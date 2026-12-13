"""Server energy records, the meter tracker and the metered COP."""

import asyncio
from datetime import date, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.util import dt as dt_util

from custom_components.csnet_home.api import CSNetHomeAPI
from custom_components.csnet_home.coordinator import SERVER_ENERGY_POLL_SECONDS, SERVER_ENERGY_RETRY_SECONDS, CSNetHomeCoordinator
from custom_components.csnet_home.server_energy import (
    ELECTRICITY,
    ESTIMATED_COP_DESCRIPTIONS,
    HEAT,
    METERED_COP_DESCRIPTIONS,
    CSNetHomeMeteredCopSensor,
    CSNetHomeServerEnergySensor,
    EstimatedEnergyCounter,
    MeterTracker,
    ProducedEnergyCounter,
    UnitHeatCounter,
    energy_in_month,
    energy_on_day,
    estimated_energy_storage_key,
    estimated_meter_storage_key,
    has_energy,
    has_pulse_meter,
    hours_complete_on_day,
    meter_reading_kwh,
    meter_storage_key,
    produced_energy_storage_key,
    server_energy_descriptions,
    unit_heat_storage_key,
)
from tests.entity_names import english_name

ZERO = {"spaceHeating": 0, "spaceCooling": 0, "dhw": 0, "swp": 0}


def rec(heat=0, electricity=0, dhw=0, **when):
    """Build one record of the server."""
    return {"time": when, "input": ZERO | {"spaceHeating": electricity}, "capacity": ZERO | {"spaceHeating": heat, "dhw": dhw}}


# One unit without a pulse meter, as the maintainer's: heat only, a stray kWh of input in a month
ENERGY = [
    {
        "indoorId": 6996,
        "hourly": [rec(5, year=2026, month=11, day=13, hour=h) for h in range(8)] + [rec(4, year=2026, month=11, day=12, hour=h) for h in range(24)],
        "daily": [rec(96, year=2026, month=11, day=12), rec(88, year=2026, month=11, day=11), rec(70, year=2026, month=10, day=31)],
        "monthly": [rec(1200, 2, year=2026, month=11), rec(900, year=2026, month=10)],
    }
]
NOW = datetime(2026, 11, 13, 8, 30, tzinfo=dt_util.UTC)


def test_today_adds_up_the_hours_recorded_so_far():
    """A day in progress is counted up to its last full hour."""
    assert energy_on_day(ENERGY, date(2026, 11, 13), HEAT) == 40
    assert energy_on_day(ENERGY, date(2026, 11, 12), HEAT) == 96
    # a day with no hourly records left falls back to its daily record
    assert energy_on_day(ENERGY, date(2026, 11, 11), HEAT) == 88
    assert energy_on_day(ENERGY, date(2026, 11, 1), HEAT) == 0


def test_month_uses_the_monthly_record_then_the_days():
    """The month's own record wins; without one the days of the month are added."""
    assert energy_in_month(ENERGY, date(2026, 11, 13), HEAT) == 1200
    without_month = [dict(ENERGY[0], monthly=[])]
    assert energy_in_month(without_month, date(2026, 11, 13), HEAT) == 96 + 88


@pytest.mark.parametrize("energy", [None, "text", {}])
def test_no_records_is_unknown_not_zero(energy):
    """Before the first answer the sensors are unknown."""
    assert energy_on_day(energy, date(2026, 11, 13), HEAT) is None
    assert energy_in_month(energy, date(2026, 11, 13), HEAT) is None


def test_odd_records_are_skipped():
    """Missing blocks, text and negative values do not break the sums."""
    energy = [
        {"hourly": [{"time": {"year": 2026, "month": 11, "day": 13, "hour": 1}, "capacity": {"spaceHeating": "x", "dhw": -3}}, "junk", {"time": None}]},
        "junk",
    ]
    assert energy_on_day(energy, date(2026, 11, 13), HEAT) == 0


def test_several_indoor_units_are_added_up():
    """The installation's figure is the sum of its units."""
    two = ENERGY + [{"indoorId": 7000, "hourly": [rec(3, year=2026, month=11, day=13, hour=1)], "daily": [], "monthly": []}]
    assert energy_on_day(two, date(2026, 11, 13), HEAT) == 43


def test_unit_without_a_meter_gets_heat_sensors_only():
    """A stray kWh, in a month or in a day, is not a meter (seen on the maintainer's unit)."""
    assert has_energy(ENERGY, ELECTRICITY) is True
    assert has_pulse_meter(ENERGY) is False
    stray_day = [dict(ENERGY[0], daily=ENERGY[0]["daily"] + [rec(60, 1, year=2026, month=11, day=10)])]
    assert has_pulse_meter(stray_day) is False
    assert not [d for d in server_energy_descriptions(stray_day) if d.kind == ELECTRICITY]
    assert [d.key for d in server_energy_descriptions(ENERGY)] == ["server_heat_today", "server_heat_yesterday", "server_heat_month"]


def test_unit_with_a_meter_and_hot_water_gets_the_split_and_the_electricity():
    """Electricity sensors need electricity in proportion to the heat; the split needs two uses."""
    energy = [{"daily": [rec(50, 12, dhw=8, year=2026, month=11, day=12)], "monthly": [rec(900, 250, dhw=120, year=2026, month=11)], "hourly": []}]
    keys = [d.key for d in server_energy_descriptions(energy)]
    assert keys == [
        "server_heat_today",
        "server_heat_yesterday",
        "server_heat_month",
        "server_heat_today_spaceheating",
        "server_heat_today_dhw",
        "server_electricity_yesterday",
        "server_electricity_month",
    ]
    names = [english_name(d) for d in server_energy_descriptions(energy)]
    assert names == [
        "Heat today (csnet)",
        "Heat yesterday (csnet)",
        "Heat this month (csnet)",
        "Heat today space heating (csnet)",
        "Heat today hot water (csnet)",
        "Electricity yesterday (csnet)",
        "Electricity this month (csnet)",
    ]


@pytest.mark.parametrize("energy", [None, [], [{"hourly": [], "daily": [], "monthly": []}]])
def test_nothing_recorded_gives_no_sensors(energy):
    """No records, no entities."""
    assert server_energy_descriptions(energy) == []


