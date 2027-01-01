"""The units of an account with several: which one is the main one, and a view of the coordinator for each (issue #343).

The unit, energy and monitoring sensors were written for one unit: they read
the first indoor unit of the answers. An account may have several (a Yutaki
S80 and a Yutaki M for issue #343). Each unit then gets its own ``UnitView``:
it answers like the coordinator, with the data of that unit only, and keeps
what is learnt and counted for it.

The main unit keeps the unique ids, the devices and the stored figures there
were before; those of the other units carry the id of their indoor unit. An
account with one unit, or with units in cascade (they work as one), has no
view at all: its sensors use the coordinator itself.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.helpers.storage import Store

from .const import CONF_POWER_SUPPLY, CONF_UNIT_POWER_SUPPLY, DEFAULT_POWER_SUPPLY, DOMAIN
from .health import HealthMonitor, HealthSettings

_LOGGER = logging.getLogger(__name__)

UNITS_STORAGE_VERSION = 1


def units_storage_key(entry_id: str) -> str:
    """Return the storage key of the roles of an entry's units."""
    return f"{DOMAIN}.units.{entry_id}"


def reported_units(installation_devices_data) -> dict[str, tuple[dict, dict]]:
    """Return {indoor unit id: (device, indoor unit)} of the units whose status CSNet sent, in the order of the answer."""
    devices = installation_devices_data.get("data") if isinstance(installation_devices_data, dict) else None
    units = {}
    for device in devices if isinstance(devices, list) else []:
        indoors = device.get("indoors") if isinstance(device, dict) else None
        for indoor in indoors if isinstance(indoors, list) else []:
            if isinstance(indoor, dict) and indoor.get("id") is not None and isinstance(indoor.get("heatingStatus"), dict) and indoor["heatingStatus"]:
                units[str(indoor["id"])] = (device, indoor)
    return units


def _known_to_csnet(coordinator) -> set[str]:
    """Return the ids of the indoor units CSNet names anywhere, also those whose status it left out of this answer."""
    answer = coordinator.get_installation_devices_data()
    devices = answer.get("data") if isinstance(answer, dict) else None
    known = {str(zone.get("parent_id")) for zone in coordinator.get_sensors_data() or []}
    for device in devices if isinstance(devices, list) else []:
        indoors = device.get("indoors") if isinstance(device, dict) else None
        known |= {str(indoor.get("id")) for indoor in indoors if isinstance(indoor, dict)} if isinstance(indoors, list) else set()
    return known


def _in_cascade(units: dict[str, tuple[dict, dict]]) -> bool:
    """Return whether some of the units work as one: their heat and power are those of the whole."""
    return any(indoor.get("cascadeMaster") is True or indoor.get("slaveOfCascade") is True for _device, indoor in units.values())


class UnitRoles:
    """Which unit is the main one, remembered so that the sensors stay on their unit when another comes or goes."""

    def __init__(self, main: str | None = None, others: list[str] | None = None) -> None:
        """Initialize with what was stored."""
        self.main = main
        self.others = list(others or [])

    @classmethod
    def from_stored(cls, stored) -> UnitRoles:
        """Return the stored roles, or none when they cannot be read."""
        if not isinstance(stored, dict) or not isinstance(stored.get("main"), str) or not isinstance(stored.get("others"), list):
            return cls()
        return cls(stored["main"], [unit for unit in stored["others"] if isinstance(unit, str)])

    def as_stored(self) -> dict[str, Any]:
        """Return what is kept across restarts."""
        return {"main": self.main, "others": list(self.others)}

    def assign(self, units, known=()) -> bool:
        """Give a role to the units that have none; return whether something changed.

        ``known`` has the units CSNet still names without sending their status.
        Nothing is decided before two units are there: CSNet may leave one out
        of an answer, and the one left would take the sensors and the history
        of the main one. The first listed is then the main one, as it was
        before there were roles. When it is gone and a unit never seen is
        there, its gateway was replaced (CSNet then gives new ids): the new one
        takes its place. A unit known as another one never does.
        """
        if self.main is None and len(units) < 2:
            return False
        before = self.as_stored()
        new = [unit for unit in units if unit != self.main and unit not in self.others]
        if new and self.main not in units and self.main not in known:
            if self.main is not None:
                _LOGGER.info("The main unit %s is gone: its sensors now show the unit %s", self.main, new[0])
            self.main = new.pop(0)
        self.others += new
        return self.as_stored() != before


