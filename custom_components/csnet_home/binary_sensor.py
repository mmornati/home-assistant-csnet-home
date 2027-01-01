"""Binary sensors for what the unit is running right now, and for the link to CSNet Manager.

They decode ``heatingStatus.systemStatus2Flags`` the way the CSNet web app
does, plus the defrost state, and sit on the same device as the unit's
other sensors. The connection sensor says whether the last poll of CSNet
Manager brought the readings, and what went wrong when it did not. The
monitoring sensors turn on when the readings show a sign of trouble (see
health.py).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity, BinarySensorEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import CIRCUIT_1_ZONES, CIRCUIT_2_ZONES, DHW_ZONES, DOMAIN, OPST_DHW_ON
from .coordinator import CSNetHomeConfigEntry, CSNetHomeCoordinator
from .health import HEALTH_CHECKS
from .helpers import status_flags
from .sensor import SYSTEM_STATUS_FLAG_BITS, _get_heating_status_from_installation_data, unit_device_info
from .units import main_unit, unit_suffix, unit_views

_LOGGER = logging.getLogger(__name__)

# Binary sensors only read what the coordinator fetched
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class CSNetHomeBinarySensorDescription(BinarySensorEntityDescription):
    """A binary sensor read from the unit status.

    ``flag`` names a bit of systemStatus2Flags; without it the sensor reads
    ``status_key`` (anything above 0 means on, as in the web app, or one of
    ``on_values`` when given). ``needs_zone`` limits the sensor to units
    that have one of these zones.
    """

    flag: str | None = None
    status_key: str | None = None
    on_values: frozenset[int] | None = None
    needs_zone: frozenset[int] | None = None


BINARY_SENSOR_DESCRIPTIONS: tuple[CSNetHomeBinarySensorDescription, ...] = (
    CSNetHomeBinarySensorDescription(key="compressor", translation_key="compressor", device_class=BinarySensorDeviceClass.RUNNING, flag="compressor_on"),
    CSNetHomeBinarySensorDescription(key="defrost", translation_key="defrost", device_class=BinarySensorDeviceClass.RUNNING, status_key="defrosting"),
    CSNetHomeBinarySensorDescription(
        key="water_pump_1",
        translation_key="water_pump",
        translation_placeholders={"number": "1"},
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="water_pump_1",
    ),
    CSNetHomeBinarySensorDescription(
        key="water_pump_2",
        translation_key="water_pump",
        translation_placeholders={"number": "2"},
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="water_pump_2",
    ),
    CSNetHomeBinarySensorDescription(
        key="water_pump_3",
        translation_key="water_pump",
        translation_placeholders={"number": "3"},
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="water_pump_3",
    ),
    CSNetHomeBinarySensorDescription(
        key="circuit_1_demand", translation_key="circuit_demand", translation_placeholders={"circuit": "1"}, flag="c1_demand", needs_zone=CIRCUIT_1_ZONES
    ),
    CSNetHomeBinarySensorDescription(
        key="circuit_2_demand", translation_key="circuit_demand", translation_placeholders={"circuit": "2"}, flag="c2_demand", needs_zone=CIRCUIT_2_ZONES
    ),
    # The heat pump heating the tank: the unit's operation status, which the
    # web app shows as "DHW on". The electric heater below is another thing.
    CSNetHomeBinarySensorDescription(
        key="dhw_production",
        translation_key="dhw_production",
        device_class=BinarySensorDeviceClass.RUNNING,
        status_key="operationStatus",
        on_values=frozenset({OPST_DHW_ON}),
        needs_zone=DHW_ZONES,
    ),
    CSNetHomeBinarySensorDescription(
        key="dhw_heater",
        translation_key="dhw_heater",
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="dhw_heater_on",
        needs_zone=DHW_ZONES,
    ),
    CSNetHomeBinarySensorDescription(
        key="dhw_recirculation",
        translation_key="dhw_recirculation",
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="dhw_recirculation",
        needs_zone=DHW_ZONES,
    ),
    CSNetHomeBinarySensorDescription(
        key="dhw_anti_legionella",
        translation_key="dhw_anti_legionella",
        device_class=BinarySensorDeviceClass.RUNNING,
        status_key="antiLegionellaStatusDHW",
        needs_zone=DHW_ZONES,
    ),
    # Equipment an installer may or may not have fitted, which the unit does
    # not announce: there for who has it, not shown to everyone
    CSNetHomeBinarySensorDescription(
        key="backup_heater",
        translation_key="backup_heater",
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="space_heater_on",
        entity_registry_enabled_default=False,
    ),
    CSNetHomeBinarySensorDescription(
        key="boiler",
        translation_key="boiler",
        device_class=BinarySensorDeviceClass.RUNNING,
        flag="boiler_on",
        entity_registry_enabled_default=False,
    ),
    CSNetHomeBinarySensorDescription(
        key="smart_function_input",
        translation_key="smart_function_input",
        flag="smart_function_input",
        entity_registry_enabled_default=False,
    ),
    CSNetHomeBinarySensorDescription(key="forced_off", translation_key="forced_off", flag="forced_off", entity_registry_enabled_default=False),
)


CLOUD_CONNECTION_DESCRIPTION = BinarySensorEntityDescription(
    key="cloud_connection",
    translation_key="cloud_connection",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
    entity_category=EntityCategory.DIAGNOSTIC,
)


def _read(heating_status, description: CSNetHomeBinarySensorDescription) -> bool | None:
    """Return the state of one binary sensor, or None when the unit does not report it."""
    if not isinstance(heating_status, dict):
        return None
    if description.flag is not None:
        flags = status_flags(heating_status.get("systemStatus2Flags"))
        if flags is None:
            return None
        return bool(flags & (1 << SYSTEM_STATUS_FLAG_BITS[description.flag]))
    value = heating_status.get(description.status_key)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        return None
    if description.on_values is not None:
        return value in description.on_values
    return value >= 1


async def async_setup_entry(hass: HomeAssistant, entry: CSNetHomeConfigEntry, async_add_entities) -> None:
    """Set up the binary sensors of the unit."""
    coordinator = entry.runtime_data.coordinator
    # there from the start: it matters most when no reading comes
    async_add_entities([CSNetHomeCloudConnectionSensor(coordinator)])
    for unit in unit_views(coordinator):
        _add_unit_sensors(entry, unit, async_add_entities)


def _add_unit_sensors(entry: CSNetHomeConfigEntry, coordinator, async_add_entities) -> None:
    """Add the binary sensors of one unit: now, and after the polls that report more."""
    created: set[str] = set()

    @callback
    def _add_reported() -> None:
        """Add the sensors the unit reports a value for and that do not exist yet.

        Runs at setup and after every poll, so a unit status that was missing
        at setup (a failed request) does not leave the sensors out until a reload.
        """
        health = getattr(coordinator, "health", None)
        if health is not None:
            # a check gets its sensor once the unit has reported the readings it needs
            checks = [check for check in HEALTH_CHECKS if check in health.supported and f"health_{check}" not in created]
            created.update(f"health_{check}" for check in checks)
            if checks:
                async_add_entities([CSNetHomeHealthSensor(coordinator, check) for check in checks])
        if all(description.key in created for description in BINARY_SENSOR_DESCRIPTIONS):
            return
        heating_status = _get_heating_status_from_installation_data(coordinator.get_installation_devices_data())
        if not isinstance(heating_status, dict):
            return
        zone_ids = {sensor.get("zone_id") for sensor in coordinator.get_sensors_data()}
        entities = []
        for description in BINARY_SENSOR_DESCRIPTIONS:
            if description.key in created:
                continue
            if description.needs_zone is not None and not zone_ids & description.needs_zone:
                continue
            # a unit that does not report the value gets no entity instead of an unknown one
            if _read(heating_status, description) is None:
                continue
            created.add(description.key)
            entities.append(CSNetHomeBinarySensor(coordinator, description))
        if entities:
            async_add_entities(entities)

    _add_reported()
    entry.async_on_unload(coordinator.async_add_listener(_add_reported))


class CSNetHomeBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """Something the unit is running or asking for right now."""

    _attr_has_entity_name = True
    entity_description: CSNetHomeBinarySensorDescription

    def __init__(self, coordinator: CSNetHomeCoordinator, description: CSNetHomeBinarySensorDescription) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{DOMAIN}-binary-{description.key}{unit_suffix(coordinator)}"

    def _heating_status(self):
        """Return the unit status of the last poll."""
        return _get_heating_status_from_installation_data(self.coordinator.get_installation_devices_data())

    @property
    def is_on(self) -> bool | None:
        """Return True when the unit reports this as running or active."""
        return _read(self._heating_status(), self.entity_description)

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device of the unit, the one its sensors are on."""
        return unit_device_info(self.coordinator)