def test_sensor_reads_its_span(monkeypatch):
    """Today, yesterday and this month, through the entity."""
    monkeypatch.setattr(dt_util, "now", lambda: NOW)
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    values = {d.key: CSNetHomeServerEnergySensor(coordinator, d, None).native_value for d in server_energy_descriptions(ENERGY)}
    assert values == {"server_heat_today": 40, "server_heat_yesterday": 96, "server_heat_month": 1200}


async def test_coordinator_reads_the_records_every_15_minutes_and_keeps_them_on_failure(hass, hass_storage, monkeypatch):
    """One request per 15 minutes; a failed one keeps the last records and never fails the poll."""
    clock = [1000.0]
    monkeypatch.setattr("custom_components.csnet_home.coordinator.time.monotonic", lambda: clock[0])
    api = MagicMock(spec=CSNetHomeAPI)
    api.logged_in = True
    api.async_get_elements_data = AsyncMock(side_effect=lambda: {"sensors": [], "common_data": {"name": "Home"}})
    api.async_get_installation_devices_data = AsyncMock(return_value={})
    api.async_get_installation_alarms = AsyncMock(return_value={"data": []})
    api.load_translations = AsyncMock()
    api.async_get_power_data = AsyncMock(return_value=ENERGY)
    hass.services = MagicMock()
    hass.services.async_call = AsyncMock()
    coordinator = CSNetHomeCoordinator(hass, 60, "entry", api=api)

    for _ in range(3):
        await coordinator._async_update_data()
        clock[0] += 60
    assert api.async_get_power_data.await_count == 1
    assert coordinator.get_server_energy() is ENERGY

    clock[0] += SERVER_ENERGY_POLL_SECONDS
    api.async_get_power_data.side_effect = RuntimeError("boom")
    await coordinator._async_update_data()
    assert api.async_get_power_data.await_count == 2
    # a failed request is not repeated on every poll, only after the retry delay
    api.async_get_power_data.side_effect = None
    api.async_get_power_data.return_value = None
    for _ in range(3):
        clock[0] += 60
        await coordinator._async_update_data()
    assert api.async_get_power_data.await_count == 2
    clock[0] += SERVER_ENERGY_RETRY_SECONDS
    await coordinator._async_update_data()
    assert api.async_get_power_data.await_count == 3
    assert coordinator.get_server_energy() is ENERGY


# What CSNet sent on 23 November 2026 while it had lost touch with the IOT
# module: no hourly or daily record, one stale month
EMPTIED_ENERGY = [{"indoorId": 6996, "hourly": [], "daily": [], "monthly": [rec(686, year=2025, month=10)], "cascadeMaster": False}]


async def test_records_without_hours_or_days_do_not_replace_the_last_ones(hass, hass_storage, monkeypatch, caplog):
    """An answer without hourly or daily records keeps the last records, is asked again after the retry delay, and logs once."""
    clock = [1000.0]
    monkeypatch.setattr("custom_components.csnet_home.coordinator.time.monotonic", lambda: clock[0])
    api = MagicMock(spec=CSNetHomeAPI)
    api.logged_in = True
    api.async_get_elements_data = AsyncMock(side_effect=lambda: {"sensors": [], "common_data": {"name": "Home"}})
    api.async_get_installation_devices_data = AsyncMock(return_value={})
    api.async_get_installation_alarms = AsyncMock(return_value={"data": []})
    api.load_translations = AsyncMock()
    api.async_get_power_data = AsyncMock(return_value=ENERGY)
    hass.services = MagicMock()
    hass.services.async_call = AsyncMock()
    coordinator = CSNetHomeCoordinator(hass, 60, "entry", api=api)
    await coordinator._async_update_server_energy(api)
    assert coordinator.get_server_energy() is ENERGY

    api.async_get_power_data.return_value = EMPTIED_ENERGY
    for _ in range(2):
        clock[0] += SERVER_ENERGY_POLL_SECONDS
        assert await coordinator._async_update_server_energy(api) is False
    assert coordinator.get_server_energy() is ENERGY
    assert caplog.text.count("sent no hourly or daily energy records") == 1
    # asked again after the retry delay, not a whole poll period
    clock[0] += SERVER_ENERGY_RETRY_SECONDS
    assert coordinator._server_energy_due()

    api.async_get_power_data.return_value = ENERGY[:]
    assert await coordinator._async_update_server_energy(api) is True
    assert coordinator.get_server_energy() == ENERGY
    assert "sends the hourly and daily energy records again" in caplog.text


async def test_records_without_hours_or_days_are_taken_when_there_is_nothing_better(hass):
    """A first answer without hourly or daily records is kept: an account may have only months."""
    api = MagicMock(spec=CSNetHomeAPI)
    api.async_get_power_data = AsyncMock(return_value=EMPTIED_ENERGY)
    coordinator = CSNetHomeCoordinator(hass, 60, "entry", api=api)
    assert await coordinator._async_update_server_energy(api) is True
    assert coordinator.get_server_energy() is EMPTIED_ENERGY


async def test_a_slow_energy_request_never_delays_the_readings(hass, hass_storage):
    """The records are read in the background: the poll ends first, one request at a time, listeners told on arrival."""
    release = asyncio.Event()

    async def slow_records():
        await release.wait()
        return ENERGY

    api = MagicMock(spec=CSNetHomeAPI)
    api.logged_in = True
    api.async_get_elements_data = AsyncMock(side_effect=lambda: {"sensors": [], "common_data": {"name": "Home"}})
    api.async_get_installation_devices_data = AsyncMock(return_value={})
    api.async_get_installation_alarms = AsyncMock(return_value={"data": []})
    api.load_translations = AsyncMock()
    api.async_get_power_data = AsyncMock(side_effect=slow_records)
    coordinator = CSNetHomeCoordinator(hass, 60, "entry", api=api)
    told = []
    coordinator.async_add_listener(lambda: told.append(coordinator.get_server_energy()))

    # two polls while the records are on their way: both end, and the request is not sent twice
    await asyncio.wait_for(coordinator._async_update_data(), 1)
    await asyncio.wait_for(coordinator._async_update_data(), 1)
    assert api.async_get_power_data.await_count == 1
    assert coordinator.get_server_energy() is None

    release.set()
    await hass.async_block_till_done(wait_background_tasks=True)
    assert coordinator.get_server_energy() is ENERGY
    # the sensors that need the records hear of them now, not at the next poll
    assert told and told[-1] is ENERGY


