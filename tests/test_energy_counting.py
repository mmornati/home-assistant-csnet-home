"""The energy counted when the clocks change, and when the meter reads 0 for a moment."""

from collections import deque
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from homeassistant.util import dt as dt_util

from custom_components.csnet_home.energy_meter import METER_MAX_STEP_KWH, MeterReadings
from custom_components.csnet_home.heat_calibration import HeatCalibration
from custom_components.csnet_home.helpers import time_between
from custom_components.csnet_home.server_energy import EstimatedEnergyCounter, MeterTracker, ProducedEnergyCounter, UnitHeatCounter

from .test_sensor_decoding import COP_RUN, _consumption_sensor, _daily_poll, _daily_sensor, _metered_daily_sensor

PARIS = ZoneInfo("Europe/Paris")
# the minute before the clocks go back, and the one before they go forward
CHANGES = {"back": datetime(2026, 10, 25, 0, 59, tzinfo=dt_util.UTC), "forward": datetime(2026, 3, 29, 0, 59, tzinfo=dt_util.UTC)}
NOON = datetime(2026, 11, 13, 12, 0, tzinfo=PARIS)


def _minutes(change, count=4):
    """Return local times a minute apart, across a change of the clocks."""
    return [(CHANGES[change] + timedelta(minutes=n)).astimezone(PARIS) for n in range(count)]


@pytest.mark.parametrize("change", CHANGES)
def test_time_between_is_the_time_that_went_by(change):
    """A minute is a minute, whatever the clock on the wall does."""
    times = _minutes(change)
    assert times[1] - times[0] != timedelta(minutes=1)
    assert [time_between(a, b) for a, b in zip(times, times[1:])] == [timedelta(minutes=1)] * 3


@pytest.mark.parametrize("change", CHANGES)
async def test_counters_go_on_through_a_clock_change(hass, change):
    """3 kW during three minutes are 0.15 kWh, for the heat and the estimated electricity."""
    heat, electricity = ProducedEnergyCounter(hass, "entry"), EstimatedEnergyCounter(hass, "entry")
    times = _minutes(change)
    for now in times:
        heat.async_update(now, 3000, "spaceHeating")
        electricity.async_update(now, 3000)
    assert heat.energy("today", "spaceHeating", times[-1]) == pytest.approx(0.15)
    assert electricity.total_kwh == pytest.approx(0.15)
    await heat.async_flush()
    await electricity.async_flush()


@pytest.mark.parametrize("change", CHANGES)
async def test_unit_heat_counter_goes_on_through_a_clock_change(hass, change):
    """The rise of the unit's own counter during the change is counted."""
    counter = UnitHeatCounter(hass, "entry")
    times = _minutes(change)
    for now, reading in zip(times, (100, 101, 101, 102)):
        counter.async_update_reading(now, reading, "spaceHeating", True)
    assert counter.energy("today", "spaceHeating", times[-1]) == pytest.approx(2)
    await counter.async_flush()


def test_calibration_window_goes_on_through_a_clock_change():
    """An hour later at the same time on the wall is not "no time went by"."""
    calibration = HeatCalibration(None, "entry")
    calibration.observe(datetime(2026, 10, 25, 2, 30, tzinfo=PARIS), 100, "spaceHeating", 3000, True)
    calibration.observe(datetime(2026, 10, 25, 2, 30, tzinfo=PARIS, fold=1), 103, "spaceHeating", 3000, True)
    assert calibration._last_reading == 103


@pytest.mark.parametrize("change", CHANGES)
def test_daily_consumption_never_goes_backward(monkeypatch, change):
    """Each minute adds the same energy; the minute of the change took off an hour's worth."""
    sensor = _daily_sensor("daily_consumption")
    sensor._get_heating_status().update(COP_RUN)
    seen = []
    for now in _minutes(change):
        monkeypatch.setattr(dt_util, "now", lambda now=now: now)
        sensor._handle_coordinator_update()
        seen.append(sensor._state)
    steps = [later - earlier for earlier, later in zip(seen, seen[1:])]
    assert steps[0] > 0
    assert steps == pytest.approx([steps[0]] * 3)


def _take(readings, *values, minutes=1):
    return [readings.take(NOON + timedelta(minutes=minutes * n), value) for n, value in enumerate(values)]


@pytest.mark.parametrize("zeros", [1, 5])
def test_a_wrong_zero_is_left_out(zeros):
    """However many polls it lasts, only what the meter counted since the last good reading is added."""
    readings = MeterReadings()
    counted = _take(readings, 5000.0, 5000.1, *[0.0] * zeros, 5000.2, 5000.3)
    assert [value for value in counted if value is not None] == pytest.approx([0.1, 0.1, 0.1])
    assert readings.total == pytest.approx(0.3)


def test_a_real_reset_is_counted_from_the_lower_reading():
    """The meter goes on from 0: what it counts from there is added."""
    readings = MeterReadings()
    counted = _take(readings, 50.0, 0.0, 0.0, 0.1, 0.2)
    assert counted[:3] == [None, None, None]
    assert counted[3:] == pytest.approx([0.1, 0.1])


