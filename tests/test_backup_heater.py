"""The backup heater of the space heating, counted in the estimated electricity (issue #345)."""

import pytest

from custom_components.csnet_home.power_calibration import (
    HEATER_READINGS,
    HEATER_SETTLE_READINGS,
    MAX_BACKUP_HEATER_W,
    PROBE_OFFSET_READINGS,
    WATTS_PER_M3H_KELVIN,
    BackupHeaterTracker,
)
from custom_components.csnet_home.sensor import CALCULATED_SENSOR_DESCRIPTIONS, CSNetHomeCalculatedSensor
from tests.test_sensor_decoding import DEVICE_DATA, _coordinator

HEATER_ON = {"systemStatus2Flags": (1 << 8) | (1 << 5)}
HEATER_OFF = {"systemStatus2Flags": 1 << 5}
# A Yutaki S 8 kW heating at 1.7 m³/h
HEATING = HEATER_OFF | {
    "operationStatus": 6,
    "ouHz": 90,
    "ouCurrent": 11,
    "ouDischargePress": 28,
    "ouSuctionPress": 7,
    "ouDischargeTemperature": 75,
    "waterFlow": 17,
    "waterInletTemp": 34,
    "waterOutletTemp": 37,
    "waterOutletHPTemp": 37,
}
ONE_DEGREE_W = 1.7 * WATTS_PER_M3H_KELVIN


def _sensor():
    return CSNetHomeCalculatedSensor(_coordinator(HEATING), DEVICE_DATA, {}, CALCULATED_SENSOR_DESCRIPTIONS["instant_consumption"])


def _heater_watts(sensor, reading, times=1):
    """Feed a reading and return what the heater adds to it, the rest of the estimate being the same without the flag."""
    for _ in range(times):
        sensor.observe_power_reading(reading)
    flags = reading["systemStatus2Flags"] & ~(1 << 8)
    return sensor._calculate_complex_power(reading) - sensor._calculate_complex_power(reading | {"systemStatus2Flags": flags})


def test_the_heat_added_after_the_exchanger_is_counted():
    """The water leaves 1 K warmer than the exchanger at 1.7 m³/h: about 2 kW of heater."""
    assert _heater_watts(_sensor(), HEATING | HEATER_ON | {"waterOutletTemp": 38}) == pytest.approx(ONE_DEGREE_W, abs=1)


def test_nothing_is_counted_while_the_flag_is_off():
    """The same temperatures without the heater: the estimate is the heat pump's alone."""
    sensor = _sensor()
    before = sensor._calculate_complex_power(HEATING)
    for _ in range(20):
        sensor.observe_power_reading(HEATING | {"waterOutletTemp": 38})
    # the current range is the only thing that could have moved it
    assert sensor._backup_heater_power(HEATING | {"waterOutletTemp": 38}) == 0
    assert sensor._calculate_complex_power(HEATING) == pytest.approx(before, rel=0.05)


def test_whole_degrees_are_averaged():
    """Readings of 0 and 2 K in turn are a heater of 1 K, not one that switches between 0 and 4 kW."""
    sensor = _sensor()
    for _ in range(HEATER_READINGS // 2):
        _heater_watts(sensor, HEATING | HEATER_ON)
        watts = _heater_watts(sensor, HEATING | HEATER_ON | {"waterOutletTemp": 39})
    assert watts == pytest.approx(ONE_DEGREE_W, abs=1)


def test_the_offset_of_the_probes_is_learnt_while_the_heater_is_off():
    """An exchanger outlet that reads 1 K above the water outlet: the same reading is then 2 K of heater, not 1."""
    sensor = _sensor()
    for _ in range(PROBE_OFFSET_READINGS):
        sensor.observe_power_reading(HEATING | {"waterOutletHPTemp": 38})
    assert _heater_watts(sensor, HEATING | HEATER_ON | {"waterOutletTemp": 38}) == pytest.approx(2 * ONE_DEGREE_W, abs=1)


@pytest.mark.parametrize(
    "reading",
    [{"ouHz": 0}, {"defrosting": 1}, {"operationStatus": 8}, {"waterOutletHPTemp": 45}, {"waterFlow": 0}],
    ids=["compressor stopped", "defrost", "hot water", "too far apart", "no flow"],
)
def test_the_offset_is_not_learnt_when_the_probes_cannot_be_compared(reading):
    """Temperatures on the move, or an outlet that is not in the flow, are no offset."""
    sensor = _sensor()
    for _ in range(PROBE_OFFSET_READINGS):
        sensor.observe_power_reading(HEATING | {"waterOutletHPTemp": 39} | reading)
    assert sensor._backup_heater().offset == 0


def test_the_offset_waits_for_the_heaters_heat_to_leave():
    """The first readings after the heater stopped teach nothing."""
    tracker = BackupHeaterTracker()
    tracker.update(True, 2, True)
    for _ in range(HEATER_SETTLE_READINGS):
        tracker.update(False, 1, True)
    assert tracker.offset == 0
    tracker.update(False, 1, True)
    assert tracker.offset == 1


@pytest.mark.parametrize(
    "reading",
    [
        {"waterOutletHPTemp": -127},
        {"waterOutletTemp": -127},
        {"waterOutletHPTemp": None},
        {"waterFlow": 0},
        {"operationStatus": 8},
        {"systemStatus2Flags": (1 << 8) | (1 << 6)},
        {"waterOutletTemp": 35},
    ],
    ids=["no exchanger probe", "no outlet probe", "probe not sent", "no flow", "hot water", "boiler too", "outlet colder"],
)
def test_a_heater_that_cannot_be_measured_is_not_counted(reading):
    """Without both probes in the same flow, or with a boiler in it, nothing is added."""
    assert _heater_watts(_sensor(), HEATING | HEATER_ON | {"waterOutletTemp": 38} | reading) == 0


def test_the_heater_counts_with_the_compressor_stopped():
    """In very cold weather the heater can run alone."""
    reading = HEATING | HEATER_ON | {"ouHz": 0, "ouCurrent": 0, "waterOutletTemp": 38}
    assert _heater_watts(_sensor(), reading) == pytest.approx(ONE_DEGREE_W, abs=1)


def test_the_heater_stays_within_what_a_unit_can_have():
    """A probe that reads far too high is not 30 kW of heater."""
    assert _heater_watts(_sensor(), HEATING | HEATER_ON | {"waterOutletTemp": 55}) == pytest.approx(MAX_BACKUP_HEATER_W, abs=1)


def test_asking_for_the_power_does_not_move_the_average():
    """Several sensors ask for the power of one reading: only a new reading counts."""
    sensor = _sensor()
    _heater_watts(sensor, HEATING | HEATER_ON | {"waterOutletTemp": 38})
    for _ in range(5):
        sensor._calculate_complex_power(HEATING | HEATER_ON | {"waterOutletTemp": 42})
    assert _heater_watts(sensor, HEATING | HEATER_ON | {"waterOutletTemp": 38}) == pytest.approx(ONE_DEGREE_W, abs=1)
