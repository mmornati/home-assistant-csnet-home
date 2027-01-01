# AGENTS.md

Instructions for AI assistants working on **CSNet Home (unofficial, for Hitachi)**, a Home Assistant custom integration for Hitachi heat pumps (Yutaki, Yutampo) fitted with the ATW-IOT-01 module. It talks to the CSNet Manager cloud (`www.csnetmanager.com`), which has no public API: the integration signs in like the web app does, reads JSON and posts forms.

User documentation: <https://mmornati.github.io/home-assistant-csnet-home>

## Rules that matter most

- **A real heat pump is on the other end.** Never send a command to a real unit (set point, mode, boost, alarm reset) without the maintainer's approval for that command. Reading is fine at the polling interval.
- **Never read `.env`** (the CSNet login) and never sign in to CSNet Manager with real credentials yourself. The maintainer seeds the local test instance (`make seed`).
- **Entity ids and unique ids are a contract** with users' dashboards and automations. Do not rename or remove an entity, a unique id, a translation key that names an entity, or an option key without saying so and adding a migration (`migration.py`).
- **A change that alters what is sent to the unit, the config flow, or entity ids waits for the maintainer.** So do releases and comments posted on issues.
- **Check a change to readings or energy figures against real units** with the replay harness (below): one unit's improvement can be another one's regression.

## Layout

```
custom_components/csnet_home/
├── __init__.py          setup, the platforms, the services (delete_alarm, start/stop_sample_recording)
├── api.py               CSNet client: login, session renewal, back-off, reads, the spaced write queue
├── coordinator.py       one poll for every entity: fetch, enrich, alarms, repair issues, monitoring
├── cloud_connection.py  how the polls went, for the connection sensor
├── config_flow.py       setup, reauthentication, and the options menu
├── const.py             constants: zone types, modes, limits, option keys
├── units.py             accounts with several units: the main one, and a view of the coordinator per unit
├── helpers.py           finding an indoor unit and its sections in the answers
├── climate.py           circuits (C1/C2, room or water control)
├── water_heater.py      hot water tank and swimming pool
├── number.py            fixed water temperature
├── sensor.py            zone, unit, energy and COP sensors (the largest file)
├── unit_sensors.py      extra unit sensors, declared as descriptions
├── binary_sensor.py     what the unit runs now, the cloud connection, the monitoring sensors
├── health.py            heat pump monitoring checks (pure logic, no Home Assistant)
├── heating_curve.py     heating curve sensors from the values the user copies in the options
├── server_energy.py     the energy records CSNet keeps (/data/power/indoors)
├── energy_meter.py      the user's electricity meter, and refusing one fed by the integration itself
├── heat_calibration.py, power_calibration.py, cop_history.py   heat and electricity estimates, COP recalculation
├── alarm_codes.py       what an alarm code means, as CSNet Manager decodes it
├── sample_recorder.py   records what CSNet sent, for the samples repository
├── migration.py         moves entities and devices of older versions to stable identifiers
├── diagnostics.py       the redacted diagnostics download
├── dashboard.py, frontend/csnet-home-cards.js   the bundled Lovelace cards
├── strings.json, translations/   texts in en, fr, de, es, it, nl, pl, pt
└── manifest.json        version (set by the release workflow)
tests/                   pytest suite; tests/replay/ replays recorded samples; tests/fixtures/ sanitized answers
scripts/test_ha.py       drives the local test Home Assistant (seed, states, diagnostics, status)
scripts/fetch_samples.py fetches the shared samples for the replay tests
scripts/update_usage_stats.py  adds the day's installations to the usage-data branch, which docs/usage.md reads
docs/                    MkDocs site (docs/wiki/*.md are the user guides)
blueprints/              automation blueprints shipped with the integration
```

## Commands

```bash
make install-dev         # .venv with custom_components/csnet_home/requirements-dev.txt and the pre-commit hooks
pytest                   # unit tests (replay tests are deselected by default)
pytest tests/test_health.py -q
black . && isort .       # formatting; CI checks both (black 25.12.0, isort 5.13.2)
pylint custom_components/csnet_home
mkdocs build --strict    # the documentation, as CI builds it (pip install -r docs/requirements.txt)
```

Replay against real units (needed for readings, estimates, energy, monitoring):

```bash
python scripts/fetch_samples.py --all
pytest -m replay
```