async def test_the_energy_records_get_a_longer_wait(hass):
    """The energy records take CSNet 5 to 20 s: they get 60 s, the readings keep 10 s."""
    from custom_components.csnet_home.const import DEFAULT_API_TIMEOUT, ENERGY_RECORDS_TIMEOUT  # pylint: disable=import-outside-toplevel

    api = CSNetHomeAPI(hass, "user", "pass")
    api.logged_in = True
    api.session = MagicMock(closed=False)
    api._async_get_json = AsyncMock(return_value={"data": ENERGY})
    assert await api.async_get_power_data() == ENERGY
    assert api._async_get_json.await_args.kwargs["timeout"] == ENERGY_RECORDS_TIMEOUT == 60
    assert DEFAULT_API_TIMEOUT == 10


def _set_meter(hass, value, unit="kWh"):
    """Set the state of the user's energy sensor."""
    hass.states.async_set("sensor.any_meter", value, {"unit_of_measurement": unit, "device_class": "energy"})


@pytest.mark.parametrize(
    ("state", "unit", "expected"),
    [
        ("1234.5", "kWh", 1234.5),
        ("1500", "Wh", 1.5),
        ("2", "MWh", 2000.0),
        ("unavailable", "kWh", None),
        ("unknown", "kWh", None),
        ("abc", "kWh", None),
        ("5", "W", None),
        ("5", None, None),
    ],
)
async def test_meter_reading_in_kwh(hass, state, unit, expected):
    """Any energy sensor works: its unit is converted, anything unusable is no reading."""
    _set_meter(hass, state, unit)
    assert meter_reading_kwh(hass, "sensor.any_meter") == expected
    assert meter_reading_kwh(hass, "sensor.missing") is None


def at(day, hour, minute=0, month=11):
    """Return a local time in November 2026."""
    return datetime(2026, month, day, hour, minute, tzinfo=dt_util.UTC)


async def test_a_day_is_measured_only_when_the_meter_was_read_at_its_start(hass, hass_storage):
    """Started in the middle of a day: no figure for it; the next day is measured."""
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()

    _set_meter(hass, "100.0")
    tracker.async_update(at(12, 15, 0))
    _set_meter(hass, "110.0")
    assert tracker.electricity("day", at(12, 20, 0)) is None

    # first poll after midnight
    _set_meter(hass, "112.0")
    tracker.async_update(at(13, 0, 1))
    _set_meter(hass, "115.5")
    assert tracker.electricity("day", at(13, 8, 0)) == pytest.approx(3.5)
    # the 12th was not measured from its start: no figure for yesterday
    assert tracker.electricity_yesterday(at(13, 8, 0)) is None

    _set_meter(hass, "130.0")
    tracker.async_update(at(14, 0, 2))
    assert tracker.electricity_yesterday(at(14, 9, 0)) == pytest.approx(18.0)
    await hass.async_block_till_done()
    assert hass_storage[meter_storage_key("entry")]["data"]["entity_id"] == "sensor.any_meter"


async def test_readings_survive_a_restart_and_a_late_start_is_not_trusted(hass, hass_storage):
    """A restart keeps the day's start; a first reading long after midnight does not start a measured day."""
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()
    _set_meter(hass, "200.0")
    tracker.async_update(at(13, 0, 1))
    await hass.async_block_till_done()

    restarted = MeterTracker(hass, "entry", "sensor.any_meter")
    await restarted.async_load()
    _set_meter(hass, "206.0")
    restarted.async_update(at(13, 10, 0))
    assert restarted.electricity("day", at(13, 10, 0)) == pytest.approx(6.0)

    # Home Assistant was off over midnight: the 14th starts at 09:00, so neither day is complete
    _set_meter(hass, "230.0")
    restarted.async_update(at(14, 9, 0))
    assert restarted.electricity("day", at(14, 9, 30)) is None
    assert restarted.electricity_yesterday(at(14, 9, 30)) is None


async def test_meter_reset_and_another_meter_start_over(hass, hass_storage):
    """A total that goes down, or a different sensor, cannot be compared with the kept start."""
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()
    _set_meter(hass, "300.0")
    tracker.async_update(at(13, 0, 1))
    _set_meter(hass, "2.0")
    tracker.async_update(at(13, 6, 0))
    assert tracker.electricity("day", at(13, 7, 0)) is None
    await hass.async_block_till_done()

    other = MeterTracker(hass, "entry", "sensor.other_meter")
    await other.async_load()
    assert other._state == {}


async def test_metered_cop_is_heat_over_measured_electricity(hass, hass_storage, monkeypatch):
    """Heat and electricity both up to the last hour the server has recorded; unknown while not measured."""
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 0, 1))
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()
    sensors = {d.span: CSNetHomeMeteredCopSensor(coordinator, d, None, tracker) for d in METERED_COP_DESCRIPTIONS}

    _set_meter(hass, "500.0")
    tracker.async_update(dt_util.now())
    assert sensors["today"].native_value is None  # ENERGY has hours 0 to 7, but 08:00 was not reached yet

    # 08:01: the meter is read at the start of the hour; the eight recorded hours have 40 kWh of heat
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 8, 1))
    _set_meter(hass, "510.0")
    tracker.async_update(dt_util.now())
    assert sensors["today"].native_value == 4.0
    assert sensors["today"].extra_state_attributes == {
        "heat_kwh": 40,
        "electricity_kwh": 10.0,
        "meter": "sensor.any_meter",
        "heat_source": "csnet",
        "electricity_source": "meter",
    }

    # 08:55: more electricity was used, but the hour is not recorded yet: the COP does not sag
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 8, 55))
    _set_meter(hass, "511.2")
    tracker.async_update(dt_util.now())
    assert sensors["today"].native_value == 4.0

    # 09:01: a new hour began, but the server has not delivered the 08:00 hour yet: still 4.0, no dip
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 9, 1))
    _set_meter(hass, "512.0")
    tracker.async_update(dt_util.now())
    assert sensors["today"].native_value == 4.0

    assert sensors["yesterday"].native_value is None  # the 12th was not measured
    assert sensors["month"].native_value is None  # nor November from its first day
    assert sensors["last_month"].native_value is None

    _set_meter(hass, "unavailable")
    assert sensors["today"].native_value == 4.0  # the readings it needs were already taken
    assert sensors["month"].native_value is None


