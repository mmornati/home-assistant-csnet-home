# Sensors Reference

Complete reference of all sensors provided by the CSNet Home (unofficial, for Hitachi) integration.

## Overview

The integration creates numerous sensors to monitor your Hitachi heat pump system. Sensors are organized into several categories:

- **Zone Sensors** - Per-zone temperature and status
- **Device Sensors** - WiFi and connectivity, and the connection of Home Assistant to CSNet Manager
- **Water System Sensors** - Hydraulic system and DHW tank monitoring
- **Environmental Sensors** - Outdoor and weather data
- **System Status Sensors** - Equipment operation status
- **What the Unit Runs Now** - Binary sensors for the compressor, the pumps, the demands and the hot water
- **Monitoring Sensors** - Signs of trouble that last
- **Equipment Sensors** - Readings only some units have: eco offset, fan coils, R290, cascade
- **Configuration Sensors** - System configuration details
- **OTC Sensors** - Outdoor Temperature Compensation settings
- **Energy and Performance Sensors** - Power, energy and COP, from your meter or estimated
- **Compressor / Outdoor Unit Sensors** - Refrigerant cycle telemetry (see [Compressor Sensors](../COMPRESSOR_SENSORS.md))
- **Alarm Sensors** - Alarm monitoring and history

!!! note "Entity IDs"
    Home Assistant builds entity IDs from the entity name, which comes from your CSNet Manager device and room names. The IDs on this page are patterns: `{device}` is the CSNet device name (often `Remote`) and `{zone}` is the room/zone name. Examples such as `sensor.remote_living_room_current_temperature` are placeholders. If you renamed an entity, or it was created by an older version, your ID may differ — check **Settings → Devices & Services → Entities**.

    Since Home Assistant 2026.4, the zone and device sensors of a new installation also start with the name of their device: `sensor.remote_living_room_remote_living_room_current_temperature`, `sensor.remote_living_room_remote_wifi_signal`. The alarm sensors are written here with that prefix; installations from before keep the short IDs, such as `sensor.alarm_history` and `sensor.total_alarms`.

