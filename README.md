<img src="./docs/images/mark.svg" alt="" width="72" height="72">

# CSNet Home for Home Assistant: unofficial integration for Hitachi heat pumps

[![GitHub Release](https://img.shields.io/github/v/release/mmornati/home-assistant-csnet-home.svg?style=for-the-badge)](https://github.com/mmornati/home-assistant-csnet-home/releases)
[![GitHub Release Date](https://img.shields.io/github/release-date/mmornati/home-assistant-csnet-home?label=Last%20Release&style=for-the-badge)](https://github.com/mmornati/home-assistant-csnet-home)
[![GitHub Commit Activity](https://img.shields.io/github/commit-activity/y/mmornati/home-assistant-csnet-home.svg?style=for-the-badge)](https://github.com/mmornati/home-assistant-csnet-home/commits/main)
[![GitHub last commit](https://img.shields.io/github/last-commit/mmornati/home-assistant-csnet-home?style=for-the-badge)](https://github.com/mmornati/home-assistant-csnet-home)
[![GitHub Workflow Status](https://img.shields.io/github/actions/workflow/status/mmornati/home-assistant-csnet-home/validate.yaml?branch=main&style=for-the-badge)](https://github.com/mmornati/home-assistant-csnet-home)
[![Installations](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json&query=%24.csnet_home.total&suffix=%2B&label=Installations&color=c5376f&style=for-the-badge&logo=homeassistant&logoColor=white)](https://mmornati.github.io/home-assistant-csnet-home/usage/)
[![License](https://img.shields.io/github/license/mmornati/home-assistant-csnet-home.svg?style=for-the-badge)](LICENSE)

A custom Home Assistant integration to control Hitachi heat pumps and air conditioning systems using the ATW-IOT-01 module through the CSNet Manager cloud service.

**Website and documentation: [mmornati.github.io/home-assistant-csnet-home](https://mmornati.github.io/home-assistant-csnet-home)**

> [!WARNING]
> **Unofficial integration.** This project is not affiliated with, endorsed by or supported by Hitachi. Hitachi provides no public API for the ATW-IOT-01 module; the author contacted Hitachi several times about an official API or Home Assistant integration and never received an answer. The integration therefore works the way the CSNet Manager web application does, and it can stop working whenever Hitachi changes its website. Hitachi, Yutaki, Yutampo and CSNet Manager are trademarks of their respective owners. See [How it works & disclaimer](https://mmornati.github.io/home-assistant-csnet-home/wiki/How-It-Works/).

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
  - [HACS (Recommended)](#hacs-recommended)
  - [Manual Installation](#manual-installation)
- [Configuration](#configuration)
- [Usage](#usage)
  - [Climate Entities](#climate-entities)
  - [Water Heater Entity](#water-heater-entity)
  - [Sensors](#sensors)
- [Troubleshooting](#troubleshooting)
- [Developer Guide](#developer-guide)
  - [Development Setup](#development-setup)
  - [Running Tests](#running-tests)
  - [Workflow Testing](#workflow-testing)
  - [End-to-End Testing](#end-to-end-testing-alternative-methods)
  - [Code Formatting](#code-formatting)
- [Known Limitations](#known-limitations)
- [Contributing](#contributing)
- [Documentation](#-documentation)
- [License](#license)

---

## 📚 Documentation

**Complete user documentation is available at:** 

### 👉 **[https://mmornati.github.io/home-assistant-csnet-home](https://mmornati.github.io/home-assistant-csnet-home)**

The documentation includes:
- 📖 **[Installation Guide](https://mmornati.github.io/home-assistant-csnet-home/wiki/Installation-Guide/)** - Step-by-step installation (HACS, manual, from source)
- ⚙️ **[Configuration Guide](https://mmornati.github.io/home-assistant-csnet-home/wiki/Configuration-Guide/)** - Initial setup and configuration
- 🌡️ **[Climate Control](https://mmornati.github.io/home-assistant-csnet-home/wiki/Climate-Control/)** - Complete climate entity guide with examples
- 💧 **[Water Heater Control](https://mmornati.github.io/home-assistant-csnet-home/wiki/Water-Heater-Control/)** - DHW management
- 📊 **[Sensors Reference](https://mmornati.github.io/home-assistant-csnet-home/wiki/Sensors-Reference/)** - Complete sensor catalog
- 🚀 **[Advanced Features](https://mmornati.github.io/home-assistant-csnet-home/wiki/Advanced-Features/)** - Silent mode, fan control, OTC
- 🏠 **[Multi-Zone Configuration](https://mmornati.github.io/home-assistant-csnet-home/wiki/Multi-Zone-Configuration/)** - C1/C2 setup guide
- 🔧 **[Troubleshooting](https://mmornati.github.io/home-assistant-csnet-home/wiki/Troubleshooting/)** - Solutions to common issues
- ❓ **[FAQ](https://mmornati.github.io/home-assistant-csnet-home/wiki/FAQ/)** - Frequently asked questions

> 💡 **Quick Start:** New to the integration? Start with the [Installation Guide](https://mmornati.github.io/home-assistant-csnet-home/wiki/Installation-Guide/) and then follow the [Configuration Guide](https://mmornati.github.io/home-assistant-csnet-home/wiki/Configuration-Guide/).

---

## Overview

As Hitachi [explains](https://device.report/manual/12211094), the ATW-IOT-01 device has replaced the older Hi-Kumo system. This change blocked previous integration methods for retrieving data and controlling Hitachi devices through Home Assistant.

This custom integration solves that problem by connecting directly to the CSNet Manager cloud service, enabling full control of your Hitachi climate systems from Home Assistant.

**Supported Devices:**
- Hitachi heat pumps with ATW-IOT-01 module
- Multi-zone climate systems
- Domestic Hot Water (DHW) heaters

> 📋 **See [SUPPORTED_DEVICES.md](docs/SUPPORTED_DEVICES.md)** for detailed device compatibility matrix and community testing results

---

## Features

### Climate Control
- **Climate entities per zone** with full Home Assistant integration:
  - HVAC modes: `off`, `heat`, and `cool` and `heat_cool` where the unit reports them
  - Presets: `comfort`, `eco` (mapped from `ecocomfort`)
  - Target temperature control with dynamic limits based on device type
  - On/Off support
  - Action reporting: `heating`, `cooling`, `idle`
  - Extended attributes: `real_mode`, `operation_status`, `timer_running`, `alarm_code`, `c1_demand`, `c2_demand`, `doingBoost`
  - **Temperature Limits** (automatically detected):
    - Read from the unit. Without a limit from the unit: 11-35°C for a circuit controlled on the room temperature, 20-80°C (heating) or 5-22°C (cooling) for one controlled on the water temperature
    - Optional manual override available in configuration

### Water Heater
- **DHW (Domestic Hot Water)** entity with:
  - Temperature control (30-80°C)
  - Operation modes: `off`, `eco`, and `performance` (boost) where the unit offers it
  - Optional maximum temperature override

### Sensors
- Temperature sensors (current and target)
- State and status sensors, and binary sensors for what runs (compressor, defrost, pumps, demands)
- Heat produced as CSNet records it, and a real COP from your own electricity meter
- Alarm monitoring with persistent notifications that say what the alarm means and link its service manual page
- Extended device information

### Heating curves
- Copy each circuit's heating curve (water law) from the unit controller into the integration options
- Get a sensor with the water temperature the curve asks for, with the whole curve in its attributes

### Dashboard cards
- Fourteen cards in the **Add card** picker, nothing else to install: overview, live water circuit, heating curve, COP, system health, connection, refrigerant circuit, temperatures, what ran, energy per day, power today, energy signature, alarms, energy KPIs
- They find their entities, use your electricity meter and the Energy dashboard price, follow light and dark themes, and speak English, French, Spanish, Polish, German, Italian, Dutch and Portuguese
- See [Dashboard Cards](https://mmornati.github.io/home-assistant-csnet-home/wiki/Dashboard-Cards/) and the [release notes](https://mmornati.github.io/home-assistant-csnet-home/release-notes/)

### Temperature schedules
- Two automation blueprints change a zone's setpoint on a schedule, from the UI: a weekly programme with several blocks a day, or day / bedtime / night
- See [Temperature Schedules](https://mmornati.github.io/home-assistant-csnet-home/wiki/Schedules/)

> **Note:** Mode and preset mappings are being refined based on community feedback in [Discussion #21](https://github.com/mmornati/home-assistant-csnet-home/discussions/21).

---

## Installation

### HACS (Recommended)

1. Ensure [HACS](https://hacs.xyz/) is installed in your Home Assistant instance
2. In Home Assistant, go to **HACS** → **Integrations**
3. Click the **"+"** button in the bottom right
4. Search for **"CSNet Home"**
5. Click **Install**
6. Restart Home Assistant
7. Continue to [Configuration](#configuration)

### Manual Installation

#### Option 1: Install from Release (Recommended)

1. Download the latest `hass-custom-csnet-home.zip` from the [Releases page](https://github.com/mmornati/home-assistant-csnet-home/releases)
2. Navigate to your Home Assistant configuration directory (where `configuration.yaml` is located)
3. Extract the contents:

```bash
cd YOUR_HASS_CONFIG_DIRECTORY
mkdir -p custom_components/csnet_home
cd custom_components/csnet_home
unzip ~/Downloads/hass-custom-csnet-home.zip
```

4. Restart Home Assistant
5. Continue to [Configuration](#configuration)

#### Option 2: Install from Git

```bash
# Clone the repository
cd /tmp
git clone https://github.com/mmornati/home-assistant-csnet-home.git

# Copy to Home Assistant
mkdir -p YOUR_HASS_CONFIG_DIRECTORY/custom_components
cp -pr home-assistant-csnet-home/custom_components/csnet_home YOUR_HASS_CONFIG_DIRECTORY/custom_components/
```

#### Option 3: Install Preview from Pull Request

For testing unreleased features or bug fixes:

1. Open the Pull Request on GitHub
2. Find the bot comment with a link to the workflow run
3. Download the artifact named `csnet_home-pr-preview`
4. Stop Home Assistant
5. Extract the ZIP contents into `YOUR_HASS_CONFIG_DIRECTORY/custom_components/csnet_home` (overwrite existing files)
6. Start Home Assistant

> **Warning:** If you installed via HACS, disable automatic updates while testing a preview to avoid overwrites.

---

## Configuration

After installation and restart:

1. Go to **Settings** → **Devices & Services** → **Integrations**
2. Click **"+ Add Integration"** in the bottom right
3. Search for **"CSNet"**
4. Enter your **CSNet Manager credentials** (same as used on the CSNet Manager website/app)
5. Click **Submit**

### Quick Start Checklist

✅ Install the integration (HACS or Manual)  
✅ Restart Home Assistant  
✅ Add the integration via Settings → Devices & Services  
✅ Enter CSNet credentials  
✅ Verify entities are created:
   - Climate entities per zone (named `device_name-room_name`)
   - DHW water heater entity (if available)
   - Temperature sensors

✅ Test controls:
   - Change climate target temperature
   - Toggle heat/cool/off modes
   - Switch preset between comfort/eco
   - For DHW, try eco/performance/off modes

---

## Usage

### Climate Entities

Each zone in your Hitachi system appears as a separate climate entity in Home Assistant.

**Entity naming:** built by Home Assistant from the CSNet device and room names, for example `climate.remote_living_room_living_room`; the device name comes first since Home Assistant 2026.4, so copy the ID from **Settings → Devices & Services → Entities**

**Available controls:**
- **HVAC Mode:** Off / Heat, and Cool and Heat/Cool where the unit reports them
- **Preset Mode:** Comfort / Eco, where the circuit has them
- **Target Temperature:** Adjustable within the device's range
- **Current Temperature:** Read from the zone sensor

**Attributes:**
```yaml
hvac_modes:
  - 'off'
  - heat
  - cool       # where the unit has cooling
  - heat_cool  # where the unit has an automatic mode
preset_modes:
  - comfort
  - eco
current_temperature: 20.5
target_temperature: 22.0
hvac_action: heating  # or cooling, idle
real_mode: 1
operation_status: 6
operation_status_text: Heating Thermostat On
alarm_code: 0
c1_demand: true
c2_demand: false
doingBoost: false
timer_running: false
```

### Water Heater Entity

If your system includes a Domestic Hot Water (DHW) heater, it appears as a `water_heater` entity.

**Entity naming:** built from the name of the hot water zone in CSNet Manager, for example `water_heater.remote_dhw_dhw`

**Available controls:**
- **Operation Mode:** Off / Eco, and Performance (boost) where the unit offers it
- **Target Temperature:** 30°C up to the maximum the unit reports (80°C without one)

### Sensors

The integration creates various sensors for monitoring:
- Per zone: current and target temperature, mode, alarm code, message and origin
- For the unit: water temperatures, flow and pressure, outdoor temperature, what is running, monitoring of signs of trouble
- Electricity, heat and COP per period
- The compressor and the refrigerant circuit

See the [Sensors Reference](https://mmornati.github.io/home-assistant-csnet-home/wiki/Sensors-Reference/) for every sensor and its entity ID.

### Alarm Notifications

When an alarm is detected (non-zero `alarm_code`), the integration automatically creates a persistent notification in Home Assistant to alert you. It says what the alarm means, in the integration's language, where it comes from, what to check, and links the Hitachi service manual page for the code. See [Alarm Codes](https://mmornati.github.io/home-assistant-csnet-home/wiki/Alarm-Codes/).

---

## Troubleshooting

### Integration Not Working?

This integration was built by observing how the CSNet Manager web application behaves, on a limited number of installations. While it works with many configurations, different devices or setups may behave differently.

**Please help improve this integration by reporting issues!**

### Getting Debug Information

To help diagnose issues:

1. **Enable debug logging** in `configuration.yaml`:

```yaml
logger:
  default: warning
  logs:
    custom_components.csnet_home: debug
```

2. **Download the diagnostics file:**
   - Go to **Settings → Devices & services → CSNet Home (unofficial, for Hitachi)**
   - Open the **⋮** menu of the entry and choose **Download diagnostics**

   The file holds the data the integration last received, with your credentials, location and serial numbers redacted.

3. **Create an issue** on [GitHub Issues](https://github.com/mmornati/home-assistant-csnet-home/issues) with:
   - Your configuration (number of zones, device type)
   - Debug logs
   - The diagnostics file (look it over before posting: zone and device names are kept)

### Control Not Working?

If a control has no effect:
1. Try the same action in the official CSNet Manager app or website
2. If it works there, download the diagnostics file (see above)
3. Report the mismatch as an issue and attach the file

### Join the Discussion

Participate in our [discussions community](https://github.com/mmornati/home-assistant-csnet-home/discussions) to:
- Share your configuration
- Help identify additional parameters
- Contribute to improving the integration
- See discussion [#21](https://github.com/mmornati/home-assistant-csnet-home/discussions/21) for ongoing parameter mapping work

---

## Developer Guide

### Development Setup

**Prerequisites:**
- Python 3.14, which current Home Assistant releases need
- Git
- Home Assistant development knowledge

**Setup steps:**

1. **Clone the repository:**

```bash
git clone https://github.com/mmornati/home-assistant-csnet-home.git
cd home-assistant-csnet-home
```

2. **Create a virtual environment:**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install development dependencies:**

```bash
pip install -r custom_components/csnet_home/requirements-dev.txt
pip install -r custom_components/csnet_home/requirements.txt
```

4. **Install pre-commit hooks:**

```bash
pre-commit install
```

### Running Tests

**Run all tests:**

```bash
pytest
```

**Run specific test file:**

```bash
pytest tests/test_api.py
pytest tests/test_climate.py
pytest tests/test_coordinator.py
```

**Run tests with coverage:**

```bash
pytest --cov=custom_components/csnet_home --cov-report term-missing
pytest --cov=custom_components/csnet_home --cov-report html
```

**Test with specific Home Assistant version:**

```bash
# installs that Home Assistant release and its own test harness
scripts/ci/install_ha.sh 2026.12.4 tests
pytest tests/ -v
```

**Test coverage reports:**
- Terminal: Shows coverage percentage and missing lines
- HTML: Open `htmlcov/index.html` in your browser for detailed coverage report

**What the tests cover:**
- API parsing of `/data/elements` response
- Coordinator update and data flow
- Climate entity behavior (modes, presets, actions, attributes)
- Sensor creation and updates
- Alarm handling and notifications
- Water heater controls

**CI/CD Testing:**

This project includes comprehensive automated testing across multiple Home Assistant versions:
- ✅ Unit tests on the latest Home Assistant release, on every pull request
- ✅ Import smoke tests on the current monthly release and the one before
- ✅ Docker-based integration tests on the last two monthly releases and `latest`
- ✅ Replay of recorded data from real units, before and after a change
- ✅ A nightly check that adds the next Home Assistant beta when there is one, and opens an issue on failure

The versions are looked up on PyPI at each run, so none is written here.

📖 **See [CI/CD Testing Documentation](CI_CD_TESTING.md)** for complete details on:
- Testing workflows and what they check
- How the Home Assistant versions are chosen
- How to interpret test results
- Running tests locally with different HA versions
- Using test fixtures
- Troubleshooting test failures

### Workflow Testing

Test GitHub Actions workflows locally before pushing:

#### Quick Validation (Fast)

```bash
./scripts/test-workflows.sh
```

This validates:
- Workflow syntax and structure
- YAML formatting
- Shell scripts in workflows
- Zip creation process

#### Full Integration Testing (with act)

Test complete workflows locally using Docker:

```bash
# Install act (macOS)
brew install act

# Or on Linux
curl -s https://raw.githubusercontent.com/nektos/act/master/install.sh | bash

# Test validation workflow
act pull_request -W .github/workflows/validate.yaml

# Test with custom event payload
act pull_request -e .github/act-events/pull_request.json

# Test release workflow (requires secrets)
act release -W .github/workflows/release.yaml --secret-file .secrets
```

**Comprehensive testing guides:**
- [Local Testing Guide](.github/LOCAL_TESTING.md) - Static validation tools
- [Integration Testing Guide](.github/INTEGRATION_TESTING.md) - Full workflow testing with `act`

### Integration Testing (Recommended)

**Test your LOCAL development code in a real Home Assistant environment with ONE command!**

This project includes a complete integration testing setup that spins up a local Home Assistant instance with **YOUR LOCAL CODE** from `custom_components/csnet_home/` automatically mounted.

🔑 **Key Feature:** Tests your current working directory code, NOT a downloaded or released version. Make changes and run `make restart` to test immediately!

#### Quick Start

```bash
# Start Home Assistant with your integration
./scripts/integration-test.sh start

# Open in browser (auto-opens on macOS)
./scripts/integration-test.sh open

# View logs
./scripts/integration-test.sh logs

# Stop when done
./scripts/integration-test.sh stop
```

#### Or using Make

```bash
make start    # Start Home Assistant
make logs     # View logs
make stop     # Stop Home Assistant
make clean    # Clean all test data
```

#### What It Does

The integration testing environment:
- ✅ Starts Home Assistant in Docker (port 8123)
- ✅ Mounts your custom component automatically
- ✅ Provides a clean test configuration
- ✅ Allows you to test the full user experience
- ✅ Hot-reloads on restart after code changes
- ✅ Isolated from your production Home Assistant

#### Testing Workflow

1. **Start the test environment:**
   ```bash
   ./scripts/integration-test.sh start
   ```

2. **Open http://localhost:8123** and create an admin account (first time only)

3. **Add your integration:**
   - Go to **Configuration** → **Integrations**
   - Click **"Add Integration"**
   - Search for **"CSNet Home (unofficial, for Hitachi)"**
   - Enter your CSNet credentials

4. **Test your integration** with real devices

5. **Make code changes**, then restart:
   ```bash
   ./scripts/integration-test.sh restart
   ```

6. **View detailed logs:**
   ```bash
   ./scripts/integration-test.sh logs
   ```

#### Available Commands

```bash
./scripts/integration-test.sh start      # Start Home Assistant
./scripts/integration-test.sh stop       # Stop Home Assistant
./scripts/integration-test.sh restart    # Restart after code changes
./scripts/integration-test.sh logs       # Follow logs (real-time)
./scripts/integration-test.sh status     # Check if running
./scripts/integration-test.sh clean      # Remove all test data
./scripts/integration-test.sh test       # Run unit tests first
```

📖 **Full documentation:** See [INTEGRATION_TESTING.md](INTEGRATION_TESTING.md) for the complete guide including:
- All commands (make and script)
- Debugging techniques
- Verification steps
- Troubleshooting solutions
- Examples and best practices

### End-to-End Testing (Alternative Methods)

#### Option 1: Your Production HA Instance

1. Install the integration (HACS or manual)
2. Enable debug logging in `configuration.yaml`:

```yaml
logger:
  default: warning
  logs:
    custom_components.csnet_home: debug
```

3. Restart HA and watch logs for `custom_components.csnet_home`
4. Check **Settings** → **System** → **Logs** in Home Assistant UI

**⚠️ Warning:** Testing on production can break your setup. Use the integration testing environment instead!

### Code Formatting

This project uses `black` for code formatting and `isort` for import sorting.

**Format code:**

```bash
# Format all Python files
black custom_components/csnet_home tests

# Sort imports
isort custom_components/csnet_home tests
```

**Check formatting (without changes):**

```bash
black --check custom_components/csnet_home tests
isort --check-only custom_components/csnet_home tests
```

Pre-commit hooks will automatically format your code before commits.

### Project Structure

```
home-assistant-csnet-home/
├── custom_components/csnet_home/   # The integration
├── blueprints/                     # Automation blueprints shipped with it
├── tests/                          # Test suite (tests/replay: recorded data of real units)
├── test_config/                    # Configuration of the local test Home Assistant
├── scripts/                        # Helper scripts, and the ones CI uses (scripts/ci)
├── docs/                           # Documentation site (docs/wiki: the user guides)
└── .github/workflows/              # CI/CD workflows
```

What each module of the integration does is listed in [AGENTS.md](AGENTS.md#layout).

---

## Known Limitations

- **Automatic mode** (`heat_cool`) is offered only where the unit reports it; the unit then decides between heating and cooling, and the entity shows which in its action
- **Accepted is not applied**: the integration knows that CSNet Manager took a command, not that the unit applied it. The next poll shows the real state
- Some fields from the elements endpoint are device-specific and undocumented; we are progressively surfacing them (see [#21](https://github.com/mmornati/home-assistant-csnet-home/discussions/21))
- The integration requires an active internet connection to communicate with the CSNet Manager cloud service
- Response times depend on the CSNet Manager service availability and response time

---

## Contributing

**Contributions are welcome!** 🎉

This integration is tested with a limited number of home installations and configurations. To make it work for everyone, we need your help!

**Ways to contribute:**
- 🐛 Report bugs and issues
- 💡 Suggest new features
- 🔧 Submit pull requests
- 📖 Improve documentation
- 💬 Participate in discussions
- ✅ Test with your device configuration

**Getting started:**
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes and ensure tests pass
4. Commit your changes (`git commit -m 'Add amazing feature'`)
5. Push to your fork (`git push origin feature/amazing-feature`)
6. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines on:
- Setting up your development environment
- Running tests and linters
- Submitting bug reports
- Pull request process

**Not a developer?** You can still help!
- Share your device configuration in [SUPPORTED_DEVICES.md](docs/SUPPORTED_DEVICES.md)
- Report what works and what doesn't
- Answer questions in discussions
- Improve documentation

Join our [discussions community](https://github.com/mmornati/home-assistant-csnet-home/discussions) to connect with other users and contributors.

---

## Additional Documentation

Developer and technical documentation:

- **[User Documentation](https://mmornati.github.io/home-assistant-csnet-home)** - Complete user guide (installation, configuration, usage)
- **[CI/CD Testing](CI_CD_TESTING.md)** - Comprehensive testing infrastructure and Home Assistant compatibility testing
- **[Dynamic Version Testing](DYNAMIC_VERSION_TESTING.md)** - How CI picks the Home Assistant versions it tests
- **[SUPPORTED_DEVICES.md](docs/SUPPORTED_DEVICES.md)** - Device compatibility matrix and testing results from the community
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guidelines, development setup, and bug reporting
- **[ALARM_API_IMPLEMENTATION.md](ALARM_API_IMPLEMENTATION.md)** - How the integration reads the installation's alarms
- **[tests/README.md](tests/README.md)** - Testing documentation and development setup
- **[Test Fixtures](tests/fixtures/README.md)** - Guide to using and creating test fixtures

---

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

---

## Support

- **📚 Documentation:** [User Guide](https://mmornati.github.io/home-assistant-csnet-home)
- **🐛 Issues:** [GitHub Issues](https://github.com/mmornati/home-assistant-csnet-home/issues)
- **💬 Discussions:** [GitHub Discussions](https://github.com/mmornati/home-assistant-csnet-home/discussions)
- **📦 Releases:** [GitHub Releases](https://github.com/mmornati/home-assistant-csnet-home/releases)

---

**Made with ❤️ for the Home Assistant community**
