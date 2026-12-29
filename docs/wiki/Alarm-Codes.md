# Alarm Codes

When your heat pump raises an alarm, the integration tells you what it means, not just its number: the same text CSNet Manager shows, in the language you chose for the integration, where the alarm comes from, what to check, and a link to the page of the Hitachi service manual that explains it.

## Where to read it

| Where | What you get |
|-------|--------------|
| `sensor.{device}_{zone}_alarm_message` | What the alarm means, for example *Auxiliary sensor 1 thermistor anomaly*. Its attributes add `alarm_code`, `origin`, `check_points` and `troubleshooting_urls` |
| `sensor.{device}_{zone}_alarm_code_formatted` | The code as the unit and CSNet Manager show it (`18`, `3E`, …) |
| `sensor.{device}_{zone}_alarm_origin` | The part of the system the alarm comes from (indoor unit, outdoor unit, inverter, …) |
| `sensor.installation_alarms_alarm_history` | The 10 most recent alarms of the installation, newest first, each with its meaning, origin and service manual pages |
| The alarm notifications | Everything above in one message (see below) |

The texts come from CSNet Manager's own translation files, read in the **Language** of the integration ([Configuration Guide](Configuration-Guide.md#field-details)): English, French, Spanish, Polish, German, Italian, Dutch or Portuguese.

## What a notification looks like