async def test_cop_today_is_unknown_when_the_hour_was_not_read_at_its_start(hass, hass_storage, monkeypatch):
    """No reading at 08:00 (Home Assistant was off then): no figure while the server's last hour ends at 08:00."""
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()
    today = CSNetHomeMeteredCopSensor(coordinator, METERED_COP_DESCRIPTIONS[0], None, tracker)

    _set_meter(hass, "500.0")
    tracker.async_update(at(13, 0, 1))
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 8, 40))
    _set_meter(hass, "510.0")
    tracker.async_update(dt_util.now())
    assert today.native_value is None

    # the readings are kept across a restart
    await hass.async_block_till_done()
    restarted = MeterTracker(hass, "entry", "sensor.any_meter")
    await restarted.async_load()
    assert restarted._state["hours"] == {"period": "2026-11-13", "marks": {"0": 500.0}}


def test_hours_recorded_so_far():
    """The hour after the last record of the day, or None without records for it."""
    assert hours_complete_on_day(ENERGY, date(2026, 11, 13)) == 8
    assert hours_complete_on_day(ENERGY, date(2026, 11, 12)) == 24
    assert hours_complete_on_day(ENERGY, date(2026, 11, 1)) is None
    assert hours_complete_on_day(None, date(2026, 11, 13)) is None


async def test_cop_last_month_needs_a_month_measured_from_start_to_end(hass, hass_storage, monkeypatch):
    """October is closed at the first poll of November, if it was measured from its first minutes."""
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()
    last_month = next(CSNetHomeMeteredCopSensor(coordinator, d, None, tracker) for d in METERED_COP_DESCRIPTIONS if d.span == "last_month")

    _set_meter(hass, "1000.0")
    tracker.async_update(at(1, 0, 2, month=10))
    _set_meter(hass, "1300.0")
    tracker.async_update(at(1, 0, 3, month=11))
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 9, 0))
    assert tracker.electricity_last_month(dt_util.now()) == pytest.approx(300.0)
    assert last_month.native_value == 3.0  # 900 kWh of heat in October


async def test_cop_sensors_exist_only_while_a_meter_is_configured(hass, hass_storage):
    """With a meter: three COP sensors. Meter removed: their registry entries are removed too."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.csnet_home.const import DOMAIN
    from custom_components.csnet_home.sensor import _server_energy_sensors

    coordinator = SimpleNamespace(
        get_server_energy=lambda: ENERGY,
        get_installation_devices_data=lambda: {},
        get_common_data=lambda: {},
        async_add_listener=lambda *a, **k: lambda: None,
        last_update_success=True,
    )
    with_meter = SimpleNamespace(entry_id="entry", data={"energy_meter": "sensor.any_meter"})
    keys = [s.entity_description.key for s in _server_energy_sensors(hass, with_meter, coordinator)]
    assert keys[-4:] == ["metered_cop_today", "metered_cop_yesterday", "metered_cop_month", "metered_cop_last_month"]

    registry = er.async_get(hass)
    registry.async_get_or_create("sensor", DOMAIN, f"{DOMAIN}-metered_cop_today")
    without_meter = SimpleNamespace(entry_id="entry", data={"energy_meter": None})
    keys = [s.entity_description.key for s in _server_energy_sensors(hass, without_meter, coordinator)]
    assert not [key for key in keys if key.startswith("metered_cop")]
    assert registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-metered_cop_today") is None


def test_each_unit_uses_its_hours_or_its_day_record():
    """One unit with hours for the day and one with only the day's record are both counted."""
    two = [
        {"hourly": [rec(5, year=2026, month=11, day=13, hour=h) for h in range(8)], "daily": []},
        {"hourly": [], "daily": [rec(30, year=2026, month=11, day=13)]},
    ]
    assert energy_on_day(two, date(2026, 11, 13), HEAT) == 70
    # up to a given hour only complete hours count, and day records cannot be split
    assert energy_on_day(two, date(2026, 11, 13), HEAT, before_hour=4) == 20


def test_a_meter_fitted_recently_is_recognised():
    """Years of records without electricity do not hide a meter that counts now."""
    old = [rec(1000, year=2025, month=m) for m in range(1, 13)]
    recent = [rec(900, 250, year=2026, month=9), rec(950, 260, year=2026, month=10), rec(1000, 280, year=2026, month=11)]
    assert has_pulse_meter([{"monthly": old + recent}]) is True
    assert has_pulse_meter([{"monthly": old + [rec(900, 1, year=2026, month=11)]}]) is False


def test_heat_counters_carry_a_reset_time_instead_of_being_ever_increasing(monkeypatch):
    """A figure the server corrects downwards must not look like a meter reset to the recorder."""
    from homeassistant.components.sensor import SensorStateClass

    monkeypatch.setattr(dt_util, "now", lambda: NOW)
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    sensors = {d.key: CSNetHomeServerEnergySensor(coordinator, d, None) for d in server_energy_descriptions(ENERGY)}

    assert sensors["server_heat_today"].state_class is SensorStateClass.TOTAL
    assert sensors["server_heat_today"].last_reset == dt_util.start_of_local_day()
    assert sensors["server_heat_month"].last_reset == dt_util.start_of_local_day().replace(day=1)
    assert sensors["server_heat_yesterday"].state_class is None
    assert sensors["server_heat_yesterday"].last_reset is None


async def test_energy_request_never_signs_in_again(hass):
    """A page instead of data fails that request only: no new login, no failed-login count."""
    import aiohttp

    api = CSNetHomeAPI(hass, "user", "pass")
    api.logged_in = True
    api.xsrf_token = "token"
    api.async_login = AsyncMock(return_value=True)
    api._register_login_failure = MagicMock()
    response = MagicMock()
    response.status = 200
    response.url = "https://www.csnetmanager.com/data/power/indoors"
    response.json = AsyncMock(side_effect=aiohttp.ContentTypeError(MagicMock(), ()))
    manager = MagicMock()
    manager.__aenter__ = AsyncMock(return_value=response)
    manager.__aexit__ = AsyncMock(return_value=False)
    api.session = MagicMock()
    api.session.closed = False
    api.session.get = MagicMock(return_value=manager)

    assert await api.async_get_power_data() is None
    assert api.session.get.call_count == 1
    api.async_login.assert_not_awaited()
    api._register_login_failure.assert_not_called()
    assert api.logged_in is True


