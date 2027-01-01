"""Energy the CSNet server has recorded for the unit, and COP from a real electricity meter.

The server keeps, per indoor unit, hourly, daily and monthly records of the
heat produced (``capacity``) and, for units with a pulse meter, of the
electricity taken (``input``), per use. These are the figures of the web
app's consumption page.

A COP needs the electricity too. Most units have no pulse meter, so the user
can name any Home Assistant energy sensor that measures the heat pump; the
COP is then server heat divided by what that sensor counted.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN, UnitOfEnergy
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .helpers import time_between
from .units import unit_suffix

_LOGGER = logging.getLogger(__name__)

# The uses the server splits energy by, with the name shown for each
USES = {
    "spaceHeating": "space heating",
    "spaceCooling": "space cooling",
    "dhw": "hot water",
    "swp": "pool",
}
HEAT = "capacity"
ELECTRICITY = "input"

METER_STORAGE_VERSION = 1
# A period only counts as measured from its start when the meter was read this soon after it began
PERIOD_START_TOLERANCE = timedelta(minutes=20)
# Below this much electricity a ratio says nothing (the server counts heat in whole kWh)
MIN_ELECTRICITY_FOR_COP_KWH = 0.5
# Longest time one reading of the estimated power may stand for
ESTIMATE_MAX_INTEGRATION_HOURS = 10 / 60
# The running total of the estimate is written at most this often (and on shutdown)
ESTIMATE_SAVE_DELAY_S = 60
# The unit's heat counter (`unitCapacity`, whole kWh) goes back to 0 after 249
# (seen on a Yutaki S 8 HP, 21 November 2026); CSNet's hourly heat is its rise
UNIT_HEAT_COUNTER_WRAP = 250
# A drop is the counter starting over when the kWh it means are no more than this,
# or than the most heat the unit can make in the time between the readings; else a reset
UNIT_HEAT_COUNTER_WRAP_MARGIN = 30
UNIT_HEAT_MAX_KW = 30
# After a longer gap the counter may have gone round more than once: start again from the reading
UNIT_HEAT_COUNTER_MAX_GAP = timedelta(hours=24)
# Electricity recorded by the server counts as metered from this share of the recorded heat
MIN_ELECTRICITY_SHARE = 0.05
RECENT_MONTHS = 3


def meter_storage_key(entry_id: str) -> str:
    """Return the storage key of the meter readings kept for an entry."""
    return f"{DOMAIN}.energy_meter.{entry_id}"


def estimated_meter_storage_key(entry_id: str) -> str:
    """Return the storage key of the period readings of the estimated electricity."""
    return f"{DOMAIN}.estimated_meter.{entry_id}"


def produced_energy_storage_key(entry_id: str) -> str:
    """Return the storage key of the heat the integration measured, by use and period."""
    return f"{DOMAIN}.produced_energy.{entry_id}"


def auto_heat_storage_key(entry_id: str) -> str:
    """Return the storage key of the heat of the automatic source, by hour, day and period."""
    return f"{DOMAIN}.auto_heat.{entry_id}"


def unit_heat_storage_key(entry_id: str) -> str:
    """Return the storage key of the heat counted from the unit's own heat counter."""
    return f"{DOMAIN}.unit_heat.{entry_id}"


def estimated_energy_storage_key(entry_id: str) -> str:
    """Return the storage key of the running total of the estimated electricity."""
    return f"{DOMAIN}.estimated_energy.{entry_id}"


def _amount(record, kind: str, use: str | None) -> float:
    """Return the kWh of one record, for one use or for all of them."""
    block = record.get(kind) if isinstance(record, dict) else None
    if not isinstance(block, dict):
        return 0.0
    uses = (use,) if use else tuple(USES)
    total = 0.0
    for key in uses:
        value = block.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
            total += value
    return total


def _matches(record, **parts) -> bool:
    """Return True when the record's time has these parts (year, month, day, hour)."""
    when = record.get("time") if isinstance(record, dict) else None
    return isinstance(when, dict) and all(when.get(name) == value for name, value in parts.items())


def _records(energy, period: str):
    """Yield the records of one period (hourly, daily, monthly) of every indoor unit."""
    if not isinstance(energy, list):
        return
    for unit in energy:
        records = unit.get(period) if isinstance(unit, dict) else None
        if isinstance(records, list):
            yield from records


def _units(energy):
    """Yield the indoor units of the records."""
    if isinstance(energy, list):
        for unit in energy:
            if isinstance(unit, dict):
                yield unit


def energy_on_day(energy, day: date, kind: str, use: str | None = None, before_hour: int | None = None) -> float | None:
    """Return the kWh of one day, or None when the server's records were never read.

    For each indoor unit the hours of the day are added up when it has any,
    so a day in progress is counted up to the last full hour; a unit without
    hours for that day contributes the day's own record. With ``before_hour``
    only the hours before it count (the hours that are complete).
    """
    if not isinstance(energy, list):
        return None
    total = 0.0
    for unit in _units(energy):
        hours = [r for r in unit.get("hourly") or [] if _matches(r, year=day.year, month=day.month, day=day.day)]
        if hours or before_hour is not None:
            total += sum(_amount(r, kind, use) for r in hours if before_hour is None or (r["time"].get("hour") or 0) < before_hour)
        else:
            total += sum(_amount(r, kind, use) for r in unit.get("daily") or [] if _matches(r, year=day.year, month=day.month, day=day.day))
    return total


def energy_in_hour(energy, day: date, hour: int, kind: str, use: str | None = None) -> float | None:
    """Return the kWh the server recorded for one hour of one day, or None when no unit has a record for that hour."""
    found = False
    total = 0.0
    for record in _records(energy, "hourly"):
        if _matches(record, year=day.year, month=day.month, day=day.day, hour=hour):
            found = True
            total += _amount(record, kind, use)
    return total if found else None


def hours_complete_on_day(energy, day: date) -> int | None:
    """Return how many hours of the day the server has recorded (the hour after the last record), or None.

    The record stamped with hour h holds the energy of h:00 to h+1:00 and
    appears a few minutes after that hour has ended.
    """
    hours = [
        r["time"].get("hour")
        for r in _records(energy, "hourly")
        if _matches(r, year=day.year, month=day.month, day=day.day) and isinstance(r["time"].get("hour"), int)
    ]
    return max(hours) + 1 if hours else None