Local test Home Assistant in Docker (`docker-compose.yml`, <http://localhost:8123>):

```bash
make start | stop | restart | logs | status
make seed                # onboard and add the integration; run by the maintainer, it reads .env
make states              # every csnet_home entity as JSON
```

Stop the test instance when nothing is being checked: it polls the same CSNet account as the maintainer's real Home Assistant.

## Conventions

- **Formatting**: black and isort with a line length of 160 (`pyproject.toml`). flake8 and pylint settings are in `setup.cfg` and `.pylintrc`.
- **Comments and docstrings** say why, in plain words, and name the issue or the unit a behaviour comes from. Keep that style.
- **Entities are created only for what the unit reports.** A value the unit does not send gets no entity rather than an unknown one; entities for equipment an installer may not have fitted are disabled by default. Platforms add missing entities after later polls, so a failed first poll does not leave them out.
- **Entity names come from the translations** (`_attr_has_entity_name = True` and a `translation_key`). Any new text goes into `strings.json` and all eight files of `translations/`; tests check that every language has it.
- **Options** live in the options flow menu (`CsnetHomeOptionsFlow`): one step per subject, stored in `entry.options` next to the others. Settings of the main form are in `entry.data`.
- **Nothing blocks or fails a poll that does not have to**: slow or optional reads (energy records, installations) run apart from the readings, and a short CSNet stall keeps the last readings for two polls.
- **Writes** go through the API client's queue, one at a time and spaced apart; the coordinator refreshes shortly after.
- **Tests**: every behaviour change comes with a test. Use the sanitized fixtures; anything recorded from a real account must be sanitized first (`tests/test_fixtures_sanitization.py`, `tests/test_security.py`). Entities that matter are also added through a real `EntityPlatform` (`tests/test_platform_registration.py`), since reading properties alone misses what Home Assistant does at registration.
- **Documentation**: a user-visible change updates the matching page in `docs/wiki/`. Release notes (`docs/release-notes.md`) are written at release time.

## CSNet facts that are easy to get wrong

- `/data/elements` gives the zones: element type 1/2 are circuits 1/2 controlled on the room temperature, 5/6 the same circuits controlled on the water temperature, 3 the hot water tank. Types 1 and 2 are water circuits with a room thermostat, not "air zones".
- `/data/installationdevices` gives each indoor unit's `heatingStatus` (over a hundred fields). Unit sensors read the first indoor unit of what their coordinator gives them: with several units on one account, a `UnitView` (`units.py`) that holds one unit only. `find_indoor_unit` falls back to the first one when a zone's unit is not found.
- Scales: `waterFlow` is tenths of m³/h, `waterPressure` fiftieths of a bar. A temperature of -127 or -67 means the probe is not fitted.
- A unit without a sensor reports a placeholder, not an absence: a Yutaki S without a pressure sensor sends 4.48 bar and a Yutaki M 4.0 bar, a unit without a pulse meter sends 0 kWh of electricity. A unit without a second cycle sends 127 for its pressures, or 0 for the discharge one (Yutaki M).
- `systemStatus2Flags` is not reliable on every model: a Yutaki S2 keeps the compressor and pump flags set while it idles. Take the compressor at its frequency (`ouHz`).
- An expired session answers 200 with the login page. A refused login raises `ConfigEntryAuthFailed` after several rejections in a row, so the account does not get locked.
- CSNet never fills in the end date of an alarm: whether one still goes on is read from what the zones and the gateway report now.

## CI and releases

- `validate.yaml` runs on every pull request: hassfest and HACS validation, black, isort, the tests on the latest Home Assistant.
- `static-analysis.yaml` runs pylint and bandit when the integration's Python code changes, and every Monday.
- `replay.yaml` replays the shared samples on the base and the head of a pull request and shows the figures before and after.
- `pr-preview.yaml` builds a ZIP of the pull request for users who want to try it. There are no pre-releases.
- `smoke-test.yaml` and `integration-test.yaml` (Docker) check several Home Assistant versions when the integration changes; `nightly-compatibility.yaml` does every night.
- `release.yaml` is started by the maintainer: it sets the version in `manifest.json`, tags, and builds the HACS ZIP.

## Pull requests

- One subject per pull request, from a branch, never straight to `main`.
- Say in the description what was checked and how (tests, replay, test instance), and what could not be.
- When the work builds on what a user shared in an issue, thank them in the pull request, add a `Co-authored-by` trailer, and leave a line ready for the release notes.

More detail: [CONTRIBUTING.md](CONTRIBUTING.md), [CI_CD_TESTING.md](CI_CD_TESTING.md), [INTEGRATION_TESTING.md](INTEGRATION_TESTING.md), [docs/wiki/Sample-Data.md](docs/wiki/Sample-Data.md).