The integration also creates **number** entities for the fixed water temperature of water circuits; they are described in [Climate Control](Climate-Control.md#number-entities-for-fixed-water-temperature).

---

## Zone Sensors

Created for **each zone/thermostat** in your system.

### Current Temperature
**Entity**: `sensor.{device}_{zone}_current_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: The actual measured temperature in the zone  
**Update Frequency**: Every scan interval (default: 60s)

**Example**: `sensor.remote_living_room_current_temperature`

**Usage in Automations**:
```yaml
trigger:
  - platform: numeric_state
    entity_id: sensor.remote_living_room_current_temperature
    below: 18
action:
  - service: climate.turn_on
    target:
      entity_id: climate.remote_living_room
```

### Target/Setting Temperature
**Entity**: `sensor.{device}_{zone}_setting_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: The target temperature setpoint  
**Update Frequency**: Every scan interval

**Example**: `sensor.remote_living_room_setting_temperature`

### Operating Mode
**Entity**: `sensor.{device}_{zone}_mode`  
**Values**: `heat`, `cool`, `off`  
**Device Class**: `enum`  
**Description**: Current operating mode of the zone

**Possible Values**:
- `heat` - Heating mode
- `cool` - Cooling mode  
- `off` - System off

### On/Off Status
**Entity**: `sensor.{device}_{zone}_on_off`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Whether the zone is powered on or off

### Doing Boost
**Entity**: `sensor.{device}_{zone}_doingboost`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Indicates if boost mode is active

**Note**: Primarily used for DHW water heater

### Alarm Code
**Entity**: `sensor.{device}_{zone}_alarm_code`  
**Values**: Numeric code (0 = no alarm)  
**Device Class**: `enum`  
**Description**: Current alarm code if any alarm is active

**Values**:
- `0` - No alarm
- `>0` - Alarm code (see alarm code reference)

### Alarm Active
**Entity**: `sensor.{device}_{zone}_alarm_active`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: `on` when the zone's alarm code is non-zero

**Usage**:
```yaml
trigger:
  - platform: state
    entity_id: sensor.remote_living_room_alarm_active
    to: "on"
action:
  - service: notify.mobile_app
    data:
      message: "Alarm detected: {{ state_attr('climate.remote_living_room', 'alarm_code') }}"
```

### Alarm Message
**Entity**: `sensor.{device}_{zone}_alarm_message`  
**Values**: What the alarm means, or unknown without alarm  
**Device Class**: `enum`  
**Description**: The text CSNet Manager gives the alarm code, in the integration's language. *See Service Manual* when CSNet has no text for the code. See [Alarm Codes](Alarm-Codes.md).

**Attributes**:
```yaml
alarm_code: "18"           # as the unit shows it
origin: "Indoor Unit"
check_points: null         # what to check, when CSNet Manager has it
troubleshooting_urls:      # Hitachi service manual pages (images on CSNet Manager)
  - https://www.csnetmanager.com/images/troubleshooting/yutaki/GB/YUTAKI_18.jpg
```

### Alarm Code Formatted
**Entity**: `sensor.{device}_{zone}_alarm_code_formatted`  
**Values**: Formatted code string  
**Device Class**: `enum`  
**Description**: The alarm code as the unit and CSNet Manager show it. Codes that carry a letter are sent BCD-encoded by CSNet and decoded the way CSNet Manager does (for example `3E`); others are shown in decimal. `0` means no alarm.

### Alarm Origin
**Entity**: `sensor.{device}_{zone}_alarm_origin`  
**Values**: Origin description  
**Device Class**: `enum`  
**Description**: Component the alarm comes from, translated into the configured language (for example indoor unit, outdoor unit, compressor, inverter, refrigerant cycle, communication). Filled for Yutaki units, empty for other units and without alarm.

### Unit Type
**Entity**: `sensor.{device}_{zone}_unit_type`  
**Values**: System type identifier  
**Device Class**: `enum`  
**Description**: Type of unit derived from the zone type:

| Value | Zone |
|-------|------|
| `water_heater` | DHW (zone 3) |
| `swimming_pool` | Swimming pool (zone 4) |
| `yutaki` | C1 water circuit (zone 5) |
| `standard` | Everything else |

---

## Device Sensors

Monitor WiFi and connectivity for each device. These sensors are named after the CSNet device only (not the zone).

!!! note
    Device sensors are created once per zone, so a device with several zones gets several identical sensors, which Home Assistant suffixes `_2`, `_3`, and so on, or tells apart by the name of the zone's device on recent versions. You can disable the duplicates.

### WiFi Signal
**Entity**: `sensor.{device}_wifi_signal`  
**Unit**: dBm  
**Device Class**: `signal_strength`  
**Description**: WiFi signal strength in decibels-milliwatts

**Interpretation**:
- `-30 to -50 dBm` - Excellent
- `-50 to -60 dBm` - Good
- `-60 to -70 dBm` - Fair
- `-70+ dBm` - Poor

**Example**: `sensor.remote_wifi_signal`

### Connectivity
**Entity**: `sensor.{device}_connectivity`  
**Values**: `on` (online), `off` (offline)  
**Device Class**: `enum`  
**Description**: `on` if the device's last communication with CSNet Manager is at most 10 minutes old

**Usage**:
```yaml
trigger:
  - platform: state
    entity_id: sensor.remote_connectivity
    to: "off"
    for: "00:05:00"
action:
  - service: notify.mobile_app
    data:
      message: "Device offline for 5 minutes"
```

### Last Communication
**Entity**: `sensor.{device}_last_communication`  
**Device Class**: `timestamp`  
**Description**: Timestamp (UTC) of the device's last communication with CSNet Manager

### CSNet Manager Connection
**Entity**: `binary_sensor.system_controller_csnet_manager_connection` (diagnostic)  
**Values**: `on` (connected), `off` (the last poll failed)  
**Device Class**: `connectivity`  
**Description**: Whether the last poll of CSNet Manager by Home Assistant brought the readings. The sensors above say whether the **unit** talks to CSNet; this one says whether **Home Assistant** does. It stays available when the polls fail, so it says why the other entities are unavailable. The other entities keep their last readings through one or two failed polls in a row and turn unavailable at the third, so this sensor can be `off` while they still show values.

**Attributes**:

| Attribute | What it is |
|-----------|------------|
| `problem` | What went wrong with the last poll (see below), empty when it worked |
| `failed_request` | The request that met the problem: `elements`, `login`, `installation devices`… |
| `detail` | The error as received, for example `HTTP 503` or `TimeoutError` |
| `last_success` / `last_failure` | When the last poll worked, and when one last failed |
| `failed_polls_in_a_row` | Failed polls since the last one that worked |
| `failed_polls_today` | Failed polls since midnight |
| `response_time` | Seconds CSNet took to answer the last good poll |

**Problems**, and on which side they usually are:

| `problem` | What happened | Usually |
|-----------|---------------|---------|
| `timeout` | No answer in time (30 seconds for the readings, 10 for a sign-in) | Either side: CSNet slow, or the connection from Home Assistant |
| `dns` | The name `www.csnetmanager.com` could not be looked up | This side: DNS or internet down |
| `no_connection` | No connection could be opened | This side (internet down), or CSNet down |
| `connection_lost` | The connection closed before the answer | Either side |
| `http_error` | CSNet answered with an error status (`detail` says which) | CSNet |
| `error_answer` | CSNet answered, but without the readings | CSNet |
| `unreadable_answer` | CSNet's answer could not be read | CSNet |
| `login_failed` / `login_rejected` | Signing in failed / the credentials were refused | CSNet / your credentials |
| `login_waiting` | Waiting before signing in again after a failed login | – |
| `no_data` | No readings, without a known reason | – |

**Usage**: one failed poll now and then is normal; notify when it lasts.
```yaml
trigger:
  - platform: state
    entity_id: binary_sensor.system_controller_csnet_manager_connection
    to: "off"
    for: "00:10:00"
action:
  - service: notify.mobile_app
    data:
      message: >
        CSNet Manager unreachable for 10 minutes:
        {{ state_attr('binary_sensor.system_controller_csnet_manager_connection', 'problem') }}
```

---

## Water System Sensors

Monitor hydraulic system operation (installation-wide). These sensors belong to the **System-Controller** device and are named `System Controller …`.

!!! note "Several units on one account"
    Each unit has its own sensors: readings, compressor, energy and COP, what it runs now, and monitoring. The **main unit** is the one with the lowest id in CSNet Manager when the integration first saw them; its sensors keep the names on this page. Those of another unit are on devices with its CSNet name, such as **System-Controller Annex** and **Compressor Outdoor Unit Annex**: `sensor.system_controller_annex_pump_speed`.

    - Another unit only gets the sensors for what it has: no circuit 2 or hot water sensor without that circuit or tank, and no water pressure when it has no pressure sensor.
    - Heat, estimated electricity and COP are those of each unit. Exception: with an **electricity meter** in the settings, the main unit's CSNet heat stays that of all units, because the meter may count them all. The other units then have their own heat and estimate.
    - Set how the outdoor unit of each other unit is powered under **Configure → Power supply of the other units**: the electricity estimate needs it.
    - The heating curve sensors, the fixed water temperature entities and the dashboard cards show one unit only.
    - If the main unit leaves the account for good, another unit does not take its place: remove the integration and add it again to make it the main one.
    - Units in cascade work as one, and keep a single set of sensors.

### Pump Speed
**Entity**: `sensor.system_controller_pump_speed`  
**Unit**: % (0-100)  
**Description**: Current water pump speed as percentage

**Example**: `sensor.system_controller_pump_speed`

### Water Flow
**Entity**: `sensor.system_controller_water_flow`  
**Unit**: m³/h (cubic meters per hour)  
**Description**: Water flow rate through the system

**Note**: Value is automatically divided by 10 from API response

### In Water Temperature
**Entity**: `sensor.system_controller_in_water_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Water inlet temperature (return from heating circuits)

### Out Water Temperature
**Entity**: `sensor.system_controller_out_water_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Water outlet temperature (supply to heating circuits)

### External Tank Temperature
**Entity**: `sensor.system_controller_external_tank_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Temperature reported by the third water outlet probe (`waterOutlet3Temp`, TWO3), typically an external tank

### Circuit 2 Water Temperature
**Entity**: `sensor.system_controller_circuit_2_water_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Supply temperature of the mixed second circuit, after the mixing valve (`waterOutlet2Temp`, THMwo2). Use it with the Mix Valve Position sensor to check that the mixing valve holds the circuit 2 water law. Shows no value on units without a second-circuit sensor.

### Heat Exchanger Water Outlet Temperature
**Entity**: `sensor.system_controller_heat_exchanger_water_outlet_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Water temperature at the heat pump's heat exchanger outlet (`waterOutletHPTemp`). The [Heat power](#heat-power) calculation uses it while the unit heats the DHW tank (the normal outlet is not in that flow), and while a backup heater or a boiler runs.

!!! note
    The DHW tank's own temperature is the `current_temperature` of the water heater entity (read from `tempDHW`). See [Water Heater Control](Water-Heater-Control.md).

### Set Water Temperature
**Entity**: `sensor.system_controller_set_water_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Target water temperature setpoint

**Usage**:
```yaml
trigger:
  - platform: template
    value_template: >
      {{ states('sensor.system_controller_out_water_temperature') | float - 
         states('sensor.system_controller_set_water_temperature') | float > 5 }}
```

### Water Pressure
**Entity**: `sensor.system_controller_water_pressure`  
**Unit**: bar  
**Device Class**: `pressure`  
**Description**: System water pressure

**Normal Range**: 1.0 - 2.5 bar  
**Note**: The raw API value is in fiftieths of a bar (104 = 2.08 bar), the same scale the CSNet app uses. Release 2.11.2 briefly divided it by 100, which halved the reading (issue #228). Some units without an electronic pressure sensor report a constant value that does not follow the gauge: if the sensor never changes, trust the gauge on the unit.

### Gas Temperature
**Entity**: `sensor.system_controller_gas_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Refrigerant gas temperature

### Liquid Temperature
**Entity**: `sensor.system_controller_liquid_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Refrigerant liquid temperature

---

## Environmental Sensors

Monitor outdoor conditions and weather.

### Outdoor Temperature
**Entity**: `sensor.system_controller_outdoor_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Current outdoor ambient temperature from heat pump sensor

**Also known as**: External temperature

### Outdoor Average Temperature
**Entity**: `sensor.system_controller_outdoor_average_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Average outdoor temperature as reported by the unit (`outdoorAmbientAverageTemp`)

### Weather Temperature
**Entity**: `sensor.system_controller_weather_temperature`  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Temperature from CSNet Manager weather service (cloud-based)

**Comparison**:
```yaml
sensor:
  - platform: template
    sensors:
      temperature_difference:
        value_template: >
          {{ (states('sensor.system_controller_outdoor_temperature') | float - 
              states('sensor.system_controller_weather_temperature') | float) | round(1) }}
        unit_of_measurement: "°C"
```

---

## System Status Sensors

Monitor equipment operation.

### Defrost
**Entity**: `binary_sensor.system_controller_defrost`  
**Values**: on / off  
**Description**: Indicates if a defrost cycle is active

**Note**: Heat pump enters defrost periodically in heating mode when outdoor coil ices up. The former `sensor.system_controller_defrost` (an `on`/`off` enum sensor) repeated this binary sensor and is removed: use the binary sensor in automations and cards.

### Mix Valve Position
**Entity**: `sensor.system_controller_mix_valve_position`  
**Unit**: % (0-100)  
**Description**: Mixing valve opening percentage

**Purpose**: Mixes return water with supply to achieve target temperature

### Central Control Enabled
**Entity**: `sensor.system_controller_central_control_enabled`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Indicates if central control is properly configured

**Requirements for "On"**:
- Central config ≥ 3 (Total Control), OR
- LCD software version ≥ 0x0222 for non-S80 models

The state is `unknown` until CSNet reports the unit's central config, and while it reports an LCD software of 0 (it does for a poll or two now and then). While it is `off`, a repair is raised in Home Assistant: see [Commands Are Ignored](Troubleshooting.md#commands-are-ignored-central-control-not-set-to-total).

### Unit Model
**Entity**: `sensor.system_controller_unit_model`  
**Values**: Model name  
**Device Class**: `enum`  
**Description**: Heat pump model type

**Possible Values**:
- `Yutaki S` - Standard model (code 0)
- `Yutaki SC` - Comfort model (code 1)
- `Yutaki S80` - 80°C model (code 2)
- `Yutaki M` - Monobloc (code 3)
- `Yutaki SC Lite` - Lite version (code 4)
- `Yutampo` - Regional model (code 5)

### LCD Software Version
**Entity**: `sensor.system_controller_lcd_software_version`  
**Values**: Version in hex format  
**Description**: LCD controller software version

**Example Value**: `0x0222`

### Central Config
**Entity**: `sensor.system_controller_central_config`  
**Values**: Configuration description  
**Device Class**: `enum`  
**Description**: Central control configuration level

**Possible Values**:
- `Unit Only ⚠️` - Basic control (0)
- `RT Only ⚠️` - Remote only (1)
- `Unit & RT ⚠️` - Combined (2)
- `Total Control` - Full control (3)
- `Total Control+` - Enhanced (4)

**Note**: ⚠️ indicates insufficient control level

---

## What the Unit Runs Now

Binary sensors of the **System-Controller** device, read from the unit's status on every poll. Each is created only when the unit reports the value, and the ones of a circuit or of the hot water only when the installation has that circuit or a tank.

| Entity | On when |
|--------|---------|
| `binary_sensor.system_controller_compressor` | The unit reports the compressor running |
| `binary_sensor.system_controller_water_pump_1`, `_2`, `_3` | The unit reports that water pump running |
| `binary_sensor.system_controller_circuit_1_demand`, `..._circuit_2_demand` | The circuit asks for heating or cooling |
| `binary_sensor.system_controller_dhw_production` | The heat pump is heating the hot water tank |
| `binary_sensor.system_controller_dhw_electric_heater` | The tank's electric heater runs |
| `binary_sensor.system_controller_dhw_recirculation` | The hot water recirculation runs |
| `binary_sensor.system_controller_dhw_anti_legionella` | An anti-legionella cycle is running |
| `binary_sensor.system_controller_backup_heater` | The backup electric heater of the circuits runs (disabled by default) |
| `binary_sensor.system_controller_boiler` | The boiler runs (disabled by default) |
| `binary_sensor.system_controller_smart_function_input` | The smart function input is active (disabled by default) |
| `binary_sensor.system_controller_forced_off` | The unit is forced off (disabled by default) |

[Defrost](#defrost) belongs to the same group.

The four sensors disabled by default are for equipment an installer may not have fitted, which the unit does not announce. Enable them in **Settings → Devices & Services → Entities** if you have it.

!!! note
    Some models do not keep these flags up to date: a Yutaki S2 leaves the compressor and pump flags on while it idles. To know whether the compressor runs, `sensor.compressor_outdoor_unit_compressor_frequency` above 0 is the safer test.

---

## Monitoring Sensors

Binary sensors of the unit's device (diagnostic, device class `problem`) that turn `on` when the readings show a sign of trouble that lasts, and `off` once it is over. They read what the integration already polls: nothing is asked of CSNet or sent to the unit. Use them in an automation to be told, for example when the water pressure falls.

| Entity | On when | For how long first |
|--------|---------|--------------------|
| `binary_sensor.system_controller_water_pressure_low` | The water pressure is under the lowest pressure (1 bar) | 5 minutes |
| `binary_sensor.system_controller_water_pressure_falling` | The pressure fell by 0.2 bar or more within 3 hours, compared with readings at a return water temperature within 3 °C (a possible leak) | 10 minutes |
| `binary_sensor.system_controller_water_pressure_high` | The water pressure is over the highest pressure (2.5 bar) | 10 minutes |
| `binary_sensor.system_controller_water_circulation` | The compressor runs with a water flow under the lowest flow (0.3 m³/h) | 5 minutes |
| `binary_sensor.system_controller_no_heat_produced` | The compressor runs, outside defrosting and cooling, with less than 1 °C between the outgoing and the return water | 45 minutes |
| `binary_sensor.system_controller_slow_heating` | The compressor runs for the circuits and the outgoing water stays more than 5 °C under its target | 2 hours |
| `binary_sensor.system_controller_short_cycling` | The compressor started more than 6 times within an hour | at once |

While a sensor is `on`, its attributes give the values that tell the problem (`pressure`, `limit`, `drop`, `flow`, `delta`, `starts`…) and `since`, when it was raised.

**Thresholds**: the pressures, the flow and the number of starts are set in the integration's **Configure** menu, under **Heat pump monitoring**. The defaults suit most installations, but the right pressure depends on yours: check the gauge and what your installer recommends. To stop one check, disable its entity.

**Good to know**:

- A sensor is created once the unit has reported the readings its check needs, so a unit without a water flow reading has no circulation sensor.
- A unit without a pressure sensor reports a placeholder instead of a pressure (see [Water Pressure](#water-pressure)). Values above 4 bar are ignored, but a placeholder under that can still create the three pressure sensors: disable them if the water pressure sensor does not follow your gauge.
- Nothing is judged while the unit's gateway is silent (see [Connectivity](#connectivity)): CSNet then repeats old values.
- The problems are not kept through a restart of Home Assistant or a reload of the integration: one that still goes on is raised again after its delay.
- These checks are hints drawn from a reading every minute, not a diagnosis, and they do not replace the unit's own alarms.

The checks were ported from the monitoring of the Homey app [homey-csnet](https://github.com/Volfieldd/homey-csnet) by Volfieldd, and adjusted to the recorded samples of real units.

---

## Configuration Sensors

System configuration details.

### Fan Coil Compatible
**Entity**: `sensor.system_controller_fan_coil_compatible`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Indicates if system supports fan coil control

**Determined by**: `systemConfigBits & 0x2000`

### C1 Thermostat Present
**Entity**: `sensor.system_controller_c1_thermostat_present`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Indicates if C1 circuit thermostat is installed

**Determined by**: `systemConfigBits & 0x40`

### C2 Thermostat Present
**Entity**: `sensor.system_controller_c2_thermostat_present`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Indicates if C2 circuit thermostat is installed

**Determined by**: `systemConfigBits & 0x80`

### Cascade Slave Mode
**Entity**: `sensor.system_controller_cascade_slave_mode`  
**Values**: `on`, `off`  
**Device Class**: `enum`  
**Description**: Indicates if system is in cascade slave configuration

**Determined by**: `systemConfigBits & 0x1000`

**Note**: Used in multi-unit cascade systems

---

## Equipment Sensors

Sensors of the **System-Controller** device, created only when the unit reports the value and has the circuit or the equipment.

| Entity | Unit | What it is | Created for |
|--------|------|------------|-------------|
| `sensor.system_controller_circuit_1_eco_offset_heating`, `..._circuit_2_...` | °C | How many degrees the eco mode takes off the setpoint in heating, as set on the unit | Each circuit |
| `sensor.system_controller_indoor_board_software` | – | Software version of the indoor unit's board, in hex | All units |
| `sensor.system_controller_dhw_mode` | – | How the tank is heated: `economic`, `standard` or `high_demand` | Units with a hot water tank |
| `sensor.system_controller_dhw_anti_legionella_temperature` | °C | Temperature of the anti-legionella cycle | Units with a hot water tank |
| `sensor.system_controller_circuit_1_fan_speed_actual`, `..._circuit_2_...` | – | The speed the fan really runs at: `off`, `low`, `medium` or `high`. The climate entity shows the speed asked for | Units set up for fan coils |
| `sensor.system_controller_primary_water_flow` | m³/h | Flow of the primary water circuit | R290 units |
| `sensor.system_controller_cascade_units_enabled`, `..._working`, `..._required` | – | Number of units of the cascade that are enabled, running now, and needed now | Units in a cascade |

---

## OTC Sensors

Outdoor Temperature Compensation configuration.

### OTC Heating Type C1
**Entity**: `sensor.system_controller_otc_heating_type_c1`  
**Values**: OTC type name  
**Device Class**: `enum`  
**Description**: OTC type for C1 circuit heating

**Possible Values**:
- `None` (0) - No OTC
- `Points` (1) - Point-based curve
- `Gradient` (2) - Gradient-based
- `Fixed` (3) - Fixed temperature

### OTC Cooling Type C1
**Entity**: `sensor.system_controller_otc_cooling_type_c1`  
**Values**: OTC type name  
**Device Class**: `enum`  
**Description**: OTC type for C1 circuit cooling

**Possible Values**:
- `None` (0) - No OTC
- `Points` (1) - Point-based curve
- `Fixed` (2) - Fixed temperature

When a circuit's OTC type is `Fixed`, a fixed water temperature number entity is created for it. See [Fixed Water Temperature Control](Climate-Control.md#fixed-water-temperature-control-water-circuits-only).

### OTC Heating Type C2
**Entity**: `sensor.system_controller_otc_heating_type_c2`  
**Values**: OTC type name  
**Device Class**: `enum`  
**Description**: OTC type for C2 circuit heating

### OTC Cooling Type C2
**Entity**: `sensor.system_controller_otc_cooling_type_c2`  
**Values**: OTC type name  
**Device Class**: `enum`  
**Description**: OTC type for C2 circuit cooling

**What is OTC?**
Outdoor Temperature Compensation automatically adjusts water temperature based on outdoor conditions for optimal efficiency and comfort.

### Heating Curve Water Temperature C1 / C2
**Entity**: `sensor.system_controller_circuit_1_heating_curve_water_temperature` (and `circuit_2`)  
**Unit**: °C  
**Device Class**: `temperature`  
**Description**: Water temperature the circuit's heating curve asks for at the unit's average outdoor temperature, computed from the curve values you enter in the integration options (**Configure**). Created only for circuits on a Points or Gradient curve whose values you entered; unavailable when the unit's curve type changes.

**Attributes**: `curve_type`, `outdoor_temperature`, `curve` (`[outdoor, water]` pairs to draw it), `vertex_offset`, the minimum and maximum water temperature when the unit reports them, and the values you entered. See [Heating Curve Values](Advanced-Features.md#heating-curve-values-water-law).

---

## Energy and Performance Sensors

Installation-wide sensors on the **System-Controller** device. The CSNet API does not report power, so the integration **estimates** the electricity from the unit's telemetry on every poll.

With an electricity meter chosen in the integration's settings (Reconfigure → Electricity meter of the heat pump), every sensor that depends on the electricity uses that meter instead. Each of them names the source it used in its `electricity_source` attribute: `meter` or `estimate`. While the meter has no reading, the estimate stands in.

The electricity power comes from the power sensor chosen in the settings (Power sensor of the heat pump) or, without one, from the power sensor of the meter's own device. With a three-phase meter that has a power sensor per phase but no total, choose a sensor that adds up the phases: otherwise the power is that of one phase only.

The heat produced comes from the source chosen in the settings (Heat produced): the heat **CSNet** Manager records for the unit (the default), the integration's own measure, **calculated** from the heat power, or **automatic**. The heat sensors and every daily or period COP use it, and show it in their `heat_source` attribute: `csnet`, `calculated` or `auto`. A unit CSNet has answered for without any heat on record uses the calculated heat. The heat power and the instant COP are always calculated: CSNet records heat by the hour only.

Every sensor is named the same way: what it is (*Electricity*, *Heat*, *COP*), the period, then where it comes from in brackets: *(metered)* or *(estimated)* for the electricity and the COPs, *(csnet)*, *(calculated)* or *(auto)* for the heat. The unique IDs did not change with these names, so existing installations keep their entity IDs and history.

| Sensor | Entity (pattern, new installation) | Unit | What it is |
|--------|------------------------------------|------|------------|
| Electricity power (metered / estimated) | `sensor.system_controller_electricity_power_metered` | W | Electrical input now |
| Electricity today (metered / estimated) | `sensor.system_controller_electricity_today_metered` | kWh | Electricity since midnight; the one for the Energy dashboard |
| Electricity yesterday / this month (metered / estimated) | `sensor.system_controller_electricity_this_month_metered`, … | kWh | Electricity of yesterday and of the month, once a whole day or month has been counted |
| Heat power (calculated) | `sensor.system_controller_heat_power_calculated` | W | Thermal output now (heating **or** cooling) |
| Heat today / yesterday / this month (csnet / calculated / auto) | `sensor.system_controller_heat_today_csnet`, … | kWh | Heat produced in the period |
| Heat today space heating / space cooling / hot water / pool (csnet / calculated / auto) | `sensor.system_controller_heat_today_hot_water_csnet`, … | kWh | Today's heat by use, when there are several |
| COP instant (metered / estimated) | `sensor.system_controller_cop_instant_metered` | – | Heat ÷ electricity of the last 15 minutes of the compressor run |
| COP today heating/cooling (metered / estimated) | `sensor.system_controller_cop_today_heating_cooling_metered` | – | Today's COP for space heating and cooling |
| COP today hot water (metered / estimated) | `sensor.system_controller_cop_today_hot_water_metered` | – | Today's COP for DHW production |
| COP today / yesterday / this month / last month (metered / estimated) | `sensor.system_controller_cop_today_metered`, … | – | Heat produced ÷ electricity of the same period. One set: metered with a meter, estimated without |

Without a meter, the electricity of yesterday and of the month is the integration's estimate, kept as a running total across restarts. Units with a pulse meter used to show CSNet's electricity there; *Electricity consumed today*, which repeated Electricity today, is removed.

### Electricity power

With a meter, the power it measures: the power sensor chosen in the settings (Power sensor of the heat pump), else the power sensor on the same device as the meter (for example `…_total_active_power` next to `…_total_active_energy`), shown as that sensor reports it, decimals included, and read at each update of the integration (once a minute by default). While that sensor has no reading, for example when the meter restarts, its last value stands in for up to 2 minutes before the estimate does. A meter without a power sensor gives what it counted over the last 10 minutes instead, once its readings span 2 minutes, in whole Watts.

Without a meter, the estimate, the sum of these parts:

- **Outdoor unit**, while the compressor runs: estimated as 1.0 W per Hz and per bar of pressure difference (with corrections above 115 Hz and above 90 °C of discharge temperature), plus 35 W for its electronics, plus the outdoor fan (up to 90 W, following its speed; 40 W when the unit does not report it). Without a usable pressure difference (a defrost, crossed pressures, or a suction pressure of 128 from a unit without that sensor) the compressor is taken as 15 W per Hz. The result is clamped to the range given by the reported compressor current (current × 220 W up to (current + 0.99) × 220 W in single phase: the mains voltage times the power factor, fitted on a metered Yutaki S 2.0; about 658 W per A in three phase). On a single-phase unit using the pressure model, below 40 Hz the current only caps the estimate: at its minimum speed a Yutaki S 2.0 reports 2 A for under 400 W. Three-phase units, and units without the pressure model, keep the current as a floor at every speed.
- **Auxiliary consumption**, which that current does not feed: 15 W for the controllers at all times, and the circulation pump while water flows.
- **Crankcase heater**, 30 W while it heats the stopped compressor.
- **Backup heater** of the space heating, while the unit reports it on (the Backup heater binary sensor): see [below](#backup-heater-in-the-estimate).

| Part | Estimate |
|------|----------|
| Controllers (standby) | 15 W, always |
| Crankcase (oil) heater | 30 W while the discharge temperature of the stopped compressor climbs, 0 W while it falls |
| Circulation pump | Up to 47 W with the square of Pump Speed, while water flows or the compressor runs |
| Backup heater | The heat it adds to the water, up to 9 kW, while the unit reports it on |
| Outdoor fan | Up to 90 W at 900 rpm, with the cube of Outdoor Fan RPM; 40 W when the unit reports no speed, 0 W during a defrost |

#### Self-calibration

The unit reports its current in whole Amps, truncated: 6 A means 6.0 to 6.99 A. Whenever the model's figure for the compressor falls outside that range, the model is wrong in a known direction, and a correction factor moves 5 % of the way towards the range. Over a few hours of running the model fits your unit, and the estimate lands inside the range instead of being cut to its edge.

- One factor per 20 Hz band of compressor frequency, each starting at 1.0 and kept between 0.6 and 1.6.
- The factors are kept across restarts and shown in the `power_calibration` attribute of Electricity power.
- Nothing is learnt during a defrost or without a usable pressure difference, which use a separate estimate (35 W + fan + 15 W per Hz). A defrost is taken from the unit's own defrost flag.
- The learning happens once per update of the integration, whatever number of sensors show the power.

With the compressor stopped the sensor shows 15 W, or 45 W while the crankcase heater is on, and more while the pump runs. The tank's electric heater is not counted.

The crankcase heater runs in cycles: the discharge temperature of the stopped compressor climbs a few degrees while it heats and falls back while it rests. The integration follows the direction of that temperature. Right after a compressor run the heater is not counted until the temperature climbs again, and after a restart of Home Assistant it is counted until the temperature first moves.

#### Backup heater in the estimate

The backup heater warms the water between the heat pump's exchanger and the water outlet, and turns practically all its electricity into heat. While the unit reports it on, the estimate adds:

water flow (m³/h) × 1163 × (Water Outlet Temperature − Heat Exchanger Water Outlet Temperature), in watts.

- The unit reports whole degrees, and one degree is about 2 kW at 1.7 m³/h: the difference is averaged over the last 10 readings. The first minutes of a run are coarse.
- The two probes can differ by themselves, by about 1 °C on some units. That offset is learnt while the unit heats with the heater off, and starts again after a restart of Home Assistant.
- Nothing is added when one of the two probes is missing, while the tank is heated, or while a boiler runs.
- As with a meter that includes the heater, the COPs that use the estimate go down while it runs: its electricity counts, while the calculated heat stays the heat pump's alone.
- With an electricity meter, nothing changes: the meter is used.

### Heat power

Thermal power = water flow (m³/h) × 1160 × ΔT, in watts.

| Operation status | ΔT used | Outlet temperature used |
|------------------|---------|-------------------------|
| Heating Thermostat On (6) | outlet − inlet | Water Outlet Temperature |
| Domestic Hot Water On (8) | outlet − inlet | Heat Exchanger Water Outlet Temperature |
| Cooling Thermostat On (3) | inlet − outlet | Water Outlet Temperature |
| Anything else | – | Output is 0 |

The unit's water outlet is used, as the unit's own heat figures are. The outlet of the heat pump's exchanger is used instead while the tank is heated, and while the unit reports a backup heater or a boiler running (the Backup heater and Boiler binary sensors), so their heat is not counted as the heat pump's. A probe the unit does not send, or reports failed, gives way to the other one.

The unit reports whole degrees. With the usual ΔT of 2 to 5 °C, half a degree is 10 to 25 % of the heat, so treat the heat power, and every COP built on it, as an estimate.

**Calibration against the unit's heat counter.** The unit also counts the heat it produced itself, in whole kWh (`unitCapacity`, the counter its own controller shows). Between two steps of that counter the unit made a known number of kWh; the integration compares it with what it measured over the same time, and learns the ratio for this unit. The measured heat is then multiplied by it, with nothing to set:

- One factor for space heating and one for cooling (both measured at the water outlet), and one for hot water (at the exchanger outlet).
- A window counts once the counter has risen by 3 kWh in space heating or cooling, or 2 kWh for hot water, with the compressor running all of it, in one use, with no defrost, no backup heater or boiler, no probe standing in for another and no reading missing. Other windows are left out.
- Only windows with the compressor running count because the counter keeps rising while the compressor is stopped and the pump runs: 20 to 40 kWh a day on a unit that cycles, with nothing to make that heat. While the compressor runs, the counter and the measured heat agree to within a few percent.
- The first fifty windows are averaged; after that each one moves the factor by 2 % of the way. This keeps the factor steady against whole-degree rounding noise, though catching up after a physical change (such as a replaced or moved probe) takes about 50 windows. The factor stays between 0.6 and 1.6, and is kept across restarts.
- It applies to the heat power, the instant COP, and the calculated heat and COPs. The `heat_calibration` attribute of the heat power shows each factor and the number of windows behind it.

A unit without that counter keeps the heat as measured.

When the first windows are learnt, the heat power, the instant COP, the daily COPs and the calculated heat step by the factor at once, so history graphs show a step at that moment. Values recorded before are not changed.

Output is also 0 when ΔT is not positive or the flow is below 0.01 m³/h.

### Heat produced

The heat of today, yesterday and this month, and today's heat split by use (space heating, space cooling, hot water, pool) when the unit has more than one. With **CSNet** as the source, it is what CSNet Manager recorded, by full hours: an hour appears a few minutes after it ends. With **calculated** as the source, the heat power is added up as it is produced, and each reading goes to the use of the operation status at that moment:

| Operation status | Use |
|------------------|-----|
| Cooling (1, 2, 3) | Space cooling |
| Domestic hot water (7, 8) | Hot water |
| Swimming pool (9, 10) | Pool |
| Anything else (space heating, defrost) | Space heating |

The calculated heat is split by the uses CSNet has recorded for the unit, or else by those of the installation (space heating; hot water and pool where it has them; cooling where a zone reports it). It is kept across restarts. Today and this month count from when the counting started, so the first day and month (when the setting was chosen) are partial and have no figure as yesterday or last month. An outage of CSNet or a stop of Home Assistant only loses the heat of those minutes: the day and the month keep their figures.

These sensors replace **Daily Output Energy**, which is removed. They were named *Heat produced today / yesterday / this month*.

### Heat from the unit's counter

The unit keeps its own running total of the heat it produced, in whole kWh, and reports it as `unitCapacity` (the **Compressor Capacity** sensor). It starts over after 249. CSNet's hourly heat is the rise of that counter, so counting the rise in Home Assistant gives the same figure as CSNet, and keeps giving it when CSNet records less heat than the unit produces (as on 22 and 23 November 2026, when CSNet recorded 0 to 1 kWh an hour while the counter rose by 3 to 10).

Beside the heat sensors above, whatever their source, the integration counts it in its own sensors, with their own entities:

| Sensor | Unit | Description |
|--------|------|-------------|
| Heat today / yesterday / this month (unit counter) | kWh | The rise of the counter in the period, in whole kWh |
| COP today / yesterday / this month / last month (unit counter, metered or estimated) | – | That heat divided by the electricity of the same period: your meter, or else the estimate |

- They are created once the counter has risen, so a unit that does not report a counter gets none.
- A rise counts only when the compressor ran at that reading or at the previous one (compressor frequency above 0). The counter keeps rising while the compressor is stopped and the pump runs: 20 to 40 kWh a day on a unit that cycles, with nothing to make that heat. On a Yutaki S 8 HP from 15 to 24 November 2026, counting every rise gave 1.08 to 1.42 times the calculated heat; counting only these gives 0.95 to 1.10. A unit that does not report the compressor frequency counts every rise. CSNet's hourly heat is the rise of the same counter, so it includes that heat too.
- Each rise goes to the use of the operation status at that moment (see the table above). The last reading is kept across restarts: the heat of a stop of Home Assistant is counted when it comes back, on that day.
- A drop counts as the counter starting over when the heat it means is small (up to 30 kWh), or no more than the unit could make in the time since the last reading (up to 30 kW): a counter that went round while Home Assistant was off is counted. Any other drop, such as one step back near the top, or a reading more than 24 hours after the previous one, counts nothing and starts again from there.
- Today and this month count from when the counting started, so the first day and month are partial and have no figure as yesterday or last month.
- Their `heat_source` attribute is `unit_counter`. The cards can show this heat and these COPs instead of, or beside, the others (option `heat_source`, see [Dashboard Cards](Dashboard-Cards.md#options)).

### COP instant

The heat delivered divided by the electricity used over the last 15 minutes of the current compressor run, rounded to 2 decimals. The unit reports whole degrees, so a single reading can be off by 20 % or more; the average evens that out. It reports `0` while the compressor is stopped, and each run starts a new average. With an electricity meter chosen in the integration's settings, the electricity is what that meter counted over the window instead of the estimate, once it has counted 20 Wh. Only readings with the compressor running and drawing current count: the poll a compressor starts up, at a few Hz and 0 A, is left out. Without a meter, each reading counts for the time since the previous one, so an extra update (after a command or a reload) weighs only the seconds it covers.

A meter on the heat pump's whole circuit can also count other loads fed from it, such as the CSNet controller and the thermostats (around 100 W on some installations). The COPs that use it then come out somewhat lower than the heat pump's own.

### Daily Sensors

- Integrated from the instant values on each update, reset at local midnight, and restored after a Home Assistant restart.
- With a meter, the electricity of each update is what the meter counted since the previous one. The first reading, one after the meter was reset and any update without a reading use the estimate instead, so the heat and the electricity always cover the same time. A meter that reads 0 for a moment and then goes back to its total is not taken for a reset: the wrong reading is left out.
- **Electricity today** uses state class `total_increasing`, so it can be added to the Energy dashboard (without a meter, remember it is an estimate; with one, add the meter itself instead).
- **COP today heating/cooling** accumulates while the unit is heating or cooling, or defrosting outside DHW production.
- **COP today hot water** accumulates while the unit is producing DHW, or defrosting outside space heating.
- Both daily COPs include the auxiliary consumption between compressor runs, as a meter on the heat pump would.
- With **calculated** heat, both daily COPs show the day's totals they come from in their `electricity_kwh` and `heat_kwh` attributes, and keep them across a restart of Home Assistant or a reload of the integration.
- With **CSNet** heat, the HVAC COP divides CSNet's space heating and cooling heat, and the DHW COP its hot water heat, by the electricity of the same full hours: `heat_kwh` and `electricity_kwh` are those hours' figures, `hours_recorded` how many hours of today CSNet has recorded, and `electricity_today_kwh` the whole day's electricity. Just after a restart, the COP keeps its last value until the start of the next hour. When the integration starts during the day without today's totals (first install, or a restart that could not restore them), the COP counts from the first full hour it saw, not from midnight, since the electricity before it is unknown.

### COP per period

The COP of today, yesterday, this month and last month: the heat produced (CSNet's or calculated, see above), divided by the electricity of the same period. With CSNet heat, today counts up to the last hour CSNet has recorded. Only one set exists at a time:

- **With a meter**: *COP … (metered)*, with what the meter counted.
- **Without a meter**: *COP … (estimated)*, with the estimated electricity. The integration keeps a running total of the estimate, across restarts, and reads it like a meter.

Choosing or removing a meter replaces one set with the other; the entities of the set no longer used are removed. The estimated set starts counting when it is created, so yesterday and last month fill in as the days go by.

!!! note "Renamed sensors"
    The daily space-heating COP sensor was renamed from **Daily COP** to **Daily HVAC COP** when cooling support was added. It now has a new unique ID, so Home Assistant creates a new entity; the old one is left orphaned and can be deleted.

    **Instant COP**, **Daily HVAC COP** and **DHW Daily COP** are now named **COP instant**, **COP today heating/cooling** and **COP today hot water**, with *(metered)* or *(estimated)*. Their unique IDs are unchanged: existing installations keep their entity IDs and history, and only the displayed name changes.

---

### Automatic heat

CSNet records the unit's heat by full hours, from the unit's own figures: the better measure, when it arrives. It sometimes does not: on 22 and 23 November 2026, while csnethome.com reported the IoT gateway offline, CSNet recorded 0 or 1 kWh an hour for hours while the unit was heating, and a COP of 1.04 for a day whose real COP was about 2.3.

With **Automatic**, each full hour keeps CSNet's heat, unless CSNet has no record for it, or recorded less than half of what the integration measured in that hour while the integration measured at least 1.5 kWh. Then the integration's heat stands in for that hour. The same test is made for each use, so CSNet's heating of an hour can be kept while its missed hot water is the integration's. The hour in progress, which CSNet records only after it ends, is the integration's. *Heat today (auto)* tells how many of today's full hours came from where in its `hours_from_csnet` and `hours_calculated` attributes.

- Today and this month do not step back for CSNet's rounding: when CSNet's record of an hour, in whole kWh, replaces a little more calculated heat (up to 3 kWh, or 10 %), the figure stays where it was until the heat that follows makes up for it. A larger drop, a correction of CSNet's records, is shown.
- An hourly record of more heat than the unit can make in an hour (30 kWh) is left out, and a day CSNet keeps a daily record of counts that record: the oldest hour CSNet keeps has been seen holding a running total.
- Hours before the integration started counting, and days of the month before it, are CSNet's.
- *COP today heating/cooling* and *COP today hot water* divide hour by hour: only the hours whose electricity the integration followed from start to end (and the hour in progress) count, so a restart or an outage does not divide a whole day of CSNet's heat by part of a day's electricity.

### Recalculating past COPs

The COP sensors keep, in Home Assistant's statistics, what they showed: with CSNet's heat on the days CSNet missed hours, or with the estimated electricity before a meter was chosen. **Configure → Recalculate past COPs** works them out again from Home Assistant's own hourly statistics: the heat of *Heat power (calculated)* (its hourly mean) over what the electricity meter chosen in the settings counted in the same hour.

1. Go to **Settings** → **Devices & Services** → **CSNet Home** → **Configure**, and choose **Recalculate past COPs**.
2. The form shows, for each day since both have statistics, the heat, the electricity, the COP the day ended with and the recalculated COP, and how many hourly statistics it would rewrite, of which sensors. Nothing is written yet.
3. Tick the box and submit to write them. *COP today*, *COP yesterday*, *COP this month*, *COP last month* (metered), and *COP today heating/cooling* on an installation without hot water or pool (the recalculation cannot split the heat by use), get, for each hour that already has a statistic, the value they would have had: today's heat over today's electricity up to that hour, the whole of yesterday's (a day with hours missing has none), and so on.

The values replaced are kept: **Configure → Put back the COPs as they were before the recalculation** writes them back. Running the recalculation again keeps the values from before the first one. Nothing is sent to the unit and no setting changes.

- It needs an electricity meter in the settings: the estimate is what is being corrected.
- Only the long-term statistics change: the history graphs of older periods and the statistics cards. The recorded states of the last days (10 by default) cannot be rewritten by an integration and keep the old values.
- The heat is always the calculated one there, whatever the Heat produced setting: Home Assistant keeps no hourly record of CSNet's heat. Before 13 November 2026 (version 2.13.0) the calculated heat power was worked out slightly differently, so the oldest days are less precise.

## Compressor / Outdoor Unit Sensors

Refrigerant cycle telemetry (compressor frequency and current, discharge/evaporator temperatures, pressures, expansion valves, outdoor fan, secondary cycle) is grouped under a separate **Compressor Outdoor Unit** device, with entity IDs such as `sensor.compressor_outdoor_unit_compressor_frequency`.

!!! note "Sensors your unit does not have"
    Outdoor units report placeholders for hardware they lack instead of leaving the field out. The integration does not create those sensors, and removes the entities older versions created for them:

    - **Suction Pressure** and **Suction Pressure Correction** when the unit reports a constant `128` (no suction pressure sensor).
    - All **Secondary …** sensors (second refrigerant cycle) unless the unit is a Yutaki S80 or reports a real second-cycle pressure (anything but `127`). Only the S80 has a second (R134a) cycle; on other models those fields hold meaningless values.

See the full list in [Compressor Sensors](../COMPRESSOR_SENSORS.md).

---

## Alarm Sensors

Monitor system alarms and history.

### Alarm History
**Entity**: `sensor.installation_alarms_alarm_history`  
**State**: Number of alarms returned by the CSNet installation alarms API  
**Description**: Count and details of recent alarms (the 10 most recent in attributes, newest first)

**Attributes**:
```yaml
recent_alarms:
  - id: 905203          # use with the csnet_home.delete_alarm service
    code: 18
    code_display: "18"  # as the unit shows it
    description: "Auxiliary sensor 1 thermistor anomaly"
    origin: "Indoor Unit"
    troubleshooting_urls:
      - https://www.csnetmanager.com/images/troubleshooting/yutaki/GB/YUTAKI_18.jpg
    timestamp: "<createdAtString from CSNet>"
    recovered: "<recoveredAtString from CSNet>"
    active: true
    device: 6996         # unitId
total_alarms: 5
last_updated: "<timestamp from CSNet>"
```

CSNet never fills in when an alarm ended: `recovered` stays `1980-01-01 00:00:00`. So `active` follows what the installation reports now: an alarm of the unit is active while one of its zones still reports the code (the zone's **Alarm Code** sensor), a lost connection (`-1`) while a gateway has not talked to CSNet for more than 10 minutes. When CSNet cannot be reached, an alarm CSNet keeps open counts as active. Short alarms often end before the next poll, so they show as not active right away. Code `-1` means the IoT module lost the CSNet server. See [Alarm Codes](Alarm-Codes.md).

**Usage**:
```yaml
trigger:
  - platform: state
    entity_id: sensor.installation_alarms_alarm_history
action:
  - service: notify.mobile_app
    data:
      message: >
        New alarm detected: 
        {{ state_attr('sensor.installation_alarms_alarm_history', 'recent_alarms')[0].description }}
```

### Total Alarms
**Entity**: `sensor.alarm_statistics_total_alarms`  
**State**: Number of zones with a non-zero alarm code  
**Description**: Count of zones currently in alarm

**Attributes**:
```yaml
active_devices:
  - device: "Remote"
    room: "Living Room"
    code: 42
    formatted_code: "42"
```

### Active Alarms
**Entity**: `sensor.alarm_statistics_active_alarms`  
**State**: Number of zones with a non-zero alarm code (same value as Total Alarms)  
**Description**: Count of zones currently in alarm, listed by name in the attributes

**Attributes**:
```yaml
devices_with_alarms:
  - "Remote - Living Room"
  - "Remote - Bedroom"
```

### Alarms by Origin
**Entity**: `sensor.alarm_statistics_alarms_by_origin`  
**State**: Number of active alarms sharing the most common origin  
**Description**: Alarms grouped by origin component

**Attributes**:
```yaml
origin_distribution:
  Indoor Unit: 2
  Compressor: 1
most_common_origin: "Indoor Unit"
```

---

## Sensor Groups for Dashboards

Organize sensors into useful groups:

### Temperature Monitoring Group

```yaml
# configuration.yaml
group:
  temperature_monitoring:
    name: Temperature Monitoring
    entities:
      - sensor.remote_living_room_current_temperature
      - sensor.remote_bedroom_current_temperature
      - sensor.system_controller_outdoor_temperature
      - sensor.system_controller_in_water_temperature
      - sensor.system_controller_out_water_temperature
```

### System Health Group

```yaml
group:
  system_health:
    name: System Health
    entities:
      - sensor.remote_connectivity
      - sensor.remote_wifi_signal
      - sensor.system_controller_water_pressure
      - sensor.alarm_statistics_total_alarms
      - sensor.alarm_statistics_active_alarms
```

### Water System Group

```yaml
group:
  water_system:
    name: Water System
    entities:
      - sensor.system_controller_pump_speed
      - sensor.system_controller_water_flow
      - sensor.system_controller_water_pressure
      - sensor.system_controller_in_water_temperature
      - sensor.system_controller_out_water_temperature
      - sensor.system_controller_set_water_temperature
```

---

## Using Sensors in Automations

### Temperature-Based Automation

```yaml
automation:
  - alias: "Alert if Zone Too Cold"
    trigger:
      - platform: numeric_state
        entity_id: sensor.remote_living_room_current_temperature
        below: 16
        for: "00:30:00"
    action:
      - service: notify.mobile_app
        data:
          message: "Living room temperature is {{ states('sensor.remote_living_room_current_temperature') }}°C"
```

### System Monitoring

```yaml
automation:
  - alias: "Alert on Low Water Pressure"
    trigger:
      - platform: numeric_state
        entity_id: sensor.system_controller_water_pressure
        below: 1.0
        for: "00:05:00"
    action:
      - service: notify.mobile_app
        data:
          title: "Low Water Pressure"
          message: "System pressure is {{ states('sensor.system_controller_water_pressure') }} bar"
      - service: persistent_notification.create
        data:
          title: "System Alert"
          message: "Check water pressure - currently {{ states('sensor.system_controller_water_pressure') }} bar"
```

### WiFi Monitoring

```yaml
automation:
  - alias: "Alert on Weak WiFi"
    trigger:
      - platform: numeric_state
        entity_id: sensor.remote_wifi_signal
        below: -75
        for: "00:10:00"
    action:
      - service: notify.mobile_app
        data:
          message: "Device WiFi signal weak: {{ states('sensor.remote_wifi_signal') }} dBm"
```

---

## Creating Custom Sensors

### Template Sensors

Calculate derived values:

```yaml
# configuration.yaml
sensor:
  - platform: template
    sensors:
      water_temperature_delta:
        friendly_name: "Water Temperature Delta"
        unit_of_measurement: "°C"
        value_template: >
          {{ (states('sensor.system_controller_out_water_temperature') | float - 
              states('sensor.system_controller_in_water_temperature') | float) | round(1) }}
      
      heating_efficiency:
        friendly_name: "Heating Efficiency"
        unit_of_measurement: "%"
        value_template: >
          {% set delta = states('sensor.water_temperature_delta') | float %}
          {% set flow = states('sensor.system_controller_water_flow') | float %}
          {{ (delta * flow * 100 / 10) | round(0) }}
      
      all_zones_comfortable:
        friendly_name: "All Zones Comfortable"
        value_template: >
          {% set zones = [
            'sensor.remote_living_room_current_temperature',
            'sensor.remote_bedroom_current_temperature'
          ] %}
          {% set targets = [
            'sensor.remote_living_room_setting_temperature',
            'sensor.remote_bedroom_setting_temperature'
          ] %}
          {{ zones | zip(targets) | 
             map('map', 'states') | 
             map('map', 'float') | 
             map('apply', 'abs', 'difference') | 
             select('<=', 1.0) | 
             list | length == zones | length }}
```

### Statistics Sensors

Track sensor history:

```yaml
sensor:
  - platform: statistics
    name: "Average Outdoor Temperature"
    entity_id: sensor.system_controller_outdoor_temperature
    state_characteristic: mean
    max_age:
      hours: 24
      
  - platform: statistics
    name: "Water Pressure Statistics"
    entity_id: sensor.system_controller_water_pressure
    state_characteristic: mean
    max_age:
      hours: 168  # 1 week
```

---

## Sensor State Classes

For energy dashboard integration:

```yaml
# Sensors already have appropriate state classes
# But you can create custom ones:

sensor:
  - platform: template
    sensors:
      daily_heating_time:
        friendly_name: "Daily Heating Time"
        unit_of_measurement: "h"
        value_template: >
          {{ state_attr('climate.remote_living_room', 'hvac_action') == 'heating' }}
```

---

## Troubleshooting Sensors

### Sensor Shows "Unavailable"

**Causes**:
1. Integration not fully initialized
2. Device offline
3. Data not available from API

**Solutions**:
- Wait for next update cycle
- Check device connectivity
- Restart integration

### Sensor Shows "Unknown"

**Causes**:
1. Value not provided by your system configuration
2. Feature not supported
3. Initial sync not complete

**Solutions**:
- Check if feature applies to your system type
- Wait for first full data sync
- Some sensors only apply to specific configurations

### Sensor Not Updating

**Causes**:
1. Scan interval too long
2. Connection issues
3. CSNet Manager service problems

**Solutions**:
- Check last_communication timestamp
- Verify connectivity sensor
- Check Home Assistant logs
- Keep the scan interval at 60 seconds or more (see [Configuration Guide](Configuration-Guide.md#scan-interval))

---

## Best Practices

### Do

- **Group related sensors** for easier dashboard organization
- **Use template sensors** to derive useful metrics
- **Monitor alarm sensors** for system health
- **Track connectivity** to detect communication issues
- **Create notifications** for critical sensor values
- **Use statistics sensors** for trend analysis

### Don't

- **Don't poll individual sensors** separately (use integration update)
- **Don't create duplicate sensors** (use existing ones)
- **Don't ignore alarm sensors** (they indicate real issues)
- **Don't set unrealistic thresholds** in automations
- **Don't assume all sensors** exist on all systems

---

## Next Steps

Explore related documentation:
- **[Advanced Features](Advanced-Features.md)** - Silent mode, fan control, OTC
- **[Climate Control](Climate-Control.md)** - Using sensors in climate control
- **[Water Heater Control](Water-Heater-Control.md)** - DHW management
- **[Troubleshooting](Troubleshooting.md)** - Sensor issues and solutions

---

**[← Back to Water Heater](Water-Heater-Control.md)** | **[Next: Advanced Features →](Advanced-Features.md)**