def test_a_total_that_comes_back_after_a_start_at_zero_is_not_consumption():
    """After a restart the meter first reads 0, then its total: nobody used 5000 kWh in a minute."""
    readings = MeterReadings()
    counted = _take(readings, 0.0, 5000.0, 5000.1)
    assert counted[:2] == [None, None]
    assert counted[2] == pytest.approx(0.1)


def test_a_meter_that_reports_rarely_is_still_counted():
    """Whole kWh, and an hour's worth at once, are real."""
    assert _take(MeterReadings(), 100.0, 100.0 + METER_MAX_STEP_KWH)[1] == METER_MAX_STEP_KWH
    assert _take(MeterReadings(), 100.0, 100.0, 100.0, 109.0, minutes=20)[-1] == 9.0


@pytest.mark.parametrize("key", ["daily_consumption", "daily_cop_hvac"])
def test_a_wrong_zero_does_not_add_the_whole_total_to_the_day(key):
    """A single 0 added the 5000 kWh the meter had counted since it was fitted."""
    states = {}
    sensor = _metered_daily_sensor(key, states)
    sensor._get_heating_status().update(COP_RUN)
    sensor._last_update_time = NOON - timedelta(minutes=1)
    for minute, reading in enumerate(("5000.0", "5000.05", "0", "5000.1", "5000.15")):
        _daily_poll(sensor, states, NOON + timedelta(minutes=minute), reading)
    used = sensor._state if key == "daily_consumption" else sensor._energy_in
    # 0.15 kWh measured, and the estimate of two minutes without a usable reading
    assert 0.15 <= used < 0.4


def test_a_wrong_zero_does_not_show_megawatts(monkeypatch):
    """The power worked out from the meter's total stays that of a heat pump."""
    states = {}
    sensor = _consumption_sensor(states)
    for minute, reading in enumerate((5000.0, 5000.05, 0, 5000.1, 5000.15, 5000.2, 5000.25)):
        states["sensor.heat_pump_energy"] = (str(reading), "kWh")
        monkeypatch.setattr(dt_util, "now", lambda minute=minute: NOON + timedelta(minutes=minute))
        sensor._handle_coordinator_update()
        assert sensor.native_value < 10000
    assert sensor.native_value == pytest.approx(3000)


def test_instant_cop_leaves_a_wrong_zero_out_and_keeps_a_short_gap():
    """The heat and the electricity of the averaged COP stay those of the same stretch."""
    states = {}
    sensor = _consumption_sensor(states)
    sensor._cop_samples = deque()

    def sample(minute, reading):
        states["sensor.heat_pump_energy"] = (reading, "kWh")
        now = NOON + timedelta(minutes=minute)
        # as at a poll: the reading first, it may clear the ones before
        meter = sensor._meter_reading_for_cop(now)
        sensor._cop_samples.append((now, 9000, 3000, meter))

    for minute, reading in enumerate(("0", "5000.0", "5000.05", "0", "5000.15", "unavailable", "5000.25")):
        sample(minute, reading)
    # 9 kW of heat over the 3 kW the meter counted, from the first good reading on
    assert sensor._metered_cop() == pytest.approx(3.0)


async def test_a_wrong_zero_keeps_the_figures_of_the_day_and_the_month(hass, hass_storage):
    """A single 0 left the day and the month without a figure until the next one."""
    meter = {"reads": 5000.0}
    tracker = MeterTracker(hass, "entry", "sensor.any_meter", reader=lambda: meter["reads"])
    start = datetime(2026, 11, 1, 0, 1, tzinfo=PARIS)
    for minute, reading in ((0, 5000.0), (300, 5004.0), (301, 0.0), (302, 5004.1)):
        meter["reads"] = reading
        for _sensor in range(3):
            tracker.async_update(start + timedelta(minutes=minute))
    now = start + timedelta(minutes=303)
    assert tracker.electricity("day", now) == pytest.approx(4.1)
    assert tracker.electricity("month", now) == pytest.approx(4.1)
    await hass.async_block_till_done()


async def test_a_reset_meter_measures_the_next_day(hass, hass_storage):
    """After a real reset the day has no figure, and the next one is measured, also for a meter that restarts daily."""
    meter = {"reads": 300.0}
    tracker = MeterTracker(hass, "entry", "sensor.any_meter", reader=lambda: meter["reads"])

    def update(day, hour, minute, reading):
        meter["reads"] = reading
        now = datetime(2026, 11, day, hour, minute, tzinfo=PARIS)
        tracker.async_update(now)
        return now

    update(12, 0, 1, 300.0)
    update(12, 6, 0, 0.0)
    assert tracker.electricity("day", update(12, 6, 1, 0.1)) is None
    update(12, 23, 59, 8.0)
    # back to 0 every midnight
    update(13, 0, 1, 0.0)
    assert tracker.electricity("day", update(13, 9, 0, 3.0)) == pytest.approx(3.0)
    await hass.async_block_till_done()