async def test_energy_sensors_through_home_assistant_and_added_when_data_arrives_late(hass, hass_storage, freezer):
    """Real setup: no records at start, records on a later poll; the sensors appear and validate."""
    # ENERGY holds November 2026 records: the sensors must read them on a day of that month
    freezer.move_to(NOW)
    from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.csnet_home.const import DOMAIN

    entry = MockConfigEntry(domain=DOMAIN, data={CONF_USERNAME: "user", CONF_PASSWORD: "pass", "energy_meter": "sensor.any_meter"})
    entry.add_to_hass(hass)
    _set_meter(hass, "100.0")
    from unittest.mock import patch

    update = AsyncMock(return_value={"sensors": [], "common_data": {}})
    with (
        patch("custom_components.csnet_home.coordinator.CSNetHomeCoordinator._async_update_data", update),
        patch("custom_components.csnet_home.CSNetHomeAPI.close", AsyncMock()),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert hass.states.get("sensor.system_controller_heat_today_csnet") is None

        coordinator = entry.runtime_data.coordinator
        coordinator._server_energy = ENERGY
        coordinator.async_set_updated_data({"sensors": [], "common_data": {}})
        await hass.async_block_till_done()

        state = hass.states.get("sensor.system_controller_heat_this_month_csnet")
        assert state is not None and float(state.state) == 1200
        assert state.attributes["state_class"] == "total"
        assert state.attributes["last_reset"]
        assert hass.states.get("sensor.system_controller_heat_yesterday_csnet") is not None
        assert hass.states.get("sensor.system_controller_cop_today_metered") is not None
        assert hass.states.get("sensor.system_controller_cop_last_month_metered").state == "unknown"

        # further polls add nothing twice
        coordinator.async_set_updated_data({"sensors": [], "common_data": {}})
        await hass.async_block_till_done()
        assert await hass.config_entries.async_unload(entry.entry_id)


async def test_cop_yesterday_waits_for_the_last_hour_of_yesterday(hass, hass_storage, monkeypatch):
    """Just after midnight the 23:00 hour is not delivered yet: no COP from a day one hour short."""
    yesterday_23_missing = [{"hourly": [rec(4, year=2026, month=11, day=12, hour=h) for h in range(23)], "daily": [], "monthly": []}]
    complete = [{"hourly": [rec(4, year=2026, month=11, day=12, hour=h) for h in range(24)], "daily": [], "monthly": []}]
    energy = [yesterday_23_missing]
    coordinator = SimpleNamespace(get_server_energy=lambda: energy[0], async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    tracker = MeterTracker(hass, "entry", "sensor.any_meter")
    await tracker.async_load()
    yesterday = next(CSNetHomeMeteredCopSensor(coordinator, d, None, tracker) for d in METERED_COP_DESCRIPTIONS if d.span == "yesterday")

    _set_meter(hass, "100.0")
    tracker.async_update(at(12, 0, 1))
    _set_meter(hass, "132.0")
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 0, 1))
    tracker.async_update(dt_util.now())
    assert yesterday.native_value is None

    energy[0] = complete
    monkeypatch.setattr(dt_util, "now", lambda: at(13, 0, 6))
    assert yesterday.native_value == 3.0  # 96 kWh of heat for 32 kWh

    # days whose hours the server no longer keeps use the day's own record
    energy[0] = [{"hourly": [], "daily": [rec(96, year=2026, month=11, day=12)], "monthly": []}]
    assert yesterday.native_value == 3.0


def _counter(hass, watts):
    """Build an estimated-energy counter, and the power the test feeds it."""
    power = {"watts": watts}
    return EstimatedEnergyCounter(hass, "entry"), power


async def test_estimated_counter_adds_the_power_over_time(hass, hass_storage):
    """1 kW for six minutes is 0.1 kWh; a gap longer than ten minutes counts ten."""
    counter, power = _counter(hass, 1000)
    await counter.async_load()
    counter.async_update(at(13, 10, 0), power["watts"])
    counter.async_update(at(13, 10, 6), power["watts"])
    assert counter.reading_kwh() == pytest.approx(0.1)
    counter.async_update(at(13, 11, 6), power["watts"])
    assert counter.reading_kwh() == pytest.approx(0.1 + 10 / 60)
    power["watts"] = 0
    counter.async_update(at(13, 11, 7), power["watts"])
    assert counter.reading_kwh() == pytest.approx(0.1 + 10 / 60)


async def test_estimated_counter_survives_a_restart(hass, hass_storage):
    """The running total is loaded back, so the day's start still holds."""
    hass_storage[estimated_energy_storage_key("entry")] = {
        "version": 1,
        "minor_version": 1,
        "key": estimated_energy_storage_key("entry"),
        "data": {"total_kwh": 12.5},
    }
    counter, _ = _counter(hass, 1000)
    await counter.async_load()
    assert counter.reading_kwh() == 12.5


async def test_estimated_electricity_is_followed_like_a_meter(hass, hass_storage):
    """The estimate's running total gives the day's electricity, from its own storage."""
    counter, _ = _counter(hass, 2000)
    tracker = MeterTracker(hass, "entry", "estimate", reader=counter.reading_kwh, storage_key=estimated_meter_storage_key("entry"))
    await tracker.async_load()
    counter.async_update(at(13, 0, 0), 2000)
    tracker.async_update(at(13, 0, 1))
    counter.async_update(at(13, 0, 6), 2000)
    counter.async_update(at(13, 0, 12), 2000)
    assert tracker.electricity("day", at(13, 0, 12)) == pytest.approx(0.4)
    await hass.async_block_till_done()
    assert estimated_meter_storage_key("entry") in hass_storage
    assert meter_storage_key("entry") not in hass_storage


