"""Support for CSNet Home sensors."""

import dataclasses
import logging
from collections import Counter, deque
from datetime import datetime, timedelta, timezone

from homeassistant.components.climate.const import HVACMode
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import (
    ATTR_RESTORED,
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    STATE_OFF,
    STATE_ON,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfEnergy,
    UnitOfFrequency,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfVolumeFlowRate,
)
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .alarm_codes import AlarmDetails
from .const import (
    CIRCUIT_2_ZONES,
    CONF_ENERGY_METER_POWER,
    CONF_HEAT_SOURCE,
    DEFAULT_HEAT_SOURCE,
    DEFAULT_POWER_SUPPLY,
    DHW_ZONES,
    DOMAIN,
    HEAT_SOURCE_AUTO,
    HEAT_SOURCE_CALCULATED,
    HEAT_SOURCE_CSNET,
    OPERATION_STATUS_MAP,
    OTC_COOLING_TYPE_NAMES,
    OTC_HEATING_TYPE_NAMES,
    POWER_SUPPLY_SINGLE_PHASE,
    POWER_SUPPLY_THREE_PHASE,
)
from .coordinator import ALARM_NOT_RECOVERED, CSNetHomeCoordinator
from .energy_meter import MeterReadings, usable_meter
from .health import PRESSURE_PLAUSIBLE_MAX
from .heat_calibration import HeatCalibration
from .helpers import (
    CENTRAL_CONFIG_TOTAL,
    YUTAKI_S80_UNIT_MODEL,
    find_indoor_unit,
    firmware_version,
    is_central_control_enabled,
    poll_brought_readings,
    status_flags,
    time_between,
    zone_device_identifier,
    zone_key,
)
from .power_calibration import BackupHeaterTracker, CrankcaseHeaterTracker, PowerCalibration
from .units import UnitView, is_other_unit, unit_device_name, unit_power_supply, unit_suffix, unit_views

_LOGGER = logging.getLogger(__name__)

# Sensors only read what the coordinator fetched
PARALLEL_UPDATES = 0

# API key(s) behind each installation sensor
INSTALLATION_SENSOR_API_KEYS = {
    "pump_speed": ["pumpSpeed"],
    "water_flow": ["waterFlow"],
    "in_water_temperature": ["waterInletTemp"],
    "out_water_temperature": ["waterOutletTemp"],
    "out_water_temperature_3": ["waterOutlet3Temp"],
    "c2_water_temperature": ["waterOutlet2Temp"],
    "set_water_temperature": ["waterTempSetting"],
    "water_pressure": ["waterPressure"],
    "mix_valve_position": ["mixingValveOpening"],
    "external_temperature": ["outdoorAmbientTemp"],
    "mean_external_temperature": ["outdoorAmbientAverageTemp"],
    "gas_temperature": ["gasTemp"],
    "liquid_temperature": ["liquidTemp"],
    # Central control configuration
    "central_config": ["centralConfig"],
    "lcd_software_version": ["lcdSoft"],
    "unit_model": ["unitModel"],
    # DHW temperatures (Issue #155)
    "bottom_dhw_temperature": ["bottomTempDHW"],
    "top_dhw_temperature": ["topTempDHW"],
    "heat_exchanger_water_outlet_temperature": ["waterOutletHPTemp"],
}

# systemConfigBits mask behind each configuration sensor
SYSTEM_CONFIG_BIT_MASKS = {
    "cascade_slave_mode": 0x1000,  # 4096
    "fan_coil_compatible": 0x2000,  # 8192
    "c1_thermostat_present": 0x40,  # 64
    "c2_thermostat_present": 0x80,  # 128
}

# heatingStatus key behind each OTC type sensor
OTC_TYPE_API_KEYS = {
    "otc_heating_type_c1": "otcTypeHeatC1",
    "otc_cooling_type_c1": "otcTypeCoolC1",
    "otc_heating_type_c2": "otcTypeHeatC2",
    "otc_cooling_type_c2": "otcTypeCoolC2",
}


# Per-zone sensor descriptions (current_temperature, mode, alarm_code, etc.)
ZONE_SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="current_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="setting_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="mode",
        device_class=SensorDeviceClass.ENUM,
        options=[HVACMode.COOL, HVACMode.HEAT, HVACMode.HEAT_COOL, HVACMode.OFF],
    ),
    SensorEntityDescription(
        key="on_off",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="doingBoost",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="alarm_code",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="alarm_active",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="alarm_message",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="alarm_code_formatted",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="alarm_origin",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="unit_type",
        device_class=SensorDeviceClass.ENUM,
    ),
)

# Per-device sensor descriptions (WiFi signal, connectivity, last communication)
DEVICE_SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="wifi_signal",
        name="WiFi Signal",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="connectivity",
        name="Connectivity",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="last_communication",
        name="Last Communication",
        device_class=SensorDeviceClass.TIMESTAMP,
    ),
)

# Installation-level (System Controller) sensor descriptions
INSTALLATION_SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="pump_speed",
        translation_key="pump_speed",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="water_flow",
        translation_key="water_flow",
        device_class=SensorDeviceClass.VOLUME_FLOW_RATE,
        native_unit_of_measurement=UnitOfVolumeFlowRate.CUBIC_METERS_PER_HOUR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="in_water_temperature",
        translation_key="in_water_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="out_water_temperature",
        translation_key="out_water_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="out_water_temperature_3",
        translation_key="out_water_temperature_3",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="c2_water_temperature",
        translation_key="c2_water_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="heat_exchanger_water_outlet_temperature",
        translation_key="heat_exchanger_water_outlet_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="set_water_temperature",
        translation_key="set_water_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="water_pressure",
        translation_key="water_pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="gas_temperature",
        translation_key="gas_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="liquid_temperature",
        translation_key="liquid_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="mix_valve_position",
        translation_key="mix_valve_position",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="external_temperature",
        translation_key="external_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="mean_external_temperature",
        translation_key="mean_external_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="weather_temperature",
        translation_key="weather_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="central_config",
        translation_key="central_config",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="lcd_software_version",
        translation_key="lcd_software_version",
    ),
    SensorEntityDescription(
        key="unit_model",
        translation_key="unit_model",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="central_control_enabled",
        translation_key="central_control_enabled",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="cascade_slave_mode",
        translation_key="cascade_slave_mode",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="fan_coil_compatible",
        translation_key="fan_coil_compatible",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="c1_thermostat_present",
        translation_key="c1_thermostat_present",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="c2_thermostat_present",
        translation_key="c2_thermostat_present",
        device_class=SensorDeviceClass.ENUM,
        options=[STATE_OFF, STATE_ON],
    ),
    SensorEntityDescription(
        key="otc_heating_type_c1",
        translation_key="otc_heating_type_c1",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="otc_cooling_type_c1",
        translation_key="otc_cooling_type_c1",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="otc_heating_type_c2",
        translation_key="otc_heating_type_c2",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="otc_cooling_type_c2",
        translation_key="otc_cooling_type_c2",
        device_class=SensorDeviceClass.ENUM,
    ),
)

# Compressor / outdoor unit sensor descriptions
COMPRESSOR_SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="compressor_frequency",
        translation_key="compressor_frequency",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="compressor_current",
        translation_key="compressor_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="compressor_capacity",
        translation_key="compressor_capacity",
    ),
    SensorEntityDescription(
        key="discharge_temperature",
        translation_key="discharge_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="evaporator_temperature",
        translation_key="evaporator_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="outdoor_ambient_temperature",
        translation_key="outdoor_ambient_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="discharge_pressure",
        translation_key="discharge_pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="suction_pressure",
        translation_key="suction_pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="suction_pressure_correction",
        translation_key="suction_pressure_correction",
    ),
    SensorEntityDescription(
        key="expansion_valve_opening",
        translation_key="expansion_valve_opening",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="ou_evo_1",
        translation_key="ou_evo_1",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="outdoor_fan_rpm",
        translation_key="outdoor_fan_rpm",
        native_unit_of_measurement="RPM",
    ),
    SensorEntityDescription(
        key="operation_status",
        translation_key="operation_status",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="system_status_flags",
        translation_key="system_status_flags",
    ),
    SensorEntityDescription(
        key="ou_code",
        translation_key="ou_code",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="ou_capacity_code",
        translation_key="ou_capacity_code",
    ),
    SensorEntityDescription(
        key="ou_pcb_software",
        translation_key="ou_pcb_software",
    ),
    SensorEntityDescription(
        key="secondary_discharge_temp",
        translation_key="secondary_discharge_temp",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_suction_temp",
        translation_key="secondary_suction_temp",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_discharge_pressure",
        translation_key="secondary_discharge_pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_suction_pressure",
        translation_key="secondary_suction_pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_compressor_frequency",
        translation_key="secondary_compressor_frequency",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_expansion_valve",
        translation_key="secondary_expansion_valve",
    ),
    SensorEntityDescription(
        key="secondary_compressor_current",
        translation_key="secondary_compressor_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_current",
        translation_key="secondary_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="secondary_superheat",
        translation_key="secondary_superheat",
    ),
    SensorEntityDescription(
        key="secondary_stop_code",
        translation_key="secondary_stop_code",
        device_class=SensorDeviceClass.ENUM,
    ),
    SensorEntityDescription(
        key="secondary_retry_code",
        translation_key="secondary_retry_code",
        device_class=SensorDeviceClass.ENUM,
    ),
)