def energy_in_month(energy, day: date, kind: str, use: str | None = None) -> float | None:
    """Return the kWh of the month the day is in, or None when the records were never read."""
    if not isinstance(energy, list):
        return None
    months = [r for r in _records(energy, "monthly") if _matches(r, year=day.year, month=day.month)]
    if months:
        return sum(_amount(r, kind, use) for r in months)
    return sum(_amount(r, kind, use) for r in _records(energy, "daily") if _matches(r, year=day.year, month=day.month))


def has_energy(energy, kind: str, use: str | None = None, period: str = "monthly") -> bool:
    """Return True when the server has ever recorded this kind of energy (for this use)."""
    return any(_amount(r, kind, use) > 0 for r in _records(energy, period))


def has_pulse_meter(energy) -> bool:
    """Return True when the recorded electricity is that of a real meter.

    A unit without a pulse meter still gets a stray kWh now and then in the
    server's records. A real meter records electricity in proportion to the
    heat: at least MIN_ELECTRICITY_SHARE of it (a COP of 20 at the very most),
    over the last RECENT_MONTHS months on record.
    """
    months = sorted(
        (r for r in _records(energy, "monthly") if isinstance(r, dict) and isinstance(r.get("time"), dict)),
        key=lambda r: (r["time"].get("year") or 0, r["time"].get("month") or 0),
    )
    # the last months only: a meter fitted recently must not be judged against years without one
    recent = months[-RECENT_MONTHS:]
    heat = sum(_amount(r, HEAT, None) for r in recent)
    electricity = sum(_amount(r, ELECTRICITY, None) for r in recent)
    return electricity > 0 and electricity >= heat * MIN_ELECTRICITY_SHARE


@dataclass(frozen=True, kw_only=True)
class ServerEnergyDescription(SensorEntityDescription):
    """An energy figure read from the server's records."""

    kind: str = HEAT
    span: str = "today"  # today, yesterday or month
    use: str | None = None


def server_energy_descriptions(
    energy, heat_uses: list[str] | None = None, electricity: str | None = None, heat_label: str = "calculated"
) -> list[ServerEnergyDescription]:
    """Return the heat and electricity sensors of the unit.

    Each is named by what it is, the period and where it comes from: "Heat
    today (csnet)", "Electricity this month (metered)". With ``heat_uses`` the
    heat is counted by the integration (``heat_label``: "calculated", or
    "auto" for CSNet's hours with the calculated heat where CSNet missed
    them): its sensors always exist, split by those uses; else it is what the
    server recorded.
    ``electricity`` is "metered" or "estimated" when the electricity is the
    user's meter or the integration's estimate: its sensors always exist.
    Without it, they show what the server recorded, for a unit with a pulse
    meter only. Today's electricity is Electricity today, a sensor of its own.
    """
    common = {
        "device_class": SensorDeviceClass.ENERGY,
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "suggested_display_precision": 0,
    }
    # TOTAL with a reset time, not TOTAL_INCREASING: the server may correct a
    # figure downwards, which must not be taken for a meter reset
    increasing = {**common, "state_class": SensorStateClass.TOTAL}
    descriptions: list[ServerEnergyDescription] = []
    if heat_uses is not None or has_energy(energy, HEAT):
        heat = heat_label if heat_uses is not None else "csnet"
        descriptions += [
            ServerEnergyDescription(key="server_heat_today", translation_key=f"heat_today_{heat}", **increasing),
            ServerEnergyDescription(key="server_heat_yesterday", translation_key=f"heat_yesterday_{heat}", span="yesterday", **common),
            ServerEnergyDescription(key="server_heat_month", translation_key=f"heat_month_{heat}", span="month", **increasing),
        ]
        used = heat_uses if heat_uses is not None else [use for use in USES if has_energy(energy, HEAT, use)]
        if len(used) > 1:
            # with a single use the split would repeat the total
            descriptions += [
                ServerEnergyDescription(
                    key=f"server_heat_today_{use.lower()}",
                    translation_key=f"heat_today_{use.lower()}_{heat}",
                    use=use,
                    **increasing,
                )
                for use in used
            ]
    if electricity is None and has_pulse_meter(energy):
        electricity = "csnet"
    if electricity is not None:
        descriptions += [
            ServerEnergyDescription(
                key="server_electricity_yesterday",
                translation_key=f"electricity_yesterday_{electricity}",
                kind=ELECTRICITY,
                span="yesterday",
                **common,
            ),
            ServerEnergyDescription(
                key="server_electricity_month",
                translation_key=f"electricity_month_{electricity}",
                kind=ELECTRICITY,
                span="month",
                **increasing,
            ),
        ]
    return descriptions


# Removed: Electricity today, a sensor of its own, is today's electricity
REMOVED_ENERGY_KEYS = ("server_electricity_today",)


def read_span(energy, span: str, kind: str, use: str | None, now: datetime) -> float | None:
    """Return the kWh of today, yesterday or this month."""
    today = now.date()
    if span == "month":
        return energy_in_month(energy, today, kind, use)
    return energy_on_day(energy, today - timedelta(days=1) if span == "yesterday" else today, kind, use)