async def test_one_set_of_period_cops_with_or_without_a_meter(hass, hass_storage):
    """Without a meter: the estimated COPs. With one: the metered COPs, and the estimated ones are removed."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.csnet_home.const import DOMAIN
    from custom_components.csnet_home.sensor import _server_energy_sensors

    counter, _ = _counter(hass, 1000)
    coordinator = SimpleNamespace(
        get_server_energy=lambda: ENERGY,
        get_installation_devices_data=lambda: {},
        get_common_data=lambda: {},
        async_add_listener=lambda *a, **k: lambda: None,
        last_update_success=True,
        estimated_energy=counter,
    )
    without_meter = SimpleNamespace(entry_id="entry", data={"energy_meter": None})
    keys = [s.entity_description.key for s in _server_energy_sensors(hass, without_meter, coordinator)]
    assert keys[-4:] == [d.key for d in ESTIMATED_COP_DESCRIPTIONS]
    assert not [key for key in keys if key.startswith("metered_cop")]

    registry = er.async_get(hass)
    registry.async_get_or_create("sensor", DOMAIN, f"{DOMAIN}-estimated_cop_today")
    with_meter = SimpleNamespace(entry_id="entry", data={"energy_meter": "sensor.any_meter"})
    keys = [s.entity_description.key for s in _server_energy_sensors(hass, with_meter, coordinator)]
    assert keys[-4:] == [d.key for d in METERED_COP_DESCRIPTIONS]
    assert not [key for key in keys if key.startswith("estimated_cop")]
    assert registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-estimated_cop_today") is None


async def test_estimated_cop_says_where_its_electricity_comes_from(hass, hass_storage):
    """The estimated COP names no meter."""
    counter, _ = _counter(hass, 1000)
    tracker = MeterTracker(hass, "entry", "estimate", reader=counter.reading_kwh, storage_key=estimated_meter_storage_key("entry"))
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    sensor = CSNetHomeMeteredCopSensor(coordinator, ESTIMATED_COP_DESCRIPTIONS[0], None, tracker, counter)
    attributes = sensor.extra_state_attributes
    assert attributes["meter"] is None
    assert attributes["electricity_source"] == "estimate"


def _produced(hass, watts, use="spaceHeating"):
    """Build a heat counter, and the heat the test feeds it."""
    heat = {"watts": watts, "use": use}
    return ProducedEnergyCounter(hass, "entry"), heat


def local(day, hour, minute=0):
    """Return a local time on a fixed November 2026 day."""
    return dt_util.now().replace(year=2026, month=11, day=day, hour=hour, minute=minute, second=0, microsecond=0)


async def test_calculated_heat_is_counted_by_use(hass, hass_storage):
    """6 kW for ten minutes of heating, then 3 kW for ten minutes of hot water."""
    counter, heat = _produced(hass, 6000)
    await counter.async_load()
    counter.async_update(local(13, 10, 0), heat["watts"], heat["use"])
    counter.async_update(local(13, 10, 10), heat["watts"], heat["use"])
    heat.update(watts=3000, use="dhw")
    counter.async_update(local(13, 10, 20), heat["watts"], heat["use"])
    now = local(13, 10, 20)
    assert counter.energy("today", "spaceHeating", now) == pytest.approx(1.0)
    assert counter.energy("today", "dhw", now) == pytest.approx(0.5)
    assert counter.energy("today", None, now) == pytest.approx(1.5)
    assert counter.energy("month", None, now) == pytest.approx(1.5)
    assert counter.energy("today", "spaceCooling", now) == 0


async def test_calculated_heat_of_the_first_day_is_not_yesterday(hass, hass_storage):
    """The first day was counted from the middle of it: it has no figure as yesterday."""
    counter, heat = _produced(hass, 6000)
    when = local(13, 12, 0)
    while when <= local(14, 0, 5):
        counter.async_update(when, heat["watts"], heat["use"])
        when += timedelta(minutes=5)
    assert counter.energy("yesterday", None, local(14, 0, 5)) is None


async def test_calculated_heat_of_a_whole_day_is_yesterday(hass, hass_storage):
    """Polled every 5 minutes from before midnight to after the next: yesterday is complete."""
    counter, heat = _produced(hass, 6000)
    when = local(12, 23, 55)
    while when <= local(14, 0, 5):
        counter.async_update(when, heat["watts"], heat["use"])
        when += timedelta(minutes=5)
    assert counter.energy("yesterday", None, local(14, 0, 5)) == pytest.approx(6 * 24, rel=0.01)
    assert counter.energy("today", None, local(14, 0, 5)) == pytest.approx(1.0, rel=0.01)
    assert counter.energy("last_month", None, local(14, 0, 5)) is None


@pytest.mark.parametrize(("last_before", "first_after", "hours_counted"), [((12, 22, 0), (13, 2, 0), 22), ((13, 9, 0), (13, 13, 0), 20)])
async def test_calculated_heat_after_an_outage_keeps_the_day(hass, hass_storage, last_before, first_after, hours_counted):
    """Hours without readings, across midnight or during the day, lose only their own heat."""
    counter, heat = _produced(hass, 6000)
    readings = []
    when = local(12, 21, 0)
    while when <= local(*last_before):
        readings.append(when)
        when += timedelta(minutes=5)
    when = local(*first_after)
    while when <= local(14, 0, 5):
        readings.append(when)
        when += timedelta(minutes=5)
    for when in readings:
        counter.async_update(when, heat["watts"], heat["use"])
    yesterday = counter.energy("yesterday", None, local(14, 0, 5))
    # the hours of the 13th with readings (the first reading after the outage stands for 10 minutes)
    assert yesterday == pytest.approx(6 * (hours_counted + 10 / 60), rel=0.01)


async def test_calculated_heat_survives_a_restart(hass, hass_storage):
    """The day's and the month's heat are loaded back."""
    key = produced_energy_storage_key("entry")
    hass_storage[key] = {
        "version": 1,
        "minor_version": 1,
        "key": key,
        "data": {"periods": {"day": {"period": "2026-11-13", "from_start": True, "uses": {"dhw": 2.5}}}},
    }
    counter, heat = _produced(hass, 0)
    await counter.async_load()
    assert counter.energy("today", "dhw", local(13, 12)) == 2.5


async def test_calculated_heat_after_a_long_stop_keeps_the_day(hass, hass_storage):
    """Home Assistant stopped for an hour: the day keeps its figure, less that hour."""
    key = produced_energy_storage_key("entry")
    day = {"period": "2026-11-13", "from_start": True, "uses": {"dhw": 2.5}}
    stopped = local(13, 11).isoformat()
    hass_storage[key] = {
        "version": 1,
        "minor_version": 1,
        "key": key,
        "data": {"periods": {"day": day, "month": {"period": "2026-11", "from_start": True, "uses": {"dhw": 2.5}}}, "last_time": stopped},
    }
    counter, heat = _produced(hass, 6000)
    await counter.async_load()
    counter.async_update(local(13, 12), heat["watts"], heat["use"])
    assert counter.energy("today", None, local(13, 12)) == pytest.approx(2.5 + 1.0)  # ten minutes for the hour stopped
    when = local(13, 12, 5)
    while when <= local(14, 0, 5):
        counter.async_update(when, heat["watts"], heat["use"])
        when += timedelta(minutes=5)
    assert counter.energy("yesterday", None, local(14, 0, 5)) == pytest.approx(2.5 + 1.0 + 6 * 12, rel=0.01)


def test_calculated_heat_sensors_exist_without_csnet_records():
    """With the integration's own heat, the heat sensors exist whatever CSNet recorded, split by the given uses."""
    keys = [d.key for d in server_energy_descriptions(None, ["spaceHeating", "dhw"])]
    assert keys == ["server_heat_today", "server_heat_yesterday", "server_heat_month", "server_heat_today_spaceheating", "server_heat_today_dhw"]
    assert [d.key for d in server_energy_descriptions(None, ["spaceHeating"])] == ["server_heat_today", "server_heat_yesterday", "server_heat_month"]


