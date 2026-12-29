# Compressor and Outdoor Unit Sensors

## Overview

The CSNet Home integration monitors your heat pump's compressor and outdoor unit through a dedicated device with up to 28 sensors (17 for the primary cycle, 11 for the secondary cycle). Only the ones your unit has are created: most units have no second cycle, and some have no suction pressure sensor. They let you track the real-time performance and health of the refrigerant cycle.

The sensors are created when the CSNet installation devices data is available, and read the `heatingStatus` (primary cycle) and `secondCycle` (secondary cycle) blocks of the first indoor unit.

## Device Structure

All compressor-related sensors are grouped under a dedicated device:

- **Device Name**: `Compressor Outdoor Unit`
- **Manufacturer**: Hitachi
- **Model**: `{type} Outdoor Unit`, where the type comes from the outdoor unit code (`RAS-1`, `RAS-2`, `Yutaki`, `RAD`, or `Unknown`)
- **Software version**: outdoor unit PCB software, shown in hex

Entity IDs follow the pattern `sensor.compressor_outdoor_unit_{sensor_name}`, for example `sensor.compressor_outdoor_unit_compressor_frequency`.

## Primary Compressor Sensors

### Operational Metrics

| Sensor | Description | Unit |
|--------|-------------|------|
| **Compressor Frequency** | Current operating frequency of the compressor (`ouHz`) | Hz |
| **Compressor Current** | Electrical current draw (`ouCurrent`) | A |
| **Compressor Capacity** | The unit's running total of the heat it produced (`unitCapacity`), in whole kWh, starting over after 249; see Heat from the unit's counter in the sensors reference | - |
| **Operation Status** | Current operational state, as text | - |

**Operation Status** values: `Off`, `Cooling Demand Off`, `Cooling Thermostat Off`, `Cooling Thermostat On`, `Heating Demand Off`, `Heating Thermostat Off`, `Heating Thermostat On`, `Domestic Hot Water Off`, `Domestic Hot Water On`, `Swimming Pool Off`, `Swimming Pool On`, `Alarm` (unknown codes show as `Unknown (n)`). Its attributes are `raw_value`, `status_text` and `defrosting`.

### Temperature Sensors

| Sensor | Description | Unit |
|--------|-------------|------|
| **Discharge Temperature** | Temperature of refrigerant leaving the compressor | °C |
| **Evaporator Temperature** | Temperature at the evaporator | °C |
| **Outdoor Ambient Temperature** | Outside air temperature measured at the outdoor unit | °C |

These three values are sent by the API as unsigned bytes; the integration converts them so that sub-zero temperatures are shown correctly.

### Pressure Sensors

| Sensor | Description | Unit |
|--------|-------------|------|
| **Discharge Pressure** | High-side refrigerant pressure | bar |
| **Suction Pressure** | Low-side refrigerant pressure | bar |
| **Suction Pressure Correction** | Correction value reported by the unit | - |

### Control & Valve Sensors

| Sensor | Description | Unit |
|--------|-------------|------|
| **Expansion Valve Opening (EVI)** | Electronic expansion valve position (`evi`) | % |
| **Expansion Valve Opening (EVO)** | Outdoor expansion valve position (`ouEvo1`) | % |
| **Outdoor Fan RPM** | Speed of the outdoor unit fan | RPM |

### System Information

| Sensor | Description | Values |
|--------|-------------|--------|
| **System Status Flags** | Bitfield of system status (`systemStatus2Flags`) | Hex string, with decoded attributes |
| **Outdoor Unit Code** | Type of outdoor unit | `Unknown`, `RAS-1`, `RAS-2`, `Yutaki`, `RAD`, or `Code n` |
| **Outdoor Unit Capacity Code** | Capacity identifier | Numeric code |
| **Outdoor Unit PCB Software** | Software version of the outdoor unit PCB | Numeric value (the device info shows it in hex) |

## Secondary Cycle Sensors

For systems with a second refrigerant cycle, additional sensors read the `secondCycle` data:

| Sensor | Description | Unit |
|--------|-------------|------|
| **Secondary Discharge Temperature** | Secondary cycle discharge temperature | °C |
| **Secondary Suction Temperature** | Secondary cycle suction temperature | °C |
| **Secondary Discharge Pressure** | Secondary cycle high pressure | bar |
| **Secondary Suction Pressure** | Secondary cycle low pressure | bar |
| **Secondary Compressor Frequency** | Secondary compressor speed | Hz |
| **Secondary Compressor Current** | Secondary compressor current draw | A |
| **Secondary Current** | Additional current measurement | A |
| **Secondary Expansion Valve** | Secondary expansion valve position | - |
| **Secondary Superheat** | Superheat value (`teSH`) | - |
| **Secondary Stop Code** | Secondary cycle stop reason (`Running` when 0) | Code |
| **Secondary Retry Code** | Secondary cycle retry status (`Normal` when 0) | Code |

