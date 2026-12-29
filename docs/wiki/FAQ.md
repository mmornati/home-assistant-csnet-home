# Frequently Asked Questions (FAQ)

Quick answers to common questions about the CSNet Home (unofficial, for Hitachi) integration.

---

## General Questions

### What is this integration?

The CSNet Home (unofficial, for Hitachi) integration connects your Hitachi heat pump system to Home Assistant using the CSNet Manager cloud service. It allows you to control and monitor your heating/cooling system directly from Home Assistant.

### Which Hitachi systems are supported?

Any Hitachi heat pump equipped with the **ATW-IOT-01 module** that works with the CSNet Manager service. This includes:
- Yutaki S, SC, S80, M models
- Yutampo models  
- Systems with single or multiple zones
- Systems with or without DHW (hot water)
- Systems with a swimming pool circuit
- Fan coil compatible systems

See [Supported Devices](../SUPPORTED_DEVICES.md) for detailed compatibility.

### Do I need a CSNet Manager account?

Yes. You need an active CSNet Manager account with your system registered. This is the same account you use for the CSNet Manager mobile app or website.

### Is this cloud-based or local control?

**Cloud-based**. The integration communicates with Hitachi's CSNet Manager cloud service. It does NOT communicate directly with your heat pump locally. This means:
- Works wherever Home Assistant has internet access
- Uses the same (unofficial) web API as the CSNet Manager website
- Requires an internet connection
- Some latency in commands (5-10 seconds)

### Is this official from Hitachi?

No, this is a **community-developed integration**. It was built by observing how the CSNet Manager web application talks to its own service, since Hitachi doesn't provide an official API. Hitachi can change that interface at any time, which can break the integration until it is updated.

---

## Installation & Setup

### How do I install it?

Three methods:
1. **HACS** (recommended) - Easiest updates
2. **Manual from Release** - Download ZIP from GitHub
3. **Manual from Source** - Clone repository

See complete instructions: [Installation Guide](Installation-Guide.md)

### Do I need HACS?

No, HACS is optional but recommended. You can install manually if you prefer.

### Can I use this with Home Assistant Core?

Yes! The integration works with all Home Assistant installation types:
- Home Assistant OS
- Home Assistant Container (Docker)
- Home Assistant Core (Python venv)
- Home Assistant Supervised

### What Home Assistant version do I need?

Use a current Home Assistant release. The integration is only tested against recent versions.

### How do I update the integration?

**Via HACS**: HACS will notify when updates available. Click Update.

**Manually**: Download new release, replace files, restart Home Assistant.

---

## Configuration

### What credentials do I use?

Use your **CSNet Manager** credentials - the same username and password you use for:
- CSNet Manager mobile app
- CSNet Manager website (www.csnetmanager.com)

### What is the scan interval?

How often Home Assistant checks for updates from CSNet Manager. Default is 60 seconds.

**Recommendations**:
- **60 seconds** - Default, and the lowest value the integration accepts
- **120-180 seconds** - Less load on CSNet Manager, slower updates

