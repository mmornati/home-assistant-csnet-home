"""A meter that comes from the integration itself is refused and ignored (issue #328)."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant import config_entries, data_entry_flow
from homeassistant.const import CONF_PASSWORD, CONF_SCAN_INTERVAL, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.csnet_home import async_setup_entry, async_unload_entry
from custom_components.csnet_home.const import CARD_LANGUAGES, CONF_ENERGY_METER, CONF_ENERGY_METER_POWER, DOMAIN
from custom_components.csnet_home.cop_history import PlanError, async_plan
from custom_components.csnet_home.dashboard import dashboard_entities, meter_power_for
from custom_components.csnet_home.energy_meter import comes_from_integration, usable_meter
from custom_components.csnet_home.sensor import _electricity_tracker

OWN_POWER = "sensor.system_controller_instant_consumption"
OWN_ENERGY = "sensor.system_controller_daily_consumption"
HELPER = "sensor.pac_energie_totale"
REAL_METER = "sensor.shelly_energy"
REAL_POWER = "sensor.shelly_power"


def _sensor(hass, platform, entity_id, device_class="energy", config_entry=None, device_id=None):
    """Register a sensor of an integration."""
    object_id = entity_id.split(".", 1)[1]
    return er.async_get(hass).async_get_or_create(
        "sensor", platform, object_id, suggested_object_id=object_id, original_device_class=device_class, config_entry=config_entry, device_id=device_id
    )


def _helper(hass, domain, entity_id, options, device_class="energy"):
    """Register a helper made in the interface, with its options."""
    entry = MockConfigEntry(domain=domain, options=options)
    entry.add_to_hass(hass)
    return _sensor(hass, domain, entity_id, device_class, entry)


@pytest.fixture
def own_sensors(hass: HomeAssistant):
    """Register the integration's power and energy, side by side on its device as in Home Assistant."""
    owner = MockConfigEntry(domain="owner")
    owner.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=owner.entry_id, identifiers={(DOMAIN, "system")})
    _sensor(hass, DOMAIN, OWN_POWER, "power", device_id=device.id)
    _sensor(hass, DOMAIN, OWN_ENERGY, device_id=device.id)


@pytest.mark.usefixtures("own_sensors")
async def test_own_sensors_and_helpers_on_them_are_recognised(hass: HomeAssistant):
    """Straight, through a Riemann sum, through a chain of helpers, or as one of several sources."""
    _helper(hass, "integration", HELPER, {"source": OWN_POWER, "name": "PAC", "round": 2.0})
    _helper(hass, "utility_meter", "sensor.pac_day", {"source": HELPER, "tariffs": []})
    _helper(hass, "group", "sensor.whole_house", {"entities": [REAL_METER, "sensor.pac_day"]})
    for entity_id in (OWN_POWER, OWN_ENERGY, HELPER, "sensor.pac_day", "sensor.whole_house"):
        assert comes_from_integration(hass, entity_id), entity_id


@pytest.mark.usefixtures("own_sensors")
async def test_a_source_kept_by_registry_id_is_followed(hass: HomeAssistant):
    """Helpers may keep the registry's id of their source instead of its entity id."""
    source = er.async_get(hass).async_get(OWN_POWER)
    _helper(hass, "integration", HELPER, {"source": source.id})
    assert comes_from_integration(hass, HELPER)


@pytest.mark.usefixtures("own_sensors")
async def test_real_meters_are_kept(hass: HomeAssistant):
    """A device's sensor, a helper on it, an unknown entity, and another integration that only mentions ours."""
    _sensor(hass, "shelly", REAL_METER)
    _helper(hass, "utility_meter", "sensor.shelly_day", {"source": REAL_METER})
    _helper(hass, "other", "sensor.other_energy", {"compare_with": OWN_POWER})
    for entity_id in (REAL_METER, "sensor.shelly_day", "sensor.other_energy", "sensor.from_yaml"):
        assert not comes_from_integration(hass, entity_id), entity_id
        assert usable_meter(hass, {CONF_ENERGY_METER: entity_id}) == entity_id
    assert usable_meter(hass, {}) is None


async def test_helpers_pointing_at_each_other_do_not_hang(hass: HomeAssistant):
    """Two helpers that are each other's source end the search."""
    _helper(hass, "filter", "sensor.a", {"entity_id": "sensor.b"})
    _helper(hass, "filter", "sensor.b", {"entity_id": "sensor.a"})
    assert not comes_from_integration(hass, "sensor.a")


@pytest.mark.usefixtures("own_sensors")
async def test_the_settings_of_issue_328_fall_back_to_the_estimate(hass: HomeAssistant):
    """A Riemann sum of Instant Consumption as the meter and Instant Consumption as its power: neither is used."""
    _helper(hass, "integration", HELPER, {"source": OWN_POWER})
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_ENERGY_METER: HELPER, CONF_ENERGY_METER_POWER: OWN_POWER})
    entry.add_to_hass(hass)

    assert usable_meter(hass, entry.data) is None
    assert meter_power_for(hass, entry.data) is None
    unit = dashboard_entities(hass)["unit"]
    assert "meter_energy" not in unit and "meter_power" not in unit
    # the period sensors follow the estimate, as without a meter
    _tracker, electricity, _counter = _electricity_tracker(hass, entry, MagicMock(estimated_energy=MagicMock(), estimate_tracker=None))
    assert electricity == "estimated"
    hass.config.components.add("recorder")
    with pytest.raises(PlanError, match="no_energy_meter"):
        await async_plan(hass, entry)