## Using the Sensors

### Performance Monitoring

Monitor your heat pump by tracking:

- **Compressor Frequency** vs **Outdoor Ambient Temperature** - how hard the compressor works for the conditions
- **Discharge Temperature** - should stay within the manufacturer's operating range
- **Compressor Current** - electrical load of the compressor

For estimated power, energy and COP, use the calculated sensors described in [Energy and Performance Sensors](wiki/Sensors-Reference.md#energy-and-performance-sensors). Without an electricity meter, Electricity power (Instant Consumption on older installations) is derived from these compressor readings.

### Diagnostic Use

Signs worth investigating:

- **High Discharge Temperature** for long periods
- **Abnormal Pressures** compared with the manufacturer's specifications
- **Operation Status** stuck in unusual states
- **Frequent defrost** (see the `defrosting` attribute of Operation Status)

### Home Automation Examples

```yaml
# Alert on high discharge temperature
automation:
  - alias: "Heat Pump High Discharge Warning"
    trigger:
      - platform: numeric_state
        entity_id: sensor.compressor_outdoor_unit_discharge_temperature
        above: 80
        for:
          minutes: 5
    action:
      - service: notify.mobile_app
        data:
          message: "Heat pump discharge temperature is high: {{ states('sensor.compressor_outdoor_unit_discharge_temperature') }}°C"

# Track compressor starts
automation:
  - alias: "Log Compressor Runtime"
    trigger:
      - platform: state
        entity_id: sensor.compressor_outdoor_unit_compressor_frequency
        from: "0"
    action:
      - service: logbook.log
        data:
          name: "Compressor Started"
          message: "Compressor frequency: {{ states('sensor.compressor_outdoor_unit_compressor_frequency') }} Hz"
```

## System Status Flags Decoder

The **System Status Flags** sensor provides decoded attributes:

- `raw_value`: `systemStatus2Flags` as sent, in decimal
- `hex_value`: the same in hexadecimal

What is running, from `systemStatus2Flags`:

| Attribute | Bit |
|-----------|-----|
| `water_pump_1`, `water_pump_2`, `water_pump_3` | 2, 3, 4 |
| `compressor_on` | 5 |
| `boiler_on` | 6 |
| `dhw_heater_on` | 7 |
| `space_heater_on` | 8 |
| `smart_function_input` | 9 |
| `forced_off` | 10 |
| `dhw_recirculation` | 11 |
| `c1_demand`, `c2_demand` | 13, 14 |

The same flags have their own binary sensors: see [What the Unit Runs Now](wiki/Sensors-Reference.md#what-the-unit-runs-now).

How the system is configured, from another field, `systemConfigBits`:

- `cascade_slave`: `0x1000`
- `fan_coil_mode`: `0x2000`
- `c1_thermostat`: `0x40`
- `c2_thermostat`: `0x80`

## Data Availability

### Primary Cycle

Primary cycle sensors are populated from `heatingStatus`. Some values only change while the compressor is running.

### Secondary Cycle

Secondary cycle sensors are created only on a Yutaki S80, the model with a second (R134a) cycle, or when the unit reports a real second-cycle pressure (anything but `127`). The entities older versions created on other units are removed.

## Technical Notes

### Pressure Units

Pressure values are shown in **bar**. To convert:

- **bar to PSI**: multiply by 14.5038
- **bar to kPa**: multiply by 100

### Invalid Values

Some sensors treat specific raw values as "not available" and report no value instead:

| Sensor | Ignored values |
|--------|----------------|
| Expansion Valve Opening (EVO) | `255`, `-1` |
| Outdoor Fan RPM | `-1` |
| Outdoor Unit PCB Software | `-1` |
| Suction Pressure / Suction Pressure Correction | `128` when constant: no suction pressure sensor, the entities are not created |
| Secondary Discharge / Suction Pressure | `127` |
| Secondary Expansion Valve | `255` |

## Troubleshooting

### Sensors Show "Unknown" or "Unavailable"

- Wait for at least one full refresh cycle
- Check that the System Controller sensors are reporting (same data source)
- Some sensors only change when the system is actively heating/cooling

### No Secondary Cycle Sensors

- This is normal: only units with a second refrigerant cycle, such as the Yutaki S80, get them

### Pressure Values Seem Wrong

- Compare with the values shown by the unit's own service menu or the manufacturer's specifications for your model
- Report a mismatch on [GitHub Issues](https://github.com/mmornati/home-assistant-csnet-home/issues) with a debug log
