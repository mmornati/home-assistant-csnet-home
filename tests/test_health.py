"""The heat pump monitoring: the checks, their sensors and their thresholds."""

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant import data_entry_flow
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry, MockEntityPlatform

from custom_components.csnet_home.binary_sensor import CSNetHomeHealthSensor, async_setup_entry
from custom_components.csnet_home.const import CARD_LANGUAGES, DOMAIN
from custom_components.csnet_home.coordinator import CSNetHomeCoordinator
from custom_components.csnet_home.health import (
    CIRCULATION,
    HEALTH_CHECKS,
    HEALTH_DELAY_SECONDS,
    NO_HEAT,
    PRESSURE_DROP,
    PRESSURE_HIGH,
    PRESSURE_LOW,
    SHORT_CYCLING,
    SLOW_HEATING,
    HealthMonitor,
    HealthSample,
    HealthSettings,
    health_sample,
)

MINUTE = 60
# A unit heating normally: nothing to report
NORMAL = {"pressure": 1.5, "flow": 1.2, "compressor_running": True, "defrosting": False, "water_out": 35.0, "water_in": 31.0, "water_target": 36.0}


def _sample(minute: float, **changes) -> HealthSample:
    return HealthSample(time=minute * MINUTE, **{**NORMAL, **changes})


def _run(monitor: HealthMonitor, start: int, end: int, **changes):
    """Feed one sample a minute from start to end (included) and return what was raised and resolved, with the minute."""
    raised, resolved = [], []
    for minute in range(start, end + 1):
        new, over = monitor.update(_sample(minute, **changes))
        raised += [(minute, issue.check) for issue in new]
        resolved += [(minute, issue.check) for issue in over]
    return raised, resolved


# --- the checks ----------------------------------------------------------


def test_a_unit_heating_normally_raises_nothing():
    """Check that hours of normal readings raise nothing."""
    monitor = HealthMonitor()
    assert _run(monitor, 0, 300) == ([], [])
    assert monitor.supported == set(HEALTH_CHECKS)


def test_low_pressure_is_raised_once_it_lasts_and_ends_above_the_limit():
    """Check that low pressure waits five minutes, is raised once and ends with a margin."""
    monitor = HealthMonitor()
    assert _run(monitor, 0, 4, pressure=0.8) == ([], [])
    assert _run(monitor, 5, 30, pressure=0.8) == ([(5, PRESSURE_LOW)], [])
    assert monitor.active[PRESSURE_LOW].values == {"pressure": 0.8, "limit": 1.0}
    # just at the limit is not over yet
    assert _run(monitor, 31, 32, pressure=1.0) == ([], [])
    assert _run(monitor, 33, 33, pressure=1.05) == ([], [(33, PRESSURE_LOW)])
    assert not monitor.active


def test_an_anomaly_that_stops_before_its_delay_is_forgotten():
    """Check that a short dip does not add up with the next one."""
    monitor = HealthMonitor()
    _run(monitor, 0, 3, pressure=0.8)
    _run(monitor, 4, 4)
    assert _run(monitor, 5, 8, pressure=0.8) == ([], [])