class CSNetHomeServerEnergySensor(CoordinatorEntity, SensorEntity):
    """Energy the CSNet server has recorded for the unit."""

    _attr_has_entity_name = True
    entity_description: ServerEnergyDescription

    def __init__(
        self,
        coordinator,
        description: ServerEnergyDescription,
        device_info,
        produced: ProducedEnergyCounter | None = None,
        tracker: MeterTracker | None = None,
        counter: EstimatedEnergyCounter | None = None,
    ) -> None:
        """Initialize the sensor.

        With ``produced`` its heat is the integration's own measure. With
        ``tracker`` its electricity is what the user's meter counted, or with
        ``counter`` too the integration's estimate, followed like a meter.
        """
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{DOMAIN}-{description.key}{unit_suffix(coordinator)}"
        self._attr_device_info = device_info
        self._produced = produced if description.kind == HEAT else None
        self._tracker = tracker if description.kind == ELECTRICITY else None
        self._counter = counter if self._tracker is not None else None
        if self._tracker is not None:
            # a meter counts in Wh: its figures are worth more than whole kWh
            self._attr_suggested_display_precision = 2

    async def async_added_to_hass(self) -> None:
        """Load the heat counted, or the meter's period readings, before the first state is written."""
        if self._tracker is not None:
            await self._tracker.async_load()
            self._follow_electricity()
        await super().async_added_to_hass()

    def _follow_electricity(self) -> None:
        """Take the period readings (the estimate is brought up to date before the sensors)."""
        self._tracker.async_update(dt_util.now())

    @callback
    def _handle_coordinator_update(self) -> None:
        """Take the meter's reading first (the heat is counted before the sensors)."""
        if self._tracker is not None:
            self._follow_electricity()
        super()._handle_coordinator_update()

    @property
    def native_value(self) -> float | None:
        """Return the kWh of the sensor's span."""
        description = self.entity_description
        now = dt_util.now()
        if self._produced is not None:
            value = self._produced.energy(description.span, description.use, now)
            return round(value, 3) if value is not None else None
        if self._tracker is not None:
            value = {
                "today": lambda: self._tracker.electricity("day", now),
                "yesterday": lambda: self._tracker.electricity_yesterday(now),
                "month": lambda: self._tracker.electricity("month", now),
            }[description.span]()
            return round(value, 3) if value is not None else None
        return read_span(self.coordinator.get_server_energy(), description.span, description.kind, description.use, now)

    @property
    def extra_state_attributes(self):
        """Say where the heat or the electricity comes from."""
        if self.entity_description.kind == HEAT:
            attributes = {"heat_source": self._produced.source if self._produced is not None else "csnet"}
            if isinstance(self._produced, AutoHeatCounter) and self.entity_description.span == "today" and self.entity_description.use is None:
                # how many of today's full hours are CSNet's, and how many the calculated heat stood in for
                sources = self._produced.hour_sources(dt_util.now())
                attributes["hours_from_csnet"] = sources["csnet"]
                attributes["hours_calculated"] = sources["calculated"]
            return attributes
        if self._tracker is None:
            return {"electricity_source": "csnet"}
        return {"electricity_source": "estimate" if self._counter is not None else "meter"}

    @property
    def last_reset(self) -> datetime | None:
        """Return when the counter started: the start of the day or of the month."""
        if self.entity_description.state_class != SensorStateClass.TOTAL:
            return None
        start = dt_util.start_of_local_day()
        return start.replace(day=1) if self.entity_description.span == "month" else start


def meter_reading_kwh(hass: HomeAssistant, entity_id: str) -> float | None:
    """Return what an energy sensor of Home Assistant counts, in kWh, or None when it has no usable reading."""
    state = hass.states.get(entity_id)
    if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN, ""):
        return None
    try:
        value = float(state.state)
    except (TypeError, ValueError):
        return None
    factor = {
        UnitOfEnergy.KILO_WATT_HOUR: 1.0,
        UnitOfEnergy.WATT_HOUR: 0.001,
        UnitOfEnergy.MEGA_WATT_HOUR: 1000.0,
    }.get(state.attributes.get("unit_of_measurement"))
    if factor is None:
        return None
    return value * factor


def _period_ids(now: datetime) -> dict[str, tuple[str, datetime]]:
    """Return, for the day and the month, the period's id and when it began."""
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return {
        "day": (now.strftime("%Y-%m-%d"), start_of_day),
        "month": (now.strftime("%Y-%m"), start_of_day.replace(day=1)),
    }


class MeterTracker:
    """Remember what the electricity meter read at the start of the day and of the month.

    The meter is a running total. To know the electricity of a period, its
    reading at the start of the period is kept (also across restarts). A
    period the meter was not read at the start of is not measured: it gets no
    figure instead of a partial one.
    """

    def __init__(self, hass: HomeAssistant, entry_id: str, entity_id: str, reader=None, storage_key: str | None = None) -> None:
        """Initialize the tracker for one meter entity.

        ``reader`` returns the running total in kWh in place of the entity's
        state: the estimated electricity is followed the same way as a meter.
        """
        self.hass = hass
        self.entity_id = entity_id
        self._reader = reader or (lambda: meter_reading_kwh(hass, entity_id))
        self._store = Store(hass, METER_STORAGE_VERSION, storage_key or meter_storage_key(entry_id))
        self._state: dict = {}
        self._loaded = False
        # a reading below the period's start, until the meter rises again and tells why
        self._dropped_to: float | None = None

    async def async_load(self) -> None:
        """Load the readings kept before the last restart; another meter's readings are dropped."""
        if self._loaded:
            return
        self._loaded = True
        try:
            stored = await self._store.async_load()
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not load the meter readings: %s", exc)
            return
        if isinstance(stored, dict) and stored.get("entity_id") == self.entity_id and isinstance(stored.get("periods"), dict):
            self._state = stored["periods"]

    @callback
    def async_update(self, now: datetime) -> None:
        """Take the meter's current reading into account."""
        reading = self._reader()
        if reading is None:
            return
        if not self._explained(reading):
            return
        reset_to, self._dropped_to = self._dropped_to, None
        changed = False
        # the reading at the start of each hour of today: what was used up to that hour
        day_id = now.strftime("%Y-%m-%d")
        hours = self._state.get("hours")
        if not isinstance(hours, dict) or hours.get("period") != day_id or not isinstance(hours.get("marks"), dict):
            hours = self._state["hours"] = {"period": day_id, "marks": {}}
            changed = True
        if str(now.hour) not in hours["marks"] and now - now.replace(minute=0, second=0, microsecond=0) <= PERIOD_START_TOLERANCE:
            hours["marks"][str(now.hour)] = reading
            changed = True
        for scope, (period, began) in _period_ids(now).items():
            current = self._state.get(scope)
            read_at_start = now - began <= PERIOD_START_TOLERANCE
            if not isinstance(current, dict) or reading < current.get("start", 0):
                # first reading, or the meter was reset: this period is not measured from its start
                start = reading if reset_to is None else reset_to
                self._state[scope] = {"period": period, "start": start, "from_start": isinstance(current, dict) is False and read_at_start}
                changed = True
            elif current.get("period") != period:
                # a new period: close the previous one if it was measured from start to end
                self._state[f"last_{scope}"] = {
                    "period": current.get("period"),
                    "energy": reading - current["start"] if current.get("from_start") and read_at_start else None,
                }
                self._state[scope] = {"period": period, "start": reading, "from_start": read_at_start}
                changed = True
        if changed:
            self.hass.async_create_task(self._async_save())

    def _explained(self, reading: float) -> bool:
        """Return False while a drop below the start of a period may be a wrong reading.

        A single 0 dropped the figures of the day and of the month. The meter
        was reset only once it counts on from the lower reading.
        """
        starts = [self._state[scope].get("start", 0) for scope in ("day", "month") if isinstance(self._state.get(scope), dict)]
        if not starts or reading >= max(starts):
            self._dropped_to = None
            return True
        if self._dropped_to is None or reading <= self._dropped_to:
            self._dropped_to = reading
            return False
        return True

    async def _async_save(self) -> None:
        """Store the readings."""
        try:
            await self._store.async_save({"entity_id": self.entity_id, "periods": self._state})
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not save the meter readings: %s", exc)

    def electricity(self, scope: str, now: datetime) -> float | None:
        """Return the kWh the meter counted since the start of today or of this month, or None when not measured."""
        current = self._state.get(scope)
        period, _began = _period_ids(now)[scope]
        if not isinstance(current, dict) or current.get("period") != period or not current.get("from_start"):
            return None
        reading = self._reader()
        if reading is None or reading < current["start"]:
            return None
        return reading - current["start"]

    def electricity_until_hour(self, now: datetime, hour: int) -> float | None:
        """Return the kWh counted today from midnight to the start of the given hour, or None when not measured.

        The server counts heat by full hours, and an hour's record arrives a
        few minutes after it ended. This is the electricity that goes with
        the heat of the hours the server has recorded.
        """
        day_id = now.strftime("%Y-%m-%d")
        day = self._state.get("day")
        hours = self._state.get("hours")
        if not isinstance(day, dict) or day.get("period") != day_id or not day.get("from_start"):
            return None
        if not isinstance(hours, dict) or hours.get("period") != day_id:
            return None
        reading = (hours.get("marks") or {}).get(str(hour))
        if not isinstance(reading, (int, float)) or reading < day["start"]:
            return None
        return reading - day["start"]

    def _closed(self, scope: str, period: str) -> float | None:
        """Return the kWh of the previous day or month when it was measured from start to end."""
        last = self._state.get(f"last_{scope}")
        if not isinstance(last, dict) or last.get("period") != period:
            return None
        return last.get("energy")

    def electricity_yesterday(self, now: datetime) -> float | None:
        """Return the kWh the meter counted over the whole of yesterday, or None when not measured."""
        return self._closed("day", (now - timedelta(days=1)).strftime("%Y-%m-%d"))

    def electricity_last_month(self, now: datetime) -> float | None:
        """Return the kWh the meter counted over the whole of last month, or None when not measured."""
        return self._closed("month", (now.replace(day=1) - timedelta(days=1)).strftime("%Y-%m"))