class UnitView:
    """The coordinator as the sensors of one unit see it.

    Whatever is not about a single unit (listeners, the outcome of the last
    poll, the account's data) comes from the coordinator.
    """

    # What the sensor platform keeps for the unit. Here so that they are never
    # taken from the coordinator, where they would be those of another unit.
    power_calibration = None
    estimated_energy = None
    produced_energy = None
    unit_heat = None
    heat_calibration = None
    heat_source = None
    crankcase_heater = None
    backup_heater = None

    def __init__(self, coordinator, indoor_id: str, device: dict, *, is_main: bool, name: str, health: HealthMonitor) -> None:
        """Initialize the view of one indoor unit."""
        self._coordinator = coordinator
        self.indoor_id = indoor_id
        self.device_id = device.get("id")
        self.is_main = is_main
        self.name = name
        self.health = health
        # The main unit keeps the heat of every unit beside a meter of the user,
        # which may count the electricity of all of them
        self.heat_of_all_units = False
        self._devices: tuple[Any, Any] = (None, {})
        self._energy: tuple[Any, Any] = (None, None)

    def __getattr__(self, name: str):
        """Return what this view does not have from the coordinator."""
        if name == "_coordinator":
            raise AttributeError(name)
        return getattr(self._coordinator, name)

    def get_installation_devices_data(self):
        """Return the installation devices answer with this unit only, empty when CSNet left it out."""
        source = self._coordinator.get_installation_devices_data()
        if self._devices[0] is not source:
            found = reported_units(source).get(self.indoor_id)
            self._devices = (source, {**source, "data": [{**found[0], "indoors": [found[1]]}]} if found else {})
        return self._devices[1]

    def get_sensors_data(self) -> list:
        """Return the zones of this unit."""
        return [zone for zone in self._coordinator.get_sensors_data() or [] if str(zone.get("parent_id")) == self.indoor_id]

    def get_server_energy(self):
        """Return the energy records of this unit: the same list until they are read again, as with the coordinator."""
        source = self._coordinator.get_server_energy()
        if self.heat_of_all_units or not isinstance(source, list):
            return source
        if self._energy[0] is not source:
            self._energy = (source, [unit for unit in source if isinstance(unit, dict) and str(unit.get("indoorId")) == self.indoor_id])
        return self._energy[1]


def unit_suffix(coordinator) -> str:
    """Return what the unique ids, devices and stored figures of a unit end with: nothing for the main one."""
    return f"-{coordinator.indoor_id}" if isinstance(coordinator, UnitView) and not coordinator.is_main else ""


def is_other_unit(coordinator) -> bool:
    """Return whether this is the view of a unit that is not the main one."""
    return unit_suffix(coordinator) != ""


def unit_device_name(coordinator, name: str) -> str:
    """Return the name of a unit's device: with the unit's own name when it is not the main one."""
    return f"{name} {coordinator.name}" if is_other_unit(coordinator) else name


def unit_views(coordinator) -> list:
    """Return what the unit sensors are set up with: a view per unit, or the coordinator itself for a single unit."""
    return vars(coordinator).get("unit_views") or [coordinator]


def main_unit(coordinator):
    """Return the view of the main unit, or the coordinator itself for a single unit or while the main one is missing."""
    return next((view for view in unit_views(coordinator) if not is_other_unit(view)), coordinator)


def unit_power_supply(entry, coordinator) -> str:
    """Return the power supply set for a unit: in the settings for the main one, in the options for the others."""
    if not is_other_unit(coordinator):
        return entry.data.get(CONF_POWER_SUPPLY, DEFAULT_POWER_SUPPLY)
    supplies = entry.options.get(CONF_UNIT_POWER_SUPPLY)
    return supplies.get(coordinator.indoor_id, DEFAULT_POWER_SUPPLY) if isinstance(supplies, dict) else DEFAULT_POWER_SUPPLY


def _unit_names(units: dict[str, tuple[dict, dict]]) -> dict[str, str]:
    """Return a name for each unit: the one of its device in CSNet, with the unit's id when two share it."""
    names = {unit: str(device.get("name") or f"Unit {unit}").strip() for unit, (device, _indoor) in units.items()}
    shared = [name.casefold() for name in names.values()]
    return {unit: f"{name} {unit}" if shared.count(name.casefold()) > 1 and unit not in name else name for unit, name in names.items()}


async def async_setup_units(hass, entry, coordinator) -> None:
    """Remember the role of each unit and give the coordinator a view per unit, when there are several."""
    coordinator.unit_views = []
    units = reported_units(coordinator.get_installation_devices_data())
    if not units or _in_cascade(units):
        return
    store = Store(hass, UNITS_STORAGE_VERSION, units_storage_key(entry.entry_id))
    roles = UnitRoles.from_stored(await store.async_load())
    if roles.assign(units, _known_to_csnet(coordinator)):
        await store.async_save(roles.as_stored())
    if not roles.others:
        return
    settings = HealthSettings.from_options(entry.options)
    names = _unit_names(units)
    coordinator.unit_views = [
        UnitView(
            coordinator,
            unit,
            units[unit][0],
            is_main=unit == roles.main,
            name=names[unit],
            health=HealthMonitor(settings),
        )
        for unit in (roles.main, *roles.others)
        if unit in units
    ]
    # The first poll came before the views, and gave the coordinator's monitoring
    # the first unit listed, maybe not the main one: each starts afresh from it
    coordinator.async_update_units_health()
    _LOGGER.debug("Units of the account: %s", [(view.indoor_id, view.name, view.is_main) for view in coordinator.unit_views])


def has_unit_without_sensors(coordinator) -> bool:
    """Return whether CSNet reports a unit that was not there when the sensors were set up."""
    units = reported_units(coordinator.get_installation_devices_data())
    if len(units) < 2 or _in_cascade(units):
        return False
    return bool(set(units) - {view.indoor_id for view in vars(coordinator).get("unit_views") or []})


async def async_stored_suffixes(hass, entry_id: str) -> list[str]:
    """Return the suffixes of what is stored for an entry's units, the main one's ("") first."""
    roles = UnitRoles.from_stored(await Store(hass, UNITS_STORAGE_VERSION, units_storage_key(entry_id)).async_load())
    return ["", *(f"-{unit}" for unit in roles.others)]
