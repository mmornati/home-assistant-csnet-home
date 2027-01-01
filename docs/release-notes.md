---
title: Release notes
description: What changed in each version of the CSNet Home (unofficial, for Hitachi) integration, from the first release to today.
---

# Release notes

Every version of the integration, newest first. Install or update from HACS; each version is also on the [GitHub releases page](https://github.com/mmornati/home-assistant-csnet-home/releases).

## 2.31.0

*1 January 2027* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.31.0)

With several heat pumps on one account, each unit now has its own sensors, energy, COP and monitoring. With a single unit almost nothing changes: see below for the sensors that go away. Nothing new is sent to any unit.

#### Before you update

- **The "Secondary" compressor sensors go away on units without a second cycle that sent 0 for it:** seen on a Yutaki M and on a Yutaki S 8 kW single phase. Their values meant nothing. The Yutaki S80, which has this cycle, keeps them. Remove them from your dashboards if you show them. ([#351](https://github.com/mmornati/home-assistant-csnet-home/pull/351))
- **With several units on one account, the heat recorded by CSNet drops on the main unit,** the one with the lowest id in CSNet Manager: it no longer includes the other units. If you set an electricity meter, it stays the heat of all units, because the meter may count them all. With the "Automatic" heat source, this month's and last month's COP stay too high until the days already recorded are past. ([#351](https://github.com/mmornati/home-assistant-csnet-home/pull/351))
- **With several units, a "heat today" sensor that the main unit only had because of another one goes away,** such as space cooling on a heating-only unit. ([#351](https://github.com/mmornati/home-assistant-csnet-home/pull/351))

#### New

- **Each unit of an account has its own sensors.** The main unit keeps its entities and their history. Each other unit gets its own devices, with its name in CSNet Manager: readings, compressor, energy and COP, what it runs now, and monitoring, for what it has. The heating curve sensors, the fixed water temperature and the dashboard cards still show one unit. Units in cascade stay one. Tried on a real account with a Yutaki S80 and a Yutaki M; hot water on a second unit is not tried yet. Thanks [payorito](https://github.com/payorito) for the report, the recording and the tests. ([#343](https://github.com/mmornati/home-assistant-csnet-home/issues/343), [#351](https://github.com/mmornati/home-assistant-csnet-home/pull/351))
- **The power supply of the other units,** single or three phase, under **Configure → Power supply of the other units**. Their estimated electricity and COP depend on it. ([#351](https://github.com/mmornati/home-assistant-csnet-home/pull/351))

#### Fixed

- **No more false high pressure on a unit that always sends 4.0 bar,** such as a Yutaki M without a pressure sensor. ([#351](https://github.com/mmornati/home-assistant-csnet-home/pull/351))

## 2.30.2

*30 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.30.2)

Two fixes: the average COP on the Energy KPIs card when the heat was not recorded for the whole period, and the unit sensors of accounts with two units. Nothing is sent to the unit, and no entity changes.

#### Fixed

- **Energy KPIs: the COP only counts the days with both heat and electricity recorded.** Until now, a year in which the heat sensors started late showed a COP far too low, because all the electricity of the year was counted. The free kWh from the air follow the same rule. When days are left out, the card says how many it counted. Electricity, heat and costs do not change. ([#350](https://github.com/mmornati/home-assistant-csnet-home/pull/350))
- **With two units on one account, the unit sensors no longer switch between them.** They stay on the unit with the lowest id in CSNet Manager. What was recorded before still mixes both units. Not yet tried on a real account with two units. Thanks [payorito](https://github.com/payorito) for finding the cause and suggesting the fix. ([#343](https://github.com/mmornati/home-assistant-csnet-home/issues/343), [#344](https://github.com/mmornati/home-assistant-csnet-home/pull/344))

Reload the dashboard page after updating.

## 2.30.1

*30 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.30.1)

A fix for the Energy KPIs card, on a heat pump with a single use (heating only, or hot water only). Nothing is sent to the unit, and no entity changes.

#### Fixed

- **Energy KPIs: past days are no longer all "Standby".** On a unit with a single use, the breakdown bar counted the electricity of every past day as standby. It now goes to heating, or to hot water on a unit that only makes hot water. Totals, COPs and costs do not change. ([#349](https://github.com/mmornati/home-assistant-csnet-home/pull/349))
- **Energy KPIs: "Use not known" for days without the data to tell.** On any unit, when the electricity is shared by COP, a day without a recorded heat or COP, such as those before the heat sensors existed, now shows apart instead of as standby. ([#349](https://github.com/mmornati/home-assistant-csnet-home/pull/349))

Reload the dashboard page after updating.

## 2.30.0

*30 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.30.0)

With peak and off-peak tariffs, the dashboard cards now show what the heat pump really paid, and the estimated electricity counts the backup heater. Nothing new is sent to the unit, and no entity id changes.

#### Before you update

- **Costs on the cards can change** if your Energy dashboard has one grid source per tariff, or if your price follows the tariff. A `price` set on a card still applies to every hour. ([#347](https://github.com/mmornati/home-assistant-csnet-home/pull/347))
- **Without an electricity meter, the estimated electricity goes up and the estimated COPs go down while the backup heater runs.** The figures already recorded are not changed. With a meter, these sensors do not change. ([#348](https://github.com/mmornati/home-assistant-csnet-home/pull/348))

#### New

- **Cost by the hour with peak and off-peak tariffs.** With an electricity meter on the heat pump, the Heat pump, Energy KPIs and Energy signature cards count each hour at the tariff of that hour, not at your home's average price of today. Nothing to set. Without a meter, they use your home's average price of the period shown. Thanks [Bamie59](https://github.com/Bamie59) for the idea. ([#346](https://github.com/mmornati/home-assistant-csnet-home/issues/346), [#347](https://github.com/mmornati/home-assistant-csnet-home/pull/347))
- **The tariff of the moment on the Heat pump card:** choose the entity that gives it with `tariff_entity`, for example a Linky sensor. ([#347](https://github.com/mmornati/home-assistant-csnet-home/pull/347))
- **Your own cost entities on the Heat pump card**, with `cost_today_entity` and `cost_month_entity`. ([#347](https://github.com/mmornati/home-assistant-csnet-home/pull/347))
- **A guide for homes without a connected meter:** [two template sensors with fixed hours](wiki/Dashboard-Cards.md#no-tariff-from-your-meter-fixed-hours) give the tariff and its price. ([#347](https://github.com/mmornati/home-assistant-csnet-home/pull/347))
- **The backup heater counts in the estimated electricity.** While the unit reports it on, the estimate adds the heat it gives to the water. The first minutes of a run are approximate, because the unit reports whole degrees. The tank's electric heater is still not counted. Thanks [Bamie59](https://github.com/Bamie59) for the report and the recording. ([#345](https://github.com/mmornati/home-assistant-csnet-home/issues/345), [#348](https://github.com/mmornati/home-assistant-csnet-home/pull/348))

Reload the dashboard page after updating.

## 2.29.0

*29 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.29.0)

Home Assistant now tells you when CSNet Manager does not accept an order, and the energy totals stay right when the clocks change or when the electricity meter reads 0 for a moment. What is sent to the unit does not change, and no entity id changes.

#### Before you update

- **An automation or script stops at an order that CSNet Manager does not accept.** Until now it went on as if the order had worked. To go on anyway, add `continue_on_error: true` to that action. ([#342](https://github.com/mmornati/home-assistant-csnet-home/pull/342))
- **The actions `delete_alarm`, `start_sample_recording` and `stop_sample_recording` are for administrators only.** A dashboard button that calls one of them no longer works for other users. Automations can still call them. ([#340](https://github.com/mmornati/home-assistant-csnet-home/pull/340))

#### New

- **An error when an order is not accepted.** When CSNet Manager answers with an error, does not answer in time or refuses the login, the change of temperature, mode, preset, fan, hot water or fixed water temperature now fails with a message, in the language of Home Assistant. So does deleting an alarm. Before, only the log said so. The integration also says why it does not send an order, for example when the water temperature of a circuit is not set to a fixed value. An order that CSNet Manager accepts and the unit then ignores still shows no error. ([#342](https://github.com/mmornati/home-assistant-csnet-home/pull/342))

#### Fixed

- **Energy when the clocks go back:** the change of hour was counted as negative time, which took energy off the totals. ([#341](https://github.com/mmornati/home-assistant-csnet-home/pull/341))
- **An electricity meter that reads 0 for a moment** no longer adds its whole total to the day's electricity when it comes back. Statistics already recorded with a wrong value are not corrected: you can fix them in **Developer tools → Statistics**. ([#341](https://github.com/mmornati/home-assistant-csnet-home/pull/341))
- **Missing entities after a start with a partial answer:** when CSNet Manager gave the zones but not the unit's status, the unit, energy and fixed water temperature entities stayed out until you reloaded the integration. They are now added once the status arrives. ([#340](https://github.com/mmornati/home-assistant-csnet-home/pull/340))
- **Empty values from CSNet Manager** no longer stop the integration from setting up its entities. ([#340](https://github.com/mmornati/home-assistant-csnet-home/pull/340))
- **After the integration is unloaded**, it no longer logs in to CSNet Manager again or sends an order that was still waiting. ([#340](https://github.com/mmornati/home-assistant-csnet-home/pull/340))

## 2.28.1

*21 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.28.1)

Two fixes: the running sensors come back on units that report their status flags as a negative number, and an electricity meter built on the integration's own sensors is refused. Nothing new is sent to the unit, and no entity id changes.

#### Fixed

- **Running sensors no longer provided:** on some units, the compressor, water pump, circuit demand, DHW heater and DHW recirculation sensors disappeared, because CSNet can send the unit's status flags as a negative number and the integration took it as "not reported". They come back under the same entity ids after the update. Thanks [p4c00](https://github.com/p4c00) for the report and the diagnostics. ([#329](https://github.com/mmornati/home-assistant-csnet-home/issues/329), [#330](https://github.com/mmornati/home-assistant-csnet-home/pull/330))
- **An electricity meter that comes from the integration itself is refused.** A helper built on *Instant Consumption*, chosen as the electricity meter, froze the power and falsified the electricity and the COPs. The settings now refuse it. Where it is already set, it is ignored and a repair message says what to do; the *(estimated)* period COP sensors then replace the *(metered)* ones, so dashboards that use those need to be updated. Template sensors and helpers written in YAML cannot be checked. Thanks [p4c00](https://github.com/p4c00) for the detailed report and for confirming the cause on their unit. ([#328](https://github.com/mmornati/home-assistant-csnet-home/issues/328), [#332](https://github.com/mmornati/home-assistant-csnet-home/pull/332))

## 2.28.0

*20 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.28.0)

The integration now watches the heat pump for signs of trouble, and the dashboard cards load more reliably in the Android app. Nothing new is sent to the unit, and no entity id changes.

#### New

- **Heat pump monitoring.** Up to seven problem sensors turn on when the unit's readings show a sign of trouble that lasts: water pressure low, high or falling, poor water circulation, no heat produced, slow heating, and short cycling. A sensor is created once the unit has reported the readings it needs. The thresholds for pressure, flow and compressor starts are in **Configure → Heat pump monitoring**; to stop a check, disable its sensor. The sensors are meant for your automations: the integration sends no notification for them. Thanks [Volfieldd](https://github.com/Volfieldd), whose Homey app [homey-csnet](https://github.com/Volfieldd/homey-csnet) these checks are ported from. ([#319](https://github.com/mmornati/home-assistant-csnet-home/pull/319))

#### Fixed

- **Cards in the Android Companion App:** they could still show "Custom element doesn't exist" a few hours after clearing the cache, because the card file was loaded twice. With dashboards managed in the UI it is now loaded only once, as a dashboard resource. YAML dashboards load it as before. Thanks [davigar1391](https://github.com/davigar1391) for the fix. ([#326](https://github.com/mmornati/home-assistant-csnet-home/pull/326))
- **Removing the integration** now also removes the dashboard resource of its cards, so dashboards no longer ask for a file that is gone. The resource comes back if you add the integration again, without a restart. ([#316](https://github.com/mmornati/home-assistant-csnet-home/pull/316), [#327](https://github.com/mmornati/home-assistant-csnet-home/pull/327))

Reload the dashboard page after updating.

## 2.27.0

*13 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.27.0)

A new Energy KPIs card, a warning when the unit may ignore commands, cards that load in the Android app, and no more lost minute of heat when the integration is reloaded. Nothing new is sent to the unit, and no entity id changes.

#### New

- **Energy KPIs card** (`custom:csnet-energy-kpi-card`). Choose a week, 14 days, 30 days, a month or a year. The card shows the electricity and its cost, the heat produced and the free kWh taken from the air, the average COP, the outdoor temperature and the number of defrosts. A chart compares the period with the one before it, or with the same period last year. A bar splits the heat by use, and a table lists each day or month. The price comes from the Energy dashboard unless you set one. Units with more than one use (heating and hot water, for example) also get **Heat today … (unit counter)** sensors per use. Thanks [davigar1391](https://github.com/davigar1391) for the card. ([#313](https://github.com/mmornati/home-assistant-csnet-home/pull/313))
- **Commands ignored by the unit:** when CSNet reports that a unit's central control is not set to Total (with an older controller, or on a Yutaki S80), Home Assistant shows a repair warning that commands may be ignored, with the steps to fix it. The System health card then shows the central control row in red. The *Central Control Enabled* sensor is now `unknown`, not `off`, before CSNet has answered. ([#272](https://github.com/mmornati/home-assistant-csnet-home/pull/272), [discussion #81](https://github.com/mmornati/home-assistant-csnet-home/discussions/81))

#### Fixed

- **Cards in the Android Companion App:** they could stay as "Custom element doesn't exist: csnet-…", even after clearing the cache. The integration now also keeps a dashboard resource for the cards, updated to each new version, so you no longer need to add one by hand. A resource you added yourself for the cards is updated or merged into it. It does nothing with YAML dashboards. Thanks [davigar1391](https://github.com/davigar1391). ([#314](https://github.com/mmornati/home-assistant-csnet-home/pull/314))
- **Reloading the integration no longer loses the last minute of heat and electricity** (after saving its settings, or disabling then enabling it). The counters are now written when the integration is unloaded, not only when Home Assistant stops. ([#315](https://github.com/mmornati/home-assistant-csnet-home/pull/315))

Cards 1.6.0: reload the dashboard page after updating.

## 2.26.2

*6 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.26.2)

The heat calibration settles instead of wandering from day to day. Nothing new is sent to the unit, and no entity id changes.

#### Fixed

- **Heat calibration is steadier.** With the calculated heat, the factor learnt from the unit's heat counter moved by a tenth of the way on every new 3 kWh window. With a small water ΔT, the whole-degree temperatures make each window up to ±15 % off, so the factor kept swinging. It now moves by 2 % per window, after averaging the first 50 instead of the first 10. On the shared sample units the factor's swing is about five times smaller and the learnt value doesn't change. An install that has already learnt keeps its factor. After a probe is replaced or moved, the factor now takes one to two weeks of heating to catch up. Thanks [davigar1391](https://github.com/davigar1391) for the change and the replay of every sample unit. ([#309](https://github.com/mmornati/home-assistant-csnet-home/pull/309))
- **Heat calibration window:** an update at the same instant as the previous one (for example when the energy records arrive) no longer restarts the window being learnt. The sample replays now check the calibration and report its factor. ([#311](https://github.com/mmornati/home-assistant-csnet-home/pull/311))

## 2.26.1

*2 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.26.1)

The Energy per day card shows its numbers on more setups. Nothing new is sent to the unit, and no entity id changes.

#### Fixed

- **Energy per day card:** with both heat sources, or with 3-digit values, the bars were too narrow for the kWh written over them, so 2.26.0 left the numbers out. They are now written up inside the bars instead. Bars too short or too thin for a number still show none; hovering a day still shows every value. Cards 1.4.2: reload the dashboard page after updating. ([#308](https://github.com/mmornati/home-assistant-csnet-home/pull/308))

## 2.26.0

*2 December 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.26.0)

The Energy per day card shows its numbers, and the integration is ready for Home Assistant 2026.12. Nothing new is sent to the unit, and no entity id changes.

#### New

- **Energy per day card shows the numbers.** Each bar now shows its kWh above it when there is room: with the default 14 days it usually does, and with 30 days or more the numbers are left out instead of overlapping. On a computer, hover over a day to see all its values: electricity, heat (both sources when you show both), COP and the average outdoor temperature. Cards 1.4.1: reload the dashboard page after updating. Thanks [TomEkk33](https://github.com/TomEkk33) for the idea and the first version ([#305](https://github.com/mmornati/home-assistant-csnet-home/issues/305)). ([#306](https://github.com/mmornati/home-assistant-csnet-home/pull/306))

#### Fixed

- **Home Assistant 2026.12:** the firmware version is sent to the device registry as text. Home Assistant 2026.12 refuses a number there, which would have kept the zone, hot water and sensor devices from registering. The outdoor unit device also no longer breaks when CSNet sends no outdoor board software version. ([#304](https://github.com/mmornati/home-assistant-csnet-home/pull/304))

## 2.25.0

*30 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.25.0)

The integration now speaks German, Italian, Dutch and Portuguese, and the entity names follow your Home Assistant language. Nothing new is sent to the unit, and no entity id changes.

#### New

- **Entity names in your language.** 113 entities that always showed English names now follow the language of Home Assistant, in English, French, Spanish, Polish and the four new languages. This includes the unit, compressor, energy and COP sensors and the binary sensors. "(metered)", "(estimated)" and the other sources are translated too. A few names stay in English because translating them would change their entity id: the fixed water temperature numbers, the zone sensors, WiFi Signal, Connectivity, Last Communication, and the alarm history and statistics sensors. ([#299](https://github.com/mmornati/home-assistant-csnet-home/pull/299))
- **German, Italian, Dutch and Portuguese** cover the configuration, options, actions, entity names, alarm notifications and dashboard cards. They are also choices for the integration's **Language** and **Card language**. German and Italian link CSNet's service manual pages in their language; Dutch and Portuguese link the English ones, as CSNet has none. ([#300](https://github.com/mmornati/home-assistant-csnet-home/pull/300), [#301](https://github.com/mmornati/home-assistant-csnet-home/pull/301), [#302](https://github.com/mmornati/home-assistant-csnet-home/pull/302), [#303](https://github.com/mmornati/home-assistant-csnet-home/pull/303))

#### Changed

- The converted sensors on the System-Controller device are now shown as "System-Controller …" instead of "System Controller …", like the binary sensors already on that device. A name you set yourself is kept, and so are all entity ids.
- The integration fetches only English and your chosen language from CSNet's translation files, instead of every language at startup.

## 2.24.0

*29 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.24.0)

The alarm history no longer keeps every alarm "active" forever, a new card lists the last alarms, and the alarm notifications and actions are translated. Nothing new is sent to the unit.

#### New

- **Alarms card** (`custom:csnet-alarm-history-card`): the last alarms in plain words, newest first. The same code again within 30 minutes is one line, with ×n and the time range, and a lost connection CSNet lists once per device counts once. Heat pump codes are red, lost connections grey, with a filter for each. Tap a line for the whole text, its origin, the first and last time, how often it came, and the troubleshooting sheet as a thumbnail. Options `max_items` and `group_minutes`. See [Dashboard Cards](wiki/Dashboard-Cards.md#alarms). ([#295](https://github.com/mmornati/home-assistant-csnet-home/pull/295))
- **Alarm notifications and actions in your language.** The notification titles and labels (device, room, unit, since, alarm ID), and the names and fields of the three actions (delete alarm, start and stop sample recording), are now in French, Spanish and Polish too. ([#296](https://github.com/mmornati/home-assistant-csnet-home/pull/296))

#### Fixed

- **Every alarm of the alarm history stayed active.** CSNet never sends when an alarm ended (`recovered` stays `1980-01-01 00:00:00`), so `active` was true for all of them, months later. It now follows the installation: an alarm of the unit is active while one of its zones still reports the code, a lost connection while a gateway has not talked to CSNet for more than 10 minutes. Short alarms often end before the next poll and show as not active right away. Notifications are unchanged: each new alarm is still notified once. ([#295](https://github.com/mmornati/home-assistant-csnet-home/pull/295))
- **The service manual pages open without signing in.** 2.23.0 said a CSNet Manager sign-in was needed; the pages are plain images, and the notification no longer says so. ([#296](https://github.com/mmornati/home-assistant-csnet-home/pull/296))

#### Changed

- The alarm notifications follow the integration's **Language**: in French, Spanish or Polish, an automation that read their English labels (`Since:`, `Installation Alarm ID:`…) needs updating.

## 2.23.0

*29 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.23.0)

Alarms now say what they mean, not just their number, and the energy signature card shows today's forecast. Nothing new is sent to the unit. Thanks to @davigar1391 for the card.

#### New

- **Alarms say what they mean.** The alarm message, where the alarm comes from (indoor unit, outdoor unit, inverter…), what to check, and a link to the page of the Hitachi service manual for the code, as CSNet Manager shows them, in the integration's language. They are in the `alarm_message` sensor and its attributes, in the alarm history and in the notifications. The service manual pages open once you are signed in to CSNet Manager in the same browser. See [Alarm Codes](wiki/Alarm-Codes.md). ([#294](https://github.com/mmornati/home-assistant-csnet-home/pull/294))
- **Energy signature card: today's forecast beside tomorrow's**, worked out the same way from the weather forecast, with the cost when a price is set. ([#291](https://github.com/mmornati/home-assistant-csnet-home/pull/291))

#### Fixed

- **Alarm messages and origins were always empty.** The integration read CSNet's translation files the wrong way and looked for keys that do not exist. ([#294](https://github.com/mmornati/home-assistant-csnet-home/pull/294))
- **The alarm history showed the 10 oldest alarms** instead of the 10 most recent. ([#294](https://github.com/mmornati/home-assistant-csnet-home/pull/294))
- **Codes with a letter** are shown as the unit shows them (for example `3E`).

#### Changed

- Code `-1` now reads "Cloud connection lost…" (CSNet's text) instead of "System/Communication Error", and the alarm notifications have a new layout: an automation that read their old `Code:` / `Message:` lines needs updating.

## 2.22.3

*25 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.22.3)

The heat and COP of the unit counter no longer count heat made with the compressor stopped. Nothing new is sent to the unit. Thanks to @davigar1391 for finding it.

#### Fixed

- **The unit counter's heat and COP were too high on units that cycle.** The unit's heat counter keeps rising while the compressor is stopped and the pump runs, by 20 to 40 kWh a day on a unit that cycles, with nothing to make that heat. A rise now counts only when the compressor ran at that reading or at the previous one. On a Yutaki S 8 HP from 15 to 24 November 2026, *Heat today (unit counter)* goes from 1.08–1.42 to 0.95–1.10 times the calculated heat, and the COP of 19 November from 4.1 to 3.0. A unit that does not report its compressor frequency counts as before. Heat already counted before the update stays as it was. CSNet's hourly heat is the rise of the same counter, so the *CSNet* heat source, and the hours *Automatic* takes from CSNet, include that heat too; this release does not change them. The *Calculated* source counts heat only while the compressor runs.

## 2.22.2

*25 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.22.2)

The calculated heat is calibrated against the unit's own heat counter. Nothing new is sent to the unit. Thanks to @davigar1391 for the calibration, and for finding why the counter overstates the heat on units that cycle.

#### New

- **The calculated heat learns from the unit's heat counter.** On units that report their counter (`unitCapacity`), the integration compares the heat it measures (flow × ΔT) with the counter's rise, and learns one factor for space heating, one for cooling and one for hot water, kept across restarts and limited to 0.6–1.6. It applies to the heat power, the instant COP, and the calculated heat and COPs; the `heat_calibration` attribute of the heat power shows each factor and the number of windows behind it. It learns only while the compressor runs: the counter keeps rising while the compressor is stopped and the pump runs, by 20 to 40 kWh a day on a unit that cycles, with nothing to make that heat. When the first windows are learnt, the values above step by the factor, so history graphs show a step at that moment; values recorded before are not changed. On units whose probes already agree with the counter, the factor stays close to 1 and nothing visibly changes. ([#286](https://github.com/mmornati/home-assistant-csnet-home/pull/286))

## 2.22.1

*24 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.22.1)

One wrong reading of the unit's heat counter no longer counts as heat. Nothing new is sent to the unit.

#### Fixed

- **The heat and COP of the unit counter could jump after one wrong reading.** On 24 November 2026 CSNet sent the counter as 24 once, between two readings of 116; the integration took the drop for a reset and counted the way back up as 92 kWh in a minute, so *COP today (unit counter)* showed 4.45 instead of about 2.3. A rise larger than the unit can make in the time between two readings is no longer counted, and a drop is held until the next reading says whether it was a wrong reading or a real reset. Heat already counted before the update stays as it was. ([#287](https://github.com/mmornati/home-assistant-csnet-home/pull/287))

## 2.22.0

*24 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.22.0)

An automatic heat source, and past COPs recalculated from Home Assistant's own history. Nothing new is sent to the unit, and nothing changes until you choose one of them.

#### New

- **Heat produced: Automatic.** A third choice beside *CSNet* (still the default) and *Calculated*, in Reconfigure. Each full hour keeps CSNet's heat, unless CSNet has no record for that hour or recorded less than half of the heat the integration measured (from 1.5 kWh): then the measured heat stands in, use by use. The hour in progress is the measured heat. The sensors are named *(auto)*, and *Heat today (auto)* says how many of today's hours came from CSNet and how many were calculated. The daily COPs divide only the hours whose electricity was followed from start to end, so a restart or an outage no longer skews them. A corrupt hourly record of CSNet (one hour of 8 November 2026 held 23121 kWh) is left out. ([#285](https://github.com/mmornati/home-assistant-csnet-home/pull/285))
- **Configure → Recalculate past COPs.** Configure now opens a menu: *Heating curves* (the former form), *Recalculate past COPs*, and *Put back the COPs as they were before the recalculation* once one was made. The recalculation reads Home Assistant's hourly statistics of the calculated heat and of your energy meter, shows day by day the heat, the electricity, the COP shown and the COP recalculated, and writes only once you tick the box. The values it replaces are kept, and that menu entry puts them back. It needs an energy meter in the settings; the heating/cooling COP is rewritten only on installations without hot water or pool. Home Assistant's short-term history of the last days is not rewritten. ([#285](https://github.com/mmornati/home-assistant-csnet-home/pull/285))

## 2.21.2

*23 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.21.2)

A short stall of CSNet Manager no longer turns every entity unavailable. Nothing new is sent to the unit.

Since 22 November 2026 CSNet Manager holds every answer for 10 to 20 seconds, about every five minutes. The integration gave up after 10 seconds, so each stall failed a poll and every entity went unavailable for a minute: 40 to 60 times a day. The way the integration asks CSNet has not changed; the stalls are on CSNet's side. Thanks to @loupi2004 for the report and the logs.

#### Fixed

- **The readings get 30 seconds instead of 10.** A slow answer of CSNet now arrives instead of failing the poll. The other requests keep their limits. ([#284](https://github.com/mmornati/home-assistant-csnet-home/pull/284), [#280](https://github.com/mmornati/home-assistant-csnet-home/issues/280))
- **One or two failed polls in a row keep the last readings.** The entities stay available with the values of the last good poll, and go unavailable at the third failed poll (about three minutes without an answer), or at once if CSNet refuses the sign-in. A kept poll adds nothing to the energy and heat counters. The *CSNet Manager connection* sensor still turns off at the first failed poll and counts each one, so it can be off while the entities still show values. ([#284](https://github.com/mmornati/home-assistant-csnet-home/pull/284))

## 2.21.1

*23 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.21.1)

The card editor shows its list options in your language. Nothing new is sent to the unit.

#### Fixed

- **The options of the "Heat and COP" and "Language" lists in the card editor were in English** (Unit counter, CSNet + unit counter, Auto). They now follow the language of your Home Assistant profile, in English, French, Spanish and Polish. Cards 1.3.1: reload the dashboard page after updating. ([#283](https://github.com/mmornati/home-assistant-csnet-home/pull/283))

## 2.21.0

*23 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.21.0)

Heat and COP from the unit's own heat counter, beside CSNet's, and cards that show either or both. Nothing new is sent to the unit.

#### New

- **Heat and COP from the unit's counter.** The unit reports a running total of the heat it produced (`unitCapacity`, the Compressor Capacity sensor, in whole kWh). CSNet's hourly heat is the rise of that counter, but on 22 and 23 November 2026 CSNet recorded 0 to 1 kWh an hour while the counter rose by 3 to 10, and the COPs dropped to 0.2. The integration now counts the rise itself, in new sensors beside the others: *Heat today / yesterday / this month (unit counter)* and *COP today / yesterday / this month / last month (unit counter, metered or estimated)*. They are created once the counter has risen, and count the heat of a restart too. ([#282](https://github.com/mmornati/home-assistant-csnet-home/pull/282))
- **Cards: `heat_source` option** on Heat pump, Performance and Energy per day: `csnet` (as before), `unit_counter`, or `both` on Performance and Energy per day to compare the two. Cards 1.3.0: reload the dashboard page after updating. ([#282](https://github.com/mmornati/home-assistant-csnet-home/pull/282))

## 2.20.3

*23 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.20.3)

Heat produced and the COPs no longer fall to 0 if CSNet answers with no energy records. Nothing new is sent to the unit.

A very low COP since 22 November 2026 comes from CSNet itself: while it has trouble with the unit's IOT module, it records far less heat than the unit produces, and the COP divides that figure. Check the IOT module if CSNet's web app says the installation is no longer connected.

#### Fixed

- **Heat produced today and the COPs could fall to 0 if CSNet answered with no hourly or daily energy records**, as its csnethome.com site did on 23 November 2026 while it showed "Votre installation ne semble plus connectée avec le serveur". Such an answer no longer replaces the records read before; it is asked for again 5 minutes later, and the log says once that CSNet sent no records, then when they come back. ([#281](https://github.com/mmornati/home-assistant-csnet-home/pull/281))

## 2.20.2

*22 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.20.2)

The heat and period COP sensors no longer vanish when CSNet is slow to send its energy records. Nothing new is sent to the unit.

#### Fixed

- **Heat produced and COP today / yesterday / this month / last month stayed unavailable**, sometimes for hours after a restart. They are created once CSNet's energy records arrive, and CSNet takes 5 to 20 s to send them, against a 10 s limit. They now get 60 s, and are read in the background so a slow answer never delays the other readings; the sensors appear as soon as the records arrive. ([#279](https://github.com/mmornati/home-assistant-csnet-home/pull/279))
- **A sign-in that timed out was logged as "Login exception: "** with nothing after it, and counted as a failed sign-in. It now says "Could not sign in to CSNet Manager: TimeoutError", and the CSNet Manager connection sensor shows `timeout`. ([#278](https://github.com/mmornati/home-assistant-csnet-home/pull/278))

## 2.20.1

*22 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.20.1)

A display fix for the Connection card. Nothing else changes.

#### Fixed

- **Connection card, Unit timeline:** thin light stripes across the bar instead of one solid colour. The unit's connectivity sensor writes a history row on every update, and each row was drawn as its own block. After updating, reload the dashboard page. ([#277](https://github.com/mmornati/home-assistant-csnet-home/pull/277))

## 2.20.0

*22 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.20.0)

The connection to CSNet Manager in the dashboard cards, and a twelfth card about it. No live entity is renamed or removed, and nothing new is sent to the unit.

#### Please read before updating

- After updating, reload the dashboard page (or reset the frontend cache in the app) so the browser loads the new cards.

#### Added

- **Connection card** (`custom:csnet-connection-card`): whether Home Assistant and the unit reach CSNet Manager over the last hours, with the share of time connected, failed polls today and in a row, CSNet's answer time, the last problem and why, the unit's last contact and Wi-Fi. See [Dashboard Cards](wiki/Dashboard-Cards.md#connection). ([#276](https://github.com/mmornati/home-assistant-csnet-home/pull/276))
- **System health card:** a CSNet Manager item, red while the connection is down. ([#276](https://github.com/mmornati/home-assistant-csnet-home/pull/276))
- **Every card** shows a red line on top while CSNet Manager cannot be reached, with the reason and when the last data came. ([#276](https://github.com/mmornati/home-assistant-csnet-home/pull/276))

#### Fixed

- **System health said "Alarms: none active" during an outage**, from an unavailable sensor. Items without a reading are now left out. ([#276](https://github.com/mmornati/home-assistant-csnet-home/pull/276))
- **An unavailable "Daily COP" entity** left over from 2.9 and before is removed at startup. ([#276](https://github.com/mmornati/home-assistant-csnet-home/pull/276))

## 2.19.0

*22 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.19.0)

See when Home Assistant cannot reach CSNet Manager, and why. No entity is renamed or removed, and nothing new is sent to the unit.

#### Added

- **CSNet Manager connection** (`binary_sensor.system_controller_csnet_manager_connection`, diagnostic): `on` when the last poll brought the readings, `off` when it failed. It stays available when the other entities are not, and says what went wrong in its `problem` attribute: `timeout`, `dns`, `no_connection`, `http_error`, `error_answer`… with the request, the error, the last success and failure, the failed polls in a row and today, and the response time. See [CSNet Manager Connection](wiki/Sensors-Reference.md#csnet-manager-connection). ([#275](https://github.com/mmornati/home-assistant-csnet-home/pull/275))

#### Fixed

- **The logs of a failed poll read like an error from CSNet** even when CSNet had not answered: a timeout was logged with an empty message, followed by "status not 'success'". They now say "no answer within 10 s (timeout)", give the type and text of a connection error, and only report an answer without success when CSNet answered. ([#275](https://github.com/mmornati/home-assistant-csnet-home/pull/275))

## 2.18.0

*22 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.18.0)

Choose the power sensor of your electricity meter, for three-phase meters. No entity is renamed or removed, and nothing new is sent to the unit.

#### Added

- **Power sensor of the heat pump** (initial setup and Reconfigure), next to the electricity meter: any power sensor in W or kW, for example a helper that adds up the three phases of a meter. Left empty, the power sensor of the meter's device is used as before. Instant Consumption (the electricity power), the instant COP, the dashboard cards and the sample recording use it. It needs an electricity meter. See [Configuration Guide](wiki/Configuration-Guide.md). Reported, with a patch, by [@TomEkk33](https://github.com/TomEkk33). ([#273](https://github.com/mmornati/home-assistant-csnet-home/issues/273), [#274](https://github.com/mmornati/home-assistant-csnet-home/pull/274))

#### Fixed

- **A three-phase meter without a total power sensor gave the power of one phase only.** Choose a sensor for all phases in the new setting. When the power sensor found on the meter's device looks like one phase, a warning in the log now says so. ([#274](https://github.com/mmornati/home-assistant-csnet-home/pull/274))

## 2.17.0

*22 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.17.0)

Polish, the zone's running action taken from the unit, and blueprints to schedule a zone's temperature. No entity is renamed or removed, and nothing new is sent to the unit.

#### Please read before updating

- **A zone can now show `heating` while the room is above its setpoint.** `hvac_action` follows what the unit is doing (its operation status and the circuit's demand), as the CSNet web app does. A unit on a heating curve keeps heating with a warm room, and the zone now says so. If an automation used `hvac_action: idle` to mean "the room is warm enough", compare the temperatures instead.
- After updating, reload the dashboard page (or clear the app cache on phones) so the browser loads the Polish cards.

#### Added

- **Polish.** The integration settings, the dashboard cards and the alarm texts are now available in Polish (`pl` in **Language** and **Card language**), thanks to [@TomEkk33](https://github.com/TomEkk33). ([#266](https://github.com/mmornati/home-assistant-csnet-home/issues/266), [#268](https://github.com/mmornati/home-assistant-csnet-home/pull/268))
- **Temperature schedules from the UI.** Two automation blueprints change a zone's setpoint on a schedule: a weekly programme with several blocks a day from a schedule helper, and a day / bedtime / night programme. They only change the setpoint, and only when it differs. See [Temperature Schedules](wiki/Schedules.md). Asked by [@Franck72230](https://github.com/Franck72230) in [discussion #20](https://github.com/mmornati/home-assistant-csnet-home/discussions/20). ([#270](https://github.com/mmornati/home-assistant-csnet-home/pull/270))

#### Fixed

- **A zone showed `idle` while the heat pump was heating** as soon as the room reached its setpoint. Reported by [@loupi2004](https://github.com/loupi2004) in [discussion #227](https://github.com/mmornati/home-assistant-csnet-home/discussions/227). On the recorded samples, polls where the unit draws more than 1 kW now show `heating` 94 % of the time, against 52-62 % before. ([#269](https://github.com/mmornati/home-assistant-csnet-home/pull/269))
- **Heat pump card, water ΔT while heating the tank:** it now uses the exchanger outlet, as the water circuit card does. From [@TomEkk33](https://github.com/TomEkk33)'s contribution. ([#268](https://github.com/mmornati/home-assistant-csnet-home/pull/268))
- Very old entries saved without a language now load the English alarm texts instead of the last file loaded. ([#268](https://github.com/mmornati/home-assistant-csnet-home/pull/268))

## 2.16.0

*20 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.16.0)

Energy and COP rework: a closer electricity estimate, the electricity meter used everywhere, and a choice of where the heat produced comes from. Nothing changes in what is sent to the unit.

#### Please read before updating

- **Daily Output Energy is removed.** The *Heat produced today / yesterday / this month* sensors replace it. If you use it in the Energy dashboard, an automation or a custom card, switch to *Heat produced today*. The old *Daily COP* sensor and the defrost *sensor* (the defrost *binary sensor* stays) are removed too.
- With an electricity meter set in the settings, the electricity sensors, Instant Consumption and the COPs now show what the meter counts. The *COP … (metered)* sensors only exist with a meter, the *COP … (estimated)* ones only without one.

#### Added

- **Heat produced setting** (initial setup and Reconfigure): *Recorded by CSNet* (default, nothing changes) or *Calculated by the integration* from the water flow and temperatures. Every heat counter and COP follows it and says which in a `heat_source` attribute. Switching starts the day and month from zero. ([#263](https://github.com/mmornati/home-assistant-csnet-home/pull/263))
- **Electricity meter for every electricity sensor**, the estimate without one; each sensor says which in `electricity_source`. ([#262](https://github.com/mmornati/home-assistant-csnet-home/pull/262))
- **Record a sample of your unit** with the `start_sample_recording` / `stop_sample_recording` actions, to share it in [csnet-home-samples](https://github.com/mmornati/csnet-home-samples) and help test changes on more units. See [Sample Data](wiki/Sample-Data.md). ([#265](https://github.com/mmornati/home-assistant-csnet-home/pull/265))
- **DHW boost always offered** with the Legacy control option. ([#253](https://github.com/mmornati/home-assistant-csnet-home/pull/253))
- **The dashboard cards show the heat pump heating the DHW tank.** ([#259](https://github.com/mmornati/home-assistant-csnet-home/pull/259))

#### Improved

- **Closer electricity estimate**, fitted against a metered unit: within 0.2 kWh a day of a Shelly meter on the replayed samples. ([#260](https://github.com/mmornati/home-assistant-csnet-home/pull/260))
- **Heat at the exchanger outlet, averaged instant COP, daily COP kept across restarts.** ([#261](https://github.com/mmornati/home-assistant-csnet-home/pull/261))

Thanks to [@davigar1391](https://github.com/davigar1391) for most of this release.

## 2.15.0

*16 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.15.0)

The integration's unofficial status made explicit, and better Spanish cards. Entity ids, the domain and the HACS package are unchanged.

#### Changed

- **New displayed name: "CSNet Home (unofficial, for Hitachi)"**, with the integration's own icon and logo instead of the Hitachi logo (shown from Home Assistant 2026.3). ([#256](https://github.com/mmornati/home-assistant-csnet-home/pull/256))
- **User-Agent setting**, optional, in the setup and Reconfigure forms. Left empty, the requests are the same as before. ([#256](https://github.com/mmornati/home-assistant-csnet-home/pull/256))
- **Better Spanish texts on the dashboard cards**, thanks to [@davigar1391](https://github.com/davigar1391). ([#255](https://github.com/mmornati/home-assistant-csnet-home/pull/255))

## 2.14.3

*14 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.14.3)

Two fixes to the dashboard cards. Nothing changes in the entities or in what is sent to the unit.

#### Fixed

- **The page jumped while scrolling on phones.** Every state change of the unit rebuilt all eleven cards. The cards now keep their frame in place and only replace what changed. ([#252](https://github.com/mmornati/home-assistant-csnet-home/pull/252))
- **Numbers and dates follow the card language.** A French card under an English profile now writes 3 389 W and 8,01 €. A number format chosen in the user profile still wins. ([#252](https://github.com/mmornati/home-assistant-csnet-home/pull/252))

After updating, reload the dashboard page. In the Home Assistant app: Settings → Companion app → Debugging → Reset frontend cache.

## 2.14.2

*14 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.14.2)

A fix to the dashboard cards of 2.14.1. Nothing changes in the entities or in what is sent to the unit.

#### Fixed

- **Yesterday's electricity also counted today** on the performance card, so yesterday's COP was too low (for example 1.20 instead of 2.43). Home Assistant answers a request for daily figures up to midnight with today's partial day too; the cards now leave it out. The same fix stops this month from counting today twice, and keeps today's partial day out of the energy signature's fit and 7-day average. ([#250](https://github.com/mmornati/home-assistant-csnet-home/pull/250))

After updating, reload the dashboard page (or clear the app cache on phones) so the browser loads the new cards.

## 2.14.1

*14 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.14.1)

Fixes to the dashboard cards found on a real installation with an electricity meter and peak/off-peak tariffs, and a language setting for the cards. Nothing changes in the entities or in what is sent to the unit.

#### Please read before updating

- After updating, reload the dashboard page (or clear the app cache on phones) so the browser loads the new cards.

#### Added

- **Card language.** A new setting in the integration settings (Reconfigure): Automatic (each user's Home Assistant profile language, as before, and the default), English, French or Spanish. Each card can also set its own `language` in its editor.

#### Fixed

- **Electricity today showed 0.0 kWh** on the heat pump card when a meter is chosen but its first full day is not over. The card now reads today's and this month's electricity from the meter's own history.
- **COP from the meter right away.** The performance and heat pump cards no longer wait a full day or month after choosing a meter: until the metered COP sensors have a full period, they compute the COP from the meter's history (yesterday, this month when the meter has every day of it, today over the hours CSNet has recorded). The performance card no longer asks to choose a meter that is already chosen, and the heat pump card no longer shows an estimated COP of 0.
- **Cost with peak and off-peak tariffs.** With one Energy dashboard grid source per tariff, the cards used only the first price. They now use today's average, each tariff weighted by what it counted today.
- **The energy signature card ignored `price_entity`.** It is now used, and offered in its editor.

([#249](https://github.com/mmornati/home-assistant-csnet-home/pull/249))

## 2.14.0

*14 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.14.0)

Heating curves you can describe, eleven dashboard cards shipped with the integration, and sensors for more kinds of equipment. No existing entity is renamed or removed, and nothing new is sent to the unit.

#### Please read before updating

- **The integration now loads after the frontend** and serves its own dashboard cards from `/csnet_home_frontend/`. After updating, reload the browser page (or clear the app cache on phones) so the card picker sees them.
- **A Configure button** appears on the integration when the unit reports a heating curve type. It is optional: without values, no curve sensor is created.

#### Added

- **Heating curve values (water law, "loi d'eau").** CSNet reports which kind of curve each circuit uses, but not its values. Copy them once from the unit controller into **Settings → Devices & services → Hitachi CSNet Home → Configure**: two points for a Points curve, the gradient for a Gradient curve, and the vertex offset. Each described circuit gets `sensor.…_circuit_N_heating_curve_water_temperature`, the water temperature its curve asks for at the unit's average outdoor temperature, with the whole curve in its attributes. ([#246](https://github.com/mmornati/home-assistant-csnet-home/pull/246))
- **Eleven dashboard cards, nothing else to install.** Search for "CSNet" in the **Add card** picker: heat pump overview, live water circuit, heating curve, performance (COP), system health, refrigerant circuit, temperatures, what ran, energy per day, power today against the usual day, and the energy signature with tomorrow's forecast. They find their entities by themselves (renamed entities too), use the electricity meter chosen in the settings and the power sensor next to it, show the cost with the price of the Energy dashboard, follow light and dark themes, and speak English, French and Spanish. ([#247](https://github.com/mmornati/home-assistant-csnet-home/pull/247))
- **More equipment.** Hot water tank mode and anti-legionella, actual fan coil speed, R290 primary water flow, and cascade unit counts, each created only when the unit reports it. Accounts with several installations are reported in the diagnostics. ([#245](https://github.com/mmornati/home-assistant-csnet-home/pull/245))

#### Documentation

New [Dashboard Cards](https://mmornati.github.io/home-assistant-csnet-home/wiki/Dashboard-Cards/) page, a short narrated tour video in English and French on the home page, and a [Release notes](https://mmornati.github.io/home-assistant-csnet-home/release-notes/) page with every version since 1.0.0. ([#248](https://github.com/mmornati/home-assistant-csnet-home/pull/248))

#### Tested on

A Yutaki S with two circuits (a Points curve and a Gradient curve), no hot water tank, no cooling and no pulse meter, on Home Assistant 2026.11. The cards were checked in the card picker, the editor and more-info dialogs, in light and dark themes, in English and French. The equipment sensors of #245 could not be checked live: that unit has none of that equipment.

## 2.13.0

*14 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.13.0)

New entities for what the unit is doing and how much heat it produces, a real COP from your own electricity meter, and controls limited to what your unit can actually do. No existing entity is renamed or removed.

#### Please read before updating

- **Climate entities offer fewer options on units that lack them.** `cool` is offered only where the unit has cooling, `heat_cool` only where it has auto, and the "silent" fan mode only on units with silent mode. Eco/comfort and hot water boost follow the same rule. If an automation or dashboard uses an option your unit never had, adjust it. Only an explicit "no" from the unit removes an option; nothing changes for values the unit does not report.
- **New entities appear** on the unit's device, with ids such as `binary_sensor.system_controller_compressor` and `sensor.system_controller_heat_produced_today`.

#### Added

- **Binary sensors: what the unit is running.** Compressor, defrost, water pumps 1 to 3, circuit 1 and 2 demand, and for units with a hot water tank the DHW electric heater and DHW recirculation. Backup heater, boiler, smart function input and forced off depend on what an installer fitted, so they are created disabled: enable the ones you have.
- **Heat produced, as recorded by CSNet.** Today, yesterday and this month, from the records behind the consumption page of the CSNet web app, read every 15 minutes. Split by use (space heating, cooling, hot water, pool) when the unit has several. Units with Hitachi's pulse meter also get the electricity the server recorded.
- **COP from your own electricity meter (optional).** A new setting, "Electricity meter of the heat pump": pick any Home Assistant energy sensor (kWh, Wh or MWh) that measures the heat pump, from any device or integration. You then get COP today, yesterday, this month and last month, as CSNet's heat divided by what your meter counted.
  - A day or month gets a COP only if the meter was read within 20 minutes of its start, so the first day shows nothing until midnight has passed, and the month figure starts with the next month. Readings are kept across restarts.
  - COP today uses heat and electricity both up to the last hour CSNet has delivered, so it updates once an hour.
  - Without a meter, the existing estimate from the compressor current is unchanged.
- **Eco offset per circuit and indoor board software** sensors.
- **Diagnostics** now include the most recent energy records, which helps when reporting a question about the heat or COP figures.

#### Changed

- **Fixed water temperature limits** come from the unit when it reports them.
- A new climate attribute, `deactivated_in_current_mode`, tells when a circuit is switched off in the mode the unit is running in.
- Sensors that depend on data the unit reports are added as soon as that data arrives, without a reload, if it was missing at startup.

#### Tested on

A Yutaki S with two circuits, no hot water tank, no cooling, no silent mode and no pulse meter. The COP was validated by replaying two days of a real three-phase meter's readings and CSNet's hourly records through the integration: 99 kWh of heat over 40.70 kWh metered gave 2.43, equal to the hand calculation.

Not tested on a real unit: hot water tank, pool, cooling and fan coil units, and units with a pulse meter. Their entities are only created when the unit reports the values; reports are welcome, with the diagnostics download attached.

## 2.12.0

*13 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.12.0)

This release comes from a full review of the integration against the CSNet Manager web app. It fixes wrong readings and repeated alarm notifications, makes orders to the unit safer, and adds a diagnostics download.

#### Please read before updating

- **Three-phase units (8 and 10 HP): power, energy and COP estimates change.** These units are now detected as three-phase, so the estimated consumption is about 2.9 times higher and the COP correspondingly lower, which is closer to reality. The Energy dashboard shows a step up from the day you update; earlier days keep their old values. Smaller units are unchanged; you can force single or three-phase in the integration's settings (#231).
- **Alarm notifications.** Each alarm is notified once. An alarm whose notification you dismissed is not notified again while it stays active, also after a restart. After updating you will get the notifications for currently active alarms one more time (#238).
- **About 20 technical sensors move to the "Diagnostic" section** of their device page and no longer appear in automatically generated dashboards: software versions, model and capacity codes, configuration flags, OTC types, connectivity. Entity ids, history and automations are not affected (#243).
- **Silent mode** is only sent to units that report having one. On other units the "silent" fan mode now answers with an error instead of sending an order (#240).

#### Fixed

- **Repeated alarm notifications** (issue #185): one failed request for the alarm list made the integration forget what it had notified and notify everything again. The alarm history sensor no longer drops to 0 either (#238).
- **Readings**
  - Heat output was not counted while the compressor ran with the thermostat satisfied (#234).
  - "No probe" markers (-127, -67) are no longer shown as temperatures (#234).
  - The status flags attributes decoded the wrong field (#234).
  - Daily energy is no longer restored from a previous day after a restart, and a failed poll no longer adds energy (#234).
  - The mode sensor showed "off" for a unit in auto (#234).
  - Swimming pool temperature is read from the unit status (#234).
- **Installations with several indoor units** read the limits, flags and temperatures of each unit instead of the first one's everywhere (#233).
- **Zone data could stay one poll behind** when part of a poll failed (#233).
- **An expired session no longer makes everything unavailable for a minute**: the integration signs in again inside the same poll (#233).
- **Alarm texts** use the language you chose (#233).
- **Climate**
  - Setpoints move in 0.5 °C steps for rooms and 1 °C for water circuits, as on the unit (#235).
  - In auto, temperature limits and the water circuit setpoint follow the mode the unit is running in (#235, #240).
  - A stopped zone reports "off"; a missing temperature no longer causes an error (#235).
  - 19.9 °C was sent as 19.8 °C (#240).
  - Silent mode used a key the server does not know (#240).
- **Configuration**
  - The reconfigure screen no longer sends the stored password to the browser; password fields are masked. Leave the password empty to keep the current one (#241).
  - Changing a setting no longer signs in to CSNet again (#241).
  - The temperature override and the alarm code filter can be emptied; an unreadable alarm code list is refused (#241).
  - The alarm options have labels in English, French and Spanish (#241).

#### Changed

- **Orders to the unit** are sent one at a time and at least 1.5 s apart. An accepted order shows in Home Assistant at once instead of at the next poll, and setting a water circuit temperature no longer blocks for 1.5 s (#242).
- **The alarm list is read every 5 minutes** instead of every minute; zone alarm codes still follow the normal interval (#238).
- **The unit's device shows its model** (for example "Yutaki S") instead of "HVAC System" (#243).

#### Added

- **Diagnostics download** from the integration's menu, with account, location and hardware identifiers removed. Attach it to bug reports (#232).

#### Internal

- The API client and coordinator live on the config entry (`runtime_data`); dead code removed; less work per poll when debug logging is off (#236, #237, #239).
- A scripted local test instance for contributors: `python3 scripts/test_ha.py` (#232).

#### Not verified on a real unit

The maintainer's unit has no silent mode, no fixed-temperature water circuit, no hot water tank, no pool and no active alarm. The fixes for those rest on the web app's code and on unit tests. Reports from units that have them are welcome.

## 2.11.3

*12 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.11.3)

#### What's Changed
##### Other Changes
* fix(sensor): divide water pressure by 50 again by @mmornati in [#230](https://github.com/mmornati/home-assistant-csnet-home/pull/230)


**Full changelog**: [2.11.2...2.11.3](https://github.com/mmornati/home-assistant-csnet-home/compare/2.11.2...2.11.3)

## 2.11.2

*11 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.11.2)

#### What's Changed
##### Other Changes
* fix(sensor): don't create compressor sensors the outdoor unit lacks (suction pressure, second cycle) by @mmornati in [#226](https://github.com/mmornati/home-assistant-csnet-home/pull/226)


**Full changelog**: [2.11.1...2.11.2](https://github.com/mmornati/home-assistant-csnet-home/compare/2.11.1...2.11.2)

## 2.11.1

*11 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.11.1)

#### What's Changed
##### Other Changes
* fix(migration): use per-entry device lookup on HA 2026.11+ by @mmornati in [#225](https://github.com/mmornati/home-assistant-csnet-home/pull/225)


**Full changelog**: [2.11.0...2.11.1](https://github.com/mmornati/home-assistant-csnet-home/compare/2.11.0...2.11.1)

## 2.11.0

*11 November 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.11.0)

#### What's Changed
##### Other Changes
* fix: stable zone ids across CSNet renames, correct water pressure, add circuit 2 water temperature by @mmornati in [#224](https://github.com/mmornati/home-assistant-csnet-home/pull/224)


**Full changelog**: [2.10.0...2.11.0](https://github.com/mmornati/home-assistant-csnet-home/compare/2.10.0...2.11.0)

## 2.10.0

*30 October 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/2.10.0)

#### What's Changed
##### Other Changes
* fix: drop async_timeout dependency, repair stale tests (#206) by @mmornati in [#208](https://github.com/mmornati/home-assistant-csnet-home/pull/208)
* ci: make HA compatibility checks fail for real, add Claude release review by @mmornati in [#209](https://github.com/mmornati/home-assistant-csnet-home/pull/209)
* fix(climate): migrate to native_* temperature properties (HA 2026.11 deprecation) by @mmornati in [#207](https://github.com/mmornati/home-assistant-csnet-home/pull/207)
* ci(ha-release-review): show Claude's error text when the review step fails by @mmornati in [#210](https://github.com/mmornati/home-assistant-csnet-home/pull/210)
* ci(ha-release-review): use Claude Max token, fall back to API key by @mmornati in [#211](https://github.com/mmornati/home-assistant-csnet-home/pull/211)
* ci(ha-release-review): call the Messages API directly instead of Claude Code by @mmornati in [#213](https://github.com/mmornati/home-assistant-csnet-home/pull/213)
* fix(api): back off on login failures, retry expired writes, raise UpdateFailed/ConfigEntryAuthFailed by @mmornati in [#214](https://github.com/mmornati/home-assistant-csnet-home/pull/214)
* fix(water_heater): follow the coordinator so the entity goes unavailable when a poll fails by @mmornati in [#217](https://github.com/mmornati/home-assistant-csnet-home/pull/217)
* docs: project landing page, API audit and unofficial-API disclaimer by @mmornati in [#212](https://github.com/mmornati/home-assistant-csnet-home/pull/212)
* fix: prepare for HA 2026.11 deprecations (water heater native_*, update listener) by @mmornati in [#219](https://github.com/mmornati/home-assistant-csnet-home/pull/219)
* docs: update known limitations for login backoff, reauth and 60 s floor by @mmornati in [#215](https://github.com/mmornati/home-assistant-csnet-home/pull/215)
* fix(api): retry alarm delete after an expired session by @mmornati in [#218](https://github.com/mmornati/home-assistant-csnet-home/pull/218)
* ci(ha-release-review): make the review model configurable by @mmornati in [#220](https://github.com/mmornati/home-assistant-csnet-home/pull/220)
* ci: label-triggered Claude fix workflow for HA release reviews by @mmornati in [#221](https://github.com/mmornati/home-assistant-csnet-home/pull/221)
* fix(ha-fix): stream tool-runner turns, use the reviewed HA version's source by @mmornati in [#222](https://github.com/mmornati/home-assistant-csnet-home/pull/222)


**Full changelog**: [v2.9.0...2.10.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.9.0...2.10.0)

## 2.9.0

*19 October 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.9.0)

#### What's Changed
##### Other Changes
* fix(ci): fix Hassfest requirements error and fork PR preview comment by @mmornati in [#205](https://github.com/mmornati/home-assistant-csnet-home/pull/205)
* Enhancement: Add cooling thermal power support, dedicated DHW tank sensor, and fix missing EVO mapping by @davigar1391 in [#196](https://github.com/mmornati/home-assistant-csnet-home/pull/196)


**Full changelog**: [v2.8.0...v2.9.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.8.0...v2.9.0)

## 2.8.0

*14 June 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.8.0)

#### What's Changed
##### Other Changes
* refactor(sensor): migrate to SensorEntity + SensorEntityDescription (fixes #199) by @mmornati in [#200](https://github.com/mmornati/home-assistant-csnet-home/pull/200)


**Full changelog**: [v2.7.1...v2.8.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.7.1...v2.8.0)

## 2.7.1

*31 May 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.7.1)

#### What's Changed
##### Other Changes
* fix(ci): add Python 3.14 detection for nightly compatibility tests by @mmornati in [#192](https://github.com/mmornati/home-assistant-csnet-home/pull/192)
* Feature: Add configurable alarm notification filtering (#193) by @mmornati in [#194](https://github.com/mmornati/home-assistant-csnet-home/pull/194)
* Fix cooling min temperature locked at 20°C for water circuits by @mmornati in [#198](https://github.com/mmornati/home-assistant-csnet-home/pull/198)


**Full changelog**: [v2.7.0...v2.7.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.7.0...v2.7.1)

## 2.7.0

*22 February 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.7.0)

#### What's Changed
##### Other Changes
* feat: expose actual Output Power sensors (#166) by @mmornati in [#167](https://github.com/mmornati/home-assistant-csnet-home/pull/167)
* Remove unused is_yutaki method by @mmornati in [#169](https://github.com/mmornati/home-assistant-csnet-home/pull/169)
* test: add missing test for coordinator alarm notification by @mmornati in [#170](https://github.com/mmornati/home-assistant-csnet-home/pull/170)
* Fix temperature oscillation for Yutampo/water heaters (Issue #141) by @mmornati in [#158](https://github.com/mmornati/home-assistant-csnet-home/pull/158)
* 🧪 Add tests for CSNet Home number entity by @mmornati in [#180](https://github.com/mmornati/home-assistant-csnet-home/pull/180)
* Refactor CSNetHomeInstallationSensor state logic by @mmornati in [#168](https://github.com/mmornati/home-assistant-csnet-home/pull/168)
* ⚡ Optimize sensor data lookup to O(1) by @mmornati in [#171](https://github.com/mmornati/home-assistant-csnet-home/pull/171)
* Refactor API data extraction logic by @mmornati in [#172](https://github.com/mmornati/home-assistant-csnet-home/pull/172)
* Implement robust API response sanitization for fixtures by @mmornati in [#173](https://github.com/mmornati/home-assistant-csnet-home/pull/173)
* Refactor get_temperature_limits to use configuration map by @mmornati in [#177](https://github.com/mmornati/home-assistant-csnet-home/pull/177)
* Refactor CSNetHomeCompressorSensor state logic by @mmornati in [#174](https://github.com/mmornati/home-assistant-csnet-home/pull/174)
* Refactor coordinator update method for better maintainability by @mmornati in [#175](https://github.com/mmornati/home-assistant-csnet-home/pull/175)
* ⚡ Parallelize independent API calls in coordinator update by @mmornati in [#176](https://github.com/mmornati/home-assistant-csnet-home/pull/176)
* Refactor sensor setup to use configuration lists by @mmornati in [#178](https://github.com/mmornati/home-assistant-csnet-home/pull/178)
* ⚡ Optimize CSNetHomeClimate by inheriting from CoordinatorEntity by @mmornati in [#179](https://github.com/mmornati/home-assistant-csnet-home/pull/179)
* Alarm Management Improvements by @mmornati in [#181](https://github.com/mmornati/home-assistant-csnet-home/pull/181)


**Full changelog**: [v2.6.0...v2.7.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.6.0...v2.7.0)

## 2.6.0

*19 February 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.6.0)

#### What's Changed
##### Other Changes
* 🔒 Redact PII in debug logs by @mmornati in [#159](https://github.com/mmornati/home-assistant-csnet-home/pull/159)
* ⚡ Reuse ClientSession for Connection Pooling by @mmornati in [#160](https://github.com/mmornati/home-assistant-csnet-home/pull/160)
* Refactor HVAC mode setting logic in api.py by @mmornati in [#161](https://github.com/mmornati/home-assistant-csnet-home/pull/161)
* 🧪 Add unit tests for helpers.py by @mmornati in [#162](https://github.com/mmornati/home-assistant-csnet-home/pull/162)
* Add reconfiguration flow with validation and i18n by @mmornati in [#152](https://github.com/mmornati/home-assistant-csnet-home/pull/152)
* ⚡ Optimize get_alarm_origin with O(1) lookups by @mmornati in [#165](https://github.com/mmornati/home-assistant-csnet-home/pull/165)
* fix: Restore missing implementation from PR #155 (new sensors + Spanish language) by @mmornati in [#164](https://github.com/mmornati/home-assistant-csnet-home/pull/164)


**Full changelog**: [v2.5.0...v2.6.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.5.0...v2.6.0)

## 2.5.0

*8 February 2026* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.5.0)

#### What's Changed
##### Other Changes
* Added new functions by @davigar1391 in [#155](https://github.com/mmornati/home-assistant-csnet-home/pull/155)
* feat: Add waterOutlet3Temp (TWO3) external tank temperature sensor by @mmornati in [#156](https://github.com/mmornati/home-assistant-csnet-home/pull/156)


**Full changelog**: [v2.4.0...v2.5.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.4.0...v2.5.0)

## 2.4.0

*13 December 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.4.0)

#### What's Changed
##### 🚀 Enhancements
* ✨ Add Swimming Pool (SWP) Support by @mmornati in [#105](https://github.com/mmornati/home-assistant-csnet-home/pull/105)


**Full changelog**: [v2.3.8...v2.4.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.8...v2.4.0)

## 2.3.8

*13 December 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.8)

#### What's Changed
##### 🐛 Bug Fixes
* Fix device_info KeyError causing HA crashes with Versatile Thermostat (Closes #140) by @mmornati in [#142](https://github.com/mmornati/home-assistant-csnet-home/pull/142)
##### Other Changes
* Fix: Replace % with # in password field to match CSNet API behavior by @mmornati in [#145](https://github.com/mmornati/home-assistant-csnet-home/pull/145)


**Full changelog**: [v2.3.7...v2.3.8](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.7...v2.3.8)

## 2.3.7

*24 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.7)

#### What's Changed
##### Other Changes
* Add manual override for Legacy Fan Coil support by @davigar1391 in [#135](https://github.com/mmornati/home-assistant-csnet-home/pull/135)


**Full changelog**: [v2.3.6...v2.3.7](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.6...v2.3.7)

## 2.3.6

*22 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.6)

#### What's Changed
##### Other Changes
* Fix issue #137: Correct water heater current_temperature reading by @mmornati in [#138](https://github.com/mmornati/home-assistant-csnet-home/pull/138)


**Full changelog**: [v2.3.5...v2.3.6](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.5...v2.3.6)

## 2.3.5

*19 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.5)

#### What's Changed
##### 🐛 Bug Fixes
* Fix: Add missing helpers.py module to resolve critical startup error by @mmornati in [#134](https://github.com/mmornati/home-assistant-csnet-home/pull/134)


**Full changelog**: [v2.3.4...v2.3.5](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.4...v2.3.5)

## 2.3.4

*19 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.4)

#### What's Changed
##### Other Changes
* Dynamic Fan Coil Model Support & State Fix by @davigar1391 in [#133](https://github.com/mmornati/home-assistant-csnet-home/pull/133)

#### New Contributors
* @davigar1391 made their first contribution in [#133](https://github.com/mmornati/home-assistant-csnet-home/pull/133)

**Full changelog**: [v2.3.3...v2.3.4](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.3...v2.3.4)

## 2.3.3

*15 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.3)

#### What's Changed
##### Other Changes
* Fix issue #131: Add temperature limits validation matching JavaScript logic by @mmornati in [#132](https://github.com/mmornati/home-assistant-csnet-home/pull/132)


**Full changelog**: [v2.3.2...v2.3.3](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.2...v2.3.3)

## 2.3.2

*11 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.2)

#### What's Changed
##### Other Changes
* fix: Correct pump speed unit from m/s to percentage (Issue #128) by @mmornati in [#129](https://github.com/mmornati/home-assistant-csnet-home/pull/129)


**Full changelog**: [v2.3.1...v2.3.2](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.1...v2.3.2)

## 2.3.1

*9 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.1)

#### What's Changed
##### Other Changes
* Fix thermostat limit handling and add packaging helper by @mmornati in [#125](https://github.com/mmornati/home-assistant-csnet-home/pull/125)
* Fix #124: Negative Temperature Overflow in Compressor Sensors by @mmornati in [#126](https://github.com/mmornati/home-assistant-csnet-home/pull/126)


**Full changelog**: [v2.3.0...v2.3.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.3.0...v2.3.1)

## 2.3.0

*8 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.3.0)

#### What's Changed
##### Other Changes
* feat: Add fixed water temperature control for C1/C2 circuits (Issue #120) by @mmornati in [#121](https://github.com/mmornati/home-assistant-csnet-home/pull/121)


**Full changelog**: [v2.2.1...v2.3.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.2.1...v2.3.0)

## 2.2.1 — Water Temperature Control & Operation Status Fixes

*7 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.2.1)

#### 🎯 Overview
v2.2.1 includes important bug fixes for water temperature control synchronization and outdoor unit operation status mapping, plus enhanced documentation for fixed water temperature features.

#### ✨ New Features

##### Fixed Water Temperature Control (Issue #120)
- **New Number Entities**: Added dedicated number entities for controlling fixed water supply temperatures
  - `number.{zone}_fixed_water_temperature_heating_c1/c2`
  - `number.{zone}_fixed_water_temperature_cooling_c1/c2`
- **Circuit-Level Settings**: Fixed water temperature controls apply to both air zones (1,2) and water zones (5,6) of the same circuit
- **OTC Dependency**: Entities automatically appear only when OTC (Outdoor Temperature Compensation) type is set to "FIX"
- **Climate Entity Behavior**: 
  - Air circuits always show editable room temperature
  - Water circuits show fixed temperature when OTC is FIX, otherwise unavailable
- **Comprehensive Documentation**: Added detailed user guide in Climate Control documentation

#### 🐛 Bug Fixes

##### Outdoor Unit Operation Status Alignment (Issue #122)
- **Fixed Status Mapping**: Corrected operation status codes to properly align with CSNet constants (0-11)
- **Status Codes**:
  - 0: Off
  - 1: Cooling Demand Off
  - 2: Cooling Thermostat Off
  - 3: Cooling Thermostat On
  - 4: Heating Demand Off
  - 5: Heating Thermostat Off
  - 6: Heating Thermostat On
  - 7: DHW Off
  - 8: DHW On
  - 9: Swimming Pool Off
  - 10: Swimming Pool On
  - 11: Alarm
- **Defrost Clarification**: Removed incorrect "defrost" label when unit is heating; now properly exposed `defrosting` flag as separate attribute
- **Enhanced Attributes**: Compressor sensor now includes `status_text`, `raw_value`, and `defrosting` flag for better diagnostics

##### Immediate Data Sync
- **API Consistency**: Added 1.5-second delay before coordinator refresh to ensure server processes changes
- **async_refresh()**: Changed from `async_request_refresh()` to `async_refresh()` to wait for completion
- **Applied to Both**: Water temperature and climate entity now refresh data immediately after setting values

#### 📝 Documentation Enhancements

- **Fixed Water Temperature Guide**: Comprehensive user documentation in Climate Control section
  - Explains OTC modes and Fixed mode requirements
  - Shows how to enable fixed temperature control
  - Includes UI, service call, and automation examples
  - Troubleshooting guide for common issues

#### 🔧 Technical Changes

##### File Changes
- `custom_components/csnet_home/number.py` - New file with fixed water temperature number entities
- `custom_components/csnet_home/climate.py` - Updated OTC handling and async refresh logic
- `custom_components/csnet_home/api.py` - Added helper methods for fixed temperature operations
- `custom_components/csnet_home/__init__.py` - Registered NUMBER platform
- `custom_components/csnet_home/sensor.py` - Fixed outdoor operation status mapping
- `docs/wiki/Climate-Control.md` - Added comprehensive fixed water temperature documentation

##### Commits Included
- **#121**: feat: Add fixed water temperature control for C1/C2 circuits (Issue #120)
- **#123**: fix: align outdoor operation status mapping with CSNet constants

#### ✅ Testing
All changes pass:
- ✅ black (code formatting)
- ✅ codespell (spelling)
- ✅ flake8 (style guide)
- ✅ bandit (security)
- ✅ pylint (code analysis)
- ✅ mypy (type checking)

#### 📦 Compatibility
- Home Assistant 2023.1.0+
- All device types supported
- Backward compatible with v2.2.0

#### 🙏 Contributors
- [@mmornati](https://github.com/mmornati)

**Compare**: [v2.2.0...v2.2.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.2.0...v2.2.1)

## 2.2.0

*3 November 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.2.0)

#### What's Changed
##### Other Changes
* feat: Add comprehensive compressor and outdoor unit monitoring sensors by @mmornati in [#119](https://github.com/mmornati/home-assistant-csnet-home/pull/119)


**Full changelog**: [v2.1.1...v2.2.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.1.1...v2.2.0)

## 2.1.1

*27 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.1.1)

#### What's Changed
##### 🚀 Enhancements
* Add Comprehensive User Documentation with Automated GitHub Pages Deployment by @mmornati in [#103](https://github.com/mmornati/home-assistant-csnet-home/pull/103)
* feat: added a suite to make a local integration testing of the automation by @mmornati in [#102](https://github.com/mmornati/home-assistant-csnet-home/pull/102)
##### Other Changes
* feat: Comprehensive Home Assistant Compatibility Testing Infrastructure by @mmornati in [#104](https://github.com/mmornati/home-assistant-csnet-home/pull/104)
* Fix broken internal documentation links by @mmornati in [#106](https://github.com/mmornati/home-assistant-csnet-home/pull/106)
* Fix internal documentation links for MkDocs compatibility by @mmornati in [#107](https://github.com/mmornati/home-assistant-csnet-home/pull/107)
* Fix temperature limits and add configurable override by @mmornati in [#117](https://github.com/mmornati/home-assistant-csnet-home/pull/117)


**Full changelog**: [v2.1.0...v2.1.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.1.0...v2.1.1)

## 2.1.0

*24 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.1.0)

#### What's Changed
##### 🚀 Enhancements
* feat: Expose OTC (Outdoor Temperature Compensation) Settings (Issue #71) by @mmornati in [#101](https://github.com/mmornati/home-assistant-csnet-home/pull/101)
##### Other Changes
* Improve outdoor temperature sensor naming for better user experience by @Copilot in [#99](https://github.com/mmornati/home-assistant-csnet-home/pull/99)


**Full changelog**: [v2.0.0...v2.1.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v2.0.0...v2.1.0)

## 2.0.0

*23 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v2.0.0)

### 🎉 Release v2.0.0

This is a major release with significant new features, enhancements, and bug fixes. This release adds comprehensive diagnostics, enhanced HVAC control, improved alarm handling, and better system monitoring capabilities.

#### ✨ New Features & Enhancements

##### HVAC Control Improvements
- **Auto HVAC Mode Support** (#90) - Added support for automatic HVAC mode, allowing the system to automatically switch between heating and cooling
- **Silent/Quiet Mode Support** (#91) - Introduced silent/quiet mode control for quieter operation
- **Dynamic Temperature Limits from API** (#92) - Temperature limits are now dynamically fetched from the API for more accurate control
- **Fan Speed Control for Fan Coil Systems** (#93) - Added fan speed control capabilities for fan coil systems (Issue #66)

##### Diagnostic & Monitoring Sensors
- **WiFi Signal and Connectivity Sensors** (#94) - Added sensors to monitor WiFi signal strength and connectivity status (Issue #72)
- **System Configuration Diagnostic Sensors** (#96) - Added comprehensive system configuration diagnostic sensors (Issue #78)
- **Central Control Configuration Diagnostic Sensors** (#82) - Added diagnostic sensors for central control configuration
- **Weather Temperature Sensor** (#97) - Added outdoor weather temperature sensor integration (Issue #79)
- **Operation Status Decoder** (#98) - Decode operation status values to human-readable text for better understanding (Issue #67)

##### Device Management
- **System Controller Rename** (#83) - Renamed installation device to 'System Controller' for better clarity

##### Enhanced Alarm Handling
- **Enhanced Alarm Handling** (#95) - Improved alarm detection and handling capabilities (Issue #75)

#### 🐛 Bug Fixes

- **Fix Heating Control for elementType 5 Devices** (#59) - Fixed heating control by using correct circuit parameters for elementType 5 devices
- **Increased Maximum Heating Temperature** (#60) - Adjusted maximum heating temperature limits
- **Fix TypeError on Temperature Change** (#62) - Fixed TypeError when sensor_data becomes None during temperature changes

#### 🔧 Dependency Updates

- Bump codecov/codecov-action from 4 to 5 (#84)
- Bump peter-evans/create-or-update-comment from 4 to 5 (#85)
- Bump actions/setup-python from 5.3.0 to 6.0.0 (#86)
- Bump peter-evans/find-comment from 3 to 4 (#87)
- Bump actions/github-script from 7 to 8 (#88)

#### 📊 Statistics

- **15 Pull Requests** merged
- **9 New Features/Enhancements**
- **3 Bug Fixes**
- **5 Dependency Updates**

#### 🙏 Contributors

Thank you to all contributors who made this release possible!

---

**Full changelog**: [v1.4.2...v2.0.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.4.2...v2.0.0)

## 1.4.2 — Diagnostic Sensors & Temperature Limit Update

*23 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.4.2)

#### 🎯 What's New in v1.4.2

This release adds diagnostic capabilities to help troubleshoot heat pump control issues, increases the maximum heating temperature limit, and improves device naming for better clarity.

---

#### ✨ Features

##### 🔍 Central Control Configuration Diagnostic Sensors (#82)

Added four new diagnostic sensors to help users identify and troubleshoot why CSNET Home commands might not be working:

**New Sensors:**

1. **Central Config** (`central_config`)
   - Displays the current control mode setting on the heat pump LCD
   - Possible values: Unit Only, RT Only, Unit & RT, Total Control, Total Control+
   - ⚠️ Shows warning indicator when value is insufficient for remote control (< 3)

2. **LCD Software Version** (`lcd_software_version`)
   - Displays the LCD firmware version in hex format (e.g., `0x0222`)
   - Helps determine if firmware supports remote control features

3. **Unit Model** (`unit_model`)
   - Shows the heat pump model name (Yutaki S, SC, S80, M, SC Lite, or Yutampo)
   - Different models have different control requirements

4. **Central Control Enabled** (`central_control_enabled`)
   - **Binary sensor** indicating if remote control is properly configured
   - **ON**: Commands from CSNET Home will be accepted by the heat pump
   - **OFF**: Unit will ignore remote commands (needs LCD menu configuration)
   - Implements the same logic used in the CSNET web interface

**Problem This Solves:**

Users were encountering the error: *"Le réglage de la commande centrale n'est pas défini sur « Total »"* when trying to control their heat pump. This occurred when the heat pump's LCD was not configured for centralized control. These sensors make the configuration status visible in Home Assistant.

**How to Fix Control Issues:**

If `central_control_enabled` shows **OFF**:
1. Access the heat pump LCD menu
2. Navigate to: **Settings → Control Settings → Central Control**
3. Change to **"Total"** control mode
4. Save the configuration

All sensors read from the existing `/data/installationdevices` API endpoint and appear under the "System Controller" device.

##### 🏷️ Improved Device Naming (#83)

**Device Naming Improvements:**

1. **Installation Device Renamed:**
   - **Old:** "Installation Global"  
   - **New:** "System Controller"
   - Better reflects its role as the main heat pump controller/unit

2. **Enhanced Device Models:**
   - **Zone devices:** `PAC ATW-IOT-01` → `PAC Remote Controller`
   - **System Controller:** `PAC Installation` → `HVAC System` 
   - **API fallback:** `ATW-IOT-01` → `Remote`

**Benefits:**
- More accurate naming (ATW-IOT-01 is the IoT gateway, not the controller)
- Language-neutral device names
- Clearer device identification in Home Assistant UI
- Better represents the actual hardware functions

**⚠️ Breaking Change Notice:**
This naming change may affect automations and dashboards that reference device names. Please update any:
- Automations using device triggers/conditions
- Dashboards with hardcoded device references
- Templates referencing the old device names

##### 🌡️ Increased Maximum Heating Temperature (#60)

**Changed:** Maximum heating temperature limit increased from **35°C to 55°C**

- Provides more flexibility for users who need higher temperatures
- Aligns better with heat pump capabilities (web app shows up to 80°C for some installations)
- 55°C provides a reasonable balance between efficiency and flexibility

**Credit:** Thanks to @validide for this contribution!

---

#### 🔧 Technical Details

##### Files Changed
- `custom_components/csnet_home/sensor.py` - Added diagnostic sensors + updated device naming
- `custom_components/csnet_home/api.py` - Updated device model naming
- `custom_components/csnet_home/climate.py` - Updated device model naming  
- `custom_components/csnet_home/water_heater.py` - Updated device model naming
- `custom_components/csnet_home/const.py` - Increased max temperature limit
- `tests/test_sensor.py` - Added comprehensive tests for new sensors + updated naming tests
- `tests/test_api.py` - Updated tests for new device naming

##### Testing
- ✅ All 46 tests passing
- ✅ 100% code coverage maintained
- ⚠️ **Breaking change:** Device naming updates may require automation/dashboard updates

---

#### 📊 Statistics

- **3 PRs merged** (#60, #82, #83)
- **550+ lines added**
- **40+ lines changed**
- **2+ contributors**

---

#### 🙏 Contributors

Thank you to everyone who contributed to this release:
- @validide - Maximum temperature enhancement
- @mmornati - Diagnostic sensors implementation + device naming improvements

---

#### 📝 Upgrade Notes

##### For Most Users (Non-Breaking)
- The diagnostic sensors will appear automatically under your "System Controller" device
- Temperature limits are automatically increased

##### For Users with Automations/Dashboards (Breaking Changes)
1. **Check your automations** that use device triggers/conditions
2. **Update dashboard references** from "Installation Global" to "System Controller"  
3. **Review templates** that reference device names
4. **Test all affected automations** after upgrade

The device entity IDs remain the same - only display names have changed.

---

#### 🔜 Coming Next

- Additional diagnostic capabilities based on user feedback
- Further UI/UX improvements

---

**Full changelog**: [v1.4.1...v1.4.2](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.4.1...v1.4.2)

## 1.4.1 — Bug Fix Release

*22 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.4.1)

#### What's Changed

##### Bug Fixes
* **Fix TypeError when sensor_data becomes None during temperature change** (#62)
  - Resolved an issue where  could become  during temperature updates, causing a TypeError
  - Added proper None checks in the climate entity's  method
  - Prevents Home Assistant from logging errors when sensor data temporarily becomes unavailable
  - Added comprehensive test coverage for this scenario

##### Technical Details
This patch release addresses a race condition that could occur when updating climate entity data, improving the stability and reliability of the integration.

**Full changelog**: [v1.4.0...v1.4.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.4.0...v1.4.1)

## 1.3.1

*20 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.3.1)

#### What's Changed
##### 🚀 Bug Fixing
* fix: problem in changing HVAC modes in some contexts


**Full changelog**: [v1.2.3...v1.3.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.2.3...v1.3.1)

## 1.3.0

*19 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.3.0)

##### Summary
- Fix and enhance climate entity using elements API:
  - Correct HVAC mode mapping (off/heat/cool) and actions (heating/cooling/idle)
  - Add presets (comfort/eco) from `ecocomfort`
  - Expose extra attributes: `real_mode`, `operation_status`, `timer_running`, `alarm_code`, `c1_demand`, `c2_demand`, `doingBoost`
  - Implement `turn_on`/`turn_off` behavior
- Add unit tests for climate entity
- Improve README with features, quick start, local testing, and known limitations
- Add PR preview workflow to attach a ZIP artifact to every PR
- Lint/quality fixes (flake8, pylint) and pre-commit stability (Bandit/pbr)

##### Motivation
- Align entity behavior with data available from the elements endpoint
- Facilitate pre-merge testing via downloadable ZIP from PR runs
- Improve developer and user documentation and testing ergonomics
- Resolve pre-commit issues to keep CI green

##### Changes
- `custom_components/csnet_home/climate.py`:
  - Fix mode logic, presets, actions; add extra attributes and on/off
- `custom_components/csnet_home/sensor.py`:
  - Clean no-else-return; minor state logic cleanup
- `custom_components/csnet_home/api.py`:
  - Remove unused import; document `get_current_temperature`; clean no-else-return
- `tests/test_climate.py`:
  - New tests for modes, presets, actions, attributes, on/off, temperature, unique_id
- `README.md`:
  - Features, Quick Start, local testing, known limitations, link to discussion
- `.github/workflows/pr-preview.yaml`:
  - New workflow: builds and uploads `hass-custom-csnet-home.zip` to PR as artifact and comments with run link
- `.pre-commit-config.yaml`:
  - Ensure Bandit hook installs `pbr`
- `custom_components/csnet_home/requirements-dev.txt`:
  - Add `bandit` and `pbr` to support local runs

##### How to test
- Unit tests
  - Run: `python -m venv .venv && . .venv/bin/activate && pip install -r custom_components/csnet_home/requirements-dev.txt -r custom_components/csnet_home/requirements.txt && pytest -q`
- Pre-commit
  - Run: `pre-commit clean && pre-commit install --install-hooks && pre-commit run --all-files`
- PR Preview ZIP
  - On this PR, check the bot comment for the Actions run link
  - Download artifact `csnet_home-pr-preview`
  - Unzip into `YOUR_HASS_CONFIG_DIRECTORY/custom_components/csnet_home`
  - Restart HA and validate entity behavior (modes, presets, actions)

##### Backwards compatibility
- No breaking config changes expected
- AUTO hvac mode not exposed as settable (documented in README)

##### Related
- Parameter discussion and mapping ideas: https://github.com/mmornati/home-assistant-csnet-home/discussions/21

## 1.2.3

*9 October 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.2.3)

#### What's Changed
##### Other Changes
* Fixing Cooling temperature set by @CrazYoshi in [#44](https://github.com/mmornati/home-assistant-csnet-home/pull/44)
* Hvac mode fix by @CrazYoshi in [#51](https://github.com/mmornati/home-assistant-csnet-home/pull/51)
* Fix: allow HVAC to start also in COOL and AUTO mode by @MiquelT in [#50](https://github.com/mmornati/home-assistant-csnet-home/pull/50)

#### New Contributors
* @MiquelT made their first contribution in [#50](https://github.com/mmornati/home-assistant-csnet-home/pull/50)

**Full changelog**: [v1.2.2...v1.2.3](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.2.2...v1.2.3)

## 1.2.2

*2 April 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.2.2)

#### What's Changed
##### Other Changes
* multiple sensors by @CrazYoshi in [#37](https://github.com/mmornati/home-assistant-csnet-home/pull/37)


**Full changelog**: [v1.2.1...v1.2.2](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.2.1...v1.2.2)

## 1.2.1

*8 March 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.2.1)

#### What's Changed
##### 🚀 Enhancements
* feat: using detected XSRF token instead of statics by @mmornati in [#30](https://github.com/mmornati/home-assistant-csnet-home/pull/30)
##### 🐛 Bug Fixes
* Fix for current heating temperature by @CrazYoshi in [#25](https://github.com/mmornati/home-assistant-csnet-home/pull/25)
* Fix for setting temperature by @CrazYoshi in [#29](https://github.com/mmornati/home-assistant-csnet-home/pull/29)

#### New Contributors
* @CrazYoshi made their first contribution in [#25](https://github.com/mmornati/home-assistant-csnet-home/pull/25)

**Full changelog**: [v1.2.0...v1.2.1](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.2.0...v1.2.1)

## 1.2.0

*26 February 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.2.0)

#### What's Changed
##### 🚀 Enhancements
* feat: add heating information in the UI by @mmornati in [#23](https://github.com/mmornati/home-assistant-csnet-home/pull/23)


**Full changelog**: [v1.1.0...v1.2.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.1.0...v1.2.0)

## 1.1.0

*17 February 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.1.0)

### Release 1.1.0

This release is adding the **full management for the Water Heater** connected to the Hitachi heat pump. A great first contribution from @MakeTotalSense 🎉 



#### What's Changed
##### 🚀 Enhancements
* feat: upload coverage result to codecov by @mmornati in [#18](https://github.com/mmornati/home-assistant-csnet-home/pull/18)
* Issue 11 by @MakeTotalSense in [#19](https://github.com/mmornati/home-assistant-csnet-home/pull/19)

#### New Contributors
* @MakeTotalSense made their first contribution in [#19](https://github.com/mmornati/home-assistant-csnet-home/pull/19)

**Full changelog**: [v1.0.1...v1.1.0](https://github.com/mmornati/home-assistant-csnet-home/compare/v1.0.1...v1.1.0)

## 1.0.1

*2 February 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.0.1)

### Release 1.0.1

This release is full made by @MakeTotalSense 🥳 🎉  A **big** **big** thanks to him for this big contribution.

There are some major fixes related to missing or not correctly working functions and a big improvement (a first step, another one will be added to the next release) to correctly support the Water Heater.
In this version is added to HomeAssistant as a `ClimateEntity`. This allows to change the temperature but the most important feature (force an heating mode) is still missing.


#### 🚀 Enhancements
- fix: settings for water heater temperature (#15)
- fix: added max/min temperatures based on device type (#12)

#### 🐛 Bug Fixes
- fix: added missing preset modes changes (#17)
- fix: Prevent breaking data when names are missing (#5)
- fix: current temperature not updated (#3)

#### 📚 Documentation
- feat: documentation improvements (#7)

#### 🧰 Maintenance
- Merge pull request #1 from mmornati/dependabot/github_actions/actions/setup-python-5.4.0
- build(deps): bump actions/setup-python from 5.3.0 to 5.4.0

## 1.0.0

*26 January 2025* · [GitHub release](https://github.com/mmornati/home-assistant-csnet-home/releases/tag/v1.0.0)

### First Release

First Integration release version supporting Hitachi Yutaki and creating Climate Components and sensors in Home Assistant.



**Full Changelog**: https://github.com/mmornati/home-assistant-csnet-home/commits/v1.0.0