class EstimatedEnergyCounter:
    """A running total of the estimated electricity, kept across restarts.

    It stands in for a meter where the user has none, so the COP of the day
    and of the month can be worked out the same way: heat the server recorded
    over the electricity of the same period.
    """

    def __init__(self, hass: HomeAssistant, entry_id: str, max_hours: float = ESTIMATE_MAX_INTEGRATION_HOURS) -> None:
        """Initialize; it is fed the estimated power of each new reading."""
        self.hass = hass
        self._max_hours = max_hours
        self._store = Store(hass, METER_STORAGE_VERSION, estimated_energy_storage_key(entry_id))
        self.total_kwh = 0.0
        self._last_time: datetime | None = None
        self._loaded = False
        # a delayed save is waiting: written at once when the entry is unloaded
        self._unsaved = False

    async def async_load(self) -> None:
        """Load the total kept before the last restart."""
        if self._loaded:
            return
        self._loaded = True
        try:
            stored = await self._store.async_load()
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not load the estimated electricity: %s", exc)
            return
        if isinstance(stored, dict) and isinstance(stored.get("total_kwh"), (int, float)) and stored["total_kwh"] >= 0:
            self.total_kwh = float(stored["total_kwh"])

    def reading_kwh(self) -> float:
        """Return the running total, as a meter would."""
        return self.total_kwh

    @callback
    def async_update(self, now: datetime, watts: float) -> None:
        """Add the estimated power of a new reading for the time since the last one.

        Called once per update of the coordinator, by the listener that also
        lets the power model learn from the reading.
        """
        if self._last_time is not None and watts > 0:
            # after an outage the last reading says nothing about the gap
            hours = min(time_between(self._last_time, now).total_seconds() / 3600.0, self._max_hours)
            if hours > 0:
                self.total_kwh += watts * hours / 1000.0
                self._store.async_delay_save(self._data_to_save, ESTIMATE_SAVE_DELAY_S)
                self._unsaved = True
        self._last_time = now

    def _data_to_save(self) -> dict:
        """Return what is kept across restarts."""
        return {"total_kwh": self.total_kwh}

    async def async_flush(self) -> None:
        """Write the total now when a save is waiting.

        A delayed save is written when Home Assistant stops, not when the entry
        is reloaded: the figures counted in the last minute would be lost.
        """
        if self._unsaved:
            self._unsaved = False
            await self._store.async_save(self._data_to_save())