async def test_heat_sensor_shows_the_calculated_heat(hass, hass_storage):
    """The sensor reads the integration's count and says so."""
    counter, heat = _produced(hass, 6000, "dhw")
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    description = next(d for d in server_energy_descriptions(None, ["spaceHeating", "dhw"]) if d.key == "server_heat_today_dhw")
    sensor = CSNetHomeServerEnergySensor(coordinator, description, None, counter)
    now = dt_util.now()
    counter.async_update(now - timedelta(minutes=10), heat["watts"], heat["use"])
    counter.async_update(now, heat["watts"], heat["use"])
    assert sensor.native_value == pytest.approx(1.0, abs=0.001)
    assert sensor.extra_state_attributes == {"heat_source": "calculated"}
    assert CSNetHomeServerEnergySensor(coordinator, description, None).extra_state_attributes == {"heat_source": "csnet"}


async def test_period_cop_with_calculated_heat(hass, hass_storage):
    """The period COP divides the integration's heat by the electricity of the same period, up to now."""
    counter, _ = _counter(hass, 2000)
    produced, _ = _produced(hass, 6000)
    tracker = MeterTracker(hass, "entry", "estimate", reader=counter.reading_kwh, storage_key=estimated_meter_storage_key("entry"))
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    sensor = CSNetHomeMeteredCopSensor(coordinator, ESTIMATED_COP_DESCRIPTIONS[0], None, tracker, counter, produced=produced)
    start = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0)
    for minutes in (0, 5, 10, 15):
        when = start + timedelta(minutes=minutes)
        counter.async_update(when, 2000)  # the listener of the power model, before the sensors
        produced.async_update(when, 6000, "spaceHeating")
        with patch("custom_components.csnet_home.server_energy.dt_util.now", return_value=when):
            sensor._follow()
    with patch("custom_components.csnet_home.server_energy.dt_util.now", return_value=start + timedelta(minutes=15)):
        assert sensor.native_value == 3.0
        assert sensor.extra_state_attributes["heat_source"] == "calculated"


async def test_calculated_heat_gives_heat_sensors_and_cops_without_csnet_records(hass, hass_storage):
    """With the integration's own heat, a unit CSNet recorded nothing for still gets them all."""
    from custom_components.csnet_home.sensor import _server_energy_sensors

    counter, _ = _counter(hass, 1000)
    produced, _ = _produced(hass, 6000)
    coordinator = SimpleNamespace(
        get_server_energy=lambda: None,
        get_sensors_data=lambda: [{"zone_id": 1}, {"zone_id": 3}],
        get_installation_devices_data=lambda: {},
        get_common_data=lambda: {},
        async_add_listener=lambda *a, **k: lambda: None,
        last_update_success=True,
        estimated_energy=counter,
        produced_energy=produced,
    )
    entry = SimpleNamespace(entry_id="entry", data={"energy_meter": None})
    sensors = _server_energy_sensors(hass, entry, coordinator)
    keys = [s.entity_description.key for s in sensors]
    assert keys == [
        "server_heat_today",
        "server_heat_yesterday",
        "server_heat_month",
        "server_heat_today_spaceheating",
        "server_heat_today_dhw",
        "server_electricity_yesterday",
        "server_electricity_month",
        *[d.key for d in ESTIMATED_COP_DESCRIPTIONS],
    ]
    assert all(s.extra_state_attributes["heat_source"] == "calculated" for s in sensors[:5])


@pytest.mark.parametrize("electricity", ["metered", "estimated"])
def test_a_meter_or_the_estimate_gives_electricity_sensors_without_csnet_records(electricity):
    """The meter's or the estimate's electricity sensors exist even when CSNet records no electricity of a meter."""
    descriptions = server_energy_descriptions(ENERGY, electricity=electricity)
    assert [d.key for d in descriptions][-2:] == ["server_electricity_yesterday", "server_electricity_month"]
    assert [english_name(d) for d in descriptions][-2:] == [f"Electricity yesterday ({electricity})", f"Electricity this month ({electricity})"]
    assert not [d for d in server_energy_descriptions(ENERGY) if d.kind == ELECTRICITY]


def test_calculated_heat_is_named_so():
    """The heat names say where the heat comes from."""
    names = [english_name(d) for d in server_energy_descriptions(None, ["spaceHeating", "dhw"])]
    assert names == [
        "Heat today (calculated)",
        "Heat yesterday (calculated)",
        "Heat this month (calculated)",
        "Heat today space heating (calculated)",
        "Heat today hot water (calculated)",
    ]


async def test_electricity_sensors_show_what_the_meter_counted(hass, hass_storage):
    """The month comes from the meter's readings, not from CSNet."""
    reading = {"kwh": 100.0}
    tracker = MeterTracker(hass, "entry", "sensor.meter", reader=lambda: reading["kwh"])
    coordinator = SimpleNamespace(get_server_energy=lambda: ENERGY, async_add_listener=lambda *a, **k: lambda: None, last_update_success=True)
    descriptions = {d.key: d for d in server_energy_descriptions(ENERGY, electricity="metered")}
    month = CSNetHomeServerEnergySensor(coordinator, descriptions["server_electricity_month"], None, tracker=tracker)
    midnight = dt_util.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    with patch("custom_components.csnet_home.server_energy.dt_util.now", return_value=midnight):
        tracker.async_update(midnight)
    reading["kwh"] = 103.456
    later = midnight + timedelta(hours=5)
    with patch("custom_components.csnet_home.server_energy.dt_util.now", return_value=later):
        assert month.native_value == 3.456
    assert month.extra_state_attributes == {"electricity_source": "meter"}
    assert month._attr_suggested_display_precision == 2
    from_csnet = CSNetHomeServerEnergySensor(coordinator, descriptions["server_electricity_month"], None)
    assert from_csnet.extra_state_attributes == {"electricity_source": "csnet"}


