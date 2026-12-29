"""Test CSNet Home climate entity."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.components.climate import FAN_AUTO, FAN_ON, HVACAction, HVACMode
from homeassistant.components.climate.const import ClimateEntityFeature
from homeassistant.const import UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError

from custom_components.csnet_home.climate import CSNetHomeClimate
from custom_components.csnet_home.const import (
    CONF_MAX_TEMP_OVERRIDE,
    DOMAIN,
    HEATING_MAX_TEMPERATURE,
    HEATING_MIN_TEMPERATURE,
    OPST_ALARM,
    OPST_COOL_D_OFF,
    OPST_COOL_T_OFF,
    OPST_COOL_T_ON,
    OPST_DHW_OFF,
    OPST_DHW_ON,
    OPST_HEAT_D_OFF,
    OPST_HEAT_T_OFF,
    OPST_HEAT_T_ON,
    OPST_OFF,
    OPST_SWP_OFF,
    OPST_SWP_ON,
    OTC_COOLING_TYPE_FIX,
    OTC_COOLING_TYPE_NONE,
    OTC_COOLING_TYPE_POINTS,
    OTC_HEATING_TYPE_FIX,
    OTC_HEATING_TYPE_GRADIENT,
    OTC_HEATING_TYPE_NONE,
    OTC_HEATING_TYPE_POINTS,
)


def build_entity(
    hass,
    *,
    mode=1,
    on_off=1,
    cur=19.5,
    setp=20.0,
    ecocomfort=1,
    silent_mode=0,
    fan1_speed=None,
    fan2_speed=None,
    is_fan_coil=False,
    zone_id=1,
    operation_status=5,
):
    """Create a CSNetHomeClimate with minimal surroundings."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Living",
        "parent_id": 1706,
        "room_id": 395,
        "operation_status": operation_status,
        "mode": mode,
        "real_mode": mode,
        "on_off": on_off,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": ecocomfort,
        "silent_mode": silent_mode,
        "current_temperature": cur,
        "setting_temperature": setp,
        "zone_id": zone_id,
        "fan1_speed": fan1_speed,
        "fan2_speed": fan2_speed,
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Setup installation devices data for fan coil compatibility check
    installation_devices_data = {}
    if is_fan_coil:
        installation_devices_data = {
            "heatingStatus": {
                "systemConfigBits": 0x2000,  # Fan coil compatible
                "fan1ControlledOnLCD": 3,  # Heating + Cooling
                "fan2ControlledOnLCD": 3,  # Heating + Cooling
            }
        }

    # Inject a fake API; will be overridden in tests that call it
    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: is_fan_coil,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: is_fan_coil,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: installation_devices_data,
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    coordinator.get_sensor_data_by_id = lambda device_id, room_id, zone_id: next(
        (s for s in coordinator.get_sensors_data() if (s.get("device_id"), s.get("room_id"), s.get("zone_id")) == (device_id, room_id, zone_id)),
        None,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    return entity


def test_hvac_mode_mapping_off(hass):
    """Return OFF when on_off is 0."""
    entity = build_entity(hass, mode=1, on_off=0)
    assert entity.hvac_mode == HVACMode.OFF


def test_hvac_mode_mapping_heat(hass):
    """Return HEAT when on and mode=1."""
    entity = build_entity(hass, mode=1, on_off=1)
    assert entity.hvac_mode == HVACMode.HEAT


def test_hvac_mode_mapping_cool(hass):
    """Return COOL when on and mode=0."""
    entity = build_entity(hass, mode=0, on_off=1)
    assert entity.hvac_mode == HVACMode.COOL


def test_hvac_mode_mapping_auto(hass):
    """Return HEAT_COOL when on and mode=2."""
    entity = build_entity(hass, mode=2, on_off=1)
    assert entity.hvac_mode == HVACMode.HEAT_COOL


def test_preset_mode(hass):
    """Map ecocomfort 0->eco and 1->comfort."""
    assert build_entity(hass, ecocomfort=0).preset_mode == "eco"
    assert build_entity(hass, ecocomfort=1).preset_mode == "comfort"
    # default path for unknown values
    assert build_entity(hass, ecocomfort=-1).preset_mode == "comfort"


def test_hvac_action_falls_back_to_temperatures_without_operation_status(hass):
    """A unit that reports no operation status keeps the setpoint/room comparison."""
    # Heating when setpoint > current in heat mode
    assert build_entity(hass, mode=1, cur=19.0, setp=20.0, operation_status=None).hvac_action == HVACAction.HEATING
    # Cooling when setpoint < current in cool mode
    assert build_entity(hass, mode=0, cur=23.0, setp=21.0, operation_status=None).hvac_action == HVACAction.COOLING
    # Idle otherwise
    assert build_entity(hass, mode=1, cur=20.0, setp=20.0, operation_status=None).hvac_action == HVACAction.IDLE


def test_hvac_action_with_missing_temperatures(hass):
    """Without operation status, a missing temperature gives idle instead of a TypeError."""
    assert build_entity(hass, mode=1, cur=None, setp=20.0, operation_status=None).hvac_action == HVACAction.IDLE
    assert build_entity(hass, mode=0, cur=23.0, setp=None, operation_status=None).hvac_action == HVACAction.IDLE


def test_hvac_action_is_off_when_the_zone_is_off(hass):
    """A stopped zone is off, whatever the unit is doing for other zones."""
    entity = build_entity(hass, mode=1, on_off=0, cur=18.0, setp=21.0, operation_status=6)
    assert entity.hvac_action == HVACAction.OFF


@pytest.mark.parametrize("zone_id", [1, 2, 5, 6])
@pytest.mark.parametrize("cur", [18.0, 19.0, 20.0])
def test_hvac_action_is_heating_while_the_unit_heats(hass, zone_id, cur):
    """Heating Thermostat On with demand is heating, wherever the room is against its setpoint (#227)."""
    entity = build_entity(hass, mode=1, cur=cur, setp=19.0, zone_id=zone_id, operation_status=OPST_HEAT_T_ON)
    entity._sensor_data["c1_demand"] = True
    entity._sensor_data["c2_demand"] = True
    assert entity.hvac_action == HVACAction.HEATING


@pytest.mark.parametrize("zone_id", [1, 2, 5, 6])
def test_hvac_action_is_cooling_while_the_unit_cools(hass, zone_id):
    """Cooling Thermostat On with demand is cooling, even with the room below its setpoint."""
    entity = build_entity(hass, mode=0, cur=22.0, setp=24.0, zone_id=zone_id, operation_status=OPST_COOL_T_ON)
    entity._sensor_data["c1_demand"] = True
    entity._sensor_data["c2_demand"] = True
    assert entity.hvac_action == HVACAction.COOLING


@pytest.mark.parametrize(
    "status",
    [OPST_OFF, OPST_COOL_D_OFF, OPST_COOL_T_OFF, OPST_HEAT_D_OFF, OPST_HEAT_T_OFF, OPST_DHW_OFF, OPST_DHW_ON, OPST_SWP_ON, OPST_ALARM],
)
def test_hvac_action_is_idle_when_the_unit_does_not_run_the_zones(hass, status):
    """Thermostat off, hot water, pool or alarm: the zone is idle, even far below its setpoint."""
    entity = build_entity(hass, mode=1, cur=15.0, setp=21.0, operation_status=status)
    entity._sensor_data["c1_demand"] = True
    entity._sensor_data["c2_demand"] = True
    assert entity.hvac_action == HVACAction.IDLE


@pytest.mark.parametrize(("zone_id", "c1_demand", "c2_demand"), [(1, False, True), (5, False, True), (2, True, False), (6, True, False)])
def test_hvac_action_is_idle_without_demand_on_the_zone_circuit(hass, zone_id, c1_demand, c2_demand):
    """The unit heats the other circuit only: this zone is idle."""
    entity = build_entity(hass, mode=1, cur=18.0, setp=21.0, zone_id=zone_id, operation_status=OPST_HEAT_T_ON)
    entity._sensor_data["c1_demand"] = c1_demand
    entity._sensor_data["c2_demand"] = c2_demand
    assert entity.hvac_action == HVACAction.IDLE


def test_hvac_action_heats_when_the_unit_does_not_report_demand(hass):
    """A missing demand flag does not hide heating."""
    entity = build_entity(hass, mode=1, cur=20.0, setp=19.0, zone_id=2, operation_status=OPST_HEAT_T_ON)
    entity._sensor_data["c2_demand"] = None
    assert entity.hvac_action == HVACAction.HEATING


@pytest.mark.parametrize(("real_mode", "expected_mode"), [(1, 1), (0, 0), (None, 2), (2, 2)])
def test_auto_mode_limits_follow_what_the_unit_is_doing(hass, real_mode, expected_mode):
    """In auto, limits are asked for the running mode; without one, as before."""
    entity = build_entity(hass, mode=2, is_fan_coil=True)
    entity._sensor_data["real_mode"] = real_mode
    entity._cached_limits = None
    asked = []

    def limits(zone_id, mode, data, indoor_id=None):
        asked.append(mode)
        return (None, None)

    api = entity.entry.runtime_data.api
    api.get_temperature_limits = limits

    entity._calculate_temperature_limits()

    assert asked == [expected_mode]


def test_target_temperature_step_by_zone_type(hass):
    """Room setpoints move by 0.5 °C, water setpoints by 1 °C."""
    assert build_entity(hass, zone_id=1).target_temperature_step == 0.5
    assert build_entity(hass, zone_id=2).target_temperature_step == 0.5
    assert build_entity(hass, zone_id=5).target_temperature_step == 1.0
    assert build_entity(hass, zone_id=6).target_temperature_step == 1.0


def test_extra_state_attributes(hass):
    """Expose extra attributes from elements payload."""
    entity = build_entity(hass)
    attrs = entity.extra_state_attributes
    assert attrs["real_mode"] == 1
    assert attrs["operation_status"] == 5
    assert attrs["c1_demand"] is True
    assert attrs["c2_demand"] is False


@pytest.mark.asyncio
async def test_turn_off_calls_api(hass):
    """Call API with hvac_mode OFF when turning off."""
    entity = build_entity(hass, mode=1, on_off=1)
    api = entity.entry.runtime_data.api
    await entity.async_turn_off()
    api.async_set_hvac_mode.assert_awaited()
    called_args = api.async_set_hvac_mode.call_args[0]
    # args: zone_id, parent_id, hvac_mode
    assert called_args[2] == HVACMode.OFF


@pytest.mark.asyncio
async def test_turn_on_preserves_mode(hass):
    """Restore last mode when turning on (heat/cool/auto)."""
    # When last mode is heat
    entity = build_entity(hass, mode=1, on_off=0)
    api = entity.entry.runtime_data.api
    await entity.async_turn_on()
    called_args = api.async_set_hvac_mode.call_args[0]
    assert called_args[2] == HVACMode.HEAT

    # When last mode is cool
    entity = build_entity(hass, mode=0, on_off=0)
    api = entity.entry.runtime_data.api
    await entity.async_turn_on()
    called_args = api.async_set_hvac_mode.call_args[0]
    assert called_args[2] == HVACMode.COOL

    # When last mode is auto
    entity = build_entity(hass, mode=2, on_off=0)
    api = entity.entry.runtime_data.api
    await entity.async_turn_on()
    called_args = api.async_set_hvac_mode.call_args[0]
    assert called_args[2] == HVACMode.HEAT_COOL


@pytest.mark.asyncio
async def test_set_temperature_updates_state_on_success(hass):
    """Update target temperature locally on success."""
    entity = build_entity(hass, mode=1, on_off=1, setp=19.0)
    await entity.async_set_temperature(temperature=21.0)
    assert entity.native_target_temperature == 21.0


def test_temperatures_exposed_under_native_and_legacy_names(hass):
    """Serve native_* to HA >= 2026.11 and the old names to older releases."""
    entity = build_entity(hass, mode=1, on_off=1, cur=19.5, setp=20.0)
    assert entity.native_current_temperature == 19.5
    assert entity.native_target_temperature == 20.0
    assert entity._attr_native_temperature_unit == UnitOfTemperature.CELSIUS
    assert entity.current_temperature == 19.5
    assert entity.target_temperature == 20.0
    assert entity._attr_temperature_unit == UnitOfTemperature.CELSIUS


def test_unique_id_contains_device_id(hass):
    """Include device_id in unique_id for stability."""
    entity = build_entity(hass)
    uid = entity.unique_id
    assert "1234" in uid


@pytest.mark.asyncio
async def test_handle_coordinator_update_handles_missing_sensor_data(hass):
    """Test that _handle_coordinator_update handles when sensor data becomes None gracefully."""
    entity = build_entity(hass, mode=1, on_off=1, cur=19.5, setp=20.0)

    # Modify coordinator to return empty list (simulating room not found)
    coordinator = entity.entry.runtime_data.coordinator
    coordinator.get_sensors_data = lambda: []

    # This should not raise TypeError even though sensor_data becomes None
    entity._handle_coordinator_update()

    # Verify entity handles None sensor_data gracefully
    assert entity.native_current_temperature is None
    assert entity.native_target_temperature is None
    assert entity.hvac_mode == HVACMode.OFF
    assert entity.preset_mode == "comfort"
    assert not entity.extra_state_attributes
    assert entity.hvac_action == HVACAction.IDLE
    assert entity.is_heating() is False
    assert entity.is_cooling() is False


@pytest.mark.asyncio
async def test_handle_coordinator_update_preserves_sensor_data_when_found(hass):
    """Test that _handle_coordinator_update works correctly when sensor data is found."""
    entity = build_entity(hass, mode=1, on_off=1, cur=19.5, setp=20.0)

    # Mock async_write_ha_state to avoid platform requirement in tests
    entity.async_write_ha_state = lambda: None

    # Update should preserve the sensor data
    entity._handle_coordinator_update()

    # Verify entity still has valid data
    assert entity.native_current_temperature == 19.5
    assert entity.native_target_temperature == 20.0
    assert entity.hvac_mode == HVACMode.HEAT


def test_fan_mode_mapping_silent_off(hass):
    """Return FAN_AUTO when silent_mode is 0."""
    entity = build_entity(hass, silent_mode=0)
    assert entity.fan_mode == FAN_AUTO


def test_fan_mode_mapping_silent_on(hass):
    """Return FAN_ON when silent_mode is 1."""
    entity = build_entity(hass, silent_mode=1)
    assert entity.fan_mode == FAN_ON


def test_fan_mode_mapping_silent_none(hass):
    """Return FAN_AUTO when silent_mode is None."""
    entity = build_entity(hass)
    # Remove silent_mode to test None case
    entity._sensor_data["silent_mode"] = None
    assert entity.fan_mode == FAN_AUTO


@pytest.mark.asyncio
async def test_set_fan_mode_to_silent(hass):
    """Test setting fan mode to silent (FAN_ON)."""
    entity = build_entity(hass, silent_mode=0)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode(FAN_ON)

    api.async_set_silent_mode.assert_awaited()
    called_args = api.async_set_silent_mode.call_args[0]
    # args: zone_id, parent_id, silent_mode
    assert called_args[0] == 1  # zone_id
    assert called_args[1] == 1706  # parent_id
    assert called_args[2] is True  # silent_mode enabled
    # Check local state updated
    assert entity._sensor_data["silent_mode"] == 1


@pytest.mark.asyncio
async def test_set_fan_mode_to_normal(hass):
    """Test setting fan mode to normal (FAN_AUTO)."""
    entity = build_entity(hass, silent_mode=1)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode(FAN_AUTO)

    api.async_set_silent_mode.assert_awaited()
    called_args = api.async_set_silent_mode.call_args[0]
    assert called_args[0] == 1  # zone_id
    assert called_args[1] == 1706  # parent_id
    assert called_args[2] is False  # silent_mode disabled
    # Check local state updated
    assert entity._sensor_data["silent_mode"] == 0


def test_extra_state_attributes_includes_silent_mode(hass):
    """Verify silent_mode is included in extra attributes."""
    entity = build_entity(hass, silent_mode=1)
    attrs = entity.extra_state_attributes
    assert "silent_mode" in attrs
    assert attrs["silent_mode"] == 1


def test_fan_modes_available(hass):
    """Verify fan modes are available."""
    entity = build_entity(hass)
    assert entity.fan_modes is not None
    assert FAN_AUTO in entity.fan_modes
    assert FAN_ON in entity.fan_modes


def test_supported_features_includes_fan_mode(hass):
    """Verify FAN_MODE is in supported features."""
    entity = build_entity(hass)
    assert entity.supported_features & ClimateEntityFeature.FAN_MODE


def test_dynamic_temperature_limits_heating_mode(hass):
    """Test that min/max temp are dynamically set based on heating mode."""
    entity = build_entity(hass, mode=1)  # Heating mode

    # Mock the API and coordinator to return temperature limits
    mock_api = SimpleNamespace(
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (11, 30),
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
    )
    mock_coordinator = SimpleNamespace(
        get_installation_devices_data=lambda: {
            "heatingStatus": {
                "heatAirMinC1": 11,
                "heatAirMaxC1": 30,
            }
        },
        get_sensors_data=lambda: [entity._sensor_data],
        get_common_data=lambda: {"device_status": {1234: {"name": "Hitachi PAC", "firmware": "1.0.0"}}},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
    )

    entity.entry.runtime_data.api = mock_api
    mock_coordinator.hass = hass
    entity.entry.runtime_data.coordinator = mock_coordinator
    entity.coordinator = mock_coordinator

    # Test min and max temperature
    assert entity.min_temp == 11
    assert entity.max_temp == 30


def test_dynamic_temperature_limits_cooling_mode(hass):
    """Test that min/max temp are dynamically set based on cooling mode."""
    entity = build_entity(hass, mode=0)  # Cooling mode

    # Mock the API and coordinator to return temperature limits for cooling
    mock_api = SimpleNamespace(
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (16, 30),
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
    )
    mock_coordinator = SimpleNamespace(
        get_installation_devices_data=lambda: {
            "heatingStatus": {
                "coolAirMinC1": 16,
                "coolAirMaxC1": 30,
            }
        },
        get_sensors_data=lambda: [entity._sensor_data],
        get_common_data=lambda: {"device_status": {1234: {"name": "Hitachi PAC", "firmware": "1.0.0"}}},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
    )

    entity.entry.runtime_data.api = mock_api
    mock_coordinator.hass = hass
    entity.entry.runtime_data.coordinator = mock_coordinator
    entity.coordinator = mock_coordinator

    # Test min and max temperature for cooling mode
    assert entity.min_temp == 16
    assert entity.max_temp == 30


def test_dynamic_temperature_limits_fallback_to_defaults(hass):
    """Test that min/max temp fall back to defaults when API data is missing."""
    entity = build_entity(hass, mode=1)

    # Mock the API to return None (no data available)
    mock_api = SimpleNamespace(
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
    )
    mock_coordinator = SimpleNamespace(
        get_installation_devices_data=lambda: {},
        get_sensors_data=lambda: [entity._sensor_data],
        get_common_data=lambda: {"device_status": {1234: {"name": "Hitachi PAC", "firmware": "1.0.0"}}},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
    )

    entity.entry.runtime_data.api = mock_api
    mock_coordinator.hass = hass
    entity.entry.runtime_data.coordinator = mock_coordinator
    entity.coordinator = mock_coordinator

    # Test that defaults are used
    assert entity.min_temp == HEATING_MIN_TEMPERATURE
    assert entity.max_temp == HEATING_MAX_TEMPERATURE


def test_dynamic_temperature_limits_zone2(hass):
    """Test temperature limits for zone 2 (C2 circuit)."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Bedroom",
        "parent_id": 1706,
        "room_id": 396,
        "operation_status": 5,
        "mode": 1,  # Heat mode
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": False,
        "c2_demand": True,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 18.0,
        "setting_temperature": 20.0,
        "zone_id": 2,  # Zone 2
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Mock the API to return zone 2 temperature limits
    mock_api = SimpleNamespace(
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (12, 28),
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
    )
    mock_coordinator = SimpleNamespace(
        get_installation_devices_data=lambda: {
            "heatingStatus": {
                "heatAirMinC2": 12,
                "heatAirMaxC2": 28,
            }
        },
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
    )

    entry.runtime_data.api = mock_api
    mock_coordinator.hass = hass
    entry.runtime_data.coordinator = mock_coordinator

    entity = CSNetHomeClimate(mock_coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()

    # Test min and max temperature for zone 2
    assert entity.min_temp == 12
    assert entity.max_temp == 28


def test_max_temp_override_in_config(hass):
    """Test that max_temp_override from config takes precedence."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Living Room",
        "parent_id": 1706,
        "room_id": 395,
        "operation_status": 5,
        "mode": 1,  # Heat mode
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 20.0,
        "setting_temperature": 22.0,
        "zone_id": 1,  # Zone 1
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}

    # Create entry with max_temp_override set to 45
    entry = SimpleNamespace(entry_id="test-entry", data={CONF_MAX_TEMP_OVERRIDE: 45}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Mock the API to return normal temperature limits (should be overridden)
    mock_api = SimpleNamespace(
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (11, 30),
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
    )
    mock_coordinator = SimpleNamespace(
        get_installation_devices_data=lambda: {
            "heatingStatus": {
                "heatAirMinC1": 11,
                "heatAirMaxC1": 30,
            }
        },
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
    )

    entry.runtime_data.api = mock_api
    mock_coordinator.hass = hass
    entry.runtime_data.coordinator = mock_coordinator

    entity = CSNetHomeClimate(mock_coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()

    # Test that override value is used (45°C instead of API limit 30°C or default 35°C)
    assert entity.min_temp == 11  # Min is not overridden
    assert entity.max_temp == 45  # Max is overridden


def test_max_temp_no_override(hass):
    """Test that max_temp uses API/defaults when no override is configured."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Living Room",
        "parent_id": 1706,
        "room_id": 395,
        "operation_status": 5,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 20.0,
        "setting_temperature": 22.0,
        "zone_id": 1,
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}

    # Create entry WITHOUT max_temp_override
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))  # No override

    # Mock the API to return temperature limits
    mock_api = SimpleNamespace(
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (11, 30),
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
    )
    mock_coordinator = SimpleNamespace(
        get_installation_devices_data=lambda: {
            "heatingStatus": {
                "heatAirMinC1": 11,
                "heatAirMaxC1": 30,
            }
        },
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
    )

    entry.runtime_data.api = mock_api
    mock_coordinator.hass = hass
    entry.runtime_data.coordinator = mock_coordinator

    entity = CSNetHomeClimate(mock_coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()

    # Test that API value is used (30°C from API)
    assert entity.max_temp == 30


# Fan Coil System Tests
def test_fan_coil_system_detection(hass):
    """Verify fan coil system is detected correctly."""
    # Non-fan coil system
    entity = build_entity(hass, is_fan_coil=False)
    assert entity._is_fan_coil is False

    # Fan coil system
    entity = build_entity(hass, is_fan_coil=True)
    assert entity._is_fan_coil is True


def test_fan_modes_for_fan_coil_system(hass):
    """Verify fan modes for fan coil systems include speed options."""
    entity = build_entity(hass, is_fan_coil=True)
    assert entity.fan_modes is not None
    assert "off" in entity.fan_modes
    assert "low" in entity.fan_modes
    assert "medium" in entity.fan_modes
    assert "auto" in entity.fan_modes
    # Should not have silent mode options
    assert FAN_AUTO not in entity.fan_modes or entity.fan_modes != [FAN_AUTO, FAN_ON]


def test_fan_modes_for_non_fan_coil_system(hass):
    """Verify fan modes for non-fan coil systems use silent mode."""
    entity = build_entity(hass, is_fan_coil=False)
    assert entity.fan_modes is not None
    assert FAN_AUTO in entity.fan_modes
    assert FAN_ON in entity.fan_modes


def test_fan_mode_reading_for_fan_coil_c1(hass):
    """Test reading fan mode for fan coil circuit 1."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=2)
    assert entity.fan_mode == "medium"


def test_fan_mode_reading_for_fan_coil_c2(hass):
    """Test reading fan mode for fan coil circuit 2."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=2, fan2_speed=1)
    assert entity.fan_mode == "low"


def test_fan_mode_reading_auto_for_fan_coil(hass):
    """Test reading fan mode auto for fan coil."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=3)
    assert entity.fan_mode == "auto"


def test_fan_mode_reading_off_for_fan_coil(hass):
    """Test reading fan mode off for fan coil."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=0)
    assert entity.fan_mode == "off"


def test_fan_mode_reading_none_for_fan_coil(hass):
    """Test reading fan mode when None for fan coil."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=None)
    assert entity.fan_mode == "auto"


@pytest.mark.asyncio
async def test_set_fan_mode_for_fan_coil_low(hass):
    """Test setting fan mode to low for fan coil system."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=3)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("low")

    api.async_set_fan_speed.assert_awaited()
    called_args = api.async_set_fan_speed.call_args[0]
    # args: zone_id, parent_id, fan_speed, circuit
    assert called_args[0] == 1  # zone_id
    assert called_args[1] == 1706  # parent_id
    assert called_args[2] == 1  # fan speed low
    assert called_args[3] == 1  # circuit 1
    # Check local state updated
    assert entity._sensor_data["fan1_speed"] == 1


@pytest.mark.asyncio
async def test_set_fan_mode_for_fan_coil_medium(hass):
    """Test setting fan mode to medium for fan coil system."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=0)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("medium")

    api.async_set_fan_speed.assert_awaited()
    called_args = api.async_set_fan_speed.call_args[0]
    assert called_args[2] == 2  # fan speed medium
    assert entity._sensor_data["fan1_speed"] == 2


@pytest.mark.asyncio
async def test_set_fan_mode_for_fan_coil_auto(hass):
    """Test setting fan mode to auto for fan coil system."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=1)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("auto")

    api.async_set_fan_speed.assert_awaited()
    called_args = api.async_set_fan_speed.call_args[0]
    assert called_args[2] == 3  # fan speed auto
    assert entity._sensor_data["fan1_speed"] == 3


@pytest.mark.asyncio
async def test_set_fan_mode_for_fan_coil_off(hass):
    """Test setting fan mode to off for fan coil system."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=2)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("off")

    api.async_set_fan_speed.assert_awaited()
    called_args = api.async_set_fan_speed.call_args[0]
    assert called_args[2] == 0  # fan speed off
    assert entity._sensor_data["fan1_speed"] == 0


@pytest.mark.asyncio
async def test_set_fan_mode_for_fan_coil_c2(hass):
    """Test setting fan mode for fan coil circuit 2."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=2, fan2_speed=0)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("low")

    api.async_set_fan_speed.assert_awaited()
    called_args = api.async_set_fan_speed.call_args[0]
    assert called_args[0] == 2  # zone_id 2
    assert called_args[3] == 2  # circuit 2
    assert entity._sensor_data["fan2_speed"] == 1


@pytest.mark.asyncio
async def test_set_fan_mode_invalid_for_fan_coil(hass):
    """Test setting invalid fan mode for fan coil system does nothing."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=2)
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("invalid_mode")

    # Should not call the API
    api.async_set_fan_speed.assert_not_awaited()


def test_extra_state_attributes_for_fan_coil(hass):
    """Verify fan coil attributes are included in extra state attributes."""
    entity = build_entity(hass, is_fan_coil=True, fan1_speed=2, fan2_speed=1)
    attrs = entity.extra_state_attributes
    assert "is_fan_coil_compatible" in attrs
    assert attrs["is_fan_coil_compatible"] is True
    assert "fan1_speed" in attrs
    assert attrs["fan1_speed"] == 2
    assert "fan2_speed" in attrs
    assert attrs["fan2_speed"] == 1
    assert "fan1_control_available" in attrs
    assert "fan2_control_available" in attrs


def test_extra_state_attributes_for_non_fan_coil(hass):
    """Verify fan coil attributes indicate non-compatibility."""
    entity = build_entity(hass, is_fan_coil=False)
    attrs = entity.extra_state_attributes
    assert "is_fan_coil_compatible" in attrs
    assert attrs["is_fan_coil_compatible"] is False
    # Should not have fan speed attributes
    assert "fan1_speed" not in attrs or attrs["fan1_speed"] is None
    assert "fan2_speed" not in attrs or attrs["fan2_speed"] is None


# Operation Status Decoding Tests
def test_operation_status_off(hass):
    """Test operation status decoding for OFF state."""
    entity = build_entity(hass, operation_status=OPST_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_OFF
    assert attrs["operation_status_text"] == "Off"


def test_operation_status_cool_d_off(hass):
    """Test operation status decoding for Cooling Demand Off."""
    entity = build_entity(hass, operation_status=OPST_COOL_D_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_COOL_D_OFF
    assert attrs["operation_status_text"] == "Cooling Demand Off"


def test_operation_status_cool_t_off(hass):
    """Test operation status decoding for Cooling Thermostat Off."""
    entity = build_entity(hass, operation_status=OPST_COOL_T_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_COOL_T_OFF
    assert attrs["operation_status_text"] == "Cooling Thermostat Off"


def test_operation_status_cool_t_on(hass):
    """Test operation status decoding for Cooling Thermostat On."""
    entity = build_entity(hass, operation_status=OPST_COOL_T_ON)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_COOL_T_ON
    assert attrs["operation_status_text"] == "Cooling Thermostat On"


def test_operation_status_heat_d_off(hass):
    """Test operation status decoding for Heating Demand Off."""
    entity = build_entity(hass, operation_status=OPST_HEAT_D_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_HEAT_D_OFF
    assert attrs["operation_status_text"] == "Heating Demand Off"


def test_operation_status_heat_t_off(hass):
    """Test operation status decoding for Heating Thermostat Off."""
    entity = build_entity(hass, operation_status=OPST_HEAT_T_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_HEAT_T_OFF
    assert attrs["operation_status_text"] == "Heating Thermostat Off"


def test_operation_status_heat_t_on(hass):
    """Test operation status decoding for Heating Thermostat On."""
    entity = build_entity(hass, operation_status=OPST_HEAT_T_ON)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_HEAT_T_ON
    assert attrs["operation_status_text"] == "Heating Thermostat On"


def test_operation_status_dhw_off(hass):
    """Test operation status decoding for Domestic Hot Water Off."""
    entity = build_entity(hass, operation_status=OPST_DHW_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_DHW_OFF
    assert attrs["operation_status_text"] == "Domestic Hot Water Off"


def test_operation_status_dhw_on(hass):
    """Test operation status decoding for Domestic Hot Water On."""
    entity = build_entity(hass, operation_status=OPST_DHW_ON)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_DHW_ON
    assert attrs["operation_status_text"] == "Domestic Hot Water On"


def test_operation_status_swp_off(hass):
    """Test operation status decoding for Swimming Pool Off."""
    entity = build_entity(hass, operation_status=OPST_SWP_OFF)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_SWP_OFF
    assert attrs["operation_status_text"] == "Swimming Pool Off"


def test_operation_status_swp_on(hass):
    """Test operation status decoding for Swimming Pool On."""
    entity = build_entity(hass, operation_status=OPST_SWP_ON)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_SWP_ON
    assert attrs["operation_status_text"] == "Swimming Pool On"


def test_operation_status_alarm(hass):
    """Test operation status decoding for Alarm state."""
    entity = build_entity(hass, operation_status=OPST_ALARM)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == OPST_ALARM
    assert attrs["operation_status_text"] == "Alarm"


def test_operation_status_unknown(hass):
    """Test operation status decoding for unknown status code."""
    entity = build_entity(hass, operation_status=99)
    attrs = entity.extra_state_attributes
    assert attrs["operation_status"] == 99
    assert attrs["operation_status_text"] == "Unknown (99)"


def test_operation_status_text_in_attributes(hass):
    """Verify operation_status_text is included in extra attributes."""
    entity = build_entity(hass, operation_status=OPST_HEAT_T_ON)
    attrs = entity.extra_state_attributes
    assert "operation_status" in attrs
    assert "operation_status_text" in attrs
    assert attrs["operation_status_text"] == "Heating Thermostat On"


# OTC (Outdoor Temperature Compensation) Tests - Issue #71


def test_otc_attributes_zone1_heating_fix(hass):
    """Test OTC attributes for zone 1 with heating fixed type."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Living",
        "parent_id": 1706,
        "room_id": 395,
        "operation_status": 5,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 20.0,
        "setting_temperature": 21.0,
        "zone_id": 1,
        "fan1_speed": None,
        "fan2_speed": None,
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Setup installation devices data with OTC information
    installation_devices_data = {
        "heatingStatus": {
            "otcTypeHeatC1": OTC_HEATING_TYPE_FIX,
            "otcTypeCoolC1": OTC_COOLING_TYPE_FIX,
            "otcTypeHeatC2": OTC_HEATING_TYPE_NONE,
            "otcTypeCoolC2": OTC_COOLING_TYPE_NONE,
        }
    }

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: installation_devices_data,
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    attrs = entity.extra_state_attributes

    # Verify OTC attributes are present for zone 1 (circuit 1)
    assert "otc_heating_type" in attrs
    assert "otc_heating_type_name" in attrs
    assert "otc_cooling_type" in attrs
    assert "otc_cooling_type_name" in attrs
    assert attrs["otc_heating_type"] == OTC_HEATING_TYPE_FIX
    assert attrs["otc_heating_type_name"] == "Fixed"
    assert attrs["otc_cooling_type"] == OTC_COOLING_TYPE_FIX
    assert attrs["otc_cooling_type_name"] == "Fixed"


def test_otc_attributes_zone2_heating_gradient(hass):
    """Test OTC attributes for zone 2 with heating gradient type."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Bedroom",
        "parent_id": 1706,
        "room_id": 396,
        "operation_status": 5,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": False,
        "c2_demand": True,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 19.0,
        "setting_temperature": 20.0,
        "zone_id": 2,
        "fan1_speed": None,
        "fan2_speed": None,
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Setup installation devices data with OTC information for circuit 2
    installation_devices_data = {
        "heatingStatus": {
            "otcTypeHeatC1": OTC_HEATING_TYPE_FIX,
            "otcTypeCoolC1": OTC_COOLING_TYPE_FIX,
            "otcTypeHeatC2": OTC_HEATING_TYPE_GRADIENT,
            "otcTypeCoolC2": OTC_COOLING_TYPE_POINTS,
        }
    }

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: installation_devices_data,
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    attrs = entity.extra_state_attributes

    # Verify OTC attributes are present for zone 2 (circuit 2)
    assert "otc_heating_type" in attrs
    assert "otc_heating_type_name" in attrs
    assert "otc_cooling_type" in attrs
    assert "otc_cooling_type_name" in attrs
    assert attrs["otc_heating_type"] == OTC_HEATING_TYPE_GRADIENT
    assert attrs["otc_heating_type_name"] == "Gradient"
    assert attrs["otc_cooling_type"] == OTC_COOLING_TYPE_POINTS
    assert attrs["otc_cooling_type_name"] == "Points"


def test_otc_attributes_zone5_water_circuit(hass):
    """Test OTC attributes for zone 5 (water circuit C1)."""
    sensor_data = {
        "device_name": "Hitachi Yutaki",
        "device_id": 1234,
        "room_name": "Water Circuit",
        "parent_id": 1706,
        "room_id": 397,
        "operation_status": 5,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 45.0,
        "setting_temperature": 50.0,
        "zone_id": 5,  # Water circuit
        "fan1_speed": None,
        "fan2_speed": None,
    }
    common_data = {"name": "Hitachi Yutaki", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Setup installation devices data with OTC information
    installation_devices_data = {
        "heatingStatus": {
            "otcTypeHeatC1": OTC_HEATING_TYPE_POINTS,
            "otcTypeCoolC1": OTC_COOLING_TYPE_FIX,
            "otcTypeHeatC2": OTC_HEATING_TYPE_NONE,
            "otcTypeCoolC2": OTC_COOLING_TYPE_NONE,
        }
    }

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: installation_devices_data,
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    attrs = entity.extra_state_attributes

    # Verify OTC attributes are present for zone 5 (circuit 1 water)
    assert "otc_heating_type" in attrs
    assert "otc_heating_type_name" in attrs
    assert "otc_cooling_type" in attrs
    assert "otc_cooling_type_name" in attrs
    assert attrs["otc_heating_type"] == OTC_HEATING_TYPE_POINTS
    assert attrs["otc_heating_type_name"] == "Points"
    assert attrs["otc_cooling_type"] == OTC_COOLING_TYPE_FIX
    assert attrs["otc_cooling_type_name"] == "Fixed"


def test_otc_attributes_no_installation_data(hass):
    """Test OTC attributes when no installation data is available."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Living",
        "parent_id": 1706,
        "room_id": 395,
        "operation_status": 5,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 20.0,
        "setting_temperature": 21.0,
        "zone_id": 1,
        "fan1_speed": None,
        "fan2_speed": None,
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: None,  # No installation data
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    attrs = entity.extra_state_attributes

    # Verify OTC attributes are not present when no installation data
    assert "otc_heating_type" not in attrs
    assert "otc_heating_type_name" not in attrs
    assert "otc_cooling_type" not in attrs
    assert "otc_cooling_type_name" not in attrs


def test_otc_attributes_zone3_dhw_no_otc(hass):
    """Test that OTC attributes are not present for zone 3 (DHW)."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Water Heater",
        "parent_id": 1706,
        "room_id": 398,
        "operation_status": 8,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": False,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 50.0,
        "setting_temperature": 55.0,
        "zone_id": 3,  # DHW - should not have OTC
        "fan1_speed": None,
        "fan2_speed": None,
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    # Setup installation devices data with OTC information
    installation_devices_data = {
        "heatingStatus": {
            "otcTypeHeatC1": OTC_HEATING_TYPE_FIX,
            "otcTypeCoolC1": OTC_COOLING_TYPE_FIX,
            "otcTypeHeatC2": OTC_HEATING_TYPE_NONE,
            "otcTypeCoolC2": OTC_COOLING_TYPE_NONE,
        }
    }

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: installation_devices_data,
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    attrs = entity.extra_state_attributes

    # Verify OTC attributes are NOT present for zone 3 (DHW has no circuits)
    assert "otc_heating_type" not in attrs
    assert "otc_heating_type_name" not in attrs
    assert "otc_cooling_type" not in attrs
    assert "otc_cooling_type_name" not in attrs


# Device Info Tests - Issue #140
def test_device_info_with_complete_data(hass):
    """Test device_info property with complete data (initial state)."""
    entity = build_entity(hass)
    device_info = entity.device_info

    assert device_info is not None
    assert device_info.name == "Hitachi PAC-Living"
    assert device_info.manufacturer == "Hitachi"
    assert device_info.model == "Hitachi PAC Remote Controller"
    assert device_info.sw_version == "1.0.0"
    # Identified by the stable zone ids, not the renameable room name
    assert (DOMAIN, "zone-1234-395-1") in device_info.identifiers


def test_device_info_with_missing_firmware(hass):
    """Test device_info property when firmware is missing (defensive access)."""
    sensor_data = {
        "device_name": "Hitachi PAC",
        "device_id": 1234,
        "room_name": "Living",
        "parent_id": 1706,
        "room_id": 395,
        "operation_status": 5,
        "mode": 1,
        "real_mode": 1,
        "on_off": 1,
        "timer_running": False,
        "alarm_code": 0,
        "c1_demand": True,
        "c2_demand": False,
        "ecocomfort": 1,
        "silent_mode": 0,
        "current_temperature": 19.5,
        "setting_temperature": 20.0,
        "zone_id": 1,
    }
    # Missing firmware key
    common_data = {"name": "Hitachi PAC"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: {},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    device_info = entity.device_info

    # Should not raise KeyError, firmware should be None
    assert device_info is not None
    assert device_info.sw_version is None


def test_device_info_after_update_with_nested_structure(hass):
    """Test device_info property after update when _common_data is full dict."""
    entity = build_entity(hass)

    # Simulate update: replace _common_data with full common_data dict
    entity._common_data = {"device_status": {1234: {"name": "Hitachi PAC", "firmware": "2.0.0"}}}

    device_info = entity.device_info

    assert device_info.name == "Hitachi PAC-Living"
    assert device_info.model == "Hitachi PAC Remote Controller"
    assert device_info.sw_version == "2.0.0"


def test_device_info_with_missing_device_status(hass):
    """Test device_info when device_status is missing after update."""
    entity = build_entity(hass)

    # Simulate update with missing device_status
    entity._common_data = {"device_status": {}}

    device_info = entity.device_info

    # Should not raise KeyError, should use defaults
    assert device_info is not None
    assert device_info.model == "Unknown Remote Controller"
    assert device_info.sw_version is None


def test_device_info_with_missing_sensor_data_keys(hass):
    """Test device_info when sensor_data keys are missing."""
    sensor_data = {
        "device_id": 1234,
        # Missing device_name and room_name
    }
    common_data = {"name": "Hitachi PAC", "firmware": "1.0.0"}
    entry = SimpleNamespace(entry_id="test-entry", data={}, runtime_data=SimpleNamespace(api=None, coordinator=None))

    entry.runtime_data.api = SimpleNamespace(
        async_set_hvac_mode=AsyncMock(return_value=True),
        async_set_temperature=AsyncMock(return_value=True),
        set_preset_modes=AsyncMock(return_value=True),
        async_set_silent_mode=AsyncMock(return_value=True),
        async_set_fan_speed=AsyncMock(return_value=True),
        is_fan_coil_compatible=lambda data, indoor_id=None: False,
        has_silent_mode=lambda data, indoor_id=None: True,
        get_fan_control_availability=lambda circuit, mode, data, indoor_id=None: False,
        get_temperature_limits=lambda zone_id, mode, data, indoor_id=None: (None, None),
    )
    coordinator = SimpleNamespace(
        get_sensors_data=lambda: [sensor_data],
        get_common_data=lambda: {"device_status": {1234: common_data}},
        get_installation_devices_data=lambda: {},
        async_request_refresh=AsyncMock(return_value=None),
        async_schedule_refresh_after_write=MagicMock(),
        hass=hass,
    )
    entry.runtime_data.coordinator = coordinator

    entity = CSNetHomeClimate(coordinator, entry, sensor_data, common_data)
    entity.async_write_ha_state = MagicMock()
    device_info = entity.device_info

    # Should not raise KeyError, should use defaults
    assert device_info is not None
    assert device_info.name == "Unknown Device-Unknown Room"


def test_initial_preset_mode_eco(hass):
    """The cached preset is eco when ecocomfort is 0 (0 = Eco, 1 = Comfort)."""
    assert build_entity(hass, ecocomfort=0)._attr_preset_mode == "eco"
    assert build_entity(hass, ecocomfort=1)._attr_preset_mode == "comfort"


@pytest.mark.asyncio
async def test_set_preset_mode_optimistic_value(hass):
    """After setting a preset, the optimistic ecocomfort matches the API encoding."""
    entity = build_entity(hass, ecocomfort=1)
    entity.hass = hass

    await entity.async_set_preset_mode("eco")
    assert entity._sensor_data["ecocomfort"] == 0
    assert entity.preset_mode == "eco"

    await entity.async_set_preset_mode("comfort")
    assert entity._sensor_data["ecocomfort"] == 1
    assert entity.preset_mode == "comfort"


@pytest.mark.asyncio
async def test_set_preset_mode_failure_keeps_value(hass):
    """A failed preset write leaves the current value untouched."""
    entity = build_entity(hass, ecocomfort=1)
    entity.hass = hass
    entity.entry.runtime_data.api.set_preset_modes = AsyncMock(return_value=False)

    with pytest.raises(HomeAssistantError):
        await entity.async_set_preset_mode("eco")
    assert entity._sensor_data["ecocomfort"] == 1


def test_fan_mode_reading_for_c1_water_zone(hass):
    """Zone 5 (C1 water) reads the C1 fan speed."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=5, fan1_speed=1, fan2_speed=2)
    assert entity.fan_mode == "low"


@pytest.mark.asyncio
async def test_set_fan_mode_for_c1_water_zone_uses_circuit1(hass):
    """Zone 5 (C1 water) sets the fan speed on circuit 1, not circuit 2."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=5, fan1_speed=3)
    entity.hass = hass
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("low")

    assert api.async_set_fan_speed.call_args[0][3] == 1
    assert entity._sensor_data["fan1_speed"] == 1


@pytest.mark.asyncio
async def test_set_fan_mode_for_c2_water_zone_uses_circuit2(hass):
    """Zone 6 (C2 water) keeps using circuit 2."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=6, fan2_speed=3)
    entity.hass = hass
    api = entity.entry.runtime_data.api

    await entity.async_set_fan_mode("low")

    assert api.async_set_fan_speed.call_args[0][3] == 2


def test_climate_follows_csnet_room_rename(hass):
    """Renaming the room in CSNet Manager must not orphan the climate entity."""
    entity = build_entity(hass, mode=1, on_off=1, cur=19.5, setp=20.0)
    entity.async_write_ha_state = lambda: None
    unique_id = entity.unique_id
    coordinator = entity.entry.runtime_data.coordinator
    renamed = dict(entity._sensor_data, room_name="Etage", current_temperature=21.0)
    coordinator.get_sensors_data = lambda: [renamed]

    entity._handle_coordinator_update()

    assert entity.native_current_temperature == 21.0
    assert entity.name == "Etage"
    assert entity.unique_id == unique_id == f"{DOMAIN}-climate-1234-395-1"


@pytest.mark.parametrize(
    ("hvac_mode", "expected"),
    [
        (HVACMode.OFF, {"on_off": 0, "mode": 1}),  # the mode setting is kept for the next start
        (HVACMode.HEAT, {"on_off": 1, "mode": 1}),
        (HVACMode.COOL, {"on_off": 1, "mode": 0}),
        (HVACMode.HEAT_COOL, {"on_off": 1, "mode": 2}),
    ],
)
async def test_set_hvac_mode_shows_the_change_at_once(hass, hvac_mode, expected):
    """An accepted order is shown without waiting for the next poll."""
    entity = build_entity(hass, mode=1, on_off=1)
    await entity.async_set_hvac_mode(hvac_mode)

    assert {key: entity._sensor_data[key] for key in expected} == expected
    assert entity.hvac_mode == hvac_mode
    entity.async_write_ha_state.assert_called_once()


async def test_refused_orders_change_nothing(hass):
    """When CSNet does not accept an order, the entity keeps showing what the unit has."""
    entity = build_entity(hass, mode=1, on_off=1, setp=19.0, ecocomfort=1)
    api = entity.entry.runtime_data.api
    api.async_set_hvac_mode = AsyncMock(return_value=False)
    api.async_set_temperature = AsyncMock(return_value=False)
    api.set_preset_modes = AsyncMock(return_value=False)

    with pytest.raises(HomeAssistantError):
        await entity.async_set_hvac_mode(HVACMode.OFF)
    with pytest.raises(HomeAssistantError):
        await entity.async_set_temperature(temperature=22.0)
    with pytest.raises(HomeAssistantError):
        await entity.async_set_preset_mode("eco")

    assert entity.hvac_mode == HVACMode.HEAT
    assert entity.native_target_temperature == 19.0
    assert entity.preset_mode == "comfort"
    entity.async_write_ha_state.assert_not_called()
    entity.coordinator.async_schedule_refresh_after_write.assert_not_called()


@pytest.mark.parametrize(("zone_id", "reads_back"), [(1, False), (2, False), (5, True), (6, True)])
async def test_setpoint_is_shown_at_once_and_water_circuits_are_read_back(hass, zone_id, reads_back):
    """The service call no longer waits; a water circuit asks for a read-back shortly after."""
    entity = build_entity(hass, zone_id=zone_id, setp=19.0)
    await entity.async_set_temperature(temperature=21.0)

    assert entity._sensor_data["setting_temperature"] == 21.0
    entity.async_write_ha_state.assert_called_once()
    assert entity.coordinator.async_schedule_refresh_after_write.called is reads_back


@pytest.mark.parametrize(
    ("mode", "real_mode", "expected_mode"),
    [
        (2, 0, 0),  # auto, unit cooling: the cooling fixed temperature
        (2, 1, 1),  # auto, unit heating: the heating fixed temperature
        (2, None, 2),  # auto, running mode unknown: as before
        (1, 0, 1),  # heat stays heat whatever the unit reports
        (0, 1, 0),  # cool stays cool
    ],
)
async def test_water_circuit_setpoint_uses_the_running_mode(hass, mode, real_mode, expected_mode):
    """In auto, the fixed water temperature written is the one of the mode the unit runs in."""
    entity = build_entity(hass, mode=mode, zone_id=5, setp=35.0)
    entity._sensor_data["real_mode"] = real_mode
    api = entity.entry.runtime_data.api
    checked = []
    api.is_fixed_water_temperature_editable = lambda circuit, mode, data, indoor_id=None: checked.append((circuit, mode)) or True
    entity.coordinator.get_installation_devices_data = lambda: {"heatingStatus": {}}

    await entity.async_set_temperature(temperature=40.0)

    assert checked == [(1, expected_mode)]
    api.async_set_temperature.assert_awaited_once_with(5, 1706, expected_mode, temperature=40.0)
    # shown at once, read back shortly after without blocking the call
    assert entity._sensor_data["setting_temperature"] == 40.0
    entity.coordinator.async_schedule_refresh_after_write.assert_called_once()


@pytest.mark.parametrize(("real_mode", "expected_mode"), [(0, 0), (1, 1), (None, 2)])
def test_water_circuit_target_is_shown_for_the_running_mode(hass, real_mode, expected_mode):
    """The setpoint shown in auto is checked against the same mode as the one it is written for."""
    entity = build_entity(hass, mode=2, zone_id=5, setp=35.0)
    entity._sensor_data["real_mode"] = real_mode
    checked = []
    entity.entry.runtime_data.api.is_fixed_water_temperature_editable = lambda circuit, mode, data, indoor_id=None: checked.append(mode) or True
    entity.coordinator.get_installation_devices_data = lambda: {"heatingStatus": {}}

    assert entity.native_target_temperature == 35.0
    assert checked == [expected_mode]


async def test_silent_mode_is_not_sent_to_a_unit_without_one(hass):
    """The order would be a real one for the unit: refuse it and say why."""
    entity = build_entity(hass, silent_mode=0)
    api = entity.entry.runtime_data.api
    asked = []
    api.has_silent_mode = lambda data, indoor_id=None: asked.append(indoor_id) or False

    with pytest.raises(HomeAssistantError):
        await entity.async_set_fan_mode(FAN_ON)

    assert asked == [1706]
    api.async_set_silent_mode.assert_not_awaited()
    assert entity.fan_mode == FAN_AUTO


async def test_a_water_temperature_that_is_not_fixed_is_not_sent(hass):
    """The unit computes it from the outdoor temperature: say so instead of doing nothing."""
    entity = build_entity(hass, mode=1, zone_id=6, setp=35.0)
    api = entity.entry.runtime_data.api
    api.is_fixed_water_temperature_editable = lambda *args: False
    entity.coordinator.get_installation_devices_data = lambda: {"heatingStatus": {}}

    with pytest.raises(HomeAssistantError) as error:
        await entity.async_set_temperature(temperature=40.0)

    assert (error.value.translation_key, error.value.translation_placeholders) == ("water_temperature_not_fixed", {"circuit": "2"})
    api.async_set_temperature.assert_not_awaited()


async def test_a_fan_speed_the_unit_does_not_allow_is_not_sent(hass):
    """The unit controls the fan itself in this mode: say so instead of doing nothing."""
    entity = build_entity(hass, is_fan_coil=True, zone_id=1, fan1_speed=2)
    api = entity.entry.runtime_data.api
    api.get_fan_control_availability = lambda *args: False

    with pytest.raises(HomeAssistantError) as error:
        await entity.async_set_fan_mode("low")

    assert error.value.translation_key == "fan_speed_not_available"
    api.async_set_fan_speed.assert_not_awaited()


def _capable(hass, **fields):
    """Build a climate entity whose zone data carries these capability fields."""
    entity = build_entity(hass, mode=fields.pop("mode", 1), ecocomfort=fields.pop("ecocomfort", 1))
    entity._sensor_data.update(fields)
    entity._update_capabilities()
    return entity


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({}, [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL, HVACMode.HEAT_COOL]),  # not reported: as before
        ({"has_cooling": None, "has_auto": None}, [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL, HVACMode.HEAT_COOL]),
        ({"has_cooling": False, "has_auto": False}, [HVACMode.OFF, HVACMode.HEAT]),  # heating-only unit
        ({"has_cooling": True, "has_auto": False}, [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL]),
        ({"has_cooling": True, "has_auto": True}, [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL, HVACMode.HEAT_COOL]),
        # the mode the zone is in is always offered, whatever the unit says
        ({"has_cooling": False, "has_auto": False, "mode": 0}, [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL]),
        ({"has_cooling": False, "has_auto": False, "mode": 2}, [HVACMode.OFF, HVACMode.HEAT, HVACMode.HEAT_COOL]),
    ],
)
def test_modes_offered_follow_what_the_unit_can_do(hass, fields, expected):
    """Only an explicit "no" from the unit removes cool or auto."""
    assert _capable(hass, **fields).hvac_modes == expected


def test_silent_mode_is_offered_only_on_units_that_have_one(hass):
    """Without silent mode there is no fan mode at all on a unit without fan coils."""
    entity = build_entity(hass)
    entity.coordinator.get_installation_devices_data = lambda: {"heatingStatus": {}}
    api = entity.entry.runtime_data.api

    api.has_silent_mode = lambda data, indoor_id=None: True
    entity._update_capabilities()
    assert entity.fan_modes == [FAN_AUTO, FAN_ON]
    assert entity.supported_features & ClimateEntityFeature.FAN_MODE

    api.has_silent_mode = lambda data, indoor_id=None: False
    entity._update_capabilities()
    assert entity.fan_modes is None
    assert not entity.supported_features & ClimateEntityFeature.FAN_MODE

    # a poll without unit data keeps what was known instead of flipping the control
    entity.coordinator.get_installation_devices_data = lambda: {}
    api.has_silent_mode = lambda data, indoor_id=None: True
    entity._update_capabilities()
    assert entity.fan_modes is None


def test_fan_coil_units_keep_their_fan_speeds(hass):
    """Fan speed control does not depend on silent mode."""
    entity = build_entity(hass, is_fan_coil=True, fan1_speed=1)
    entity.entry.runtime_data.api.has_silent_mode = lambda data, indoor_id=None: False
    entity._update_capabilities()
    assert entity.supported_features & ClimateEntityFeature.FAN_MODE
    assert "low" in entity.fan_modes


@pytest.mark.parametrize(("ecocomfort", "offered"), [(1, True), (0, True), (None, True), (-1, False)])
def test_presets_are_offered_only_where_the_circuit_has_them(hass, ecocomfort, offered):
    """-1 is CSNet's "no eco/comfort choice" for this circuit."""
    entity = _capable(hass, ecocomfort=ecocomfort)
    assert bool(entity.supported_features & ClimateEntityFeature.PRESET_MODE) is offered


def test_capabilities_follow_the_polls(hass):
    """What is offered is recomputed with each poll's data."""
    entity = build_entity(hass)
    assert HVACMode.COOL in entity.hvac_modes
    entity.coordinator.get_sensors_data()[0].update({"has_cooling": False, "has_auto": False})
    entity._handle_coordinator_update()
    assert entity.hvac_modes == [HVACMode.OFF, HVACMode.HEAT]
