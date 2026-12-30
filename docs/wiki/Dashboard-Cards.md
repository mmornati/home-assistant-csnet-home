# Dashboard Cards

The integration ships fourteen dashboard cards. You don't need to install anything else: no HACS frontend download and no third-party card. After the integration is set up (and the browser page is reloaded once), the cards appear in the dashboard **Add card** picker. Search for **CSNet**.

The cards find their entities themselves, so a card works as soon as you add it, even if you renamed the entities or use Home Assistant in another language. They follow your theme (light and dark) and are translated to English, French, Spanish, Polish, German, Italian, Dutch and Portuguese: by default in each user's profile language, or in the **Card language** chosen in the integration settings. Numbers and dates follow the same language (a French card writes 3 389 W and 8,01 €), unless the user chose a number format in their profile.

| Card | Type | What it shows |
|------|------|---------------|
| Heat pump | `custom:csnet-heat-pump-card` | Power gauge with a spinning fan while the compressor runs, the unit's status, compressor frequency, outdoor temperature, water ΔT, today's electricity, heat and COP |
| Water circuit | `custom:csnet-water-circuit-card` | Live diagram: outdoor unit, flow and return temperatures (the flow is the heat exchanger's outlet while the tank is being heated), each circuit with its room temperature, setpoint and demand, the mixing valve of circuit 2, the hot water tank and pool when present, pumps, flow rate and pressure |
| Heating curve | `custom:csnet-heating-curve-card` | The heating curves you entered in the integration options, where the unit is on them now, and the unit's water target over the last days |
| Performance | `custom:csnet-performance-card` | COP now, today, yesterday, this month and last month, with the share of heat taken from the air |
| System health | `custom:csnet-system-health-card` | Alarms, the connection to CSNet Manager, gateway, central control, defrost and water pressure |
| Refrigerant circuit | `custom:csnet-refrigerant-card` | Compressor frequency and current, discharge, evaporator, gas and liquid temperatures, pressures, expansion valve, outdoor fan |
| Temperatures | `custom:csnet-temperatures-card` | Flow, return, after the mixing valve, water target and outdoor temperature over the last hours, with the compressor frequency behind |
| Activity | `custom:csnet-activity-card` | What ran over the last hours, with the total time: compressor, defrost, each circuit's demand, hot water (the heat pump heating the tank), the tank's electric heater, pumps, backup heater, boiler |
| Energy per day | `custom:csnet-daily-energy-card` | Electricity and heat per day, the COP of each day and the average outdoor temperature |
| Power today | `custom:csnet-power-profile-card` | Today's power against the average day of the last two weeks |
| Energy signature | `custom:csnet-energy-signature-card` | Today's and tomorrow's electricity from the weather forecast, kWh per degree colder, 7-day average and base load |
| Connection | `custom:csnet-connection-card` | Whether Home Assistant and the unit reach CSNet Manager: the last hours as timelines with the share of time connected, failed polls today and in a row, answer time, last data, last problem and why, the unit's last contact and Wi-Fi |
| Alarms | `custom:csnet-alarm-history-card` | The last alarms in plain words, newest first and grouped: when, how often, where from, whether one is still going on, and the troubleshooting sheet |
| Energy KPIs | `custom:csnet-energy-kpi-card` | Period KPIs (electricity, cost, heat, free kWh from air, average COP, outdoor temperature and defrosts), previous-period and year-over-year comparison chart (`week`, `14d`, `30d`, `month`, `year`), use breakdown and daily/monthly details table |

Tap any value to open its entity's details.

While Home Assistant cannot reach CSNet Manager, every card shows a red line on top with the reason and when the last data came, so values shown as unavailable have an explanation. Tap it to open the [CSNet Manager connection](Sensors-Reference.md#csnet-manager-connection) sensor.

<div class="csnet-video" markdown>
<iframe src="../../videos/csnet-home-tour/?embed=1&lang=en" title="A one-minute narrated tour of the integration" loading="lazy" allow="fullscreen; autoplay" allowfullscreen></iframe>
</div>

*A one-minute narrated tour ([version française](../../videos/csnet-home-tour/?lang=fr)).*

![A heat pump view built only from the bundled cards](../images/cards/board-light.jpg#only-light){ loading=lazy }
![A heat pump view built only from the bundled cards](../images/cards/board-dark.jpg#only-dark){ loading=lazy }

*A view made only of the bundled cards, on a Yutaki S with two circuits, a three-phase electricity meter and a month of history.*

## The cards

### Heat pump

![Heat pump card](../images/cards/card-heat-pump-light.jpg#only-light){ loading=lazy width="560" }
![Heat pump card](../images/cards/card-heat-pump-dark.jpg#only-dark){ loading=lazy width="560" }

### Water circuit

![Water circuit card](../images/cards/card-water-circuit-light.jpg#only-light){ loading=lazy width="560" }
![Water circuit card](../images/cards/card-water-circuit-dark.jpg#only-dark){ loading=lazy width="560" }

### Heating curve

![Heating curve card](../images/cards/card-heating-curve-light.jpg#only-light){ loading=lazy width="560" }
![Heating curve card](../images/cards/card-heating-curve-dark.jpg#only-dark){ loading=lazy width="560" }

### Performance

![Performance card](../images/cards/card-performance-light.jpg#only-light){ loading=lazy width="560" }
![Performance card](../images/cards/card-performance-dark.jpg#only-dark){ loading=lazy width="560" }

### System health

![System health card](../images/cards/card-system-health-light.jpg#only-light){ loading=lazy width="560" }
![System health card](../images/cards/card-system-health-dark.jpg#only-dark){ loading=lazy width="560" }

### Connection

The link between Home Assistant and CSNet Manager, and between the unit and CSNet, over the last hours (green: connected, red: not, grey: no history yet), with the share of time each was connected. Below: failed polls today and in a row, CSNet's answer time, when the last data came, the last problem and its reason (no answer in time, no name lookup, an error from CSNet…), the unit's last contact and its Wi-Fi signal. A failed poll now and then is normal; several in a row, or a red Home Assistant line while the unit's line stays green, point to the connection on your side.

### Alarms

The last alarms of the **Alarm History** sensor, newest first. The same code again within 30 minutes is one line, with "×n" and the time range; a lost connection CSNet lists once per device counts once. Heat pump codes are red, lost connections (`-1`) grey, and the buttons on top show all of them, only the heat pump's or only the connections. Tap a line to see the whole text, its origin, the first and last time, how often it came, and the troubleshooting sheet when CSNet has one (tap it to open it full size). "ongoing" marks an alarm the installation still reports (see [Alarm History](Sensors-Reference.md#alarm-history)). The sensor keeps the last 10 alarms; the total counts all of them.

### Refrigerant circuit

![Refrigerant circuit card](../images/cards/card-refrigerant-light.jpg#only-light){ loading=lazy width="560" }
![Refrigerant circuit card](../images/cards/card-refrigerant-dark.jpg#only-dark){ loading=lazy width="560" }

### Temperatures

![Temperatures card](../images/cards/card-temperatures-light.jpg#only-light){ loading=lazy width="560" }
![Temperatures card](../images/cards/card-temperatures-dark.jpg#only-dark){ loading=lazy width="560" }

### Activity

![Activity card](../images/cards/card-activity-light.jpg#only-light){ loading=lazy width="560" }
![Activity card](../images/cards/card-activity-dark.jpg#only-dark){ loading=lazy width="560" }

### Energy per day

![Energy per day card](../images/cards/card-daily-energy-light.jpg#only-light){ loading=lazy width="560" }
![Energy per day card](../images/cards/card-daily-energy-dark.jpg#only-dark){ loading=lazy width="560" }

With a few days of history only, as here, the chart has few bars; it fills up as Home Assistant keeps statistics.

Each bar shows its kWh over it when there is room for the number. When there isn't (both heat sources, or more days), the number is written up the bar, inside it; bars too short or too thin for it, as with 30 days or more, show no number. On a computer, hover over a day to see all its values: electricity, heat, COP and the average outdoor temperature.

### Power today

![Power today card](../images/cards/card-power-profile-light.jpg#only-light){ loading=lazy width="560" }
![Power today card](../images/cards/card-power-profile-dark.jpg#only-dark){ loading=lazy width="560" }

### Energy signature

![Energy signature card](../images/cards/card-energy-signature-light.jpg#only-light){ loading=lazy width="560" }
![Energy signature card](../images/cards/card-energy-signature-dark.jpg#only-dark){ loading=lazy width="560" }

It needs an electricity figure (your meter, or the electricity CSNet records with a pulse meter) and at least 7 days of history for the fit.

### Energy KPIs

Interactive energy overview with period navigation (**Week**, **14d**, **30d**, **Month**), metric switcher (**Electricity**, **Heat**, **COP**, **Cost**, **Heat + Elec + COP**), previous-period and year-over-year comparisons, a breakdown bar by use (heat by use out of the box, or electricity by use when optional per-use electricity sensors are configured), and a clickable daily details table.

Without per-use electricity sensors, the electricity of each day is shared from its heat and COP: what they don't explain is **Standby**. Days without a recorded heat or COP, such as those before the heat sensors existed, count as **Use not known**.

The **COP** and the free kWh from the air only count the days with both heat and electricity recorded. When days are left out, the card says how many it counted: a year in which the heat sensors started in November shows the COP since November.

Cost uses `price` / `price_entity` when configured, or falls back automatically to the electricity price from Home Assistant's Energy dashboard. Daily defrosts are counted automatically from the integration's `defrost` binary sensor, or read from `defrosts_entity` when a dedicated daily counter is configured.

## Less to configure

The cards take what the integration already knows:

- **Your electricity meter.** When you chose the heat pump's electricity meter in the integration settings (Reconfigure → Electricity meter of the heat pump), the cards use it for the electricity per day and the energy signature. For the power, they use the **power sensor** chosen in the settings (Power sensor of the heat pump) or, without one, the one on the meter's device (for example `…_total_active_power` next to `…_total_active_energy`), instead of the estimated power.
- **The electricity price** set in the Energy dashboard (grid consumption → price), to show the cost of today and of this month. One grid source per tariff (peak and off-peak, for example) is supported. A card can set its own with `price` or `price_entity`. See [Peak and off-peak tariffs](#peak-and-off-peak-tariffs).
- **The electricity meter's own statistics** for today and this month, when you chose a meter in the integration settings, so the overview shows what the meter counted from midnight even before the metered COP has a full day.
- **The weather forecast** of your first weather entity, for the energy signature. A card can choose another with `weather_entity`.

### Peak and off-peak tariffs

With one grid source per tariff in the Energy dashboard, each with its price, there is nothing to set on the cards. **Leave `price` empty**: it applies to every hour.

- **With an electricity meter of the heat pump**, the cards count what the heat pump paid hour by hour: its kWh of the hour, at the tariff whose counter rose in that hour. The price shown on the Heat pump card is then the heat pump's own average of the day.
- **A price entity that follows the tariff** works too, in the Energy dashboard or as `price_entity`, when Home Assistant keeps its long-term statistics (a sensor with `state_class: measurement`). Without them, every hour counts at the price of the moment.
- **Without a meter on the heat pump**, the cards use your home's average price of the period: each tariff weighted by what the whole home used.

What stays approximate: an hour in which the tariff changes is shared as your home used it (today is counted by 5 minutes), and an hour without any purchase from the grid (solar) takes the price of the last one before it. Hours your counters have no statistics for (before you added them, for example) count at the average price of the other hours of the period. With one counter per tariff, past hours count at today's price of that tariff, unless Home Assistant keeps the history of its price entity. The year view of the Energy KPIs uses your home's average price of each month.

To show the tariff of the moment on the Heat pump card, choose an entity that says it with `tariff_entity`, for example your electricity meter's tariff sensor or the `select` of a utility meter helper. It is only shown: the costs do not use it, since Home Assistant keeps the history of such an entity for a few days only.

#### No tariff from your meter: fixed hours

When nothing in Home Assistant says which tariff applies (no Linky or other connected meter), and your off-peak hours are the same every day, two template sensors are enough: one with the tariff, to show it, and one with its price, to count the cost. Add them to `configuration.yaml`, with your own hours and prices, then restart Home Assistant:

```yaml
template:
  - sensor:
      # Off-peak from 01:38 to 07:08 and from 13:08 to 15:38
      - name: "Electricity tariff"
        unique_id: electricity_tariff
        state: >
          {% set t = now().strftime('%H:%M') %}
          {{ 'Off-peak' if '01:38' <= t < '07:08' or '13:08' <= t < '15:38' else 'Peak' }}

      # Its price: state_class makes Home Assistant keep its history
      - name: "Electricity price"
        unique_id: electricity_price
        unit_of_measurement: "EUR/kWh"
        state_class: measurement
        state: "{{ 0.1572 if is_state('sensor.electricity_tariff', 'Off-peak') else 0.2250 }}"
```

- **Hours that go past midnight** need `or`: for 22:30 to 06:30, write `t >= '22:30' or t < '06:30'`.
- The sensors follow the clock and change within the minute.
- You can also create them without YAML, in **Settings → Devices & services → Helpers → Create helper → Template → Sensor**: copy the text of `state`, and for the price also set the unit and the state class.

Then give them to the card:

```yaml
type: custom:csnet-heat-pump-card
tariff_entity: sensor.electricity_tariff
price_entity: sensor.electricity_price
```

`price_entity` can also be set on the Energy KPIs and Energy signature cards. Or choose the price sensor once in the Energy dashboard (your grid consumption → *Use an entity with current price*): the cards then find it by themselves, without `price_entity`.

The history of the price starts when you create the sensor. Hours before that count at the price of the moment, so the cost of the first month is only right from the following month. The hour by hour cost also needs an [electricity meter on the heat pump](Sensors-Reference.md#electricity-power): without one, the estimated electricity is multiplied by the price of the moment.

#### Your own cost entities

To show a cost worked out elsewhere, give the Heat pump card your own entities. They are shown as they are, in their own unit:

```yaml
type: custom:csnet-heat-pump-card
tariff_entity: sensor.linky_current_price
cost_today_entity: sensor.heat_pump_cost_today
cost_month_entity: sensor.heat_pump_cost_month
```

## A ready-made view

Paste this into a new view (dashboard → edit → ⋮ → Raw configuration editor) to get all the cards:

```yaml
title: Heat pump
path: heat-pump
type: sections
max_columns: 4
sections:
  - type: grid
    cards:
      - type: custom:csnet-heat-pump-card
      - type: custom:csnet-performance-card
  - type: grid
    column_span: 2
    cards:
      - type: custom:csnet-water-circuit-card
      - type: custom:csnet-heating-curve-card
      - type: custom:csnet-power-profile-card
      - type: custom:csnet-daily-energy-card
      - type: custom:csnet-energy-kpi-card
  - type: grid
    cards:
      - type: custom:csnet-system-health-card
      - type: custom:csnet-refrigerant-card
      - type: custom:csnet-energy-signature-card
      - type: custom:csnet-connection-card
      - type: custom:csnet-alarm-history-card
  - type: grid
    column_span: 2
    cards:
      - type: custom:csnet-temperatures-card
      - type: custom:csnet-activity-card
```

## Options

Every card accepts `title` (an empty title hides it) and `language` (`auto`, `en`, `fr`, `es`, `pl`, `de`, `it`, `nl` or `pt`; by default the **Card language** of the integration settings, else the user's profile language). Some cards have more options, also available in the visual editor:

| Card | Option | Meaning |
|------|--------|---------|
| Heat pump | `power_entity` | A power sensor (W) to use instead of the integration's estimate, for example a real electricity meter on the heat pump's circuit |
| Heat pump | `max_power` | Value of a full gauge, in W (default 4000) |
| Heat pump, Energy signature | `price`, `price_entity` | Electricity price per kWh, instead of the Energy dashboard's |
| Heat pump | `tariff_entity` | An entity with the current electricity tariff, shown under the gauge |
| Heat pump | `cost_today_entity`, `cost_month_entity` | Your own cost of today and of this month, shown instead of the calculated ones |
| Temperatures, Activity, Connection | `hours` | Hours shown (default 24) |
| Energy per day | `days` | Days shown (default 14) |
| Heat pump, Performance, Energy per day | `heat_source` | Where the heat and the COPs come from: `csnet` (the heat sensors, as chosen in the settings; the default), `unit_counter` (the [unit's own heat counter](Sensors-Reference.md#heat-from-the-units-counter)) or, on Performance and Energy per day, `both`, to compare them. Energy per day then draws CSNet's heat as a lighter bar beside the counter's, each with its COP. The counter's heat has statistics from the day its sensors were created |
| Power today | `days` | Days the average day is made of (default 14) |
| Energy signature | `days`, `weather_entity` | Days the fit is made of (default 60); weather entity for the forecast |
| Heating curve | `days` | Days of history drawn as dots (default 30, 0 for none); the last 3 days are coloured |
| System health | `pressure_min`, `pressure_max` | Normal water pressure range of your installation, in bar. Outside it, the pressure is flagged. Without them the pressure is only shown |
| Alarms | `max_items`, `group_minutes` | Lines shown (default 10); alarms of the same code closer than this many minutes make one line (default 30, 0 to never group) |
| Energy KPIs | `period`, `heat_source`, `price`, `price_entity`, `legacy_price`, `defrosts_entity` | Default period (`week`, `14d`, `30d`, `month`, `year`); heat source (`csnet` or `unit_counter`); electricity price or price entity (else Energy dashboard price); fallback price for past days without price history; optional daily defrost counter (otherwise counted from the `defrost` binary sensor). Optional `elec_heating_entity`, `elec_dhw_entity`, `elec_cooling_entity`, `elec_standby_entity` override per-use electricity (without them, per-use electricity and COP are derived from the integration's daily HVAC and DHW COP sensors, whether metered or estimated) |

Any entity a card uses can be replaced with `<role>_entity`, for example `outdoor_entity: sensor.my_weather_station`. The roles:

| Role | Entity |
|------|--------|
| `power`, `heat_power`, `cop_now` | Power (your meter's power sensor when there is one, else the estimated consumption), output power, instant COP |
| `meter_energy`, `meter_power` | The electricity meter chosen in the integration settings, and its power sensor (the one chosen in the settings, else the one on the meter's device) |
| `energy_today`, `heat_today` | Daily consumption and heat (estimated) |
| `server_heat_today` / `_yesterday` / `_month`, `server_heat_today_heating` / `_cooling` / `_dhw` / `_pool`, `server_electricity_yesterday` / `_month` | Heat today (total and per use), yesterday and this month (recorded by CSNet or calculated, as chosen in the settings); electricity of yesterday and the month (your meter, or the estimate) |
| `cop_today`, `cop_yesterday`, `cop_month`, `cop_last_month` | COP from your electricity meter |
| `unit_heat_today` / `_yesterday` / `_month`, `unit_heat_today_heating` / `_cooling` / `_dhw` / `_pool`, `unit_cop_today` / `_yesterday` / `_month` / `_last_month` | Heat (total and per use) and COPs from the unit's own heat counter |
| `daily_cop_hvac`, `daily_cop_dhw` | Daily heating/cooling and hot-water COP sensors (metered or estimated) |
| `water_out`, `water_in`, `water_target`, `water_c2`, `water_flow`, `water_pressure`, `mix_valve` | Water side |
| `outdoor`, `outdoor_average` | Outdoor temperature, and the average the unit uses for its curves |
| `cloud_connection` | The CSNet Manager connection sensor |
| `compressor`, `defrost`, `pump_1`, `pump_2`, `pump_3`, `backup_heater`, `boiler` | What runs |
| `compressor_frequency`, `compressor_current`, `discharge_temperature`, `evaporator_temperature`, `gas_temperature`, `liquid_temperature`, `discharge_pressure`, `suction_pressure`, `expansion_valve`, `outdoor_fan_rpm` | Refrigerant circuit |

## Heating curve card

The lines are drawn from the curve values you enter in **Settings → Devices & services → CSNet Home → Configure** (see [Heating Curve Values](Advanced-Features.md#heating-curve-values-water-law)). Without them the card still shows the unit's water target and its history, with a reminder to enter the curves.

The dots are the unit's water target, averaged per hour, against the average outdoor temperature, from Home Assistant's long-term statistics. Coloured dots are the last 3 days. Markers show the actual flow temperature and, with a mixing valve, the water of circuit 2 after the valve: the unit makes water for the warmer curve and the valve cools it for the other circuit. When the dots sit above the line, the unit is adding room compensation; below, it is in eco mode or the line does not match the unit's settings.

## Performance card

The COP needs an electricity figure. With an electricity meter chosen in the integration settings (Reconfigure → Electricity meter of the heat pump), the card shows the metered COP. Without one, it shows the estimated COP. A period with neither shows the heat produced only.

## Troubleshooting

- **The cards are not in the picker**: reload the browser page (the card file is loaded when the page opens). On the companion app, pull down to refresh or clear the frontend cache.
- **"CSNet Home is not set up, or this browser loaded an older version"**: the integration is not loaded, or the browser still runs a cached page from before the update. Reload the page.
- **A value shows "–"**: the unit does not report it, or the entity is disabled. Enable the entity, or replace it with `<role>_entity`.

## Energy signature card

Each past day gives a point: the electricity used against the day's average outdoor temperature. A straight line through these points (kWh = a + b × outdoor temperature) says how much more the house needs per degree colder, and, with the forecast of today and of tomorrow, about how much each day will use. Today's figure is for the whole day; it shows "no forecast available" once the weather entity no longer gives today. The fit quality (r²) tells how well the line explains the days: low values mean other things (holidays, hot water, sun) weigh more than the outdoor temperature. It needs at least 7 days of history, and is an estimate, not a promise.

The base load is the lowest hourly power of the last 14 days: what the unit draws when it does not heat (pumps, electronics).