async def test_without_a_meter_the_electricity_is_the_estimate(hass, hass_storage):
    """Without a meter the yesterday and month sensors follow the estimate, and say so."""
    from custom_components.csnet_home.sensor import _server_energy_sensors

    counter, _ = _counter(hass, 1000)
    coordinator = SimpleNamespace(
        get_server_energy=lambda: ENERGY,
        get_installation_devices_data=lambda: {},
        get_common_data=lambda: {},
        async_add_listener=lambda *a, **k: lambda: None,
        last_update_success=True,
        estimated_energy=counter,
    )
    entry = SimpleNamespace(entry_id="entry", data={"energy_meter": None})
    sensors = _server_energy_sensors(hass, entry, coordinator)
    electricity = [s for s in sensors if s.entity_description.key.startswith("server_electricity")]
    assert [english_name(s) for s in electricity] == ["Electricity yesterday (estimated)", "Electricity this month (estimated)"]
    assert all(s.extra_state_attributes == {"electricity_source": "estimate"} for s in electricity)
    cops = [s for s in sensors if s.entity_description.key.startswith("estimated_cop")]
    assert {id(s._tracker) for s in electricity + cops} == {id(electricity[0]._tracker)}


async def test_electricity_today_of_csnet_is_removed(hass, hass_storage):
    """Electricity today, a sensor of its own, took its place."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.csnet_home.const import DOMAIN
    from custom_components.csnet_home.sensor import _server_energy_sensors

    registry = er.async_get(hass)
    registry.async_get_or_create("sensor", DOMAIN, f"{DOMAIN}-server_electricity_today")
    coordinator = SimpleNamespace(
        get_server_energy=lambda: ENERGY,
        get_installation_devices_data=lambda: {},
        get_common_data=lambda: {},
        async_add_listener=lambda *a, **k: lambda: None,
        last_update_success=True,
    )
    _server_energy_sensors(hass, SimpleNamespace(entry_id="entry", data={"energy_meter": "sensor.any_meter"}), coordinator)
    assert registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-server_electricity_today") is None


async def test_one_meter_tracker_for_every_sensor(hass, hass_storage):
    """The electricity sensors and the metered COPs share one tracker, also when sensors are added later."""
    from custom_components.csnet_home.sensor import _server_energy_sensors

    coordinator = SimpleNamespace(
        get_server_energy=lambda: ENERGY,
        get_installation_devices_data=lambda: {},
        get_common_data=lambda: {},
        async_add_listener=lambda *a, **k: lambda: None,
        last_update_success=True,
    )
    entry = SimpleNamespace(entry_id="entry", data={"energy_meter": "sensor.any_meter"})
    sensors = _server_energy_sensors(hass, entry, coordinator)
    electricity = [s for s in sensors if s.entity_description.key.startswith("server_electricity")]
    cops = [s for s in sensors if s.entity_description.key.startswith("metered_cop")]
    assert len(electricity) == 2 and len(cops) == 4
    trackers = {id(s._tracker) for s in electricity + cops}
    assert len(trackers) == 1
    again = _server_energy_sensors(hass, entry, coordinator)
    assert {id(s._tracker) for s in again if hasattr(s, "_tracker") and s._tracker is not None} == trackers


async def test_a_reload_keeps_the_heat_of_the_last_minute(hass, hass_storage):
    """A delayed save is only written when Home Assistant stops: the unload writes it at once.

    Seen in the replay of a cold night: the entry reloaded at midnight came back
    with the month's heat of 23:58, the heat counted at 23:59 was lost.
    """
    counter, heat = _produced(hass, 6000)
    await counter.async_load()
    counter.async_update(local(23, 23, 58), heat["watts"], heat["use"])
    counter.async_update(local(23, 23, 59), heat["watts"], heat["use"])
    assert produced_energy_storage_key("entry") not in hass_storage  # still waiting for its delay
    await counter.async_flush()
    reloaded, _ = _produced(hass, 6000)
    await reloaded.async_load()
    assert reloaded.energy("month", None, local(23, 23, 59)) == pytest.approx(0.1)
    # the first reading after the reload counts from the last one before it
    reloaded.async_update(local(24, 0, 0), heat["watts"], heat["use"])
    assert reloaded.energy("month", None, local(24, 0, 0)) == pytest.approx(0.2)


async def test_an_unload_without_new_figures_writes_nothing(hass, hass_storage):
    """Nothing waiting to be saved: the storage is left as it was (also after a load that failed)."""
    counter, _ = _produced(hass, 6000)
    await counter.async_flush()
    estimated, _ = _counter(hass, 1000)
    await estimated.async_flush()
    unit = UnitHeatCounter(hass, "entry")
    await unit.async_flush()
    await hass.async_block_till_done()
    assert produced_energy_storage_key("entry") not in hass_storage
    assert estimated_energy_storage_key("entry") not in hass_storage
    assert unit_heat_storage_key("entry") not in hass_storage


async def test_a_reload_keeps_the_estimated_electricity_and_the_unit_counter(hass, hass_storage):
    """The estimated electricity and the unit's heat counter are written at the unload too."""
    estimated, power = _counter(hass, 1000)
    await estimated.async_load()
    estimated.async_update(local(13, 10, 0), power["watts"])
    estimated.async_update(local(13, 10, 6), power["watts"])
    unit = UnitHeatCounter(hass, "entry")
    await unit.async_load()
    unit.async_update_reading(local(13, 10, 0), 100, "spaceHeating", True)
    unit.async_update_reading(local(13, 10, 6), 101, "spaceHeating", True)
    await estimated.async_flush()
    await unit.async_flush()
    assert hass_storage[estimated_energy_storage_key("entry")]["data"]["total_kwh"] == pytest.approx(0.1)
    reloaded = UnitHeatCounter(hass, "entry")
    await reloaded.async_load()
    assert reloaded.energy("today", None, local(13, 10, 6)) == 1.0
    assert hass_storage[unit_heat_storage_key("entry")]["data"]["last_reading"] == 101