def test_high_pressure_follows_the_setting():
    """Check that the high pressure limit comes from the settings."""
    monitor = HealthMonitor(HealthSettings(pressure_max=2.0))
    raised, _ = _run(monitor, 0, 15, pressure=2.2)
    assert raised == [(HEALTH_DELAY_SECONDS[PRESSURE_HIGH] // MINUTE, PRESSURE_HIGH)]


def test_a_pressure_drop_is_found_against_the_recent_readings():
    """Check that a fall within the window is raised, and ends once the pressure is back."""
    monitor = HealthMonitor()
    _run(monitor, 0, 90, pressure=1.6)
    raised, _ = _run(monitor, 91, 110, pressure=1.35)
    assert raised == [(101, PRESSURE_DROP)]
    assert monitor.active[PRESSURE_DROP].values == {"pressure": 1.35, "reference": 1.6, "drop": 0.25}
    # half the way back is enough: 1.6 - 0.2 / 2
    assert _run(monitor, 111, 111, pressure=1.45) == ([], [])
    assert _run(monitor, 112, 112, pressure=1.5) == ([], [(112, PRESSURE_DROP)])


def test_no_drop_without_an_hour_of_readings():
    """Check that a drop is not looked for before the readings cover an hour."""
    monitor = HealthMonitor()
    _run(monitor, 0, 30, pressure=1.6)
    assert _run(monitor, 31, 55, pressure=1.3) == ([], [])


def test_pressure_is_compared_at_the_same_water_temperature():
    """Check that colder water, which lowers the pressure, is not a drop."""
    monitor = HealthMonitor()
    _run(monitor, 0, 90, pressure=1.6, water_in=40.0, water_out=44.0, water_target=45.0)
    assert _run(monitor, 91, 150, pressure=1.35, water_in=25.0, water_out=29.0, water_target=30.0, compressor_running=False) == ([], [])


def test_a_placeholder_pressure_is_not_a_reading():
    """A unit without a pressure sensor alternates placeholders: neither high pressure nor a drop."""
    monitor = HealthMonitor()
    events = []
    for minute in range(0, 400):
        raw = 224 if (minute // 100) % 2 == 0 else 112
        status = {"waterPressure": raw, "ouHz": 30, "waterFlow": 24, "waterInletTemp": 30, "waterOutletTemp": 33, "waterTempSetting": 33, "defrosting": 0}
        events += monitor.update(health_sample(status, minute * MINUTE))[0]
    assert not events


def test_poor_circulation_only_counts_while_the_compressor_runs():
    """A Yutaki S2 idles with no flow: that is not a circulation problem."""
    monitor = HealthMonitor()
    assert _run(monitor, 0, 60, flow=0.0, compressor_running=False) == ([], [])
    raised, _ = _run(monitor, 61, 70, flow=0.1)
    assert raised == [(66, CIRCULATION)]
    assert _run(monitor, 71, 71, flow=1.0) == ([], [(71, CIRCULATION)])


def test_a_compressor_that_makes_no_heat():
    """Check that no temperature difference for 45 minutes is raised, and not while defrosting."""
    monitor = HealthMonitor()
    raised, _ = _run(monitor, 0, 50, water_out=31.0, water_in=31.0)
    assert raised == [(45, NO_HEAT)]
    assert _run(monitor, 51, 51, water_out=33.0) == ([], [(51, NO_HEAT)])

    defrosting = HealthMonitor()
    assert _run(defrosting, 0, 90, water_out=28.0, water_in=31.0, defrosting=True) == ([], [])
    cooling = HealthMonitor()
    assert _run(cooling, 0, 90, water_out=12.0, water_in=15.0, cooling=True) == ([], [])


def test_water_far_under_its_target_for_two_hours():
    """Check that slow heating is raised after two hours and never while the unit heats the tank."""
    monitor = HealthMonitor()
    raised, _ = _run(monitor, 0, 125, water_out=30.0, water_in=27.0, water_target=40.0)
    assert raised == [(120, SLOW_HEATING)]
    assert _run(monitor, 126, 126, water_out=38.0, water_in=34.0, water_target=40.0) == ([], [(126, SLOW_HEATING)])

    tank = HealthMonitor()
    assert _run(tank, 0, 200, water_out=30.0, water_in=27.0, water_target=40.0, heating_tank=True) == ([], [])
    assert SLOW_HEATING in tank.supported


def test_short_cycles_are_counted_over_an_hour():
    """Check that more starts than the limit within an hour are raised, and end once an hour stays under it."""
    monitor = HealthMonitor(HealthSettings(starts_per_hour=3))
    raised = []
    for minute in range(0, 40):
        # a start every 8 minutes
        new, _ = monitor.update(_sample(minute, compressor_running=minute % 8 >= 4))
        raised += [(minute, issue.check) for issue in new]
    assert raised == [(28, SHORT_CYCLING)]
    # the fourth start raised it; the values follow the starts that came after
    assert monitor.active[SHORT_CYCLING].values == {"starts": 5, "limit": 3}
    _, resolved = _run(monitor, 40, 110)
    # five starts (minutes 4 to 36): over once two of them are more than an hour old
    assert resolved == [(72, SHORT_CYCLING)]


def test_a_gap_between_polls_restarts_the_timers():
    """Check that an anomaly seen before a long gap is not taken as having lasted through it."""
    monitor = HealthMonitor()
    _run(monitor, 0, 2, pressure=0.8)
    assert _run(monitor, 60, 63, pressure=0.8) == ([], [])
    assert _run(monitor, 64, 65, pressure=0.8) == ([(65, PRESSURE_LOW)], [])


def test_nothing_is_judged_without_a_sample():
    """Check that a poll without a unit status changes nothing."""
    monitor = HealthMonitor()
    _run(monitor, 0, 10, pressure=0.8)
    assert monitor.update(None) == ([], [])
    assert monitor.is_raised(PRESSURE_LOW)


# --- reading the unit status ---------------------------------------------


def test_sample_reads_the_unit_status_as_the_sensors_do():
    """Check the scales, and that the compressor is taken at its frequency rather than its flag."""
    status = {
        "waterPressure": 63,
        "waterFlow": 17,
        "ouHz": 0,
        # a Yutaki S2 keeps the compressor flag set while idle
        "systemStatus2Flags": 1 << 5,
        "defrosting": 0,
        "mode": 1,
        "operationStatus": 6,
        "waterInletTemp": 30,
        "waterOutletTemp": 33,
        "waterOutletHPTemp": -127,
        "waterTempSetting": 35,
    }
    assert health_sample(status, 10.0) == HealthSample(
        time=10.0, pressure=1.26, flow=1.7, compressor_running=False, defrosting=False, water_out=33, water_in=30, water_target=35
    )


def test_sample_of_a_unit_heating_its_tank_takes_the_heat_pump_outlet():
    """While heating the tank the circuit probe reads below the return: the heat shows on the other probe."""
    sample = health_sample({"ouHz": 40, "operationStatus": 8, "waterInletTemp": 45, "waterOutletTemp": 29, "waterOutletHPTemp": 50}, 0.0)
    assert sample.heating_tank is True
    assert sample.water_out == 50


@pytest.mark.parametrize(
    ("status", "field", "expected"),
    [
        ({"waterPressure": 224}, "pressure", None),
        ({"waterPressure": 0}, "pressure", None),
        ({"waterFlow": -1}, "flow", None),
        ({"systemStatus2Flags": 1 << 5}, "compressor_running", True),
        ({"systemStatus2Flags": -8148}, "compressor_running", True),
        ({"systemStatus2Flags": -8180}, "compressor_running", False),
        ({"systemStatus2Flags": -1}, "compressor_running", None),
        ({}, "compressor_running", None),
        ({"defrosting": -1}, "defrosting", None),
        ({"waterInletTemp": -67}, "water_in", None),
        ({"waterTempSetting": 0}, "water_target", None),
        ({"mode": 0}, "cooling", True),
    ],
)
def test_sample_leaves_out_what_the_unit_does_not_report(status, field, expected):
    """Check that placeholders and missing values are not readings."""
    assert getattr(health_sample(status, 0.0), field) is expected


def test_no_sample_without_a_unit_status():
    """Check that there is no sample without a unit status."""
    assert health_sample(None, 0.0) is None


def test_settings_from_options_keep_the_defaults_for_what_is_missing_or_wrong():
    """Check that only valid stored values replace the defaults."""
    assert HealthSettings.from_options({}) == HealthSettings()
    options = {"health_pressure_min": 0.8, "health_pressure_max": "high", "health_starts_per_hour": 4.0, "health_flow_min": 0, "health_pressure_drop": 0}
    assert HealthSettings.from_options(options) == HealthSettings(pressure_min=0.8, starts_per_hour=4, flow_min=0.0)


# --- the coordinator and the sensors -------------------------------------


def _devices(status):
    return {"data": [{"indoors": [{"id": 1706, "heatingStatus": status}]}]}


LOW_PRESSURE_STATUS = {"waterPressure": 30, "ouHz": 30, "waterFlow": 20, "waterInletTemp": 30, "waterOutletTemp": 33, "waterTempSetting": 33}


async def test_coordinator_feeds_the_monitoring_unless_the_gateway_is_silent(hass: HomeAssistant):
    """Check that each poll is judged at its time, and that the old values of a silent gateway are not."""
    coordinator = CSNetHomeCoordinator(hass, 60, "entry")
    assert coordinator.health.settings == HealthSettings()
    now = 1_800_000_000.0
    with patch("custom_components.csnet_home.coordinator.dt_util.utcnow", side_effect=lambda: SimpleNamespace(timestamp=lambda: now)):
        coordinator._update_health(_devices(LOW_PRESSURE_STATUS))
        now += 6 * MINUTE
        coordinator._update_health(_devices(LOW_PRESSURE_STATUS))
        assert coordinator.health.is_raised(PRESSURE_LOW)

        # the gateway stopped talking: CSNet repeats its last values, which prove nothing
        coordinator._device_data = {"common_data": {"device_status": {1: {"lastComm": 0, "currentTimeMillis": 11 * 60 * 1000}}}}
        now += MINUTE
        coordinator._update_health(_devices({**LOW_PRESSURE_STATUS, "waterPressure": 75}))
        assert coordinator.health.is_raised(PRESSURE_LOW)

        coordinator._device_data = {"common_data": {"device_status": {1: {"lastComm": 0, "currentTimeMillis": 60 * 1000}}}}
        now += MINUTE
        coordinator._update_health(_devices({**LOW_PRESSURE_STATUS, "waterPressure": 75}))
        assert not coordinator.health.is_raised(PRESSURE_LOW)


def test_coordinator_takes_the_thresholds_from_the_entry_options(hass: HomeAssistant):
    """Check that the entry options set the thresholds."""
    entry = MockConfigEntry(domain=DOMAIN, options={"health_pressure_min": 0.7})
    entry.add_to_hass(hass)
    assert CSNetHomeCoordinator(hass, 60, entry.entry_id, config_entry=entry).health.settings.pressure_min == 0.7


def _sensor_coordinator(monitor):
    return SimpleNamespace(
        health=monitor,
        data={},
        get_installation_devices_data=lambda: {},
        get_sensors_data=lambda: [],
        get_common_data=lambda: {},
        async_add_listener=lambda *args, **kwargs: lambda: None,
        last_update_success=True,
        connection=SimpleNamespace(connected=True, as_attributes=lambda: {}),
    )


async def test_a_check_gets_its_sensor_once_the_unit_reports_what_it_needs():
    """A unit without a pressure reading gets no pressure sensors; they come when it reports one."""
    monitor = HealthMonitor()
    coordinator = _sensor_coordinator(monitor)
    listeners, created = [], []
    coordinator.async_add_listener = lambda listener, *args: listeners.append(listener) or (lambda: None)
    entry = SimpleNamespace(runtime_data=SimpleNamespace(coordinator=coordinator), async_on_unload=lambda unsubscribe: None)
    await async_setup_entry(None, entry, created.extend)
    assert [entity.entity_description.key for entity in created] == ["cloud_connection"]

    monitor.update(_sample(0, pressure=None))
    listeners[0]()
    keys = [entity.entity_description.key for entity in created[1:]]
    assert keys == [f"health_{check}" for check in (CIRCULATION, NO_HEAT, SLOW_HEATING, SHORT_CYCLING)]

    monitor.update(_sample(1))
    listeners[0]()
    listeners[0]()
    assert [entity.entity_description.key for entity in created[5:]] == [f"health_{check}" for check in (PRESSURE_LOW, PRESSURE_DROP, PRESSURE_HIGH)]


async def test_sensor_is_on_while_the_problem_lasts_and_tells_its_values(hass: HomeAssistant):
    """Through a real entity platform: the id, the name, the state and the attributes."""
    monitor = HealthMonitor()
    coordinator = _sensor_coordinator(monitor)
    platform = MockEntityPlatform(hass, domain="binary_sensor", platform_name=DOMAIN)
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    platform.config_entry = entry
    await platform.platform_data.async_load_translations()
    entity = CSNetHomeHealthSensor(coordinator, PRESSURE_LOW)
    await platform.async_add_entities([entity])
    await hass.async_block_till_done()

    assert entity.unique_id == f"{DOMAIN}-health-pressure_low"
    assert entity.entity_category is EntityCategory.DIAGNOSTIC
    state = hass.states.get("binary_sensor.system_controller_water_pressure_low")
    assert state.state == "off"
    assert state.attributes["device_class"] == "problem"
    assert "pressure" not in state.attributes

    _run(monitor, 0, 5, pressure=0.8)
    entity.async_write_ha_state()
    state = hass.states.get("binary_sensor.system_controller_water_pressure_low")
    assert state.state == "on"
    assert state.attributes["pressure"] == 0.8
    assert state.attributes["limit"] == 1.0
    assert state.attributes["since"] == "1970-01-01T00:05:00+00:00"


# --- the options form ----------------------------------------------------


@pytest.fixture
def bypass_setup_entry():
    """Skip the real setup when the options flow reloads the entry."""
    with (
        patch("custom_components.csnet_home.async_setup_entry", return_value=True),
        patch("custom_components.csnet_home.async_unload_entry", return_value=True),
    ):
        yield


async def _open_monitoring(hass, options=None):
    entry = MockConfigEntry(domain=DOMAIN, data={}, options=options or {})
    entry.add_to_hass(hass)
    menu = await hass.config_entries.options.async_init(entry.entry_id)
    assert "monitoring" in menu["menu_options"]
    return entry, await hass.config_entries.options.async_configure(menu["flow_id"], {"next_step_id": "monitoring"})


async def test_options_form_stores_the_thresholds_and_keeps_the_other_options(hass: HomeAssistant, bypass_setup_entry):
    """Check that the thresholds are stored next to the other options, and an emptied field goes back to its default."""
    entry, form = await _open_monitoring(hass, {"c2_gradient": 1.2, "health_flow_min": 0.5})
    assert form["type"] == data_entry_flow.FlowResultType.FORM
    assert [str(key) for key in form["data_schema"].schema] == [
        "health_pressure_min",
        "health_pressure_max",
        "health_pressure_drop",
        "health_flow_min",
        "health_starts_per_hour",
    ]
    suggested = {str(key): key.description["suggested_value"] for key in form["data_schema"].schema}
    assert suggested == {
        "health_pressure_min": 1.0,
        "health_pressure_max": 2.5,
        "health_pressure_drop": 0.2,
        "health_flow_min": 0.5,
        "health_starts_per_hour": 6,
    }

    result = await hass.config_entries.options.async_configure(
        form["flow_id"], {"health_pressure_min": 0.8, "health_pressure_max": 2.0, "health_starts_per_hour": 4}
    )
    assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert entry.options == {"c2_gradient": 1.2, "health_pressure_min": 0.8, "health_pressure_max": 2.0, "health_starts_per_hour": 4.0}
    assert HealthSettings.from_options(entry.options) == HealthSettings(pressure_min=0.8, pressure_max=2.0, starts_per_hour=4)


async def test_options_form_refuses_a_highest_pressure_under_the_lowest(hass: HomeAssistant, bypass_setup_entry):
    """Check that the highest pressure must be above the lowest, the default one included."""
    entry, form = await _open_monitoring(hass)
    result = await hass.config_entries.options.async_configure(form["flow_id"], {"health_pressure_min": 2.0, "health_pressure_max": 1.5})
    assert result["errors"] == {"health_pressure_max": "pressure_max_not_above_min"}
    result = await hass.config_entries.options.async_configure(form["flow_id"], {"health_pressure_min": 2.6})
    assert result["errors"] == {"health_pressure_max": "pressure_max_not_above_min"}
    assert entry.options == {}


def test_every_monitoring_text_exists_in_each_language():
    """Check that each sensor and each field of the form has a text in every language."""
    base = Path(__file__).parent.parent / "custom_components" / "csnet_home"
    fields = {"health_pressure_min", "health_pressure_max", "health_pressure_drop", "health_flow_min", "health_starts_per_hour"}
    files = [base / "strings.json", *(base / "translations" / f"{language}.json" for language in CARD_LANGUAGES if language != "auto")]
    assert len(files) > 2
    for file in files:
        texts = json.loads(file.read_text(encoding="utf-8"))
        for check in HEALTH_CHECKS:
            assert texts["entity"]["binary_sensor"][f"health_{check}"]["name"], file.name
        step = texts["options"]["step"]["monitoring"]
        assert set(step["data"]) == fields, file.name
        assert set(step["data_description"]) == fields, file.name
        assert texts["options"]["step"]["init"]["menu_options"]["monitoring"], file.name
        assert texts["options"]["error"]["pressure_max_not_above_min"], file.name


@pytest.mark.parametrize("raw", [200, 224])
def test_the_pressure_of_a_unit_without_a_sensor_is_no_reading(raw):
    """A Yutaki M sends 4.0 bar all along (issue #343), a Yutaki S 4.48 bar: neither is a high pressure."""
    assert health_sample({"waterPressure": raw}, 0).pressure is None
    assert health_sample({"waterPressure": 199}, 0).pressure == 3.98