Each poll makes 2 requests to csnetmanager.com, and a few slower ones are added every 5 and 15 minutes, so the integration does not accept values below 60 seconds. See [Configuration Guide](Configuration-Guide.md#scan-interval).

### Can I change settings after setup?

Yes. Go to Settings → Devices & Services → CSNet Home (unofficial, for Hitachi) → ⋮ → **Reconfigure**.

You can change every setting from the initial setup: credentials, scan interval, language, maximum temperature override, fan coil control model and alarm notification options. The integration reloads automatically after saving.

### Why does it need my CSNet password?

The integration must log in to CSNet Manager on your behalf to retrieve data and send commands. Your credentials are stored in the integration's config entry in Home Assistant's `.storage` folder, like other integrations' credentials, so protect your Home Assistant backups and configuration directory.

---

## Features & Capabilities

### What can I control?

**Climate (per zone)**:
- Turn on/off
- Set target temperature
- Change HVAC mode (Heat/Cool/Auto/Off)
- Switch preset (Eco/Comfort)
- Fan modes (silent or speed control)

**Water Heater** (if you have DHW):
- Turn on/off
- Set temperature
- Change mode (Off/Eco/Performance)

**Swimming Pool** (if present):
- Turn on/off
- Set temperature (24-33°C)

**Fixed water temperature** (water circuits whose OTC type is Fixed):
- Set heating/cooling water temperature through number entities

### What can I monitor?

**Zone Sensors**:
- Current & target temperature
- Operation status
- Alarm codes
- WiFi signal & connectivity

**System Sensors**:
- Water temperature (in/out)
- Water flow & pressure
- Outdoor temperature
- Pump speed
- Defrost status
- OTC settings
- Estimated power, energy and COP
- Compressor and outdoor unit telemetry
- And many more!

See complete list: [Sensors Reference](Sensors-Reference.md)

### Can I control multiple zones independently?

Yes! Each zone/thermostat gets its own climate entity that can be controlled independently.

### Does it work with Alexa/Google Home?

Yes, through Home Assistant. If you've connected Home Assistant to Alexa or Google Home, you can expose these climate entities and control them via voice.

### Is there a ready-made dashboard?

Yes. The integration ships fourteen dashboard cards (overview, live water circuit, heating curve, COP, health, connection, energy charts and more). Search for **CSNet** in the **Add card** picker, or paste the example view from [Dashboard Cards](Dashboard-Cards.md). No other card has to be installed.

### Can I see my heating curve (water law)?

CSNet does not report the curve values, only which kind of curve each circuit uses. Copy the values from the unit controller into the integration options (**Configure**) and you get a sensor with the water temperature the curve asks for, and the **Heating curve** card draws it. See [Heating Curve Values](Advanced-Features.md#heating-curve-values-water-law).

### Can I create automations?

Absolutely! All entities can be used in Home Assistant automations, scripts, and scenes. Check the automation examples in [Climate Control](Climate-Control.md) and [Water Heater Control](Water-Heater-Control.md) pages.

---

## Operation

### How fast do commands execute?

Commands typically take **5-15 seconds** to execute because they go through the cloud:
1. Home Assistant → CSNet Manager (cloud)
2. CSNet Manager → Your heat pump
3. Confirmation back

This is normal for cloud-based control.

### How often does data update?

Every **scan_interval** seconds (default: 60). Not real-time, but sufficient for most use cases.

### Will this interfere with the CSNet Manager app?

No. Both can be used simultaneously. Changes made in either place will sync (after the next update cycle).

### What happens if my internet goes down?

- Home Assistant loses connection to CSNet Manager
- Entities stop updating
- You can't control via Home Assistant
- **BUT** your heat pump continues operating with its last settings
- Physical controls still work
- When internet returns, connection restores automatically

### What happens if CSNet Manager service is down?

Same as internet down - you lose control via Home Assistant but the heat pump continues operating normally. You can still use physical controls.

---

## Zones & Circuits

### What's the difference between zones and circuits?

**Circuit** (C1, C2): Physical hydraulic circuit from heat pump
- C1 = First heating circuit
- C2 = Second heating circuit (if present)

**Zone**: Area controlled by a thermostat
- Can be air zones (room thermostats)
- Or water zones (floor heating areas)

### How many zones can I have?

Depends on your system configuration:
- **Single zone**: 1 thermostat, 1 climate entity
- **Dual zone**: 2 thermostats, 2 climate entities
- **With DHW**: Plus 1 water heater entity
- **With swimming pool**: Plus 1 more water heater entity

### What's Zone 3? Zone 5?

**Internal zone IDs**:
- Zone 1 = C1 Air circuit (room thermostat 1)
- Zone 2 = C2 Air circuit (room thermostat 2)
- Zone 3 = DHW (water heater)
- Zone 4 = Swimming pool (SWP)
- Zone 5 = C1 Water circuit (floor heating/radiators)
- Zone 6 = C2 Water circuit

### I have floor heating - what zone is that?

Usually Zone 5 (C1 Water) or Zone 6 (C2 Water) depending on circuit.

---

## DHW / Water Heater

### What is DHW?

Domestic Hot Water - your hot water heater/tank.

### Do I get a water heater entity?

Only if your system has DHW configured in CSNet Manager. If you have DHW but no entity, check CSNet Manager configuration.

### What's the difference between Eco and Performance mode?

- **Eco**: DHW on, boost off
- **Performance** (Boost): DHW on with the unit's DHW boost requested; what boost does depends on the unit's configuration

Use Performance before baths or when you need hot water quickly.

### What temperature should I set?

**Recommended**: 50-55°C
- **Minimum**: 50°C (prevents legionella)
- **Maximum**: 55°C (prevents scaling, optimal efficiency)

---

## Modes & Presets

### What's the difference between mode and preset?

**HVAC Mode**: What type of conditioning
- Heat, Cool, Heat/Cool (Auto), Off

**Preset Mode**: The circuit's eco/comfort setting on the unit
- Comfort = normal operation
- Eco = the unit's eco mode

### Why don't I see "Auto" mode?

Home Assistant calls it "Heat/Cool". It is the unit's Auto mode - the system heats or cools as needed.

### What does Eco mode actually do?

The integration switches the circuit's eco mode on the unit. The setpoint change applied in eco mode is configured on the unit (or in CSNet Manager), not in Home Assistant.

### Can I create custom presets?

Not directly in the integration, but you can:
- Use Home Assistant scenes
- Create automations with specific temperature settings
- Use input_select helpers for custom modes

---

## Sensors

### Why do some sensors show "Unknown"?

Common reasons:
- Sensor doesn't apply to your system type
- Feature not configured in CSNet Manager
- Initial data sync not complete yet
- That data isn't provided by your model

This is usually normal - just hide/disable sensors you don't need.

### Why is outdoor temperature different from weather apps?

`sensor.system_controller_outdoor_temperature` comes from your heat pump's sensor, which may differ slightly from weather services. Both are valid - the heat pump sensor is what the system uses for control.

### What's a good WiFi signal?

- **-30 to -50 dBm**: Excellent
- **-50 to -60 dBm**: Good
- **-60 to -70 dBm**: Fair
- **-70 dBm or worse**: Poor (may cause issues)

If signal is poor, consider WiFi extender or repositioning.

---

## Advanced Features

### What is Silent Mode?

Silent mode switches the unit's silent setting to reduce outdoor unit noise. Use at night or when noise is a concern.

**Note**: Not available on climate entities in fan coil mode (they have fan speed control instead).

### What is fan speed control?

On fan coil compatible systems, you can control indoor fan speed:
- `standard` model (default): Off, Low, Medium, Auto
- `legacy` model: Low, Medium, High, Auto

Replaces silent mode functionality. The model is chosen in the setup or reconfigure form; see [Fan Coil Control Model](Advanced-Features.md#fan-coil-control-model).

### How do I know if I have fan coil?

Check `sensor.system_controller_fan_coil_compatible`:
- **On**: You have fan speed control
- **Off**: You have silent mode instead

If you selected the `legacy` fan coil model, every climate entity uses fan speed control regardless of this sensor.

### What is OTC?

**Outdoor Temperature Compensation** - System automatically adjusts water temperature based on outdoor temperature for optimal efficiency.

OTC sensors show your configuration:
- Type (None, Points, Gradient, Fixed)
- Separate for heating and cooling
- Separate for C1 and C2 circuits

The OTC type is configured in CSNet Manager, not via HA. CSNet does not report the curve values themselves; you can copy them into the integration options to get a sensor with the water temperature the curve asks for, see [Heating Curve Values](Advanced-Features.md#heating-curve-values-water-law). When the type is Fixed, you can set the fixed water temperature from HA through number entities; see [Fixed Water Temperature Control](Climate-Control.md#fixed-water-temperature-control-water-circuits-only).

---

## Alarms

### I got an alarm notification - what do I do?

1. Read the notification: it says what the alarm means, where it comes from and what to check
2. Open its **Troubleshooting** link, the page of the Hitachi service manual for that code (sign in to CSNet Manager in the same browser first)
3. Try basic troubleshooting (power cycle, check water pressure)
4. Call your installer if the alarm persists, with the code and the page

### What do alarm codes mean?

The integration tells you: `sensor.{device}_{zone}_alarm_message` holds the text CSNet Manager gives the code, in the integration's language, and its attributes add the origin, check points and service manual pages. [Alarm Codes](Alarm-Codes.md) lists the Yutaki codes and explains where each detail comes from. `0` means no alarm, `-1` that the IoT module lost the CSNet server.

### Can I silence alarm notifications?

Yes. The notifications are created by the integration itself. In **Reconfigure** you can:
- Turn off **Enable Alarm Notifications** entirely, or
- List codes to ignore in **Filtered Alarm Codes** (comma-separated, default `-1` for communication errors)

Filtered alarms still show up in the alarm sensors. We recommend keeping notifications for real fault codes. See [Built-in Alarm Notifications](Advanced-Features.md#built-in-alarm-notifications).

### Can I delete an alarm from CSNet Manager?

Yes, with the `csnet_home.delete_alarm` service. See [Deleting Alarms](Advanced-Features.md#deleting-alarms).

---

## Troubleshooting

### Why aren't my controls working?

Check:
1. Is system actually on? (Check `on_off` sensor)
2. Is HVAC mode correct? (Not "Off")
3. Any alarms? (Check `alarm_code`)
4. Is device online? (Check `connectivity` sensor)
5. Did you wait 1-2 minutes for sync?

See [Troubleshooting](Troubleshooting.md) for detailed help.

### Why do I see "Unavailable"?

Usually means connection lost to CSNet Manager:
- Check internet connection
- Check if CSNet Manager website is accessible
- Check the **CSNet Manager Connection** binary sensor: its `problem` attribute says whether the request timed out, the name could not be looked up, or CSNet answered with an error
- Check `connectivity` sensor (the unit's own link to CSNet)
- Try reloading integration

### Temperature isn't updating

Temperatures update every **scan_interval** (default 60 seconds), not real-time. Wait a minute and check again.

### I changed something but it's not reflected

Changes can take:
- 5-15 seconds for command to execute
- Up to next scan_interval for confirmation
- So potentially 60-75 seconds total

This is normal for cloud-based control.

---

## Performance & Resources

### Does this use a lot of internet data?

No, very little:
- API calls return JSON responses
- Default 60-second interval = 2 requests/minute, plus the alarm list every 5 minutes and the energy records every 15 ([details](How-It-Works.md#what-it-does-on-the-network))

### Will this slow down my Home Assistant?

No, the integration is lightweight:
- Runs asynchronously
- Single update check per interval
- Minimal processing required

### Can I reduce API calls?

Yes, increase `scan_interval` (via **Reconfigure**):
- 120 seconds = half as many calls
- 180 seconds = one-third as many calls

Trade-off: less responsive updates.

---

## Comparison & Alternatives

### How is this different from Hi-Kumo integration?

Hi-Kumo was the old system. New ATW-IOT-01 module replaced it. This integration:
- ✅ Works with new ATW-IOT-01 hardware
- ✅ Uses CSNet Manager (current system)
- ❌ Won't work with old Hi-Kumo systems

### Are there other ways to integrate Hitachi?

For ATW-IOT-01 systems, this is currently the only known Home Assistant integration.

### Can I control this locally without cloud?

No, not with ATW-IOT-01. The module only communicates with Hitachi's cloud service. There's no documented local API.

---

## Privacy & Security

### Where are my credentials stored?

In the Home Assistant config entry, in the file `.storage/core.config_entries` of your configuration directory. **Home Assistant does not encrypt this file**: like for most cloud integrations, the password is stored in clear text, and so is in any backup that is not encrypted. Protect access to your Home Assistant host and to your backups, and use a password for CSNet Manager that you use nowhere else.

The credentials are only sent to CSNet Manager, over HTTPS, to sign in. They are not in the diagnostics download.

### Can the integration author see my data?

No. The integration runs entirely on your Home Assistant instance. No data is sent to the developer or any third party (only to Hitachi's CSNet Manager service).

### Is my system secure?

Security depends on:
- Your Home Assistant security
- Your CSNet Manager password strength
- Your network security

Use strong passwords and keep Home Assistant updated.

---

## Contributing & Support

### How can I contribute?

Many ways:
- Report bugs on GitHub Issues
- Share your device configuration in Supported Devices
- Answer questions in Discussions
- Submit code improvements via Pull Requests
- Improve documentation
- Test preview builds

See the [Contributing Guide](https://github.com/mmornati/home-assistant-csnet-home/blob/main/CONTRIBUTING.md) on GitHub.

### Where do I report bugs?

GitHub Issues: https://github.com/mmornati/home-assistant-csnet-home/issues

Please include:
- Home Assistant version
- Integration version
- System type and configuration
- Debug logs
- Steps to reproduce

### Where do I ask questions?

GitHub Discussions: https://github.com/mmornati/home-assistant-csnet-home/discussions

Search first - your question may already be answered!

### Is there a Discord/Forum?

Currently we use GitHub Discussions for community support. This keeps everything searchable and organized.

---

## Future Development

### Will feature X be added?

Check GitHub Issues for requested features. If it's not there, create a feature request!

Development priorities:
1. Bug fixes and stability
2. Support for more device types
3. New features based on community feedback

### Can I sponsor development?

The project is open source and maintained by volunteers. The best way to support is:
- Report issues and help test fixes
- Contribute code or documentation
- Help other users in Discussions
- Spread the word

### Roadmap?

There's no fixed roadmap. Development is driven by:
- Community bug reports
- Feature requests
- Contributor availability
- Discovery of new API capabilities

---

## Quick Links

- **[Home](Home.md)** - Documentation home
- **[Installation Guide](Installation-Guide.md)** - How to install
- **[Configuration Guide](Configuration-Guide.md)** - How to configure
- **[Troubleshooting](Troubleshooting.md)** - Fix issues
- **[GitHub Repository](https://github.com/mmornati/home-assistant-csnet-home)** - Source code
- **[GitHub Issues](https://github.com/mmornati/home-assistant-csnet-home/issues)** - Bug reports
- **[GitHub Discussions](https://github.com/mmornati/home-assistant-csnet-home/discussions)** - Community support

---

## Still Have Questions?

If your question isn't answered here:

1. **Search the documentation** - Use your browser's find function (Ctrl+F)
2. **Check [Troubleshooting](Troubleshooting.md)** - Common issues covered there
3. **Search [GitHub Discussions](https://github.com/mmornati/home-assistant-csnet-home/discussions)** - May already be answered
4. **Ask in Discussions** - Create a new discussion thread

---

**[← Back to Home](Home.md)** | **[Back to Troubleshooting](Troubleshooting.md)**