# Calculated instantaneous power / COP sensor descriptions
CALCULATED_SENSOR_DESCRIPTIONS: dict[str, SensorEntityDescription] = {
    "instant_consumption": SensorEntityDescription(
        key="instant_consumption",
        translation_key="instant_consumption",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    "heating_power": SensorEntityDescription(
        key="heating_power",
        translation_key="heating_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    "instant_cop": SensorEntityDescription(
        key="instant_cop",
        translation_key="instant_cop",
        state_class=SensorStateClass.MEASUREMENT,
    ),
}

# Daily accumulating energy / COP sensor descriptions
DAILY_SENSOR_DESCRIPTIONS: dict[str, SensorEntityDescription] = {
    "daily_consumption": SensorEntityDescription(
        key="daily_consumption",
        translation_key="daily_consumption",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    "daily_cop_hvac": SensorEntityDescription(
        key="daily_cop_hvac",
        translation_key="daily_cop_hvac",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    "daily_cop_dhw": SensorEntityDescription(
        key="daily_cop_dhw",
        translation_key="daily_cop_dhw",
        state_class=SensorStateClass.MEASUREMENT,
    ),
}


def _convert_unsigned_to_signed_byte(value):
    """Convert an unsigned byte (0-255) to a signed byte (-128 to 127).

    This is necessary because temperature values transmitted from the device
    may be sent as unsigned bytes (0-255), but should be interpreted as signed
    when they represent negative temperatures.

    For example:
    - 246 (unsigned) should be interpreted as -10°C (signed)
    - 250 (unsigned) should be interpreted as -6°C (signed)

    Args:
        value: The value to convert (int or None)

    Returns:
        Converted signed value or None if input is None
    """
    if value is None or not isinstance(value, int):
        return value

    # If the value is in the range 128-255, it should be converted to negative
    if value > 127:
        return value - 256

    return value


def _get_heating_status_from_installation_data(installation_data):
    """Get heatingStatus from installation devices data (first indoor)."""
    if not isinstance(installation_data, dict):
        return None

    data_array = installation_data.get("data", [])
    if isinstance(data_array, list) and len(data_array) > 0:
        first_device = data_array[0]
        if isinstance(first_device, dict):
            indoors_array = first_device.get("indoors", [])
            if isinstance(indoors_array, list) and len(indoors_array) > 0:
                first_indoors = indoors_array[0]
                if isinstance(first_indoors, dict):
                    return first_indoors.get("heatingStatus", {})

    return None


# Raw values the outdoor unit reports for sensors it does not have
# Temperature sensors. No real reading is this low; CSNet sends -127 or -67
# when the probe does not exist.
NO_SENSOR_TEMPERATURE_BELOW = -60
NO_SENSOR_TEMPERATURE_KEYS = frozenset(
    {
        # installation sensors
        "in_water_temperature",
        "out_water_temperature",
        "out_water_temperature_3",
        "c2_water_temperature",
        "set_water_temperature",
        "heat_exchanger_water_outlet_temperature",
        "gas_temperature",
        "liquid_temperature",
        "external_temperature",
        "mean_external_temperature",
        # compressor / outdoor unit sensors
        "discharge_temperature",
        "evaporator_temperature",
        "outdoor_ambient_temperature",
        "secondary_discharge_temp",
        "secondary_suction_temp",
    }
)


def _is_missing_probe(value) -> bool:
    """Return True for the marker CSNet sends when a temperature probe is not fitted."""
    return isinstance(value, (int, float)) and value <= NO_SENSOR_TEMPERATURE_BELOW


# systemStatus2Flags: what is running right now (bit numbers from the CSNet web app)
SYSTEM_STATUS_FLAG_BITS = {
    "water_pump_1": 2,
    "water_pump_2": 3,
    "water_pump_3": 4,
    "compressor_on": 5,
    "boiler_on": 6,
    "dhw_heater_on": 7,
    "space_heater_on": 8,
    "smart_function_input": 9,
    "forced_off": 10,
    "dhw_recirculation": 11,
    "c1_demand": 13,
    "c2_demand": 14,
}


def _compressor_drawing(heating_status) -> bool:
    """Return True when the compressor runs and draws current.

    A compressor starting up reports a few Hz and 0 A for a poll: the
    electricity is then next to nothing while the water still carries the
    last run's heat, a ratio that means nothing. A unit that does not report
    the current is taken at its frequency.
    """
    if (heating_status.get("ouHz") or 0) <= 0:
        return False
    current = heating_status.get("ouCurrent")
    return current is None or current > 0


# Heat sources after the heat pump's exchanger: while one runs, the heat is
# measured at the exchanger outlet so its heat is not counted as the heat pump's
OTHER_HEAT_SOURCE_FLAGS = ("space_heater_on", "boiler_on")

# operationStatus values of the cooling states (demand off, thermostat off, thermostat on)
COOLING_OPERATION_STATUSES = (1, 2, 3)

# Longest interval one reading may stand for when accumulating daily energy
MAX_ENERGY_INTEGRATION_HOURS = 5 / 60

SUCTION_PRESSURE_ABSENT = 128  # 0x80, constant on units without the sensor
SECOND_CYCLE_PRESSURE_ABSENT = 127
SUCTION_PRESSURE_KEYS = ("suction_pressure", "suction_pressure_correction")

# Watts per reported compressor Amp, by outdoor unit power supply (Issue #229).
# Single phase: the mains voltage times the power factor. Fitted on a
# Yutaki S 2.0 with a meter, over a hot water run and a heating run.
# Three phase uses 400 V * sqrt(3) * cos(phi), with cos(phi) assumed to be 0.95.
WATTS_PER_AMP_SINGLE_PHASE = 220.0
# Below this compressor frequency a single-phase unit's reported current is not
# taken as a floor while the pressure model runs: at its minimum speed a Yutaki
# S 2.0 reports 2 A for under 400 W. Three-phase units can under-read instead
# (2 A for 1.7 kW), and without the pressure model the current is all there is.
CURRENT_FLOOR_MIN_HZ = 40
# Suction pressure of a unit without that sensor: no pressure difference to model with
SUCTION_PRESSURE_MISSING = 128
# Watts of the compressor per Hz and per bar of pressure difference. With the
# fixed and auxiliary consumption counted apart, a metered Yutaki S 2.0 fits
# 1.0 from its minimum speed (31 Hz) to 65 Hz.
COMPRESSOR_FACTOR = 1.0
WATTS_PER_AMP_THREE_PHASE = 400.0 * 1.732 * 0.95
# Auxiliary consumption of the estimated power (compressor aside).
# The controllers of the indoor and outdoor units, at all times
STANDBY_POWER_W = 15.0
# Crankcase (oil) heater of the compressor: runs in cycles while the compressor is stopped
CRANKCASE_HEATER_POWER_W = 30.0  # measured: 45 W in all with the controllers
# Inverter and outdoor electronics, while the compressor runs
OUTDOOR_ELECTRONICS_POWER_W = 35.0
# Circulation pump: from PUMP_MIN_POWER_W to PUMP_MAX_POWER_W with the square
# of its speed. Measured: about 15 W at 60 % and 47 W at 100 %.
PUMP_MIN_POWER_W = 0.0
PUMP_MAX_POWER_W = 47.0
# Outdoor fan: with the cube of its speed, up to FAN_MAX_POWER_W at FAN_MAX_RPM
FAN_MAX_POWER_W = 90.0
FAN_MAX_RPM = 900.0
FAN_DEFAULT_POWER_W = 40.0  # for units that do not report the speed
# Window the instant COP is averaged over
INSTANT_COP_WINDOW = timedelta(minutes=15)
# Electricity a meter has to count in that window before the instant COP uses it
MIN_METERED_COP_KWH = 0.02
# Without a power sensor, the meter's power is what it counted over this window,
# once its readings span at least METER_POWER_MIN_MINUTES
METER_POWER_WINDOW = timedelta(minutes=10)
METER_POWER_MIN_MINUTES = 2
# How long the meter's last power stands in while its power sensor has no
# reading (a restart of the meter), before the estimate takes over
METER_POWER_GRACE = timedelta(minutes=2)

# Yutaki outdoor capacity codes (ouCapacityCode & 0x7F, as decoded by CSNet
# Manager's getUnitCapacitiText): 64 = 8 HP, 80 = 10 HP. These sizes only
# exist with a three phase power supply.
THREE_PHASE_ONLY_CAPACITY_CODES = (64, 80)


def _detect_power_supply(heating_status):
    """Guess the outdoor unit power supply from its capacity code.

    CSNet Manager does not expose the number of phases. 8 and 10 HP outdoor
    units are three phase only; smaller sizes exist in both variants, so
    they default to single phase unless the user overrides it.
    """
    capacity_code = heating_status.get("ouCapacityCode")
    if isinstance(capacity_code, int) and (capacity_code & 0x7F) in THREE_PHASE_ONLY_CAPACITY_CODES:
        return POWER_SUPPLY_THREE_PHASE
    return POWER_SUPPLY_SINGLE_PHASE


def _get_second_cycle_from_installation_data(installation_data):
    """Get secondCycle from installation devices data (first indoor)."""
    if not isinstance(installation_data, dict):
        return None
    data_array = installation_data.get("data", [])
    if isinstance(data_array, list) and data_array and isinstance(data_array[0], dict):
        indoors_array = data_array[0].get("indoors", [])
        if isinstance(indoors_array, list) and indoors_array and isinstance(indoors_array[0], dict):
            return indoors_array[0].get("secondCycle")
    return None


def unsupported_compressor_sensor_keys(installation_data) -> set[str]:
    """Return compressor sensor keys the installed unit has no hardware for.

    Units report placeholders for missing sensors instead of omitting them:
    a constant 128 for the suction pressure, 127 for the second cycle
    pressures (0 for the discharge one of a Yutaki M, issue #343), and drifting meaningless temperatures for a second cycle that
    only the Yutaki S80 has. Those sensors are not created.
    """
    heating_status = _get_heating_status_from_installation_data(installation_data) or {}
    second_cycle = _get_second_cycle_from_installation_data(installation_data) or {}
    unsupported: set[str] = set()

    if heating_status.get("ouSuctionPress") in (None, SUCTION_PRESSURE_ABSENT):
        unsupported.update(SUCTION_PRESSURE_KEYS)

    # Only the S80 has a second (R134a) refrigerant cycle
    has_second_cycle = heating_status.get("unitModel") == YUTAKI_S80_UNIT_MODEL or second_cycle.get("dischargePressure") not in (
        None,
        0,
        SECOND_CYCLE_PRESSURE_ABSENT,
    )
    if not has_second_cycle:
        unsupported.update(d.key for d in COMPRESSOR_SENSOR_DESCRIPTIONS if d.key.startswith("secondary_"))

    return unsupported


def _name_for(zone_name: str, friendly_name: str) -> str:
    """Build a backward-compatible entity name.

    Older versions of this integration composed entity names by concatenating
    the device name, the room name and the friendly name (``"Hitachi PAC Living
    Pump Speed"``). We preserve that exact format to avoid changing
    ``entity_id`` and user-visible names for existing users.
    """
    return f"{zone_name} {friendly_name}"


def _coerce_description(
    description_or_key,
    device_class=None,
    unit=None,
    friendly_name=None,
):
    """Build a ``SensorEntityDescription`` from either the new or legacy API.

    The integration was refactored in issue #199 to use
    :class:`SensorEntityDescription` objects. To avoid breaking existing tests
    (and any third-party automations that may rely on the old constructor
    signature) we still accept the legacy positional arguments and translate
    them into a description on the fly.

    Note: ``SensorEntityDescription`` uses the ``FrozenOrThawed`` metaclass
    which can produce two flavours of instances (a regular class instance and
    a frozen dataclass instance). A plain ``isinstance`` check is therefore
    unreliable - we duck-type on the ``key`` attribute instead.
    """
    if hasattr(description_or_key, "key") and not isinstance(description_or_key, str):
        return description_or_key
    return SensorEntityDescription(
        key=description_or_key,
        device_class=device_class,
        native_unit_of_measurement=unit,
        name=friendly_name,
    )


# heatingStatus.unitModel to the commercial name of the unit
UNIT_MODEL_NAMES = {
    0: "Yutaki S",
    1: "Yutaki SC",
    2: "Yutaki S80",
    3: "Yutaki M",
    4: "Yutaki SC Lite",
    5: "Yutampo",
}

# Sensors about the equipment and its configuration rather than about the
# heating itself: versions, model and capacity codes, configuration flags,
# connectivity. Home Assistant lists them under "Diagnostic" on the device
# page and leaves them out of generated dashboards. The status flags sensor is
# not in the list: its attributes say what is running right now.
DIAGNOSTIC_SENSOR_KEYS = frozenset(
    {
        "unit_type",
        "wifi_signal",
        "connectivity",
        "last_communication",
        "central_config",
        "lcd_software_version",
        "unit_model",
        "central_control_enabled",
        "cascade_slave_mode",
        "fan_coil_compatible",
        "c1_thermostat_present",
        "c2_thermostat_present",
        "otc_heating_type_c1",
        "otc_cooling_type_c1",
        "otc_heating_type_c2",
        "otc_cooling_type_c2",
        "ou_code",
        "ou_capacity_code",
        "ou_pcb_software",
        "secondary_stop_code",
        "secondary_retry_code",
    }
)


def unit_device_info(coordinator) -> DeviceInfo:
    """Return the device of the unit: the one the installation sensors are on."""
    heating_status = _get_heating_status_from_installation_data(coordinator.get_installation_devices_data())
    unit_model = heating_status.get("unitModel") if isinstance(heating_status, dict) else None
    known = isinstance(unit_model, int) and not isinstance(unit_model, bool)
    return DeviceInfo(
        name=unit_device_name(coordinator, "System-Controller"),
        manufacturer="Hitachi",
        model=UNIT_MODEL_NAMES.get(unit_model, "HVAC System") if known else "HVAC System",
        sw_version=firmware_version((coordinator.get_common_data() or {}).get("firmware")),
        identifiers={(DOMAIN, f"System-Controller{unit_suffix(coordinator)}")},
    )


def _unit_sensors(coordinator) -> list:
    """Return the extra unit sensors this unit reports values for."""
    from .unit_sensors import CSNetHomeUnitSensor, unit_sensor_descriptions  # pylint: disable=import-outside-toplevel

    def read_unit():
        return find_indoor_unit(coordinator.get_installation_devices_data())

    zone_ids = {sensor.get("zone_id") for sensor in coordinator.get_sensors_data()}
    device_info = unit_device_info(coordinator)
    return [CSNetHomeUnitSensor(coordinator, description, device_info, read_unit) for description in unit_sensor_descriptions(read_unit(), zone_ids)]


def _heating_curve_sensors(hass, entry, coordinator, remove_stale: bool = True) -> list:
    """Return a sensor per circuit whose heating curve the user entered in the options.

    At setup (``remove_stale``) the sensors of curves the user emptied are removed too.
    """
    # imported here: that module is only needed by this platform's setup
    from .heating_curve import (  # pylint: disable=import-outside-toplevel
        CIRCUIT_ZONES,
        CSNetHomeHeatingCurveSensor,
        curve_circuits,
        curve_from_options,
        unique_id,
    )

    if is_other_unit(coordinator):
        # the options hold the curves of the main unit's circuits
        return []

    def read_status():
        return _get_heating_status_from_installation_data(coordinator.get_installation_devices_data())

    status = read_status()
    zone_ids = {sensor.get("zone_id") for sensor in coordinator.get_sensors_data()}
    circuits = curve_circuits(status, zone_ids)
    sensors = [
        CSNetHomeHeatingCurveSensor(coordinator, circuit, entry.options, unit_device_info(coordinator), read_status)
        for circuit, curve_type in circuits.items()
        if curve_from_options(entry.options, circuit, curve_type) is not None
    ]
    if remove_stale and isinstance(status, dict):
        # a curve removed from the options, or a circuit that no longer uses one: its sensor goes
        kept = {sensor.unique_id for sensor in sensors}
        entity_registry = er.async_get(hass)
        for circuit in CIRCUIT_ZONES:
            if unique_id(circuit) in kept:
                continue
            entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, unique_id(circuit))
            if entity_id:
                entity_registry.async_remove(entity_id)
    return sensors


# Removed: Daily Output Energy (the heat sensors replace it) and Defrost (the
# Defrost binary sensor repeats it)
# daily_cop_heating: the "Daily COP" of 2.9 and before, left in the registry since
REMOVED_INSTALLATION_SENSOR_KEYS = ("daily_heating", "defrost", "daily_cop_heating")

# The sensors whose electricity is the meter's or the estimate's, named like
# the period sensors: what it is, the period, then "(metered)" or "(estimated)"
KEYS_NAMED_BY_ELECTRICITY = ("instant_consumption", "daily_consumption", "instant_cop", "daily_cop_hvac", "daily_cop_dhw")


def _named_for_its_electricity(description: SensorEntityDescription, energy_meter: str | None) -> SensorEntityDescription:
    """Return the description with its electricity in the name: "(metered)" or "(estimated)"."""
    if description.key not in KEYS_NAMED_BY_ELECTRICITY:
        return description
    return dataclasses.replace(description, translation_key=f"{description.translation_key}_{'metered' if energy_meter else 'estimated'}")


def _power_reading_follower(coordinator, observer):
    """Return the listener that lets the power model learn from each update of the coordinator.

    Added before the sensors' own listeners, it runs first at every update:
    the crankcase heater's state, the model's correction factor, the
    estimated electricity and the calculated heat are then up to date when
    the sensors read them.
    """

    @callback
    def _follow() -> None:
        if not poll_brought_readings(coordinator):
            return
        heating_status = observer._get_heating_status()  # pylint: disable=protected-access
        if not heating_status:
            return
        observer.observe_power_reading(heating_status)
        # the estimated electricity, followed like a meter, also without any COP sensor
        now = dt_util.now()
        counter = getattr(coordinator, "estimated_energy", None)
        if counter is not None:
            counter.async_update(now, observer._calculate_complex_power(heating_status))  # pylint: disable=protected-access
        # the heat the integration measures, when it is the source of the heat
        produced = getattr(coordinator, "produced_energy", None)
        if produced is not None:
            watts, op_status, _text = observer._get_thermal_power_values(heating_status)  # pylint: disable=protected-access
            produced.async_update(now, watts, _heat_use(op_status))
        # what the unit's heat counter teaches about the measured heat
        heat_calibration = getattr(coordinator, "heat_calibration", None)
        if heat_calibration is not None:
            measured, use, learnable = observer._calibration_reading(heating_status)  # pylint: disable=protected-access
            heat_calibration.observe(now, heating_status.get("unitCapacity"), use, measured, learnable)
        # the unit's own heat counter, counted for what the unit is doing now
        unit_heat = getattr(coordinator, "unit_heat", None)
        if unit_heat is not None:
            hz = heating_status.get("ouHz")
            unit_heat.async_update_reading(
                now,
                heating_status.get("unitCapacity"),
                _heat_use(heating_status.get("operationStatus")),
                hz > 0 if isinstance(hz, (int, float)) and not isinstance(hz, bool) else None,
            )

    return _follow


def _shared(coordinator, name: str, make):
    """Return the object kept on the coordinator under that name, made on first use."""
    found = vars(coordinator).get(name)
    if found is None:
        found = make()
        setattr(coordinator, name, found)
    return found


def _heat_uses(coordinator, energy) -> list[str]:
    """Return the uses the calculated heat is split by: those CSNet recorded, else those of the installation."""
    from .server_energy import HEAT, USES, has_energy  # pylint: disable=import-outside-toplevel

    recorded = [use for use in USES if has_energy(energy, HEAT, use)]
    if recorded:
        return recorded
    sensors_data = coordinator.get_sensors_data() or []
    zones = {sensor.get("zone_id") for sensor in sensors_data}
    uses = ["spaceHeating"]
    if any(sensor.get("has_cooling") is True for sensor in sensors_data):
        uses.append("spaceCooling")
    if 3 in zones:
        uses.append("dhw")
    if 4 in zones:
        uses.append("swp")
    return uses


def _heat_use(op_status) -> str:
    """Return the use the heat of an operation status goes to, as CSNet names it."""
    if op_status in COOLING_OPERATION_STATUSES:
        return "spaceCooling"
    if op_status in (7, 8):
        return "dhw"
    if op_status in (9, 10):
        return "swp"
    return "spaceHeating"


def _unit_meter(hass, entry, coordinator) -> str | None:
    """Return the user's electricity meter for a unit: the settings have one, which goes with the main unit."""
    return None if is_other_unit(coordinator) else usable_meter(hass, entry.data)


def _electricity_tracker(hass, entry, coordinator):
    """Return (tracker, "metered" or "estimated", estimate counter) for the electricity of the period sensors.

    One tracker of the period readings of the electricity, shared by every
    sensor that uses them, also when sensors are added later on: the user's
    meter, or else the integration's estimate, followed like a meter. The
    tracker is None without either.
    """
    from .server_energy import MeterTracker, estimated_meter_storage_key  # pylint: disable=import-outside-toplevel

    meter = _unit_meter(hass, entry, coordinator)
    counter = getattr(coordinator, "estimated_energy", None)
    if meter:
        return _shared(coordinator, "meter_tracker", lambda: MeterTracker(hass, entry.entry_id, meter)), "metered", counter
    if counter is not None:
        stored_as = f"{entry.entry_id}{unit_suffix(coordinator)}"
        tracker = _shared(
            coordinator,
            "estimate_tracker",
            lambda: MeterTracker(hass, stored_as, "estimate", reader=counter.reading_kwh, storage_key=estimated_meter_storage_key(stored_as)),
        )
        return tracker, "estimated", counter
    return None, None, counter


def _unit_heat_sensors(hass, entry, coordinator) -> list:
    """Return the heat and COP sensors of the unit's own heat counter, once it has counted some heat.

    They stand beside the heat CSNet records (or the calculated heat), so
    both can be compared. A unit whose counter never rises gets none.
    """
    from .server_energy import (  # pylint: disable=import-outside-toplevel
        CSNetHomeMeteredCopSensor,
        CSNetHomeServerEnergySensor,
        unit_cop_descriptions,
        unit_heat_descriptions,
    )

    unit_heat = getattr(coordinator, "unit_heat", None)
    if unit_heat is None or not unit_heat.has_counted:
        return []
    device_info = unit_device_info(coordinator)
    heat_uses = _heat_uses(coordinator, coordinator.get_server_energy())
    sensors: list = [CSNetHomeServerEnergySensor(coordinator, description, device_info, unit_heat) for description in unit_heat_descriptions(heat_uses)]
    tracker, electricity, counter = _electricity_tracker(hass, entry, coordinator)
    if tracker is not None:
        estimate = counter if electricity == "estimated" else None
        sensors += [
            CSNetHomeMeteredCopSensor(coordinator, description, device_info, tracker, estimate, produced=unit_heat)
            for description in unit_cop_descriptions(electricity)
        ]
    return sensors


def _server_energy_sensors(hass, entry, coordinator) -> list:
    """Return the sensors for the heat and electricity of the unit, and the COP of each period.

    The heat is what the server recorded, or the integration's own measure
    when the user chose it (or the server has none). The period COPs divide it
    by the electricity of the same period: the user's meter when one is
    configured ("metered"), or else the integration's estimate ("estimated").
    Only one of the two sets exists at a time.
    """
    # imported here: that module is only needed by this platform's setup
    from .server_energy import (  # pylint: disable=import-outside-toplevel
        ESTIMATED_COP_DESCRIPTIONS,
        HEAT,
        METERED_COP_DESCRIPTIONS,
        REMOVED_ENERGY_KEYS,
        CSNetHomeMeteredCopSensor,
        CSNetHomeServerEnergySensor,
        has_energy,
        server_energy_descriptions,
    )

    energy = coordinator.get_server_energy()
    device_info = unit_device_info(coordinator)
    produced = getattr(coordinator, "produced_energy", None)
    heat_uses = _heat_uses(coordinator, energy) if produced is not None else None
    meter = _unit_meter(hass, entry, coordinator)
    tracker, electricity, counter = _electricity_tracker(hass, entry, coordinator)
    estimate = counter if not meter else None

    sensors: list = [
        CSNetHomeServerEnergySensor(coordinator, description, device_info, produced, tracker, estimate)
        for description in server_energy_descriptions(energy, heat_uses, electricity, getattr(produced, "source", "calculated"))
    ]
    has_heat = produced is not None or has_energy(energy, HEAT)

    if meter:
        unused = ESTIMATED_COP_DESCRIPTIONS
        if has_heat:
            sensors += [
                CSNetHomeMeteredCopSensor(coordinator, description, device_info, tracker, produced=produced) for description in METERED_COP_DESCRIPTIONS
            ]
    else:
        unused = METERED_COP_DESCRIPTIONS
        if tracker is not None and has_heat:
            sensors += [
                CSNetHomeMeteredCopSensor(coordinator, description, device_info, tracker, counter, produced=produced)
                for description in ESTIMATED_COP_DESCRIPTIONS
            ]
    # the other set goes: the meter was added to or removed from the settings;
    # and the sensors that are no more
    entity_registry = er.async_get(hass)
    for key in [description.key for description in unused] + list(REMOVED_ENERGY_KEYS):
        entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-{key}{unit_suffix(coordinator)}")
        if entity_id:
            entity_registry.async_remove(entity_id)
    _remove_heat_uses_of_other_units(hass, coordinator)
    return sensors


def _remove_heat_uses_of_other_units(hass, coordinator) -> None:
    """Drop the "heat today" sensors the main unit had for a use that only another unit has.

    The records of all the units were read as one before each had its own: a
    heating only unit got the space cooling of the other (issue #343).
    """
    from .server_energy import HEAT, USES, has_energy  # pylint: disable=import-outside-toplevel

    if not isinstance(coordinator, UnitView) or not coordinator.is_main:
        return
    energy = coordinator.get_server_energy()
    if not has_energy(energy, HEAT):
        # not read yet, or nothing to tell the uses from
        return
    used = {use for use in USES if has_energy(energy, HEAT, use)}
    entity_registry = er.async_get(hass)
    for use in USES:
        # with a single use there is no split at all
        if use in used and len(used) > 1:
            continue
        for key in ("server_heat_today", "unit_heat_today"):
            entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-{key}_{use.lower()}")
            state = hass.states.get(entity_id) if entity_id else None
            # only what an earlier version left: never a sensor in use
            if entity_id and (state is None or state.attributes.get(ATTR_RESTORED)):
                entity_registry.async_remove(entity_id)
                _LOGGER.info("Removed %s: only another unit of the account has this use", entity_id)


def _apply_description_attrs(entity: SensorEntity, description: SensorEntityDescription) -> None:
    """Copy the relevant description fields onto the entity's ``_attr_*`` slots.

    :class:`homeassistant.components.sensor.SensorEntity` exposes its
    ``device_class``/``state_class``/``native_unit_of_measurement`` via
    ``_attr_*`` attributes. Assigning the description to
    ``self.entity_description`` is not enough; the values must also be copied
    to the entity attributes so that the framework (and the Energy dashboard)
    can pick them up. This is the root cause of issue #199.
    """
    # IMPORTANT: Set the _attr_* slots BEFORE assigning ``entity_description``,
    # because some metaclass descriptors in ``SensorEntity`` reset the
    # ``_attr_*`` cache when ``entity_description`` is replaced. Doing it in
    # this order keeps the values visible to the framework.
    if description.device_class is not None:
        entity._attr_device_class = description.device_class
    if description.state_class is not None:
        entity._attr_state_class = description.state_class
    if description.native_unit_of_measurement is not None:
        entity._attr_native_unit_of_measurement = description.native_unit_of_measurement
    if description.options is not None:
        entity._attr_options = description.options
    if description.key in DIAGNOSTIC_SENSOR_KEYS:
        entity._attr_entity_category = EntityCategory.DIAGNOSTIC
    entity.entity_description = description


def _remove_unsupported_compressor_entities(hass, unsupported_keys, suffix: str = "") -> None:
    """Drop registry entries left by sensors earlier versions created regardless."""
    entity_registry = er.async_get(hass)
    for key in unsupported_keys:
        entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-compressor-{key}{suffix}")
        if entity_id:
            entity_registry.async_remove(entity_id)
            _LOGGER.info("Removed %s: the outdoor unit has no such sensor", entity_id)


def _meter_power_sensor(hass, entry) -> str | None:
    """Return the power sensor of the settings' electricity meter, and warn when it was found and seems to be one phase."""
    from .dashboard import looks_like_one_phase, meter_power_for  # pylint: disable=import-outside-toplevel

    power = meter_power_for(hass, entry.data)
    # found rather than chosen, also when the chosen one is passed over
    if power and power != entry.data.get(CONF_ENERGY_METER_POWER) and looks_like_one_phase(power):
        _LOGGER.warning(
            "The electricity meter's power sensor %s seems to measure a single phase, so the electricity power may be "
            "only part of the heat pump's. Choose a power sensor for all phases (a total, or a helper that adds them "
            "up) in the integration's settings",
            power,
        )
    return power


# The device of the installation-level sensors
SYSTEM_DEVICE_DATA = {
    "device_name": "System",
    "device_id": "global",
    "room_name": "Controller",
    "parent_id": "global",
    "room_id": "global",
}
COMPRESSOR_DEVICE_DATA = {
    "device_name": "Compressor",
    "device_id": "compressor",
    "room_name": "Outdoor Unit",
    "parent_id": "compressor",
    "room_id": "compressor",
}

# Sensors that only mean something with a circuit 2 or a hot water tank
CIRCUIT_2_SENSOR_KEYS = frozenset({"c2_water_temperature", "mix_valve_position", "c2_thermostat_present", "otc_heating_type_c2", "otc_cooling_type_c2"})
DHW_SENSOR_KEYS = frozenset({"bottom_dhw_temperature", "top_dhw_temperature", "daily_cop_dhw"})


def _applies_to_unit(coordinator, key: str) -> bool:
    """Return whether a sensor is about something the unit has.

    Only asked for the units other than the main one: the main unit has always
    had every sensor, and keeps them.
    """
    if key == "weather_temperature":
        # the same for the whole account
        return False
    zone_ids = {sensor.get("zone_id") for sensor in coordinator.get_sensors_data()}
    if key in CIRCUIT_2_SENSOR_KEYS:
        return bool(zone_ids & CIRCUIT_2_ZONES)
    if key in DHW_SENSOR_KEYS:
        return bool(zone_ids & DHW_ZONES)
    return True


def _installation_sensors(coordinator, known=frozenset()) -> list:
    """Return the readings of a unit; for a unit other than the main one, only what it reports and is not in ``known``."""
    sensors = []
    for description in INSTALLATION_SENSOR_DESCRIPTIONS:
        if is_other_unit(coordinator) and not _applies_to_unit(coordinator, description.key):
            continue
        if f"{DOMAIN}-installation-{description.key}{unit_suffix(coordinator)}" in known:
            continue
        sensor = CSNetHomeInstallationSensor(coordinator, SYSTEM_DEVICE_DATA, coordinator.get_common_data(), description)
        if is_other_unit(coordinator):
            value = sensor.native_value
            if value is None or (description.key == "water_pressure" and value >= PRESSURE_PLAUSIBLE_MAX):
                continue
        sensors.append(sensor)
    return sensors


def _compressor_sensors(coordinator, known=frozenset()) -> list:
    """Return the sensors of a unit's outdoor unit, without those it has no hardware for."""
    unsupported = unsupported_compressor_sensor_keys(coordinator.get_installation_devices_data())
    sensors = []
    for description in COMPRESSOR_SENSOR_DESCRIPTIONS:
        if description.key in unsupported or f"{DOMAIN}-compressor-{description.key}{unit_suffix(coordinator)}" in known:
            continue
        sensor = CSNetHomeCompressorSensor(coordinator, COMPRESSOR_DEVICE_DATA, coordinator.get_common_data(), description)
        if is_other_unit(coordinator) and sensor.native_value is None:
            continue
        sensors.append(sensor)
    return sensors


async def _async_unit_entities(hass, entry, coordinator) -> list:
    """Return the sensors of one unit, and start what counts and learns for them."""
    sensors: list = []
    # what is learnt and counted is stored per unit, under the entry's id for the main one
    stored_as = f"{entry.entry_id}{unit_suffix(coordinator)}"
    installation_devices_data = coordinator.get_installation_devices_data()
    if installation_devices_data:
        common_data = coordinator.get_common_data()
        power_supply = unit_power_supply(entry, coordinator)
        # What the power model learnt about this unit, kept across restarts
        calibration = PowerCalibration(hass, stored_as)
        await calibration.async_load()
        coordinator.power_calibration = calibration
        # The power model's own instance: it learns from each reading once,
        # before the sensors ask for the power, and feeds the estimate
        observer = CSNetHomeCalculatedSensor(coordinator, SYSTEM_DEVICE_DATA, common_data, CALCULATED_SENSOR_DESCRIPTIONS["instant_consumption"])
        observer.power_supply = power_supply

        # Where the electricity comes from: the user's meter (and the power
        # sensor they chose, else the one of the same device), or else the estimate
        energy_meter = _unit_meter(hass, entry, coordinator)
        energy_meter_power = None
        if energy_meter:
            energy_meter_power = _meter_power_sensor(hass, entry)
            if isinstance(coordinator, UnitView):
                # it may count the electricity of every unit: the heat divided by it stays that of all of them
                coordinator.heat_of_all_units = True
            coordinator.estimated_energy = None
        else:
            from .server_energy import EstimatedEnergyCounter  # pylint: disable=import-outside-toplevel

            max_hours = observer._max_integration_hours()  # pylint: disable=protected-access
            counter = EstimatedEnergyCounter(hass, stored_as, max_hours=max_hours)
            await counter.async_load()
            coordinator.estimated_energy = counter

        # Where the heat produced comes from: the heat CSNet records, the
        # integration's own measure, or CSNet's hours with the integration's
        # measure for the hours CSNet missed ("auto"), by the user's choice.
        # A unit CSNet has recorded no heat for gets the integration's measure.
        from .server_energy import HEAT, AutoHeatCounter, ProducedEnergyCounter, has_energy  # pylint: disable=import-outside-toplevel

        heat_source = entry.data.get(CONF_HEAT_SOURCE, DEFAULT_HEAT_SOURCE)
        server_energy = coordinator.get_server_energy()
        # only once CSNet has answered: records that could not be read yet are no sign of a unit without them
        if heat_source != HEAT_SOURCE_CALCULATED and server_energy is not None and not has_energy(server_energy, HEAT):
            heat_source = HEAT_SOURCE_CALCULATED
        coordinator.heat_source = heat_source
        coordinator.produced_energy = None
        if heat_source in (HEAT_SOURCE_CALCULATED, HEAT_SOURCE_AUTO):
            max_hours = observer._max_integration_hours()  # pylint: disable=protected-access
            if heat_source == HEAT_SOURCE_AUTO:
                produced = AutoHeatCounter(hass, stored_as, coordinator.get_server_energy, max_hours=max_hours)
            else:
                produced = ProducedEnergyCounter(hass, stored_as, max_hours=max_hours)
            await produced.async_load()
            coordinator.produced_energy = produced

        # The unit's own heat counter, counted beside the heat above when the unit reports one
        from .server_energy import UnitHeatCounter  # pylint: disable=import-outside-toplevel

        # made also when the first reading has no counter yet (a slow first answer):
        # it counts from the first reading that has one, and gets sensors once it rose
        unit_heat = UnitHeatCounter(hass, stored_as)
        await unit_heat.async_load()
        coordinator.unit_heat = unit_heat
        # The measured heat, corrected by what that counter teaches, kept across restarts
        heat_calibration = HeatCalibration(hass, stored_as)
        await heat_calibration.async_load()
        coordinator.heat_calibration = heat_calibration

        follow = _power_reading_follower(coordinator, observer)
        follow()
        entry.async_on_unload(coordinator.async_add_listener(follow))
        # delayed saves are written when Home Assistant stops, not when the entry is reloaded
        for kept in (coordinator.estimated_energy, coordinator.produced_energy, unit_heat, heat_calibration):
            if kept is not None:
                entry.async_on_unload(kept.async_flush)

        # Sensors that are no more: Daily Output Energy gave way to the heat
        # sensors, and the Defrost sensor repeated the Defrost binary sensor
        registry = er.async_get(hass)
        for key in REMOVED_INSTALLATION_SENSOR_KEYS:
            stale = registry.async_get_entity_id("sensor", DOMAIN, f"{DOMAIN}-installation-{key}")
            if stale:
                registry.async_remove(stale)

        sensors.extend(_installation_sensors(coordinator))

        # ----------------------------------------------------------------------
        # Calculated Sensors (Instantaneous)
        # ----------------------------------------------------------------------
        for description in CALCULATED_SENSOR_DESCRIPTIONS.values():
            calculated_sensor = CSNetHomeCalculatedSensor(
                coordinator,
                SYSTEM_DEVICE_DATA,
                common_data,
                _named_for_its_electricity(description, energy_meter),
            )
            calculated_sensor.power_supply = power_supply
            calculated_sensor.energy_meter = energy_meter
            calculated_sensor.energy_meter_power = energy_meter_power
            sensors.append(calculated_sensor)

        # ----------------------------------------------------------------------
        # Accumulated Sensors (Daily)
        # ----------------------------------------------------------------------
        for description in DAILY_SENSOR_DESCRIPTIONS.values():
            if is_other_unit(coordinator) and not _applies_to_unit(coordinator, description.key):
                continue
            calculated_sensor = CSNetHomeDailySensor(
                coordinator,
                SYSTEM_DEVICE_DATA,
                common_data,
                _named_for_its_electricity(description, energy_meter),
            )
            calculated_sensor.power_supply = power_supply
            calculated_sensor.energy_meter = energy_meter
            calculated_sensor.heat_source = heat_source
            sensors.append(calculated_sensor)

    # Energy the server recorded for the unit, and COP from the user's own meter
    sensors.extend(_server_energy_sensors(hass, entry, coordinator))
    # Heat and COP from the unit's own heat counter, beside them
    sensors.extend(_unit_heat_sensors(hass, entry, coordinator))

    # More readings of the unit, where the unit reports them
    sensors.extend(_unit_sensors(coordinator))

    # Water temperature of each heating curve the user entered in the options
    sensors.extend(_heating_curve_sensors(hass, entry, coordinator))

    # Add compressor/outdoor unit sensors
    if installation_devices_data:
        _remove_unsupported_compressor_entities(hass, unsupported_compressor_sensor_keys(installation_devices_data), unit_suffix(coordinator))
        sensors.extend(_compressor_sensors(coordinator))
    return sensors


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up sensors for CSNet Home."""
    _LOGGER.debug("Starting CSNet Home sensor setup")

    coordinator = entry.runtime_data.coordinator

    sensors = []
    common_data = coordinator.get_common_data()
    for sensor_data in coordinator.get_sensors_data():
        device_common_data = common_data.get("device_status", {}).get(sensor_data["device_id"], {})

        for description in ZONE_SENSOR_DESCRIPTIONS:
            sensors.append(
                CSNetHomeSensor(
                    coordinator,
                    sensor_data,
                    device_common_data,
                    description,
                )
            )

        for description in DEVICE_SENSOR_DESCRIPTIONS:
            sensors.append(
                CSNetHomeDeviceSensor(
                    coordinator,
                    sensor_data,
                    device_common_data,
                    description,
                )
            )

    # The readings, energy and compressor sensors of each unit
    units = unit_views(coordinator)
    for unit in units:
        sensors.extend(await _async_unit_entities(hass, entry, unit))

    # Add alarm history sensor (shows recent alarms from installation alarms API)
    sensors.append(CSNetHomeAlarmHistorySensor(coordinator, coordinator.get_common_data()))

    # Add alarm statistics sensors (total count, by origin, by device)
    sensors.append(
        CSNetHomeAlarmStatisticsSensor(
            coordinator,
            coordinator.get_common_data(),
            "total_alarm_count",
        )
    )
    sensors.append(
        CSNetHomeAlarmStatisticsSensor(
            coordinator,
            coordinator.get_common_data(),
            "active_alarm_count",
        )
    )
    sensors.append(
        CSNetHomeAlarmStatisticsSensor(
            coordinator,
            coordinator.get_common_data(),
            "alarm_by_origin",
        )
    )

    async_add_entities(sensors)

    # The energy and unit sensors exist only for what the unit reports. When a
    # request failed during setup, or the unit starts reporting something
    # later, they are added then instead of waiting for a reload.
    known = {sensor.unique_id for sensor in sensors if sensor.unique_id}
    for unit in units:
        _add_sensors_once_reported(hass, entry, unit, known, async_add_entities)


def _add_sensors_once_reported(hass, entry, coordinator, known: set, async_add_entities) -> None:
    """Follow the polls, to add the sensors of a unit that could not be told at setup."""
    seen: list = [id(coordinator.get_server_energy())]

    @callback
    def _add_when_reported() -> None:
        # the unit and heating curve sensors are a handful of readings: looked at after every poll
        candidates = [
            *_unit_sensors(coordinator),
            *_heating_curve_sensors(hass, entry, coordinator, remove_stale=False),
            *_unit_heat_sensors(hass, entry, coordinator),
        ]
        # the energy sensors are only looked at again when the records were read again
        if id(coordinator.get_server_energy()) != seen[0]:
            seen[0] = id(coordinator.get_server_energy())
            candidates = [*_server_energy_sensors(hass, entry, coordinator), *candidates]
        if is_other_unit(coordinator) and coordinator.get_installation_devices_data():
            candidates += [*_installation_sensors(coordinator, known), *_compressor_sensors(coordinator, known)]
        new = [s for s in candidates if s.unique_id not in known]
        if new:
            known.update(s.unique_id for s in new)
            async_add_entities(new)

    entry.async_on_unload(coordinator.async_add_listener(_add_when_reported))


class CSNetHomeSensor(CoordinatorEntity, SensorEntity):
    """Representation of a per-zone sensor from the CSNet Home integration."""

    def __init__(
        self,
        coordinator: CSNetHomeCoordinator,
        sensor_data,
        common_data,
        description_or_key: SensorEntityDescription | str,
        device_class=None,
        unit=None,
    ):
        """Initialize the sensor."""
        super().__init__(coordinator)
        description = _coerce_description(description_or_key, device_class=device_class, unit=unit)
        _apply_description_attrs(self, description)
        self._coordinator = coordinator
        self._sensor_data = sensor_data
        self._common_data = common_data
        self._key = description.key
        self._device_id = sensor_data.get("device_id")
        self._room_id = sensor_data.get("room_id")
        self._zone_id = sensor_data.get("zone_id")
        self._zone_key = zone_key(sensor_data)
        self._name = self._build_name(sensor_data)
        _LOGGER.debug("Configuring Sensor %s", self._name)

    @property
    def native_value(self):
        """Return the current state of the sensor."""
        value = self._sensor_data.get(self._key)
        if self._key == "mode":
            if value == 0:
                return HVACMode.COOL
            if value == 1:
                return HVACMode.HEAT
            if value == 2:
                return HVACMode.HEAT_COOL
            return HVACMode.OFF
        if self._key == "on_off":
            return STATE_ON if value == 1 else STATE_OFF
        if self._key == "doingBoost":
            return STATE_ON if value else STATE_OFF
        if self._key == "alarm_active":
            # computed from alarm_code
            alarm_code = self._sensor_data.get("alarm_code")
            return STATE_ON if alarm_code not in (None, 0) else STATE_OFF
        return value

    @property
    def extra_state_attributes(self):
        """Return what the alarm means beyond its text: origin, check points, service manual pages."""
        if self._key != "alarm_message":
            return None
        details = self._sensor_data.get("alarm_details")
        if not isinstance(details, dict):
            return None
        return {
            "alarm_code": details.get("code_display"),
            "origin": details.get("origin"),
            "check_points": details.get("check_points"),
            "troubleshooting_urls": details.get("troubleshooting_urls") or [],
        }

    @callback
    def _handle_coordinator_update(self) -> None:
        """Update sensor with latest data from coordinator."""
        sensor_data = self._coordinator.get_sensor_data_by_id(self._device_id, self._room_id, self._zone_id)
        if sensor_data:
            self._sensor_data = sensor_data
            # Follow renames made in CSNet Manager
            self._name = self._build_name(sensor_data)
            self.async_write_ha_state()

    def _build_name(self, sensor_data):
        """Return the entity name for the zone's current room name."""
        device_name = sensor_data.get("device_name", "Unknown")
        room_name = sensor_data.get("room_name", "Unknown")
        return _name_for(f"{device_name} {room_name}", self._key)

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        device_name = self._sensor_data.get("device_name", "Unknown Device")
        room_name = self._sensor_data.get("room_name", "Unknown Room")
        device_id = self._sensor_data.get("device_id")

        # Handle both data structures:
        # 1. Device-specific dict (initial): _common_data = {"name": "...", "firmware": "..."}
        # 2. Full common_data dict (after update): _common_data = {"device_status": {...}}
        if "device_status" in self._common_data:
            # After update: nested structure
            device_status = self._common_data.get("device_status", {}).get(device_id, {})
            device_name_from_status = device_status.get("name", "Unknown")
            firmware = device_status.get("firmware")
        else:
            # Initial state: direct access
            device_name_from_status = self._common_data.get("name", "Unknown")
            firmware = self._common_data.get("firmware")

        return DeviceInfo(
            name=f"{device_name}-{room_name}",
            manufacturer="Hitachi",
            model=f"{device_name_from_status} Remote Controller",
            sw_version=firmware_version(firmware),
            identifiers={(DOMAIN, zone_device_identifier(self._sensor_data))},
        )

    @property
    def name(self) -> str:
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        # Built from the stable zone ids: CSNet room names can be renamed.
        return f"{DOMAIN}-zone-{self._zone_key}-{self._key}"


class CSNetHomeInstallationSensor(CoordinatorEntity, SensorEntity):
    """Representation of an installation-level sensor from the CSNet Home integration."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: CSNetHomeCoordinator,
        device_data,
        common_data,
        description_or_key: SensorEntityDescription | str,
        device_class=None,
        unit=None,
        friendly_name=None,
    ):
        """Initialize the installation sensor."""
        super().__init__(coordinator)
        description = _coerce_description(
            description_or_key,
            device_class=device_class,
            unit=unit,
            friendly_name=friendly_name,
        )
        _apply_description_attrs(self, description)
        self._coordinator = coordinator
        self._device_data = device_data
        self._common_data = common_data
        self._key = description.key
        # the last on/off of central_control_enabled, kept while CSNet does not say
        self._last_central_control = None
        _LOGGER.debug("Configuring Installation Sensor %s", self._key)

    def _get_heating_status(self):
        """Get heatingStatus from installation devices data."""
        installation_data = self._coordinator.get_installation_devices_data()
        return _get_heating_status_from_installation_data(installation_data)

    def _unit_model_name(self) -> str:
        """Return the unit's commercial name, or a generic one when the unit reports no known model."""
        heating_status = self._get_heating_status()
        unit_model = heating_status.get("unitModel") if isinstance(heating_status, dict) else None
        if isinstance(unit_model, int) and not isinstance(unit_model, bool):
            return UNIT_MODEL_NAMES.get(unit_model, "HVAC System")
        return "HVAC System"

    def _get_raw_value(self):
        """Get raw value from installation data or heating status."""
        installation_data = self._coordinator.get_installation_devices_data()

        # Try to find the value using different possible key names
        possible_keys = INSTALLATION_SENSOR_API_KEYS.get(self._key, [self._key])
        value = None

        # Look in the correct API response structure: data[0].indoors[0].heatingStatus
        if isinstance(installation_data, dict):
            # First try direct access
            for possible_key in possible_keys:
                value = installation_data.get(possible_key)
                if value is not None:
                    return value

            # If not found, try in heatingStatus structure
            heating_status = self._get_heating_status()
            if heating_status:
                for possible_key in possible_keys:
                    value = heating_status.get(possible_key)
                    if value is not None:
                        return value

        return None

    def _handle_central_control_config(self, value):
        """Handle central control configuration sensors."""
        if self._key == "unit_model":
            # Decode unit model codes
            return UNIT_MODEL_NAMES.get(value, f"Unknown ({value})")

        if self._key == "lcd_software_version":
            # Format as hex version (e.g., 0x0222 = v2.34)
            if isinstance(value, int) and value > 0:
                return f"0x{value:04X}"
            return value

        if self._key == "central_config":
            # Decode central config values
            config_names = {
                0: "Unit Only",
                1: "RT Only",
                2: "Unit & RT",
                3: "Total Control",
                4: "Total Control+",
            }
            if value is None:
                return None
            decoded = config_names.get(value, f"Unknown ({value})")
            if isinstance(value, int) and not isinstance(value, bool) and value < CENTRAL_CONFIG_TOTAL:
                decoded += " ⚠️"  # Warning for insufficient control
            return decoded

        return value

    def _handle_central_control_enabled(self):
        """Return whether the unit applies CSNet commands, or None (unknown) before CSNet says.

        CSNet sends lcdSoft 0 for a poll or two on running units: the last
        answer is kept then, so the state does not go unknown and back.
        """
        enabled = is_central_control_enabled(self._get_heating_status())
        if enabled is None:
            return self._last_central_control
        self._last_central_control = STATE_ON if enabled else STATE_OFF
        return self._last_central_control

    def _handle_diagnostic_sensors(self):
        """Handle System Configuration Diagnostic sensors (Issue #78)."""
        heating_status = self._get_heating_status()
        if not heating_status:
            return STATE_OFF

        system_config_bits = heating_status.get("systemConfigBits", 0)

        mask = SYSTEM_CONFIG_BIT_MASKS.get(self._key)
        if mask:
            return STATE_ON if (system_config_bits & mask) > 0 else STATE_OFF

        return STATE_OFF

    def _handle_otc_sensors(self):
        """Handle OTC (Outdoor Temperature Compensation) sensors (Issue #71)."""
        heating_status = self._get_heating_status()
        if not heating_status:
            return "Unknown"

        api_key = OTC_TYPE_API_KEYS.get(self._key)
        if api_key:
            otc_value = heating_status.get(api_key)
            if otc_value is not None:
                # Return the descriptive name for the OTC type
                if "heating" in self._key:
                    return OTC_HEATING_TYPE_NAMES.get(otc_value, f"Unknown ({otc_value})")
                return OTC_COOLING_TYPE_NAMES.get(otc_value, f"Unknown ({otc_value})")

        return "Unknown"

    def _handle_simple_transformations(self, value):
        """Handle special cases and transformations for different sensor types."""
        if self._key == "water_flow":
            # waterFlow value must be divided by 10 to have the right measurement unit
            if isinstance(value, (int, float)):
                return value / 10
            return value

        if self._key == "water_pressure":
            # waterPressure is in fiftieths of a bar, as the CSNet app reads it:
            # 54 is 1.08 bar, 104 is 2.08 bar, matching the gauges on Yutaki
            # units (issue #228). Units without a pressure sensor may report a
            # constant value that does not track the gauge.
            if isinstance(value, (int, float)):
                return value / 50
            return value

        if self._key in NO_SENSOR_TEMPERATURE_KEYS:
            # A probe that is not fitted reports a marker such as -127 or -67
            # instead of a temperature (second circuit, third outlet, tank...).
            if _is_missing_probe(value):
                return None
            return value

        if self._key in ["pump_speed", "mix_valve_position"]:
            # These values are already in percentage (0-100) from the API
            return value

        return value

    @property
    def native_value(self):
        """Return the current state of the sensor."""
        # Special handling for weather_temperature from cloud service (Issue #79)
        if self._key == "weather_temperature":
            common_data = self._coordinator.get_common_data()
            return common_data.get("weather_temperature")

        # 1. Handle complex calculated/logic-based sensors first
        if self._key == "central_control_enabled":
            return self._handle_central_control_enabled()

        if self._key in [
            "cascade_slave_mode",
            "fan_coil_compatible",
            "c1_thermostat_present",
            "c2_thermostat_present",
        ]:
            return self._handle_diagnostic_sensors()

        if self._key in [
            "otc_heating_type_c1",
            "otc_cooling_type_c1",
            "otc_heating_type_c2",
            "otc_cooling_type_c2",
        ]:
            return self._handle_otc_sensors()

        # 2. Get raw value
        value = self._get_raw_value()

        # 3. Handle config lookups (Unit Model, LCD version, etc)
        if self._key in ["unit_model", "lcd_software_version", "central_config"]:
            return self._handle_central_control_config(value)

        # 4. Handle standard transformations (division, boolean map)
        return self._handle_simple_transformations(value)

    @callback
    def _handle_coordinator_update(self) -> None:
        """Update sensor with latest data from coordinator."""
        self.async_write_ha_state()

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        return DeviceInfo(
            name=unit_device_name(self._coordinator, f"{self._device_data['device_name']}-{self._device_data['room_name']}"),
            manufacturer="Hitachi",
            # the unit's commercial name when the unit reports a known model
            model=self._unit_model_name(),
            sw_version=firmware_version(self._common_data.get("firmware")),
            identifiers={
                (
                    DOMAIN,
                    f"{self._device_data['device_name']}-{self._device_data['room_name']}{unit_suffix(self._coordinator)}",
                )
            },
        )

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return f"{DOMAIN}-installation-{self._key}{unit_suffix(self._coordinator)}"


class CSNetHomeCalculatedSensor(CSNetHomeInstallationSensor):
    """Sensor for calculated instantaneous values (Power, Consumption, COP).

    Introduced in PR #155 by davigar1391.
    Computes instant_consumption, heating_power and instant_cop from raw
    compressor telemetry using a physics-based model validated against
    reported Amperage.
    """

    # Configured outdoor unit power supply ("auto", "single_phase" or
    # "three_phase"); set from the config entry in async_setup_entry.
    power_supply = DEFAULT_POWER_SUPPLY

    # The user's electricity meter (an energy sensor), when one is configured
    energy_meter: str | None = None
    # The power sensor of the meter's device, when it has one
    energy_meter_power: str | None = None
    # Meter readings (time, kWh) the power is worked out from, without a power sensor
    _meter_samples: deque | None = None
    # What the meter counted, wrong readings left out (see MeterReadings)
    _meter_readings: MeterReadings | None = None
    # The power sensor's last reading: (time, W)
    _last_meter_power: tuple | None = None

    def _max_integration_hours(self) -> float:
        """Return the longest time one reading may stand for.

        Two polling intervals, and never less than five minutes, so a slow
        polling interval is integrated in full while an outage is not.
        """
        interval = getattr(self.coordinator, "update_interval", None)
        if interval is None:
            return MAX_ENERGY_INTEGRATION_HOURS
        return max(MAX_ENERGY_INTEGRATION_HOURS, 2 * interval.total_seconds() / 3600.0)

    def _meter_kwh(self) -> float | None:
        """Return the meter's running total in kWh, or None without a meter or a reading."""
        if not self.energy_meter or not self.hass:
            return None
        from .server_energy import meter_reading_kwh  # pylint: disable=import-outside-toplevel

        return meter_reading_kwh(self.hass, self.energy_meter)

    def _meter_total(self, now) -> float | None:
        """Take the meter's reading, and return what it counted since the first one, or None when it cannot tell."""
        if self._meter_readings is None:
            self._meter_readings = MeterReadings()
        self._meter_readings.take(now, self._meter_kwh())
        return self._meter_readings.total if self._meter_readings.valid else None

    def _meter_reading_for_cop(self, now) -> float | None:
        """Return the meter's running total for the averaged COP, or None when it has none or a wrong one.

        The total itself: across a short gap its readings still go with the heat of the same stretch.
        """
        reading = self._meter_kwh()
        if self._meter_readings is None:
            self._meter_readings = MeterReadings()
        self._meter_readings.take(now, reading)
        if self._meter_readings.jumped and self._cop_samples:
            # the readings before were wrong: they cannot be compared with this one
            self._cop_samples = deque((*sample[:3], None) for sample in self._cop_samples)
            return reading
        return reading if self._meter_readings.valid else None

    def _meter_power_sensor_w(self) -> float | None:
        """Return the reading of the meter's power sensor in W, or None when it has none."""
        state = self.hass.states.get(self.energy_meter_power)
        if state is None:
            return None
        try:
            value = float(state.state)
        except (TypeError, ValueError):
            return None
        factor = {"W": 1.0, "kW": 1000.0}.get(state.attributes.get("unit_of_measurement"))
        # as the sensor reports it, decimals included (kW only converted)
        return round(value * factor, 3) if factor is not None and value >= 0 else None

    def _meter_power_w(self) -> float | None:
        """Return the power the meter measures, or None when it cannot tell.

        From the power sensor of the meter's device when there is one, else
        from what the meter counted over the last minutes.
        """
        if not self.energy_meter or not self.hass:
            return None
        if self.energy_meter_power:
            now = dt_util.now()
            value = self._meter_power_sensor_w()
            if value is not None:
                self._last_meter_power = (now, value)
                return value
            # a meter restarting: its last power stands in for a moment
            last = self._last_meter_power
            if last is not None and timedelta(0) <= time_between(last[0], now) <= METER_POWER_GRACE:
                return last[1]
            return None
        samples = self._meter_samples
        if not samples or len(samples) < 2:
            return None
        hours = time_between(samples[0][0], samples[-1][0]).total_seconds() / 3600.0
        counted = samples[-1][1] - samples[0][1]
        if hours * 60 < METER_POWER_MIN_MINUTES or counted < 0:
            return None
        return counted * 1000.0 / hours

    def _follow_meter(self, now) -> None:
        """Keep the meter readings the power is worked out from."""
        if self._meter_samples is None:
            self._meter_samples = deque()
        total = self._meter_total(now)
        if total is None:
            # no reading, or one that does not follow the others: start over
            self._meter_samples.clear()
            return
        self._meter_samples.append((now, total))
        while len(self._meter_samples) > 2 and time_between(self._meter_samples[1][0], now) >= METER_POWER_WINDOW:
            self._meter_samples.popleft()

    # Readings the instant COP is averaged over: (time, heat W, estimated
    # electricity W, meter reading kWh or None), taken at each poll while the
    # compressor runs
    _cop_samples: deque | None = None
    _outlet_probe_missing_logged = False

    def _poll_seconds(self) -> float:
        """Return the coordinator's poll interval in seconds."""
        interval = getattr(self.coordinator, "update_interval", None)
        return interval.total_seconds() if isinstance(interval, timedelta) and interval.total_seconds() > 0 else 60.0

    def _estimated_cop(self) -> float | None:
        """Return the heat over the estimated electricity across the window, or None.

        Each reading counts for the time since the one before it (the first of
        the window for one poll interval), so an extra refresh a few seconds
        after a poll weighs a few seconds, not a whole poll.
        """
        heat = electricity = 0.0
        previous = None
        for when, sample_heat, sample_power, _meter in self._cop_samples or ():
            seconds = time_between(previous, when).total_seconds() if previous is not None else self._poll_seconds()
            previous = when
            heat += sample_heat * seconds
            electricity += sample_power * seconds
        if electricity <= 0:
            return None
        return round(heat / electricity, 2)

    def _metered_cop(self) -> float | None:
        """Return the heat over the meter's electricity across the window, or None.

        The heat of each reading stands until the next one, so both cover the
        same stretch: from the first reading with a meter value to the last.
        """
        samples = [sample for sample in self._cop_samples or () if sample[3] is not None]
        if len(samples) < 2:
            return None
        electricity_kwh = samples[-1][3] - samples[0][3]
        if electricity_kwh < MIN_METERED_COP_KWH:
            # too little counted yet, or the meter was reset
            return None
        heat_kwh = sum(earlier[1] * time_between(earlier[0], later[0]).total_seconds() / 3_600_000 for earlier, later in zip(samples, samples[1:]))
        return round(heat_kwh / electricity_kwh, 2)

    def _drop_old_cop_samples(self, now) -> None:
        """Forget the readings that have left the averaging window."""
        while self._cop_samples and time_between(self._cop_samples[0][0], now) > INSTANT_COP_WINDOW:
            self._cop_samples.popleft()

    @callback
    def _handle_coordinator_update(self) -> None:
        """Keep the readings of the averaged instant COP, then write the state."""
        if self._key == "instant_consumption" and self.energy_meter and not self.energy_meter_power:
            self._follow_meter(dt_util.now())
        if self._key == "instant_cop" and poll_brought_readings(self.coordinator):
            if self._cop_samples is None:
                self._cop_samples = deque()
            heating_status = self._get_heating_status()
            if heating_status and _compressor_drawing(heating_status):
                now = dt_util.now()
                self._drop_old_cop_samples(now)
                heat = self._get_thermal_power_values(heating_status)[0]
                meter = self._meter_reading_for_cop(now)
                self._cop_samples.append((now, heat, self._calculate_complex_power(heating_status), meter))
            elif not heating_status or (heating_status.get("ouHz") or 0) <= 0:
                # the compressor stopped: the next run starts a new average
                self._cop_samples.clear()
        super()._handle_coordinator_update()

    def _watts_per_amp(self, heating_status):
        """Return the Watts drawn per reported compressor Amp."""
        power_supply = self.power_supply
        if power_supply not in (POWER_SUPPLY_SINGLE_PHASE, POWER_SUPPLY_THREE_PHASE):
            power_supply = _detect_power_supply(heating_status)
        if power_supply == POWER_SUPPLY_THREE_PHASE:
            return WATTS_PER_AMP_THREE_PHASE
        return WATTS_PER_AMP_SINGLE_PHASE

    def _power_calibration(self) -> PowerCalibration:
        """Return the calibration shared by the sensors of this coordinator."""
        calibration = getattr(self._coordinator, "power_calibration", None)
        if not isinstance(calibration, PowerCalibration):
            calibration = PowerCalibration()
            try:
                self._coordinator.power_calibration = calibration
            except AttributeError:  # pragma: no cover - a coordinator that takes no attribute
                pass
        return calibration

    def _crankcase_heater(self) -> CrankcaseHeaterTracker:
        """Return the crankcase heater tracker shared by the sensors of this coordinator."""
        tracker = getattr(self._coordinator, "crankcase_heater", None)
        if not isinstance(tracker, CrankcaseHeaterTracker):
            tracker = CrankcaseHeaterTracker()
            try:
                self._coordinator.crankcase_heater = tracker
            except AttributeError:  # pragma: no cover - a coordinator that takes no attribute
                pass
        return tracker

    def _backup_heater(self) -> BackupHeaterTracker:
        """Return the backup heater tracker shared by the sensors of this coordinator."""
        tracker = getattr(self._coordinator, "backup_heater", None)
        if not isinstance(tracker, BackupHeaterTracker):
            tracker = BackupHeaterTracker()
            try:
                self._coordinator.backup_heater = tracker
            except AttributeError:  # pragma: no cover - a coordinator that takes no attribute
                pass
        return tracker

    @staticmethod
    def _backup_heater_reading(heating_status) -> tuple[bool, float | None, bool]:
        """Return (heater on, water outlet minus exchanger outlet in K or None, whether the probes can be compared).

        The boiler is left out: its heat is not electricity. While the tank is
        heated the water outlet is not in the flow, and tells nothing.
        """
        flags = status_flags(heating_status.get("systemStatus2Flags")) or 0
        heater_on = bool(flags & (1 << SYSTEM_STATUS_FLAG_BITS["space_heater_on"]))
        boiler_on = bool(flags & (1 << SYSTEM_STATUS_FLAG_BITS["boiler_on"]))
        outlet, exchanger = heating_status.get("waterOutletTemp"), heating_status.get("waterOutletHPTemp")
        numbers = all(isinstance(value, (int, float)) and not _is_missing_probe(value) for value in (outlet, exchanger))
        flowing = (heating_status.get("waterFlow") or 0) > 0
        if not numbers or not flowing or boiler_on or heating_status.get("operationStatus") == 8:
            return heater_on, None, False
        learnable = (heating_status.get("ouHz") or 0) > 0 and not heating_status.get("defrosting")
        return heater_on, outlet - exchanger, learnable

    def _backup_heater_power(self, heating_status) -> float:
        """Return the Watts of the space heating's backup heater, 0 while it is off or cannot be measured."""
        heater_on, gain, _learnable = self._backup_heater_reading(heating_status)
        if not heater_on or gain is None:
            return 0.0
        return self._backup_heater().watts(heating_status["waterFlow"] / 10.0)

    @property
    def extra_state_attributes(self):
        """Show the learnt correction factors: of the power on the consumption sensor, of the heat on the heat power."""
        if self._key == "heating_power":
            calibration = getattr(self.coordinator, "heat_calibration", None)
            return {"heat_calibration": calibration.as_attributes() if calibration is not None else {}}
        if self._key != "instant_consumption":
            return None
        return {
            "electricity_source": "meter" if self._meter_power_w() is not None else "estimate",
            "power_calibration": self._power_calibration().as_attributes(),
        }

    @staticmethod
    def _pump_power(heating_status, compressor_running: bool) -> float:
        """Return the Watts of the circulation pump, from the speed the unit reports.

        The pump runs while water flows, or while the compressor runs. Its
        speed is still reported after it stops, so the speed alone does not
        say that it runs.
        """
        if not ((heating_status.get("waterFlow") or 0) > 0 or compressor_running):
            return 0.0
        speed = heating_status.get("pumpSpeed")
        if not isinstance(speed, (int, float)) or speed <= 0:
            return 0.0
        return PUMP_MIN_POWER_W + (PUMP_MAX_POWER_W - PUMP_MIN_POWER_W) * (min(speed, 100) / 100.0) ** 2

    @staticmethod
    def _fan_power(heating_status) -> float:
        """Return the Watts of the outdoor fan while the compressor runs."""
        rpm = heating_status.get("fanRPM")
        if isinstance(rpm, (int, float)) and rpm >= 0:
            return FAN_MAX_POWER_W * min(1.0, rpm / FAN_MAX_RPM) ** 3
        # no speed reported: the fan stops during a defrost
        return 0.0 if heating_status.get("defrosting") else FAN_DEFAULT_POWER_W

    def observe_power_reading(self, heating_status) -> None:
        """Learn from a new reading of the unit: once per update of the coordinator.

        The crankcase heater's state follows the discharge temperature, the
        backup heater's power the temperatures around it, and the model's
        correction factor the reported current. The power
        itself is then a plain calculation, however many sensors ask for it.
        """
        terms = self._power_terms(heating_status)
        self._crankcase_heater().update(terms["hz"] > 0, terms["discharge_temperature"])
        self._backup_heater().update(*self._backup_heater_reading(heating_status))
        if terms["compressor_power"] is not None:
            base = terms["base_power"]
            self._power_calibration().learn(terms["hz"], terms["compressor_power"], terms["min_watts"] - base, terms["max_watts"] - base)

    def _power_terms(self, heating_status) -> dict:
        """Return the parts of the power model for a reading, changing nothing.

        ``compressor_power`` is the pressure model's uncorrected figure, or
        None when it cannot be used (a defrost, or no usable pressures).
        ``min_watts`` and ``max_watts`` are the range of the reported current.
        """
        hz = heating_status.get("ouHz", 0) or 0
        p_high = heating_status.get("ouDischargePress", 0) or 0
        p_low = heating_status.get("ouSuctionPress", 0) or 0
        t_discharge = _convert_unsigned_to_signed_byte(heating_status.get("ouDischargeTemperature"))
        current_amps = heating_status.get("ouCurrent", 0) or 0
        watts_per_amp = self._watts_per_amp(heating_status)

        # The pressure model needs both pressures and no defrost
        delta_p = p_high - p_low
        uses_pressures = not heating_status.get("defrosting") and p_low != SUCTION_PRESSURE_MISSING and delta_p > 0

        compressor_power = None
        if hz > 0 and uses_pressures:
            # A. RPM Saturation (>115 Hz)
            factor_rpm = 1.0 - (hz - 115) * 0.008 if hz > 115 else 1.0
            # B. Temperature Correction (>90°C)
            t = t_discharge or 0
            factor_temp = 1.0 - (t - 90) * 0.025 if t > 90 else 1.0
            compressor_power = COMPRESSOR_FACTOR * hz * delta_p * factor_rpm * factor_temp

        # Range the reported current allows. It is truncated to whole Amps: 6 A
        # means 6.0 to 6.99 A (1320 to 1538 W single phase). A single-phase unit
        # over-reads at low speed: there, with the pressure model, it only caps.
        single_phase = watts_per_amp == WATTS_PER_AMP_SINGLE_PHASE
        floor = hz >= CURRENT_FLOOR_MIN_HZ or not (single_phase and uses_pressures)
        return {
            "hz": hz,
            "discharge_temperature": t_discharge,
            "auxiliary_power": STANDBY_POWER_W + self._pump_power(heating_status, hz > 0) + self._backup_heater_power(heating_status),
            "base_power": OUTDOOR_ELECTRONICS_POWER_W + self._fan_power(heating_status),
            "compressor_power": compressor_power,
            "min_watts": current_amps * watts_per_amp if floor else 0.0,
            "max_watts": (current_amps + 0.99) * watts_per_amp,
        }

    def _calculate_complex_power(self, heating_status):
        """Calculate power using the complex physical model with guardrails.

        The outdoor unit (compressor, inverter, fan) is kept inside the range
        of its reported current. The pump, the controllers and the backup
        heater are fed apart from that current and are added on top. It only reads what
        observe_power_reading learnt: asking for it changes nothing.
        """
        terms = self._power_terms(heating_status)
        hz = terms["hz"]
        # Controllers, pump and backup heater: drawn whether or not the compressor runs
        auxiliary_power = terms["auxiliary_power"]

        # Compressor OFF (0 Hz): the auxiliary consumption, and the crankcase
        # heater during the part of its cycle it is heating
        if hz == 0:
            return round(auxiliary_power + (CRANKCASE_HEATER_POWER_W if self._crankcase_heater().heating else 0.0))

        base_power = terms["base_power"]
        min_watts, max_watts = terms["min_watts"], terms["max_watts"]
        if terms["compressor_power"] is None:
            # A defrost, by the unit's own flag, or no usable pressures
            # (crossed, or no suction sensor): the current's range carries it
            calculated_power = base_power + (hz * 15)
        else:
            calculated_power = base_power + terms["compressor_power"] * self._power_calibration().factor(hz)

        # 6. Guardrail System (Protection)
        outdoor_power = calculated_power

        if calculated_power < min_watts:
            # Error: Formula result too low, correct to minimum
            outdoor_power = min_watts
        elif calculated_power > max_watts:
            # Error: Formula result too high, correct to maximum
            outdoor_power = max_watts

        return round(outdoor_power + auxiliary_power)

    def _get_operation_status_text(self, operation_status):
        """Return a normalized operation status text."""
        if isinstance(operation_status, str):
            return operation_status
        return OPERATION_STATUS_MAP.get(operation_status, "")

    def _get_thermal_power_values(self, heating_status):
        """Return (heat in Watts, operation status, its text), corrected by what the unit's heat counter taught."""
        thermal_power, op_status, op_status_text, use, clean = self._measure_heat(heating_status)
        if thermal_power and clean:
            calibration = getattr(self.coordinator, "heat_calibration", None)
            if calibration is not None:
                thermal_power = round(thermal_power * calibration.factor(use), 2)
        return thermal_power, op_status, op_status_text

    def _calibration_reading(self, heating_status):
        """Return (heat in Watts as measured, use, whether the calibration may learn from it).

        Only readings with the compressor running teach the calibration: the
        unit's counter keeps rising while the compressor is stopped and the
        pump runs, with nothing to make that heat.
        """
        measured, _status, _text, use, clean = self._measure_heat(heating_status)
        return measured, use, clean and (heating_status.get("ouHz") or 0) > 0

    def _measure_heat(self, heating_status):
        """Return (heat in Watts, operation status, its text, use, clean) as the probes measure it, uncorrected.

        ``clean`` is True when the heat was measured at the use's own probe
        (the water outlet in space heating and cooling, the exchanger outlet
        for hot water), with no defrost, no backup heater or boiler, and no probe
        standing in for a missing one: the readings a correction applies to.
        """
        raw_flow = heating_status.get("waterFlow", 0)
        flow_rate = raw_flow / 10.0 if raw_flow else 0
        temp_in = heating_status.get("waterInletTemp", 0)
        op_status = heating_status.get("operationStatus")
        op_status_text = self._get_operation_status_text(op_status).lower()

        # The unit's water outlet, as its own heat figures do. The outlet of
        # the heat pump's exchanger instead while the tank is heated (the water
        # outlet is not in that flow), and while a backup heater or a boiler
        # runs, so their heat is not counted as the heat pump's. A probe the
        # unit does not send, or reports failed, gives way to the other one.
        flags = status_flags(heating_status.get("systemStatus2Flags")) or 0
        other_heat_source = any(flags & (1 << SYSTEM_STATUS_FLAG_BITS[flag]) for flag in OTHER_HEAT_SOURCE_FLAGS)
        probes = ("waterOutletTemp", "waterOutletHPTemp")
        if op_status == 8 or other_heat_source:
            probes = probes[::-1]
        temp_out = heating_status.get(probes[0])
        own_probe = not (temp_out is None or _is_missing_probe(temp_out))
        if not own_probe:
            if not self._outlet_probe_missing_logged:
                _LOGGER.debug("No %s temperature (%s): measuring the heat at %s", probes[0], temp_out, probes[1])
                self._outlet_probe_missing_logged = True
            temp_out = heating_status.get(probes[1], 0)

        use = _heat_use(op_status)
        # Without both probes there is no temperature difference to measure
        if _is_missing_probe(temp_in) or _is_missing_probe(temp_out):
            return 0, op_status, op_status_text, use, False

        is_cooling = "cooling thermostat on" in op_status_text
        is_heating = "heating thermostat on" in op_status_text or op_status in (6, 8)

        # The compressor also runs outside "thermostat on" (for example in
        # "heating thermostat off" while a circuit still calls for heat). The
        # heat it delivers then counts too, except in cooling or while defrosting.
        compressor_running = (heating_status.get("ouHz") or 0) > 0
        in_cooling_state = op_status in COOLING_OPERATION_STATUSES or "cooling" in op_status_text
        if compressor_running and not in_cooling_state:
            is_heating = True
        # A defrost takes heat from the water, whatever the status says
        if heating_status.get("defrosting"):
            is_heating = False

        if is_cooling:
            delta_t = temp_in - temp_out
        elif is_heating:
            delta_t = temp_out - temp_in
        else:
            delta_t = 0

        thermal_power = 0
        if delta_t > 0 and flow_rate >= 0.01:
            thermal_power = round(flow_rate * 1160 * delta_t, 2)

        clean = own_probe and not other_heat_source and not heating_status.get("defrosting")
        return thermal_power, op_status, op_status_text, use, clean

    @property
    def native_value(self):
        """Calculate and return the state."""
        heating_status = self._get_heating_status()
        if not heating_status:
            return 0

        # 1. Instant Consumption (Watts) - complex model with guardrails
        instant_consumption = self._calculate_complex_power(heating_status)

        if self._key == "instant_consumption":
            # what the user's meter measures, when it can tell
            metered = self._meter_power_w()
            if metered is not None:
                # the power sensor's reading as it is; a figure worked out from the energy, in whole Watts
                return metered if self.energy_meter_power else round(metered)
            return instant_consumption

        # 2. Heating / Thermal Power (Watts)
        heating_power, _, _ = self._get_thermal_power_values(heating_status)

        if self._key == "heating_power":
            return heating_power

        # 3. Instant COP: 0 while the compressor is stopped, else the heat over
        # the electricity of the last minutes. A single reading swings widely,
        # because the unit reports whole degrees.
        if self._key == "instant_cop":
            if (heating_status.get("ouHz") or 0) <= 0 or instant_consumption <= 0:
                return 0.0
            if self._cop_samples:
                self._drop_old_cop_samples(dt_util.now())
            if not self._cop_samples and not _compressor_drawing(heating_status):
                # starting up: no current drawn yet, the water still warm from before
                return 0.0
            if self._cop_samples and self.energy_meter:
                # the electricity the user's meter counted, when it has counted enough
                metered = self._metered_cop()
                if metered is not None:
                    return metered
            estimated = self._estimated_cop()
            if estimated is not None:
                return estimated
            return round(heating_power / instant_consumption, 2)

        return None


# Daily COPs, and the attributes that keep the totals they are worked out from
DAILY_COP_KEYS = ("daily_cop_hvac", "daily_cop_dhw")
ATTR_ELECTRICITY_KWH = "electricity_kwh"
ATTR_HEAT_KWH = "heat_kwh"
# with the heat CSNet records: the whole day's electricity, kept across restarts
ATTR_ELECTRICITY_TODAY_KWH = "electricity_today_kwh"
# with the automatic heat: the day's electricity at the start of each hour followed from its start
ATTR_ELECTRICITY_MARKS = "electricity_at_hour_start_kwh"


class CSNetHomeDailySensor(CSNetHomeCalculatedSensor, RestoreEntity):
    """Sensor for accumulated daily values (Energy, Daily COP) with reset.

    Introduced in PR #155 by davigar1391.
    Accumulates daily_consumption, daily_cop_hvac and daily_cop_dhw. Resets
    at local midnight and restores state after HA restarts via SensorState
    restoration.
    """

    # Where a daily COP's heat comes from: the integration's measure, or the heat CSNet recorded
    heat_source: str = HEAT_SOURCE_CALCULATED

    def __init__(
        self,
        coordinator: CSNetHomeCoordinator,
        device_data,
        common_data,
        description_or_key: SensorEntityDescription | str,
        device_class=None,
        unit=None,
        friendly_name=None,
    ):
        """Initialize the daily sensor."""
        super().__init__(
            coordinator,
            device_data,
            common_data,
            description_or_key,
            device_class=device_class,
            unit=unit,
            friendly_name=friendly_name,
        )
        self._state = 0.0
        # Dedicated accumulators for this instance
        self._energy_in = 0.0  # Input energy (Electricity)
        self._energy_out = 0.0  # Output energy (Heat)
        self._last_update_time = None
        # the meter's readings, to count what it measured since the last poll
        self._meter_readings = MeterReadings()
        self._electricity_source: str | None = None
        # With the heat CSNet records: the day's electricity at the start of
        # each hour, to go with the heat of the hours CSNet has recorded
        self._electricity_by_hour: dict[int, float] = {}
        self._csnet_figures: tuple[float, float, int] | None = None
        # The hour from which the electricity has been counted: 0 when it
        # covers the whole day, else the first hour whose start was seen
        self._counted_since_hour: int | None = None

    async def async_added_to_hass(self):
        """Restore state and set up initial values."""
        await super().async_added_to_hass()
        # Restore the last known state. We still use the legacy
        # ``async_get_last_state`` API because the current Home Assistant
        # release (2026.2) does not expose ``async_get_last_sensor_data``
        # on ``RestoreEntity``. The ``_attr_native_value`` cache is what
        # ``SensorEntity`` reads on the next ``native_value`` access.
        last_state = await self.async_get_last_state()
        # A total saved on an earlier day belongs to that day: start from zero
        saved_today = bool(last_state) and dt_util.as_local(last_state.last_updated).date() == dt_util.now().date()
        if last_state and saved_today and last_state.state not in (None, "unknown", "unavailable"):
            try:
                clean_state = str(last_state.state).replace(",", ".")
                self._state = float(clean_state)
            except (TypeError, ValueError):
                self._state = 0.0
            # A daily COP is a ratio of two totals: without them the day's
            # COP would start over from the readings after the restart
            if self._key in DAILY_COP_KEYS:
                attributes = getattr(last_state, "attributes", None) or {}
                try:
                    # with the heat CSNet records, electricity_kwh is that of the recorded hours only
                    self._energy_in = max(0.0, float(attributes.get(ATTR_ELECTRICITY_TODAY_KWH, attributes.get(ATTR_ELECTRICITY_KWH, 0.0))))
                    # an unknown heat (None) keeps the electricity
                    self._energy_out = max(0.0, float(attributes.get(ATTR_HEAT_KWH) or 0.0))
                    # the restored total holds the day's electricity since midnight
                    self._counted_since_hour = 0
                except (TypeError, ValueError):
                    self._energy_in = self._energy_out = 0.0
                if self.heat_source == HEAT_SOURCE_AUTO:
                    # the electricity at the start of each hour followed today, to divide hour by hour
                    marks = attributes.get(ATTR_ELECTRICITY_MARKS)
                    for hour, reading in (marks.items() if isinstance(marks, dict) else ()):
                        try:
                            self._electricity_by_hour[int(hour)] = max(0.0, float(reading))
                        except (TypeError, ValueError):
                            continue
        else:
            self._state = 0.0
        self._last_update_time = dt_util.now()

    @property
    def extra_state_attributes(self):
        """Show the day's totals a daily COP comes from, which are also kept across restarts."""
        source = self._electricity_source or ("meter" if self.energy_meter else "estimate")
        if self._key == "daily_consumption":
            return {"electricity_source": source}
        if self._key not in DAILY_COP_KEYS:
            return None
        if self.heat_source == HEAT_SOURCE_CSNET:
            heat, electricity, hours = self._csnet_figures or (None, None, None)
            return {
                ATTR_HEAT_KWH: round(heat, 4) if heat is not None else None,
                ATTR_ELECTRICITY_KWH: round(electricity, 4) if electricity is not None else None,
                "hours_recorded": hours,
                ATTR_ELECTRICITY_TODAY_KWH: round(self._energy_in, 4),
                "heat_source": HEAT_SOURCE_CSNET,
                "electricity_source": source,
            }
        if self.heat_source == HEAT_SOURCE_AUTO:
            heat, electricity = self._auto_figures(dt_util.now())
            return {
                # the heat and electricity of the hours divided: those followed from start to end, and the hour in progress
                ATTR_HEAT_KWH: round(heat, 4) if heat is not None else None,
                ATTR_ELECTRICITY_KWH: round(electricity, 4) if electricity is not None else None,
                # what is restored after a restart: the day's electricity, and its reading at the start of each hour followed
                ATTR_ELECTRICITY_TODAY_KWH: round(self._energy_in, 4),
                ATTR_ELECTRICITY_MARKS: {str(hour): round(reading, 4) for hour, reading in sorted(self._electricity_by_hour.items())},
                "heat_source": HEAT_SOURCE_AUTO,
                "electricity_source": source,
            }
        return {
            ATTR_ELECTRICITY_KWH: round(self._energy_in, 4),
            ATTR_HEAT_KWH: round(self._energy_out, 4),
            "heat_source": HEAT_SOURCE_CALCULATED,
            "electricity_source": source,
        }

    def _auto_figures(self, now) -> tuple[float | None, float | None]:
        """Return (heat, electricity) of this COP's uses, over the hours whose electricity was counted.

        The electricity of an hour is known when its start and its end were
        marked (the hour in progress: since its start). Hours Home Assistant
        did not follow from start to end, around a restart or an outage, are
        left out of both, so the day's heat from CSNet does not meet only part
        of the day's electricity. (None, None) before the first such hour, or
        without the counter.
        """
        counter = getattr(self.coordinator, "produced_energy", None)
        marks = self._electricity_by_hour
        if counter is None or not marks or not hasattr(counter, "heat_by_hour"):
            return None, None
        electricity_by_hour = {}
        for hour, reading in marks.items():
            if hour == now.hour:
                electricity_by_hour[hour] = self._energy_in - reading
            elif hour + 1 in marks:
                electricity_by_hour[hour] = marks[hour + 1] - reading
        if not electricity_by_hour:
            return None, None
        uses = ("spaceHeating", "spaceCooling") if self._key == "daily_cop_hvac" else ("dhw",)
        heat_by_hour = counter.heat_by_hour(now, electricity_by_hour, uses)
        return max(sum(heat_by_hour.values()), 0.0), max(sum(electricity_by_hour.values()), 0.0)

    @property
    def native_value(self):
        """Return the accumulated state."""
        return round(self._state, 2)

    def _update_from_csnet_heat(self, now) -> None:
        """Divide the heat CSNet recorded today by the electricity of the same hours.

        CSNet records the heat by full hours, a few minutes after each hour.
        Only the hours whose electricity was counted are divided: after a
        start in the middle of the day, from the first hour whose start was
        seen. Until an hour can be matched, the COP stays as it was.
        """
        from .server_energy import HEAT, energy_on_day, hours_complete_on_day  # pylint: disable=import-outside-toplevel

        energy = self.coordinator.get_server_energy()
        hours = hours_complete_on_day(energy, now.date())
        start = self._counted_since_hour
        if not hours or start is None or hours <= start:
            return
        electricity = self._electricity_by_hour.get(hours)
        if electricity is None:
            return
        electricity -= self._electricity_by_hour.get(start, 0.0) if start else 0.0
        uses = ("spaceHeating", "spaceCooling") if self._key == "daily_cop_hvac" else ("dhw",)
        figures = [energy_on_day(energy, now.date(), HEAT, use, before_hour=hours) for use in uses]
        if all(figure is None for figure in figures):
            return
        heat = sum(figure or 0.0 for figure in figures)
        if start:
            heat -= sum(energy_on_day(energy, now.date(), HEAT, use, before_hour=start) or 0.0 for use in uses)
        self._csnet_figures = (heat, electricity, hours)
        if electricity > 0.01:
            self._state = heat / electricity

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator to accumulate energy."""
        # Use local time for everything to match the midnight check
        now = dt_util.now()

        # Reset at midnight - Comparison is now safe (local vs local)
        if self._last_update_time and self._last_update_time.date() != now.date():
            self._state = 0.0
            self._energy_in = 0.0
            self._energy_out = 0.0
            self._electricity_by_hour = {}
            self._csnet_figures = None
            # counted since midnight from here on
            self._counted_since_hour = 0
        # a new hour began since the last poll: its start can be marked after this poll's energy
        new_hour = self._last_update_time is not None and (self._last_update_time.date(), self._last_update_time.hour) != (now.date(), now.hour)

        # A failed poll brings no new reading: do not add energy from old values
        if not poll_brought_readings(self.coordinator):
            self.async_write_ha_state()
            return

        # Calculate time difference in hours (for Watts to Watt-hours)
        if self._last_update_time:
            time_diff = time_between(self._last_update_time, now).total_seconds() / 3600.0
            # the readings went on without a gap: an hour that began since was followed from its start
            followed = time_diff <= self._max_integration_hours()
            # After an outage the last reading says nothing about the gap
            time_diff = min(time_diff, self._max_integration_hours())
        else:
            time_diff = 0
            followed = False

        self._last_update_time = now

        # Get instantaneous values using the parent logic
        heating_status = self._get_heating_status()
        if not heating_status:
            self.async_write_ha_state()
            return

        # Re-calculate instant values locally

        # 1. Use the complex model for Consumption Power
        power_consumption_w = self._calculate_complex_power(heating_status)

        # 2. Thermal Power Logic (With DHW Temp Switch)
        heating_power_w, op_status, op_status_text = self._get_thermal_power_values(heating_status)

        # Calculate incremental Energy (kWh) -> Watts * Hours / 1000
        energy_consumption_kwh = (power_consumption_w * time_diff) / 1000.0
        energy_heating_kwh = (heating_power_w * time_diff) / 1000.0

        # With a meter, the electricity is what it counted since the last poll
        if self.energy_meter:
            reading = self._meter_kwh()
            counted = self._meter_readings.take(now, reading)
            if counted is not None:
                energy_consumption_kwh = counted
                self._electricity_source = "meter"
            elif reading is None:
                self._electricity_source = "estimate"
            # the first reading, one after a reset or a wrong one only sets the
            # start: the estimate stands in for that interval, as for the heat

        if self._key == "daily_consumption":
            self._state += energy_consumption_kwh

        # Daily COPs
        elif self._key in DAILY_COP_KEYS:
            defrost_active = heating_status.get("defrosting") == 1

            should_accumulate = False

            if self._key == "daily_cop_hvac":
                # Accumulate if Heating (6) or Cooling
                # OR Defrosting is active (AND we are not explicitly in DHW mode)
                # Space heating states (demand off, thermostat off, thermostat on):
                # the compressor can run in all three, and only what it uses and
                # delivers is added (see the power check below).
                if (
                    op_status in (4, 5, 6)
                    or "heating thermostat on" in op_status_text
                    or "cooling thermostat on" in op_status_text
                    or (defrost_active and op_status not in (7, 8))
                ):
                    should_accumulate = True

            elif self._key == "daily_cop_dhw":
                # Accumulate if DHW (8)
                # OR Defrosting is active (AND we are not explicitly in Heating mode)
                # 7 is "DHW off": the compressor may still be finishing a DHW run
                if op_status in (7, 8) or (defrost_active and op_status not in (4, 5, 6)):
                    should_accumulate = True

            if should_accumulate:
                # Only in the matching mode. The standby and pump consumption
                # between compressor runs counts too, as a meter would count it.
                self._energy_in += energy_consumption_kwh
                self._energy_out += energy_heating_kwh

                # Calculate COP based on Accumulated totals
                if self.heat_source == HEAT_SOURCE_CALCULATED and self._energy_in > 0.01:
                    self._state = self._energy_out / self._energy_in
            # If no energy consumed yet, keep previous state or 0

            if self.heat_source in (HEAT_SOURCE_CSNET, HEAT_SOURCE_AUTO):
                # with the automatic heat, an hour that began during an outage is not divided
                if new_hour and (followed or self.heat_source == HEAT_SOURCE_CSNET):
                    self._electricity_by_hour[now.hour] = self._energy_in
                    if self._counted_since_hour is None:
                        self._counted_since_hour = now.hour
                if self.heat_source == HEAT_SOURCE_AUTO:
                    heat, electricity = self._auto_figures(now)
                    if heat is not None and electricity is not None and electricity > 0.01:
                        self._state = heat / electricity
                else:
                    self._update_from_csnet_heat(now)

        self.async_write_ha_state()


class CSNetHomeDeviceSensor(CoordinatorEntity, SensorEntity):
    """Representation of a device-level sensor (WiFi, connectivity) from CSNet Home."""

    def __init__(
        self,
        coordinator: CSNetHomeCoordinator,
        sensor_data,
        common_data,
        description_or_key: SensorEntityDescription | str,
        device_class=None,
        unit=None,
        friendly_name=None,
    ):
        """Initialize the device sensor."""
        super().__init__(coordinator)
        description = _coerce_description(
            description_or_key,
            device_class=device_class,
            unit=unit,
            friendly_name=friendly_name,
        )
        _apply_description_attrs(self, description)
        self._coordinator = coordinator
        self._sensor_data = sensor_data
        self._common_data = common_data
        self._key = description.key
        self._device_id = sensor_data.get("device_id")
        self._room_id = sensor_data.get("room_id")
        self._zone_id = sensor_data.get("zone_id")
        self._zone_key = zone_key(sensor_data)
        self._name = _name_for(
            f"{sensor_data['device_name']}",
            description.name or description.key,
        )
        _LOGGER.debug("Configuring Device Sensor %s", self._name)

    def _device_status(self) -> dict:
        """Return this device's entry of common_data["device_status"].

        The entity is created with that entry itself and, after the first
        coordinator update, holds the whole common_data dict: accept both, so
        the values are there from the start instead of after the first poll.
        """
        common_data = self._common_data or {}
        if "device_status" in common_data:
            return common_data["device_status"].get(self._device_id) or {}
        return common_data

    @property
    def native_value(self):
        """Return the current state of the sensor."""
        device_status = self._device_status()

        if not device_status:
            return None

        if self._key == "wifi_signal":
            # Return RSSI value (WiFi signal strength in dBm)
            return device_status.get("rssi")

        if self._key == "connectivity":
            # Calculate connectivity status based on lastComm timestamp
            # Device is considered offline if last communication was > 10 minutes ago
            last_comm = device_status.get("lastComm")
            current_time = device_status.get("currentTimeMillis")

            if last_comm is None or current_time is None:
                return STATE_OFF  # Unknown status = offline

            # Calculate time difference in milliseconds
            time_diff_ms = current_time - last_comm
            # Convert to minutes
            time_diff_minutes = time_diff_ms / 1000 / 60

            # Online if last communication was within 10 minutes
            return STATE_ON if time_diff_minutes <= 10 else STATE_OFF

        if self._key == "last_communication":
            # Return last communication as a timezone-aware datetime object
            # (the SensorEntity timestamp device class requires datetime, not
            # stringified ISO 8601).
            last_comm = device_status.get("lastComm")
            if last_comm is None:
                return None

            # Convert from milliseconds to seconds and create datetime
            timestamp_seconds = last_comm / 1000
            return datetime.fromtimestamp(timestamp_seconds, tz=timezone.utc)

        return None

    @callback
    def _handle_coordinator_update(self) -> None:
        """Update sensor with latest data from coordinator."""
        # Update sensor_data reference
        sensor_data = self._coordinator.get_sensor_data_by_id(self._device_id, self._room_id, self._zone_id)

        # Update common_data reference
        self._common_data = self._coordinator.get_common_data()

        if sensor_data:
            self._sensor_data = sensor_data
            self.async_write_ha_state()

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        device_status = self._device_status()
        device_name = self._sensor_data["device_name"]
        room_name = self._sensor_data.get("room_name", "Unknown")
        controller_name = device_status.get("name", "Unknown")

        return DeviceInfo(
            name=f"{device_name}-{room_name}",
            manufacturer="Hitachi",
            model=f"{controller_name} Remote Controller",
            sw_version=firmware_version(device_status.get("firmware")),
            identifiers={(DOMAIN, zone_device_identifier(self._sensor_data))},
        )

    @property
    def name(self) -> str:
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return f"{DOMAIN}-zone-{self._zone_key}-{self._key}"


def _number_or_zero(value) -> float:
    """Return value when it is a number, else 0 (to sort records missing it last)."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    return 0


class CSNetHomeAlarmHistorySensor(CoordinatorEntity, SensorEntity):
    """Sensor showing alarm history from installation alarms API."""

    def __init__(self, coordinator: CSNetHomeCoordinator, common_data):
        """Initialize the alarm history sensor."""
        super().__init__(coordinator)
        self._coordinator = coordinator
        self._common_data = common_data
        self._name = "Alarm History"

    @property
    def native_value(self):
        """Return the number of alarms in history."""
        alarms_data = self._coordinator.get_installation_alarms_data()
        if not alarms_data:
            return 0

        # Count alarms in the data
        # Check both "alarms" (original implementation) and "data" (user reported API change)
        alarms = alarms_data.get("data")
        if alarms is None:
            alarms = alarms_data.get("alarms", [])
        return len(alarms)

    @property
    def extra_state_attributes(self):
        """Return alarm history details as attributes."""
        alarms_data = self._coordinator.get_installation_alarms_data()
        if not alarms_data:
            return {}

        # Check both keys
        alarms = alarms_data.get("data")
        if alarms is None:
            alarms = alarms_data.get("alarms", [])

        # The 10 most recent alarms: CSNet lists them oldest first
        dated = [alarm for alarm in alarms if isinstance(alarm, dict)]
        dated.sort(key=lambda alarm: (_number_or_zero(alarm.get("createdAt")), _number_or_zero(alarm.get("id"))), reverse=True)
        recent_alarms = dated[:10]

        # Format alarm history for display
        alarm_list = []
        describe = getattr(self._coordinator, "describe_installation_alarm", None)
        still_active = getattr(self._coordinator, "installation_alarm_active", None)

        for alarm in recent_alarms:
            details = describe(alarm) if callable(describe) else None
            details = details if isinstance(details, AlarmDetails) else None
            # CSNet never fills in the end date: whether the unit still reports it tells
            active = still_active(alarm) if callable(still_active) else None
            if not isinstance(active, bool):
                active = alarm.get("recoveredAtString") == ALARM_NOT_RECOVERED
            alarm_entry = {
                "id": alarm.get("id"),
                "code": alarm.get("code"),
                "code_display": details.code_display if details else None,
                "description": details.description if details else None,
                "origin": details.origin if details else None,
                "troubleshooting_urls": list(details.troubleshooting_urls) if details else [],
                "timestamp": alarm.get("createdAtString"),
                "recovered": alarm.get("recoveredAtString"),
                "active": active,
                "device": alarm.get("unitId"),
            }
            alarm_list.append(alarm_entry)

        return {
            "recent_alarms": alarm_list,
            "total_alarms": len(alarms),
            "last_updated": alarms_data.get("timestamp"),
        }

    @callback
    def _handle_coordinator_update(self) -> None:
        """Update sensor with latest data from coordinator."""
        self._common_data = self._coordinator.get_common_data()
        self.async_write_ha_state()

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        return DeviceInfo(
            name="Installation Alarms",
            manufacturer="Hitachi",
            model="CSNet Home Installation",
            identifiers={(DOMAIN, "installation_alarms")},
        )

    @property
    def name(self) -> str:
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return f"{DOMAIN}-installation-alarm-history"


class CSNetHomeAlarmStatisticsSensor(CoordinatorEntity, SensorEntity):
    """Sensor showing alarm statistics."""

    _STATISTIC_FRIENDLY = {
        "total_alarm_count": "Total Alarms",
        "active_alarm_count": "Active Alarms",
        "alarm_by_origin": "Alarms by Origin",
    }

    def __init__(
        self,
        coordinator: CSNetHomeCoordinator,
        common_data,
        statistic_type: str,
        friendly_name: str | None = None,
    ):
        """Initialize the alarm statistics sensor."""
        super().__init__(coordinator)
        self._coordinator = coordinator
        self._common_data = common_data
        self._statistic_type = statistic_type
        # ``friendly_name`` is kept for backward compatibility with the legacy
        # 4-arg signature but the canonical name is derived from the
        # statistic type.
        self._name = friendly_name or self._STATISTIC_FRIENDLY.get(statistic_type, statistic_type)

    @property
    def native_value(self):
        """Return the statistic value."""
        sensors = self._coordinator.get_sensors_data()

        if self._statistic_type == "total_alarm_count":
            # Count all sensors that have ever had an alarm (alarm_code != 0)
            # This is the current active alarm count
            return sum(1 for sensor in sensors if sensor.get("alarm_code") and sensor.get("alarm_code") != 0)

        if self._statistic_type == "active_alarm_count":
            # Count currently active alarms
            return sum(1 for sensor in sensors if sensor.get("alarm_code") and sensor.get("alarm_code") != 0)

        if self._statistic_type == "alarm_by_origin":
            # Count alarms by origin
            origins = [
                sensor.get("alarm_origin") for sensor in sensors if sensor.get("alarm_code") and sensor.get("alarm_code") != 0 and sensor.get("alarm_origin")
            ]
            if not origins:
                return 0
            # Return count of most common origin
            origin_counts = Counter(origins)
            return origin_counts.most_common(1)[0][1] if origin_counts else 0

        return 0

    @property
    def extra_state_attributes(self):
        """Return detailed statistics as attributes."""
        sensors = self._coordinator.get_sensors_data()
        active_alarms = [sensor for sensor in sensors if sensor.get("alarm_code") and sensor.get("alarm_code") != 0]

        if self._statistic_type == "total_alarm_count":
            return {
                "active_devices": [
                    {
                        "device": sensor.get("device_name"),
                        "room": sensor.get("room_name"),
                        "code": sensor.get("alarm_code"),
                        "formatted_code": sensor.get("alarm_code_formatted"),
                    }
                    for sensor in active_alarms
                ]
            }

        if self._statistic_type == "active_alarm_count":
            return {"devices_with_alarms": [f"{sensor.get('device_name')} - {sensor.get('room_name')}" for sensor in active_alarms]}

        if self._statistic_type == "alarm_by_origin":
            origins = [sensor.get("alarm_origin") for sensor in active_alarms if sensor.get("alarm_origin")]
            origin_counts = Counter(origins)
            return {
                "origin_distribution": dict(origin_counts),
                "most_common_origin": (origin_counts.most_common(1)[0][0] if origin_counts else None),
            }

        return {}

    @callback
    def _handle_coordinator_update(self) -> None:
        """Update sensor with latest data from coordinator."""
        self._common_data = self._coordinator.get_common_data()
        self.async_write_ha_state()

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        return DeviceInfo(
            name="Alarm Statistics",
            manufacturer="Hitachi",
            model="CSNet Home Statistics",
            identifiers={(DOMAIN, "alarm_statistics")},
        )

    @property
    def name(self) -> str:
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return f"{DOMAIN}-{self._statistic_type}"


class CSNetHomeCompressorSensor(CoordinatorEntity, SensorEntity):
    """Representation of a compressor/outdoor unit sensor from CSNet Home."""

    _attr_has_entity_name = True

    _SENSOR_MAPPING = {
        # Primary Compressor Sensors
        "compressor_frequency": {"key": "ouHz"},
        "compressor_current": {"key": "ouCurrent"},
        "compressor_capacity": {"key": "unitCapacity"},
        # Compressor Temperatures
        "discharge_temperature": {
            "key": "ouDischargeTemperature",
            "transform": _convert_unsigned_to_signed_byte,
        },
        "evaporator_temperature": {
            "key": "ouEvapTemperature",
            "transform": _convert_unsigned_to_signed_byte,
        },
        "outdoor_ambient_temperature": {
            "key": "ouAmbientTemperature",
            "transform": _convert_unsigned_to_signed_byte,
        },
        # Compressor Pressures
        "discharge_pressure": {"key": "ouDischargePress"},
        "suction_pressure": {"key": "ouSuctionPress", "invalid": SUCTION_PRESSURE_ABSENT},
        "suction_pressure_correction": {"key": "ouSuctionPressCorrection"},
        # Expansion Valve and Control
        "expansion_valve_opening": {"key": "evi"},
        "ou_evo_1": {"key": "ouEvo1", "invalid": [255, -1]},
        "outdoor_fan_rpm": {"key": "fanRPM", "invalid": -1},
        # Outdoor Unit Information
        "operation_status": {
            "key": "operationStatus",
            "map": OPERATION_STATUS_MAP,
        },
        "system_status_flags": {
            "key": "systemStatus2Flags",
            # negative once bit 15 is set: shown as the 16 bits it stands for (issue #329)
            "transform": lambda x: f"0x{status_flags(x):04X}" if status_flags(x) is not None else None,
        },
        "ou_code": {
            "key": "ouCode",
            "map": {
                0: "Unknown",
                1: "RAS-1",
                2: "RAS-2",
                3: "Yutaki",
                4: "RAD",
            },
            "default_map": lambda x: f"Code {x}",
        },
        "ou_capacity_code": {"key": "ouCapacityCode"},
        "ou_pcb_software": {"key": "ouPcbSoft", "invalid": -1},
        # Secondary Cycle Sensors
        "secondary_discharge_temp": {
            "key": "dischargeTemp",
            "source": "second_cycle",
            "transform": _convert_unsigned_to_signed_byte,
        },
        "secondary_suction_temp": {
            "key": "suctionTemp",
            "source": "second_cycle",
            "transform": _convert_unsigned_to_signed_byte,
        },
        "secondary_discharge_pressure": {
            "key": "dischargePressure",
            "source": "second_cycle",
            "invalid": 127,
        },
        "secondary_suction_pressure": {
            "key": "suctionPressure",
            "source": "second_cycle",
            "invalid": 127,
        },
        "secondary_compressor_frequency": {
            "key": "compressorFreq",
            "source": "second_cycle",
        },
        "secondary_expansion_valve": {
            "key": "expansionValve",
            "source": "second_cycle",
            "invalid": 255,
        },
        "secondary_compressor_current": {
            "key": "compressorCurrent",
            "source": "second_cycle",
        },
        "secondary_current": {
            "key": "secondaryCurrent",
            "source": "second_cycle",
        },
        "secondary_superheat": {
            "key": "teSH",
            "source": "second_cycle",
        },
        "secondary_stop_code": {
            "key": "stopCode",
            "source": "second_cycle",
            "transform": lambda x: x if x != 0 else "Running",
        },
        "secondary_retry_code": {
            "key": "retryCode",
            "source": "second_cycle",
            "transform": lambda x: x if x != 0 else "Normal",
        },
    }

    def __init__(
        self,
        coordinator: CSNetHomeCoordinator,
        device_data,
        common_data,
        description_or_key: SensorEntityDescription | str,
        device_class=None,
        unit=None,
        friendly_name=None,
    ):
        """Initialize the compressor sensor."""
        super().__init__(coordinator)
        description = _coerce_description(
            description_or_key,
            device_class=device_class,
            unit=unit,
            friendly_name=friendly_name,
        )
        _apply_description_attrs(self, description)
        self._coordinator = coordinator
        self._device_data = device_data
        self._common_data = common_data
        self._key = description.key
        _LOGGER.debug("Configuring Compressor Sensor %s", self._key)

    def _get_heating_status(self):
        """Get heatingStatus from installation devices data."""
        installation_data = self._coordinator.get_installation_devices_data()
        return _get_heating_status_from_installation_data(installation_data)

    def _get_second_cycle(self):
        """Get secondCycle from installation devices data."""
        installation_data = self._coordinator.get_installation_devices_data()
        if not isinstance(installation_data, dict):
            return None
        data_array = installation_data.get("data", [])
        if isinstance(data_array, list) and len(data_array) > 0:
            first_device = data_array[0]
            if isinstance(first_device, dict):
                indoors_array = first_device.get("indoors", [])
                if isinstance(indoors_array, list) and len(indoors_array) > 0:
                    first_indoors = indoors_array[0]
                    if isinstance(first_indoors, dict):
                        return first_indoors.get("secondCycle", {})
        return None

    @property
    def native_value(self):
        """Return the current state of the sensor."""
        mapping = self._SENSOR_MAPPING.get(self._key)
        if not mapping:
            return None

        # Determine source
        source = mapping.get("source", "heating_status")
        if source == "heating_status":
            data = self._get_heating_status()
        elif source == "second_cycle":
            data = self._get_second_cycle()
        else:
            return None

        if not data:
            return None

        # Get raw value
        value = data.get(mapping["key"])

        # Check for invalid values
        invalid = mapping.get("invalid")
        if invalid is not None:
            if isinstance(invalid, list):
                if value in invalid:
                    return None
            elif value == invalid:
                return None

        # Check for None (unless transform handles it, but safer here generally)
        # Note: _convert_unsigned_to_signed_byte handles None.
        # But for maps, we need a value.
        if value is None:
            # Some transforms might handle None (like the lambda for flags)
            # but generally None means no data.
            # Let's let transform handle it if present, otherwise return None.
            if "transform" not in mapping:
                return None

        # Apply mapping
        if "map" in mapping:
            map_dict = mapping["map"]
            default_map = mapping.get("default_map")
            if default_map:
                return map_dict.get(value, default_map(value))
            return map_dict.get(value, f"Unknown ({value})")

        # Apply transformation
        if "transform" in mapping:
            value = mapping["transform"](value)

        if self._key in NO_SENSOR_TEMPERATURE_KEYS and _is_missing_probe(value):
            return None

        return value

    @property
    def extra_state_attributes(self):
        """Return additional attributes for certain sensors."""
        if self._key == "system_status_flags":
            heating_status = self._get_heating_status()
            if heating_status:
                raw_flags = heating_status.get("systemStatus2Flags")
                flags = status_flags(raw_flags) or 0
                config_bits = heating_status.get("systemConfigBits") or 0
                attrs = {
                    "raw_value": raw_flags if raw_flags is not None else 0,
                    "hex_value": f"0x{flags:04X}",
                }
                # What is running, from the status flags
                attrs.update({name: bool(flags & (1 << bit)) for name, bit in SYSTEM_STATUS_FLAG_BITS.items()})
                # How the system is configured: these bits live in systemConfigBits,
                # not in the status flags they used to be read from
                attrs.update(
                    {
                        "cascade_slave": bool(config_bits & 0x1000),
                        "fan_coil_mode": bool(config_bits & 0x2000),
                        "c1_thermostat": bool(config_bits & 0x40),
                        "c2_thermostat": bool(config_bits & 0x80),
                    }
                )
                return attrs

        if self._key == "operation_status":
            heating_status = self._get_heating_status()
            if heating_status:
                raw_value = heating_status.get("operationStatus")
                return {
                    "raw_value": raw_value,
                    "status_text": OPERATION_STATUS_MAP.get(raw_value, f"Unknown ({raw_value})"),
                    "defrosting": bool(heating_status.get("defrosting", 0)),
                }

        return None

    @callback
    def _handle_coordinator_update(self) -> None:
        """Update sensor with latest data from coordinator."""
        self.async_write_ha_state()

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        heating_status = self._get_heating_status()
        ou_model = "Unknown"
        ou_software = "Unknown"

        if heating_status:
            ou_code = heating_status.get("ouCode", 0)
            ou_code_map = {
                0: "Unknown",
                1: "RAS-1",
                2: "RAS-2",
                3: "Yutaki",
                4: "RAD",
            }
            ou_model = ou_code_map.get(ou_code, f"Code {ou_code}")

            ou_pcb = heating_status.get("ouPcbSoft", -1)
            # CSNet may send null (or a non-number) here: only format a real version
            if isinstance(ou_pcb, int) and not isinstance(ou_pcb, bool) and ou_pcb != -1:
                ou_software = f"0x{ou_pcb:04X}"

        return DeviceInfo(
            name=unit_device_name(self._coordinator, f"{self._device_data['device_name']} {self._device_data['room_name']}"),
            manufacturer="Hitachi",
            model=f"{ou_model} Outdoor Unit",
            sw_version=ou_software,
            identifiers={
                (
                    DOMAIN,
                    f"{self._device_data['device_name']}-{self._device_data['room_name']}{unit_suffix(self._coordinator)}",
                )
            },
        )

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return f"{DOMAIN}-compressor-{self._key}{unit_suffix(self._coordinator)}"