@pytest.mark.usefixtures("own_sensors")
async def test_only_the_power_sensor_is_passed_over_beside_a_real_meter(hass: HomeAssistant):
    """The real meter stays, with the power sensor found on its own device."""
    other = MockConfigEntry(domain="shelly")
    other.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=other.entry_id, identifiers={("shelly", "meter")})
    _sensor(hass, "shelly", REAL_METER, device_id=device.id)
    _sensor(hass, "shelly", REAL_POWER, "power", device_id=device.id)
    settings = {CONF_ENERGY_METER: REAL_METER, CONF_ENERGY_METER_POWER: OWN_POWER}
    assert usable_meter(hass, settings) == REAL_METER
    assert meter_power_for(hass, settings) == REAL_POWER


async def _set_up(hass, entry):
    """Run the integration's setup without CSNet nor platforms."""
    coordinator = MagicMock()
    coordinator.async_config_entry_first_refresh = AsyncMock()
    with (
        patch("custom_components.csnet_home.CSNetHomeCoordinator", return_value=coordinator),
        patch.object(hass.config_entries, "async_forward_entry_setups", AsyncMock()),
    ):
        assert await async_setup_entry(hass, entry)


@pytest.mark.usefixtures("own_sensors")
async def test_a_repair_names_the_ignored_sensors_until_the_settings_change(hass: HomeAssistant):
    """The repair is raised at setup, and gone once the entry is unloaded or set up with a real meter."""
    _helper(hass, "integration", HELPER, {"source": OWN_POWER})
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_USERNAME: "user", CONF_PASSWORD: "pass", CONF_ENERGY_METER: HELPER, CONF_ENERGY_METER_POWER: OWN_POWER})
    entry.add_to_hass(hass)
    issue_id = f"meter_loop_{entry.entry_id}"
    issues = ir.async_get(hass)

    await _set_up(hass, entry)
    issue = issues.async_get_issue(DOMAIN, issue_id)
    assert issue.translation_key == "meter_loop"
    assert issue.translation_placeholders == {"sensors": f"`{HELPER}`, `{OWN_POWER}`"}
    with (
        patch.object(entry.runtime_data.api, "close", AsyncMock()),
        patch.object(hass.config_entries, "async_unload_platforms", AsyncMock(return_value=True)),
    ):
        assert await async_unload_entry(hass, entry)
    assert issues.async_get_issue(DOMAIN, issue_id) is None

    await _set_up(hass, entry)
    assert issues.async_get_issue(DOMAIN, issue_id) is not None
    hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_ENERGY_METER: REAL_METER, CONF_ENERGY_METER_POWER: None})
    await _set_up(hass, entry)
    assert issues.async_get_issue(DOMAIN, issue_id) is None


@pytest.mark.usefixtures("own_sensors")
@pytest.mark.parametrize("source", [config_entries.SOURCE_USER, config_entries.SOURCE_RECONFIGURE])
async def test_the_form_refuses_them(hass: HomeAssistant, source):
    """Each field gets its own error, in the first setup and in Reconfigure; a real meter is accepted."""
    _helper(hass, "integration", HELPER, {"source": OWN_POWER})
    credentials = {CONF_USERNAME: "user", CONF_PASSWORD: "pass"}
    context = {"source": source}
    if source == config_entries.SOURCE_RECONFIGURE:
        entry = MockConfigEntry(domain=DOMAIN, data=credentials)
        entry.add_to_hass(hass)
        context["entry_id"] = entry.entry_id
    settings = credentials | {CONF_SCAN_INTERVAL: 60}
    with (
        patch("custom_components.csnet_home.async_setup_entry", return_value=True),
        patch("custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials", return_value=True),
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context=context)
        for meter, power, fields in (
            (HELPER, OWN_POWER, (CONF_ENERGY_METER, CONF_ENERGY_METER_POWER)),
            (OWN_ENERGY, REAL_POWER, (CONF_ENERGY_METER,)),
            (REAL_METER, OWN_POWER, (CONF_ENERGY_METER_POWER,)),
        ):
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"], user_input=settings | {CONF_ENERGY_METER: meter, CONF_ENERGY_METER_POWER: power}
            )
            assert result["type"] is data_entry_flow.FlowResultType.FORM
            assert result["errors"] == dict.fromkeys(fields, "meter_from_integration")
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings | {CONF_ENERGY_METER: REAL_METER})
        assert "errors" not in result or not result["errors"]
        await hass.async_block_till_done()
    assert hass.config_entries.async_entries(DOMAIN)[0].data[CONF_ENERGY_METER] == REAL_METER


def test_texts_exist_in_every_language():
    """The error and the repair are translated, and the repair names the sensors."""
    base = Path(__file__).parent.parent / "custom_components" / "csnet_home"
    files = [base / "strings.json"] + [base / "translations" / f"{language}.json" for language in CARD_LANGUAGES if language != "auto"]
    for file in files:
        texts = json.loads(file.read_text(encoding="utf-8"))
        assert texts["config"]["error"]["meter_from_integration"], file.name
        assert texts["issues"]["meter_loop"]["title"], file.name
        assert "{sensors}" in texts["issues"]["meter_loop"]["description"], file.name