With **Enable Alarm Notifications** on (the default), each new alarm creates a Home Assistant notification ([Built-in Alarm Notifications](Advanced-Features.md#built-in-alarm-notifications)). For alarm 18 on a Yutaki, from the installation alarm list, with the integration in French:

> **Code alarme 18**  
> (Unité intérieure) Anomalie de la sonde auxiliaire 1  
> Unité : Hitachi PAC (6996)  
> Depuis : 2026-11-29 18:23:47  
>  
> [Dépannage](https://www.csnetmanager.com/images/troubleshooting/yutaki/FR/YUTAKI_18.jpg)

The notification title and the labels (unit, since, alarm ID) follow the same language.

When CSNet Manager has check points for the code, they come before the link.

## The service manual pages

For most Yutaki alarm codes, and a few Yutampo ones, CSNet Manager has the pages of the Hitachi service manual that explain the alarm: what triggers it, and a step-by-step diagnosis (wiring, sensor resistance, boards to check). Some codes have two or three pages; the notification then links each one.

- The pages are images served by CSNet Manager; they open without signing in. A page CSNet Manager does not have sends you to its login page instead.
- They exist in English, French, Spanish, German and Italian. The integration links the pages in its language, and the English ones for Polish, Dutch and Portuguese.
- A few pages are missing on CSNet Manager itself (for example code 2 in French, codes 36, 53, 60 and 92 in every language). The integration then links the English pages, or none when they are missing in English too.
- In CSNet Manager the same pages are under the alarm, in **Troubleshooting**.

## Yutaki alarm codes

What CSNet Manager says each code means on a Yutaki unit, in English. The origin is the usual one: on an R290 outdoor unit some sensor alarms come from the outdoor unit, and a Yutaki M shows its own name. *Manual pages* is the number of service manual pages linked.

| Code | Meaning | Origin | Manual pages |
|------|---------|--------|--------------|
| 2 | Triggering protect. of High pressure cut | Refrigerant Cycle | 2 |
| 3 | Outdoor unit not detected | Transmission | 3 |
| 4 | Inverter communication with main PCB | Transmission | 2 |
| 5 | Inverted power supply phases | Power Supply | 1 |
| 6 | Wrong voltage for the inverter | Voltage | 2 |
| 7 | Decrease in discharge gas superheat | Refrigerant Cycle | 2 |
| 8 | High discharge gas temp. on comp. top | Refrigerant Cycle | 1 |
| 10 | 2n DHW thermistor anomaly | Indoor Unit | 1 |
| 11 | Water inlet thermistor anomaly (THMwi) | Indoor Unit | 1 |
| 12 | Water outlet thermistor anomaly (THMwo) | Indoor Unit | 1 |
| 13 | Indoor Liquid Pipe Thermistor anomaly | Indoor Unit | 1 |
| 14 | Indoor Gas Pipe Thermistor anomaly | Indoor Unit | 1 |
| 15 | Water Circuit 2 thermistor anomaly | Indoor Unit | 1 |
| 16 | Water DHW thermistor anomaly | Indoor Unit | 1 |
| 17 | Auxiliary sensor 2 anomaly (THMaux2) | Indoor Unit | 1 |
| 18 | Auxiliary sensor 1 thermistor anomaly | Indoor Unit | 1 |
| 19 | Water Plate HEX pipe thermistor anomaly (S80: other sensor) | Indoor Unit | 2 |
| 20 | Thermistor for discharge gas temperature | Outdoor Unit | 1 |
| 21 | High pressure sensor | Outdoor Unit | 1 |
| 22 | Thermistor for outdoor ambient temp. | Outdoor Unit | 1 |
| 23 | Discharge R134a pipe thermistor anomaly | Second Cycle | 1 |
| 24 | Thermistor for evaporation temperature | Outdoor Unit | 1 |
| 25 | Auxiliary sensor 3 thermistor anomaly | Indoor Unit | 1 |
| 26 | Water pressure sensor (WPS) abnormality | Indoor Unit | 1 |
| 27 | Economizer thermistor abnormality | Outdoor Unit | 1 |
| 28 | Failure of suction gas thermistor | Outdoor Unit | 1 |
| 29 | Failure of low pressure sensor | Outdoor Unit | 1 |
| 31 | Incorrect capacity setting | System | 1 |
| 33 | Water inlet thermistor anomaly (THMwi) | Indoor Unit |  |
| 34 | Water outlet thermistor anomaly (THMwo) | Indoor Unit |  |
| 35 | Incorrect indoor unit address setting | System |  |
| 36 | Incorrect indoor unit combination | System |  |
| 38 | Abnormal. picking up circuit for protec | Outdoor Unit | 1 |
| 40 | Incorrect Unit controller setting | Indoor Unit | 1 |
| 41 | High pressure switch overload | Indoor Unit | 2 |
| 42 | Pressure ratio decrease | Refrigerant Cycle | 2 |
| 43 | Pressure ratio increase | Refrigerant Cycle | 1 |
| 44 | Low pressure increase abnormality | Refrigerant Cycle | 1 |
| 45 | Very high discharge pressure protection | Refrigerant Cycle | 1 |
| 46 | High pressure fall | Refrigerant Cycle |  |
| 47 | Excessively low suction pressure | Refrigerant Cycle |  |
| 48 | Activation of overcurrent protection | Outdoor Unit Inverter | 2 |
| 49 | Refrigerant shortage detection | Refrigerant Cycle |  |
| 51 | Abnormal operation of the current sensor | Outdoor Unit Inverter | 3 |
| 53 | Protection of the Inverter PCB (Outdoor) | Outdoor Unit Inverter |  |
| 54 | Excessive temperat. of the Inverter PCB | Outdoor Unit Inverter | 2 |
| 55 | Abnormal operation of Inverter PCB (OU) | Outdoor Unit Inverter | 1 |
| 57 | Activating the protection of fan motor | Outdoor Unit Fan | 1 |
| 59 | Thermistor for condensation temperature | Outdoor Unit |  |
| 60 | Alarm on all the modules | Communication |  |
| 61 | (61) Communication Alarm. Unit Stopped Communicating | Communication |  |
| 3E | Inverter system fault | Outdoor Unit Inverter |  |
| 63 | (Communication) Transmission error between Central and indoor communication |  |  |
| 70 | Flow & Water Pump malfunction | Indoor Unit | 1 |
| 71 | Flow & Water Pump malfunction | Indoor Unit |  |
| 72 | Thermostat Heater Alarm | Indoor Unit | 1 |
| 73 | Mixing over-temperature limit | Indoor Unit | 1 |
| 74 | Unit over-temperature limit protection | Indoor Unit | 1 |
| 75 | Freeze Protection by Cold water inlet | Indoor Unit | 1 |
| 76 | Freeze Protection Stop by indoor liquid | Indoor Unit | 1 |
| 77 | Communicat. error with wireless receiver | Indoor Unit - Unit Controller | 1 |
| 78 | RF Communication failure | Indoor Unit - Unit Controller | 1 |
| 79 | Unit Capacity Setting Error | System | 1 |
| 80 | H-LINK - RCS transmission error | Indoor Unit - Unit Controller | 1 |
| 81 | Momentary Power interruption | Indoor Unit | 1 |
| 83 | Hydraulic alarm pressure | Indoor Unit | 1 |
| 84 | High Water pressure alarm | Indoor Unit | 1 |
| 85 | Drain pump error | Indoor Unit |  |
| 90 | Sensor Malpositioning | Indoor Unit |  |
| 91 | Activation of over current protection | Outdoor Unit Fan | 1 |
| 5B | Activation of over current protection | Outdoor Unit Fan | 1 |
| 92 | Abnormality in current detection circuit | Outdoor Unit Fan |  |
| 5C | Abnormality in current detection circuit | Outdoor Unit Fan |  |
| 101 | Triggering the high pressure switch | Second Cycle | 1 |
| 102 | Excessive discharge pressure | Second Cycle | 1 |
| 103 | Protection control due to low pressure | Second Cycle |  |
| 104 | Excessively low suction pressure | Second Cycle | 1 |
| 105 | Protection for low compression ratio | Second Cycle | 1 |
| 106 | Excessive high discharge gas temperature | Second Cycle |  |
| 107 | (Indoor) Activation of low pressure over-increase |  |  |
| 124 | Abnormality of fixed resistance 1 | Second Cycle |  |
| 125 | Inverter ebox ambient thermistor | Second Cycle |  |
| 126 | Discharge gas thermistor | Second Cycle |  |
| 127 | Abnormality of fixed resistance 2 | Second Cycle |  |
| 128 | Failure of suction gas thermistor | Second Cycle |  |
| 129 | Failure of discharge gas pressure sensor | Second Cycle | 1 |
| 130 | Failure of suction gas pressure sensor | Second Cycle | 1 |
| 132 | Error between Inverter PCB and Main PCB | Second Cycle | 1 |
| 134 | Power Supply Phase Anomaly | Second Cycle | 1 |
| 135 | Incorrect PCB Setting | Second Cycle | 1 |
| 136 | Incorrect PCB operation | Second Cycle |  |
| 151 | Low or high voltage for the inverter | Second Cycle | 2 |
| 152 | Abnormality in compressor current sensor | Second Cycle | 1 |
| 153 | Triggering over current protect. of Inv | Second Cycle | 3 |
| 154 | Transistor module protection activation | Second Cycle | 1 |
| 155 | Increase in the inverter fin temperature | Second Cycle | 1 |
| 156 | Inverter non operation | Second Cycle | 1 |
| 157 | Inverter communication abnormality | Second Cycle | 1 |
| 202 | Wrong settings of the controller | Indoor Unit | 1 |
| 203 | Sub room controller stops answering | Indoor Unit | 1 |
| 204 | Indoor unit stops answering to control. | Indoor Unit | 1 |
| 205 | Central Alarm, no Central message | Indoor Unit | 1 |
| 208 | Module with Repeated H-LINK address | Cascade Controller |  |
| 209 | Sub DHW configured on unexisting module | Cascade Controller |  |
| 211 | Alarm on the module 1 | Cascade Module |  |
| 212 | Alarm on the module 2 | Cascade Module |  |
| 213 | Alarm on the module 3 | Cascade Module |  |
| 214 | Alarm on the module 4 | Cascade Module |  |
| 215 | Alarm on the module 5 | Cascade Module |  |
| 216 | Alarm on the module 6 | Cascade Module |  |
| 217 | Alarm on the module 7 | Cascade Module |  |
| 218 | Alarm on the module 8 | Cascade Module |  |
| 220 | Remote controller is not compatible | Unit Controller |  |
| 238 | Compressor protection | Compressor |  |
| EE | Compressor protection | Compressor |  |

Codes with a letter (`3E`, `5B`, `5C`, `EE`) are what the unit shows; CSNet sends them encoded as a number, which the integration decodes. A code missing from the table is unknown to CSNet Manager too: it says *See Service Manual*.

Code `-1` is not a fault of the unit: the IoT module lost the CSNet server. It is filtered from notifications by default (**Filtered Alarm Codes**).

Other units (air-to-air units, adaptors, Airzone zones) get the texts CSNet Manager has for their family, without origin or service manual pages.

## What to do

1. Read the meaning and the origin, then the check points if there are any.
2. Open the service manual page and follow its diagnosis, or pass it to your installer: most steps need the unit opened.
3. Some alarms, like 18, keep the unit stopped until it is switched off and on again. If the alarm comes back, call your installer with the code and the page.
4. Once fixed, you can remove the alarm from the CSNet list with the `csnet_home.delete_alarm` service ([Deleting Alarms](Advanced-Features.md#deleting-alarms)).