class CSNetHomeHealthSensor(CoordinatorEntity, BinarySensorEntity):
    """A sign of trouble the monitoring found in the unit's readings: on while it lasts."""

    _attr_has_entity_name = True
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: CSNetHomeCoordinator, check: str) -> None:
        """Initialize the sensor of one check."""
        super().__init__(coordinator)
        self._check = check
        self.entity_description = BinarySensorEntityDescription(key=f"health_{check}", translation_key=f"health_{check}")
        self._attr_unique_id = f"{DOMAIN}-health-{check}{unit_suffix(coordinator)}"

    @property
    def is_on(self) -> bool:
        """Return True while the problem goes on."""
        return self.coordinator.health.is_raised(self._check)

    @property
    def extra_state_attributes(self) -> dict:
        """Return the values that tell the problem and since when, nothing while there is none."""
        issue = self.coordinator.health.active.get(self._check)
        if issue is None:
            return {}
        return {**issue.values, "since": dt_util.utc_from_timestamp(issue.since).isoformat()}

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device of the unit, the one its sensors are on."""
        return unit_device_info(self.coordinator)


class CSNetHomeCloudConnectionSensor(CoordinatorEntity, BinarySensorEntity):
    """Whether the last poll of CSNet Manager brought the readings, and what went wrong when not."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: CSNetHomeCoordinator) -> None:
        """Initialize the connection sensor."""
        super().__init__(coordinator)
        self.entity_description = CLOUD_CONNECTION_DESCRIPTION
        self._attr_unique_id = f"{DOMAIN}-cloud-connection"

    @property
    def available(self) -> bool:
        """Stay available when the polls fail: that is what it reports."""
        return True

    @property
    def is_on(self) -> bool | None:
        """Return True when the last poll brought the readings, None before the first poll."""
        return self.coordinator.connection.connected

    @property
    def extra_state_attributes(self) -> dict:
        """Return what went wrong, when, and how often."""
        return self.coordinator.connection.as_attributes()

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device of the unit, the one its sensors are on."""
        return unit_device_info(main_unit(self.coordinator))