class ProducedEnergyCounter:
    """The heat the integration measures, per use, for today, yesterday, this month and last month.

    It stands in for the heat CSNet records, when the user chooses the
    integration's own measure or when CSNet has recorded no heat for the unit.
    It is kept across restarts. Today and this month count from when the
    integration started counting. Yesterday and last month have a figure once
    the counting had started before they began: the first, partial day or
    month has none. An outage only loses the heat of its own minutes.
    """

    # what the heat sensors say their heat is
    source = "calculated"

    def __init__(self, hass: HomeAssistant, entry_id: str, max_hours: float = ESTIMATE_MAX_INTEGRATION_HOURS, storage_key: str | None = None) -> None:
        """Initialize; it is fed the heat of each new reading."""
        self.hass = hass
        self._max_hours = max_hours
        self._store = Store(hass, METER_STORAGE_VERSION, storage_key or produced_energy_storage_key(entry_id))
        self._periods: dict = {}
        self._last_time: datetime | None = None
        self._loaded = False
        # a delayed save is waiting: written at once when the entry is unloaded
        self._unsaved = False

    async def async_load(self) -> None:
        """Load the figures kept before the last restart."""
        if self._loaded:
            return
        self._loaded = True
        try:
            stored = await self._store.async_load()
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not load the heat produced: %s", exc)
            return
        if isinstance(stored, dict) and isinstance(stored.get("periods"), dict):
            self._periods = stored["periods"]
            try:
                # the last reading before the restart: the first reading after it stands for a few minutes at most
                self._last_time = datetime.fromisoformat(stored["last_time"]) if stored.get("last_time") else None
            except (TypeError, ValueError):
                self._last_time = None
            self._restore(stored)

    def _restore(self, stored: dict) -> None:
        """Take back what a subclass keeps besides the periods."""

    def _roll(self, now: datetime) -> None:
        """Start a new day or month when one began."""
        for scope, (period, _began) in _period_ids(now).items():
            current = self._periods.get(scope)
            if isinstance(current, dict) and current.get("period") == period:
                continue
            if isinstance(current, dict):
                # the period that ended: complete unless the counting started in the middle of it
                self._periods[f"last_{scope}"] = {**current, "complete": bool(current.get("from_start"))}
            # counted from its start when the counting was already going on before
            self._periods[scope] = {"period": period, "from_start": isinstance(current, dict), "uses": {}}

    @callback
    def async_update(self, now: datetime, watts: float, use: str | None) -> None:
        """Add the heat of a new reading, to its use, for the time since the last one.

        Called once per update of the coordinator, by the listener that also
        lets the power model learn from the reading.
        """
        hours = time_between(self._last_time, now).total_seconds() / 3600.0 if self._last_time is not None else None
        self._roll(now)
        if hours is not None and watts > 0 and use:
            # after an outage the last reading says nothing about the gap
            self._add(watts * min(hours, self._max_hours) / 1000.0, use)
        self._last_time = now
        # saved a minute later at most, when Home Assistant stops, and when the entry is unloaded
        self._delay_save()

    def _delay_save(self) -> None:
        """Save the figures a minute later at most."""
        self._store.async_delay_save(self._data_to_save, ESTIMATE_SAVE_DELAY_S)
        self._unsaved = True

    async def async_flush(self) -> None:
        """Write the figures now when a save is waiting.

        A delayed save is written when Home Assistant stops, not when the entry
        is reloaded (settings changed, disabled then enabled): the heat counted
        in the last minute would be lost, and the first reading after the
        reload would count from an older one.
        """
        if self._unsaved:
            self._unsaved = False
            await self._store.async_save(self._data_to_save())

    def _data_to_save(self) -> dict:
        """Return what is kept across restarts."""
        return {"periods": self._periods, "last_time": self._last_time.isoformat() if self._last_time else None}

    def energy(self, span: str, use: str | None, now: datetime) -> float | None:
        """Return the kWh of today, yesterday, this month or last month (of one use, or all), or None when not counted."""
        today = now.date()
        if span in ("today", "month"):
            scope = "day" if span == "today" else "month"
            period = _period_ids(now)[scope][0]
            bucket = self._periods.get(scope)
            if not isinstance(bucket, dict) or bucket.get("period") != period:
                # nothing counted yet in this period
                return 0.0
        else:
            scope = "day" if span == "yesterday" else "month"
            period = (today - timedelta(days=1)).strftime("%Y-%m-%d") if span == "yesterday" else (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
            bucket = self._periods.get(f"last_{scope}")
            if not isinstance(bucket, dict) or bucket.get("period") != period or not bucket.get("complete"):
                return None
        uses = bucket.get("uses") or {}
        return float(sum(uses.values()) if use is None else uses.get(use, 0.0))

    def _add(self, kwh: float, use: str) -> None:
        """Add heat to today and this month."""
        for scope in ("day", "month"):
            uses = self._periods[scope]["uses"]
            uses[use] = uses.get(use, 0.0) + kwh


def _records_by_hour_and_day(energy) -> tuple[dict, dict]:
    """Return the heat the server recorded, by use, per (day, hour) and per day.

    A day is its daily record, or the sum of its hours when it has no daily
    record. An hourly record of more heat than the unit can make in an hour
    is left out: the oldest hour CSNet keeps has been seen holding a running
    total (23121 kWh for one hour of 8 November 2026, a day of 80 kWh).
    Every indoor unit is added up.
    """
    hours: dict = {}
    for record in _records(energy, "hourly"):
        when = record.get("time") if isinstance(record, dict) else None
        try:
            key = (date(when["year"], when["month"], when["day"]), int(when["hour"]))
        except (KeyError, TypeError, ValueError):
            continue
        if _amount(record, HEAT, None) > UNIT_HEAT_MAX_KW:
            continue
        uses = hours.setdefault(key, dict.fromkeys(USES, 0.0))
        for use in USES:
            uses[use] += _amount(record, HEAT, use)
    days: dict = {}
    for record in _records(energy, "daily"):
        when = record.get("time") if isinstance(record, dict) else None
        try:
            day = date(when["year"], when["month"], when["day"])
        except (KeyError, TypeError, ValueError):
            continue
        total = days.setdefault(day, dict.fromkeys(USES, 0.0))
        for use in USES:
            total[use] += _amount(record, HEAT, use)
    # the days known only by their hours
    only_hours = {day for day, _hour in hours} - set(days)
    for (day, _hour), uses in hours.items():
        if day not in only_hours:
            continue
        total = days.setdefault(day, dict.fromkeys(USES, 0.0))
        for use in USES:
            total[use] += uses[use]
    return hours, days


# The automatic source keeps CSNet's heat of an hour unless the integration measured
# at least this much heat in that hour and CSNet recorded less than this share of it
AUTO_MIN_HOUR_KWH = 1.5
AUTO_MIN_SHARE = 0.5
# Today and this month hold their figure through a step back of up to this much (or
# share of it): CSNet's whole kWh replacing calculated heat. A larger one is shown.
AUTO_FLOOR_KWH = 3.0
AUTO_FLOOR_SHARE = 0.1


class AutoHeatCounter(ProducedEnergyCounter):
    """The heat CSNet records, hour by hour, with the calculated heat for the hours CSNet missed.

    CSNet records the unit's heat by full hours, from the unit's own figures:
    the better measure, when it arrives. It sometimes fails to: hours without
    a record, or with almost nothing while the unit was heating (seen on
    22 and 23 November 2026, while the CSNet gateway was reported offline).
    The integration also measures the heat itself, from the water flow and
    temperatures, at every reading. For each full hour this keeps CSNet's
    heat, unless CSNet has no record for it or recorded less than half of
    what the integration measured (at least AUTO_MIN_HOUR_KWH): then the
    integration's heat stands in. The hour in progress, which CSNet records
    only after it ends, is the integration's.

    The integration's heat of today and yesterday is kept by hour, the heat
    of each finished day of this month and last month by day, across
    restarts. Days before the counting started are CSNet's.
    """

    source = "auto"

    def __init__(self, hass: HomeAssistant, entry_id: str, energy_reader, max_hours: float = ESTIMATE_MAX_INTEGRATION_HOURS) -> None:
        """Initialize; ``energy_reader`` returns CSNet's energy records, it is fed the calculated heat of each reading."""
        super().__init__(hass, entry_id, max_hours, storage_key=auto_heat_storage_key(entry_id))
        self._energy_reader = energy_reader
        self._now: datetime | None = None

    @callback
    def async_update(self, now: datetime, watts: float, use: str | None) -> None:
        """Count the heat of a new reading, in the hour it was read in."""
        self._now = now
        # an hour with a reading was measured, also when nothing was produced in it
        self._periods.setdefault("hours", {}).setdefault(now.strftime("%Y-%m-%d"), {}).setdefault(str(now.hour), {})
        super().async_update(now, watts, use)

    def _add(self, kwh: float, use: str) -> None:
        """Add heat to today, this month and the hour of the reading."""
        super()._add(kwh, use)
        if self._now is not None:
            bucket = self._periods["hours"][self._now.strftime("%Y-%m-%d")][str(self._now.hour)]
            bucket[use] = bucket.get(use, 0.0) + kwh

    def _roll(self, now: datetime) -> None:
        """Keep the hours of today and yesterday, the total of each older day of this month and last month.

        A day's total is taken when its hours are let go, the day after it
        ended: CSNet has recorded its last hour by then.
        """
        super()._roll(now)
        today = now.date()
        yesterday = (today - timedelta(days=1)).isoformat()
        hours_kept = self._periods.setdefault("hours", {})
        days_kept = self._periods.setdefault("days", {})
        older = [day for day in hours_kept if day < yesterday]
        energy = self._energy()
        # right after a start CSNet's records are not read yet: the hours wait for them
        if older and energy is not None:
            recorded = _records_by_hour_and_day(energy)
            for day in older:
                try:
                    days_kept[day] = self._day(date.fromisoformat(day), 24, *recorded)[0]
                except ValueError:
                    pass
                del hours_kept[day]
        first_of_last_month = (today.replace(day=1) - timedelta(days=1)).replace(day=1).isoformat()
        for day in [day for day in days_kept if day < first_of_last_month]:
            del days_kept[day]
        # the floors of today and this month belong to their own period
        periods = (today.isoformat(), today.strftime("%Y-%m"))
        shown = self._periods.setdefault("shown", {})
        for key in [key for key, value in shown.items() if not isinstance(value, list) or value[:1] and value[0] not in periods]:
            del shown[key]

    def _energy(self):
        """Return CSNet's energy records, or None."""
        try:
            return self._energy_reader()
        except Exception:  # pylint: disable=broad-except
            return None

    def _hour(self, day: date, hour: int, recorded_hours: dict) -> tuple[dict, str | None]:
        """Return the heat of one full hour by use, and where it comes from: "csnet", "calculated" or None (unknown)."""
        measured = ((self._periods.get("hours") or {}).get(day.isoformat()) or {}).get(str(hour))
        recorded = recorded_hours.get((day, hour))
        if recorded is None:
            return (dict(measured), "calculated") if measured is not None else ({}, None)
        if measured is None:
            return dict(recorded), "csnet"
        measured_total = sum(measured.values())
        if measured_total >= AUTO_MIN_HOUR_KWH and sum(recorded.values()) < measured_total * AUTO_MIN_SHARE:
            return dict(measured), "calculated"
        # the same test for each use: CSNet may keep the heating and miss the hot water of the hour
        uses = dict(recorded)
        source = "csnet"
        for use, kwh in measured.items():
            if kwh >= AUTO_MIN_HOUR_KWH and uses.get(use, 0.0) < kwh * AUTO_MIN_SHARE:
                uses[use] = kwh
                source = "calculated"
        return uses, source

    def _day(self, day: date, hours: int, recorded_hours: dict, recorded_days: dict) -> tuple[dict, dict]:
        """Return the heat of the first ``hours`` full hours of a day by use, and how many hours came from where.

        A day whose hours the integration did not keep is the total kept for
        it, else CSNet's day (its daily record, or its hours without one).
        """
        counts = {"csnet": 0, "calculated": 0, "unknown": 0}
        total: dict = {}
        if day.isoformat() not in (self._periods.get("hours") or {}):
            kept = (self._periods.get("days") or {}).get(day.isoformat())
            if kept is not None:
                return dict(kept), counts
            recorded = recorded_days.get(day)
            if recorded is not None:
                return dict(recorded), {"csnet": hours, "calculated": 0, "unknown": 0}
            counts["unknown"] = hours
            return total, counts
        for hour in range(hours):
            uses, source = self._hour(day, hour, recorded_hours)
            counts[source or "unknown"] += 1
            for use, kwh in uses.items():
                total[use] = total.get(use, 0.0) + kwh
        if hours == 24 and counts["unknown"] and day in recorded_days and not any(key[0] == day for key in recorded_hours):
            # counted from the middle of the day, with CSNet's whole day on record but not its hours: CSNet's day
            return dict(recorded_days[day]), {"csnet": 24, "calculated": 0, "unknown": 0}
        return total, counts

    def _today(self, now: datetime, recorded_hours: dict, recorded_days: dict) -> tuple[dict, dict]:
        """Return today's heat by use (the full hours, then the hour in progress) and the hours' sources."""
        total, counts = self._day(now.date(), now.hour, recorded_hours, recorded_days)
        current = ((self._periods.get("hours") or {}).get(now.date().isoformat()) or {}).get(str(now.hour)) or {}
        for use, kwh in current.items():
            total[use] = total.get(use, 0.0) + kwh
        return total, counts

    def hour_sources(self, now: datetime) -> dict:
        """Return how many of today's full hours have CSNet's heat, the calculated heat, or none."""
        recorded_hours, recorded_days = _records_by_hour_and_day(self._energy())
        return self._today(now, recorded_hours, recorded_days)[1]

    def heat_by_hour(self, now: datetime, hours, uses: tuple[str, ...]) -> dict[int, float]:
        """Return today's heat of the given uses in each of the given hours: the hour in progress as counted so far."""
        recorded_hours, _recorded_days = _records_by_hour_and_day(self._energy())
        today = now.date()
        found = {}
        for hour in hours:
            if hour == now.hour:
                heat = ((self._periods.get("hours") or {}).get(today.isoformat()) or {}).get(str(hour)) or {}
            else:
                heat = self._hour(today, hour, recorded_hours)[0]
            found[hour] = sum(heat.get(use, 0.0) for use in uses)
        return found

    def energy(self, span: str, use: str | None, now: datetime) -> float | None:
        """Return the kWh of today, yesterday, this month or last month (of one use, or all), or None when unknown.

        Today and this month never go down: when CSNet's record of an hour,
        in whole kWh, replaces a little more calculated heat, the figure
        stays where it was until the heat that follows makes up for it.
        """
        value = self._compute(span, use, now)
        if span not in ("today", "month") or value is None:
            return value
        period = _period_ids(now)["day" if span == "today" else "month"][0]
        shown = self._periods.setdefault("shown", {})
        key = f"{span}:{use or 'all'}"
        last = shown.get(key)
        if isinstance(last, list) and len(last) == 2 and last[0] == period and value < last[1]:
            # a small step back is CSNet's rounding and is held; a large one is a correction of the records, shown
            if last[1] - value <= max(AUTO_FLOOR_KWH, last[1] * AUTO_FLOOR_SHARE):
                return float(last[1])
        shown[key] = [period, value]
        return value

    def _compute(self, span: str, use: str | None, now: datetime) -> float | None:
        """Return the kWh of a span as the hours' sources give it."""
        recorded_hours, recorded_days = _records_by_hour_and_day(self._energy())
        today = now.date()

        def pick(uses: dict) -> float:
            return float(sum(uses.values()) if use is None else uses.get(use, 0.0))

        if span == "today":
            return pick(self._today(now, recorded_hours, recorded_days)[0])
        if span == "yesterday":
            uses, counts = self._day(today - timedelta(days=1), 24, recorded_hours, recorded_days)
            return None if counts["unknown"] else pick(uses)
        first = today.replace(day=1)
        if span == "month":
            last = today
        else:
            last = first - timedelta(days=1)
            first = last.replace(day=1)
        total = 0.0
        day = first
        while day <= last:
            if day == today:
                uses = self._today(now, recorded_hours, recorded_days)[0]
            else:
                uses, counts = self._day(day, 24, recorded_hours, recorded_days)
                if counts["unknown"] and span == "last_month":
                    # a day of last month nobody knows the heat of: no figure rather than a partial one
                    return None
            total += pick(uses)
            day += timedelta(days=1)
        return total


class UnitHeatCounter(ProducedEnergyCounter):
    """The heat the unit counts itself, read from its heat counter, for today, yesterday, this month and last month.

    The unit reports a running total of the heat it produced in whole kWh
    (``unitCapacity``), which starts over after 249. CSNet's hourly heat is
    the rise of that counter; counting the rise here gives the same figure
    without CSNet's records, also while CSNet fails to record it. The last
    reading is kept across restarts, so the heat of an outage is counted too
    (on the day it ends).

    A rise counts only when the compressor ran at one of the two readings:
    the counter keeps rising while the compressor is stopped and the pump
    runs, by 20 to 40 kWh a day on a unit that cycles, with nothing to make
    that heat. Counting the rise while the compressor ran at either reading
    keeps the step the counter shows just after a stop.
    """

    source = "unit_counter"

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        """Initialize; it is fed the counter of each new reading."""
        super().__init__(hass, entry_id, storage_key=unit_heat_storage_key(entry_id))
        self._last_reading: int | None = None
        # whether the compressor ran at the last reading (None: not known)
        self._last_running: bool | None = None
        # a drop of the counter not yet confirmed by the next reading
        self._dropped_to: int | None = None
        # whether the counter ever rose: a unit whose counter stands still gets no sensors
        self.has_counted = False

    def _restore(self, stored: dict) -> None:
        """Take back the last reading of the counter."""
        reading = stored.get("last_reading")
        self._last_reading = reading if isinstance(reading, int) and not isinstance(reading, bool) else None
        self.has_counted = stored.get("has_counted") is True

    @staticmethod
    def rise(previous: int, reading: int, hours: float = 0.0) -> int | None:
        """Return the kWh between two readings `hours` apart, or None when the counter was reset.

        A drop is the counter starting over when the kWh across the wrap are few
        (249, then 2), or no more than the unit can make in the time between the
        readings (150, then 20 after a night without readings). A small step back
        near the top (245, then 244) is no wrap: it would mean 249 kWh in minutes.
        A rise of more than the unit can make in that time is no heat either
        (24, then 116 a minute later, after a wrong reading of 24).
        """
        most = max(UNIT_HEAT_COUNTER_WRAP_MARGIN, UNIT_HEAT_MAX_KW * hours)
        if reading >= previous:
            return reading - previous if reading - previous <= most else None
        wrap = UNIT_HEAT_COUNTER_WRAP if previous < UNIT_HEAT_COUNTER_WRAP else 256
        across = wrap - previous + reading
        if across <= most:
            # the counter started over
            return across
        return None

    @callback
    def async_update_reading(self, now: datetime, reading, use: str | None, compressor_running: bool | None = None) -> None:
        """Add the rise of the counter since the last reading to the use of the moment.

        `compressor_running` is None when the unit does not say: the rise then counts as before.
        """
        if not isinstance(reading, int) or isinstance(reading, bool) or reading < 0:
            return
        previous = self._last_reading
        gap = time_between(self._last_time, now) if self._last_time is not None else None
        ran = compressor_running is not False or self._last_running is True
        self._last_running = compressor_running
        self._roll(now)
        if previous is not None and gap is not None and timedelta(0) <= gap <= UNIT_HEAT_COUNTER_MAX_GAP:
            kwh = self.rise(previous, reading, gap.total_seconds() / 3600)
            if kwh is None and reading < previous and self._dropped_to is None:
                # A drop that is no wrap: a wrong reading (CSNet sent 24 once between two
                # readings of 116 on 24 November 2026) or the counter reset. Keep the last
                # reading until the next one says which.
                _LOGGER.debug("The unit's heat counter went from %s to %s: waiting for the next reading", previous, reading)
                self._dropped_to = reading
                self._last_time = now
                return
            if kwh is None and reading < previous and reading >= self._dropped_to:
                # the next reading goes on from the drop: the counter was reset
                _LOGGER.debug("The unit's heat counter was reset to %s: counting again from there", self._dropped_to)
                kwh = self.rise(self._dropped_to, reading, gap.total_seconds() / 3600)
                if kwh and ran:
                    self._add(float(kwh), use or "spaceHeating")
                    self.has_counted = True
            elif kwh is None:
                _LOGGER.debug("The unit's heat counter went from %s to %s: counting again from there", previous, reading)
            elif kwh and ran:
                self._add(float(kwh), use or "spaceHeating")
                self.has_counted = True
            elif kwh:
                _LOGGER.debug("The unit's heat counter rose by %s kWh with the compressor stopped: not counted", kwh)
        self._dropped_to = None
        self._last_reading = reading
        self._last_time = now
        self._delay_save()

    def _data_to_save(self) -> dict:
        """Return what is kept across restarts, with the last reading."""
        return {**super()._data_to_save(), "last_reading": self._last_reading, "has_counted": self.has_counted}


def unit_heat_descriptions(heat_uses: list[str] | None = None) -> list[ServerEnergyDescription]:
    """Return the heat sensors of the unit's own heat counter."""
    common = {
        "device_class": SensorDeviceClass.ENERGY,
        "native_unit_of_measurement": UnitOfEnergy.KILO_WATT_HOUR,
        "suggested_display_precision": 0,
    }
    increasing = {**common, "state_class": SensorStateClass.TOTAL}
    descriptions = [
        ServerEnergyDescription(key="unit_heat_today", translation_key="unit_heat_today", **increasing),
        ServerEnergyDescription(key="unit_heat_yesterday", translation_key="unit_heat_yesterday", span="yesterday", **common),
        ServerEnergyDescription(key="unit_heat_month", translation_key="unit_heat_month", span="month", **increasing),
    ]
    if heat_uses and len(heat_uses) > 1:
        descriptions += [
            ServerEnergyDescription(key=f"unit_heat_today_{use.lower()}", translation_key=f"unit_heat_today_{use.lower()}", use=use, **increasing)
            for use in heat_uses
            if use in USES
        ]
    return descriptions


@dataclass(frozen=True, kw_only=True)
class MeteredCopDescription(SensorEntityDescription):
    """A COP from server heat and metered (or estimated) electricity."""

    span: str = "today"


METERED_COP_DESCRIPTIONS = (
    MeteredCopDescription(key="metered_cop_today", translation_key="cop_today_metered"),
    MeteredCopDescription(key="metered_cop_yesterday", translation_key="cop_yesterday_metered", span="yesterday"),
    MeteredCopDescription(key="metered_cop_month", translation_key="cop_month_metered", span="month"),
    MeteredCopDescription(key="metered_cop_last_month", translation_key="cop_last_month_metered", span="last_month"),
)

# The same COPs with the estimated electricity, for an installation without a meter
ESTIMATED_COP_DESCRIPTIONS = (
    MeteredCopDescription(key="estimated_cop_today", translation_key="cop_today_estimated"),
    MeteredCopDescription(key="estimated_cop_yesterday", translation_key="cop_yesterday_estimated", span="yesterday"),
    MeteredCopDescription(key="estimated_cop_month", translation_key="cop_month_estimated", span="month"),
    MeteredCopDescription(key="estimated_cop_last_month", translation_key="cop_last_month_estimated", span="last_month"),
)


def unit_cop_descriptions(electricity: str) -> list[MeteredCopDescription]:
    """Return the COPs with the heat of the unit's own counter, the electricity "metered" or "estimated"."""
    return [
        MeteredCopDescription(key=f"unit_cop_{span}", translation_key=f"unit_cop_{span}_{electricity}", span=span)
        for span in ("today", "yesterday", "month", "last_month")
    ]


class CSNetHomeMeteredCopSensor(CoordinatorEntity, SensorEntity):
    """Heat produced divided by the electricity of the same period.

    The heat is what the server recorded, or the integration's own measure
    (``produced``). The electricity is what a meter of the user counted, or,
    without one, the integration's estimate (``counter``).
    """

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2
    entity_description: MeteredCopDescription

    def __init__(
        self,
        coordinator,
        description: MeteredCopDescription,
        device_info,
        tracker: MeterTracker,
        counter: EstimatedEnergyCounter | None = None,
        produced: ProducedEnergyCounter | None = None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{DOMAIN}-{description.key}{unit_suffix(coordinator)}"
        self._attr_device_info = device_info
        self._tracker = tracker
        self._counter = counter
        self._produced = produced

    def _follow(self) -> None:
        """Take the period readings (the heat and the estimate are brought up to date before the sensors)."""
        self._tracker.async_update(dt_util.now())

    async def async_added_to_hass(self) -> None:
        """Load the kept meter readings before the first state is written."""
        await self._tracker.async_load()
        self._follow()
        await super().async_added_to_hass()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Follow the meter at every poll."""
        self._follow()
        super()._handle_coordinator_update()

    def _figures(self) -> tuple[float | None, float | None]:
        """Return (heat, electricity) in kWh for the sensor's span."""
        now = dt_util.now()
        span = self.entity_description.span
        if self._produced is not None:
            # the integration's heat is counted as it is produced: the electricity up to now goes with it
            electricity = {
                "today": lambda: self._tracker.electricity("day", now),
                "yesterday": lambda: self._tracker.electricity_yesterday(now),
                "month": lambda: self._tracker.electricity("month", now),
                "last_month": lambda: self._tracker.electricity_last_month(now),
            }[span]()
            return self._produced.energy(span, None, now), electricity
        energy = self.coordinator.get_server_energy()
        if span == "today":
            # both up to the last hour the server has recorded: it counts heat by the hour
            complete = hours_complete_on_day(energy, now.date())
            if complete is None:
                return None, None
            return energy_on_day(energy, now.date(), HEAT, before_hour=complete), self._tracker.electricity_until_hour(now, complete)
        if span == "yesterday":
            # the last hour of yesterday is delivered a few minutes after midnight: no figure before that
            complete = hours_complete_on_day(energy, now.date() - timedelta(days=1))
            if complete is not None and complete < 24:
                return None, self._tracker.electricity_yesterday(now)
            return read_span(energy, span, HEAT, None, now), self._tracker.electricity_yesterday(now)
        if span == "last_month":
            return energy_in_month(energy, now.date().replace(day=1) - timedelta(days=1), HEAT), self._tracker.electricity_last_month(now)
        return read_span(energy, span, HEAT, None, now), self._tracker.electricity("month", now)

    @property
    def native_value(self) -> float | None:
        """Return the COP, or None while the period is not measured or too little was used."""
        heat, electricity = self._figures()
        if heat is None or electricity is None or electricity < MIN_ELECTRICITY_FOR_COP_KWH:
            return None
        return round(heat / electricity, 2)

    @property
    def extra_state_attributes(self):
        """Return the two figures the COP is made of."""
        heat, electricity = self._figures()
        return {
            "heat_kwh": round(heat, 3) if heat is not None else None,
            "heat_source": self._produced.source if self._produced is not None else "csnet",
            "electricity_kwh": round(electricity, 3) if electricity is not None else None,
            "meter": None if self._counter is not None else self._tracker.entity_id,
            "electricity_source": "estimate" if self._counter is not None else "meter",
        }
