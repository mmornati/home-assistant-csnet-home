"""Test ConfigFlows configuration."""

from unittest.mock import patch

import pytest
import voluptuous as vol
from homeassistant import config_entries, data_entry_flow
from homeassistant.const import CONF_PASSWORD, CONF_SCAN_INTERVAL, CONF_USERNAME
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.csnet_home.const import (
    CARD_LANGUAGES,
    CONF_ENABLE_ALARM_NOTIFICATIONS,
    CONF_FAN_COIL_MODEL,
    CONF_FILTERED_ALARM_CODES,
    CONF_LANGUAGE,
    CONF_MAX_TEMP_OVERRIDE,
    DEFAULT_ENABLE_ALARM_NOTIFICATIONS,
    DEFAULT_FILTERED_ALARM_CODES,
    DOMAIN,
    MIN_SCAN_INTERVAL,
)

# Define test constants
TEST_USERNAME = "test_user"
TEST_PASSWORD = "test_password"
TEST_SCAN_INTERVAL = 60
TEST_LANGUAGE = "en"
TEST_MAX_TEMP = 35
TEST_FAN_COIL_MODEL = "standard"
TEST_ENABLE_ALARM_NOTIFICATIONS = True
TEST_FILTERED_ALARM_CODES = "-1"

TEST_CONFIG = {
    CONF_USERNAME: TEST_USERNAME,
    CONF_PASSWORD: TEST_PASSWORD,
    CONF_SCAN_INTERVAL: TEST_SCAN_INTERVAL,
    CONF_LANGUAGE: TEST_LANGUAGE,
    CONF_MAX_TEMP_OVERRIDE: TEST_MAX_TEMP,
    CONF_FAN_COIL_MODEL: TEST_FAN_COIL_MODEL,
    CONF_ENABLE_ALARM_NOTIFICATIONS: TEST_ENABLE_ALARM_NOTIFICATIONS,
    CONF_FILTERED_ALARM_CODES: TEST_FILTERED_ALARM_CODES,
}


@pytest.fixture(autouse=True)
def bypass_setup_entry():
    """Skip real integration setup so flow tests never reach the CSNet cloud."""
    with patch("custom_components.csnet_home.async_setup_entry", return_value=True):
        yield


async def test_config_flow_user_init(hass: HomeAssistant):
    """Test the initial step of the config flow."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["step_id"] == "user"


async def test_config_flow_user_success(hass: HomeAssistant):
    """Test a successful configuration flow."""
    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "user"

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)

        assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
        assert result["title"] == "CSNet Home"
        assert result["data"][CONF_USERNAME] == TEST_USERNAME
        assert result["data"][CONF_PASSWORD] == TEST_PASSWORD


async def test_reconfigure_flow_success(hass: HomeAssistant):
    """Test successful reconfiguration flow."""
    # Create an existing config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=TEST_CONFIG,
        entry_id="test_entry_id",
    )
    entry.add_to_hass(hass)

    # Mock credential validation
    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        # Start reconfigure flow
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry.entry_id,
            },
        )

        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "reconfigure"

        # Update configuration with new values
        new_config = TEST_CONFIG.copy()
        new_config[CONF_SCAN_INTERVAL] = 120  # Changed from 60 to 120
        new_config[CONF_PASSWORD] = "new_password"

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)

        assert result["type"] == data_entry_flow.FlowResultType.ABORT
        assert result["reason"] == "reconfigure_successful"

        # Verify the entry was updated
        updated_entry = hass.config_entries.async_get_entry(entry.entry_id)
        assert updated_entry.data[CONF_SCAN_INTERVAL] == 120
        assert updated_entry.data[CONF_PASSWORD] == "new_password"


async def test_reconfigure_flow_invalid_credentials(hass: HomeAssistant):
    """Test reconfiguration flow with invalid credentials."""
    # Create an existing config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=TEST_CONFIG,
        entry_id="test_entry_id",
    )
    entry.add_to_hass(hass)

    # Mock credential validation to fail
    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=False,
    ):
        # Start reconfigure flow
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry.entry_id,
            },
        )

        # Submit with invalid credentials
        invalid_config = TEST_CONFIG.copy()
        invalid_config[CONF_PASSWORD] = "wrong_password"

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=invalid_config)

        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["errors"] == {"base": "invalid_auth"}

        # Verify the entry was NOT updated
        unchanged_entry = hass.config_entries.async_get_entry(entry.entry_id)
        assert unchanged_entry.data[CONF_PASSWORD] == TEST_PASSWORD


async def test_reconfigure_preserves_entry_id(hass: HomeAssistant):
    """Test that reconfigure doesn't create a new entry."""
    # Create an existing config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=TEST_CONFIG,
        entry_id="test_entry_id",
    )
    entry.add_to_hass(hass)

    original_entry_count = len(hass.config_entries.async_entries(DOMAIN))

    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry.entry_id,
            },
        )

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)

        # Verify no new entry was created
        assert len(hass.config_entries.async_entries(DOMAIN)) == original_entry_count
        assert result["type"] == data_entry_flow.FlowResultType.ABORT


async def test_reauth_flow_success(hass: HomeAssistant):
    """Test successful reauthentication flow."""
    # Create an existing config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=TEST_CONFIG,
        entry_id="test_entry_id",
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        # Start reauth flow
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_REAUTH,
                "entry_id": entry.entry_id,
            },
            data={"entry_id": entry.entry_id},
        )

        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "reauth_confirm"

        # Provide new credentials
        new_credentials = {
            CONF_USERNAME: TEST_USERNAME,
            CONF_PASSWORD: "new_password",
        }

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_credentials)

        assert result["type"] == data_entry_flow.FlowResultType.ABORT
        assert result["reason"] == "reauth_successful"

        # Verify credentials were updated
        updated_entry = hass.config_entries.async_get_entry(entry.entry_id)
        assert updated_entry.data[CONF_PASSWORD] == "new_password"


async def test_reauth_flow_invalid_password(hass: HomeAssistant):
    """Test reauthentication flow with invalid password."""
    # Create an existing config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=TEST_CONFIG,
        entry_id="test_entry_id",
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=False,
    ):
        # Start reauth flow
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_REAUTH,
                "entry_id": entry.entry_id,
            },
            data={"entry_id": entry.entry_id},
        )

        # Provide invalid credentials
        invalid_credentials = {
            CONF_USERNAME: TEST_USERNAME,
            CONF_PASSWORD: "wrong_password",
        }

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=invalid_credentials)

        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["errors"] == {"base": "invalid_auth"}

        # Verify credentials were NOT updated
        unchanged_entry = hass.config_entries.async_get_entry(entry.entry_id)
        assert unchanged_entry.data[CONF_PASSWORD] == TEST_PASSWORD


async def test_validate_credentials_connection_error(hass: HomeAssistant):
    """Test credential validation with connection error."""
    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        side_effect=Exception("Connection failed"),
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)

        # Should show form with connection error
        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["errors"] == {"base": "cannot_connect"}


async def test_config_flow_saves_alarm_notification_options(hass: HomeAssistant):
    """Test that config flow saves alarm notification options."""
    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

        assert result["type"] == data_entry_flow.FlowResultType.FORM

        # Config with custom alarm options
        custom_config = TEST_CONFIG.copy()
        custom_config[CONF_ENABLE_ALARM_NOTIFICATIONS] = False
        custom_config[CONF_FILTERED_ALARM_CODES] = "-1,-2,-3"

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=custom_config)

        assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
        assert result["data"][CONF_ENABLE_ALARM_NOTIFICATIONS] is False
        assert result["data"][CONF_FILTERED_ALARM_CODES] == "-1,-2,-3"


async def test_config_flow_default_alarm_notification_options(hass: HomeAssistant):
    """Test that config flow uses default alarm notification options."""
    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

        assert result["type"] == data_entry_flow.FlowResultType.FORM

        # Config without custom alarm options
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)

        assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
        assert result["data"][CONF_ENABLE_ALARM_NOTIFICATIONS] is DEFAULT_ENABLE_ALARM_NOTIFICATIONS
        assert result["data"][CONF_FILTERED_ALARM_CODES] == DEFAULT_FILTERED_ALARM_CODES


async def test_reconfigure_flow_updates_alarm_notification_options(hass: HomeAssistant):
    """Test that reconfigure flow updates alarm notification options."""
    # Create an existing config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data=TEST_CONFIG,
        entry_id="test_entry_id",
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        # Start reconfigure flow
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={
                "source": config_entries.SOURCE_RECONFIGURE,
                "entry_id": entry.entry_id,
            },
        )

        assert result["type"] == data_entry_flow.FlowResultType.FORM
        assert result["step_id"] == "reconfigure"

        # Update alarm notification options
        new_config = TEST_CONFIG.copy()
        new_config[CONF_ENABLE_ALARM_NOTIFICATIONS] = False
        new_config[CONF_FILTERED_ALARM_CODES] = "-5,-10"

        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)

        assert result["type"] == data_entry_flow.FlowResultType.ABORT
        assert result["reason"] == "reconfigure_successful"

        # Verify the entry was updated
        updated_entry = hass.config_entries.async_get_entry(entry.entry_id)
        assert updated_entry.data[CONF_ENABLE_ALARM_NOTIFICATIONS] is False
        assert updated_entry.data[CONF_FILTERED_ALARM_CODES] == "-5,-10"


async def test_user_flow_rejects_scan_interval_below_minimum(hass: HomeAssistant):
    """The user step refuses polling faster than MIN_SCAN_INTERVAL."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

    with pytest.raises(vol.Invalid):
        await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={**TEST_CONFIG, CONF_SCAN_INTERVAL: MIN_SCAN_INTERVAL - 1},
        )


async def _start_reconfigure(hass: HomeAssistant, data=None):
    entry = MockConfigEntry(domain=DOMAIN, data=data or TEST_CONFIG, entry_id="test_entry_id")
    entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id},
    )
    return entry, result


async def test_reconfigure_flow_rejects_scan_interval_below_minimum(hass: HomeAssistant):
    """The reconfigure step refuses polling faster than MIN_SCAN_INTERVAL."""
    _, result = await _start_reconfigure(hass)

    with pytest.raises(vol.Invalid):
        await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={**TEST_CONFIG, CONF_SCAN_INTERVAL: 30},
        )


async def test_reconfigure_flow_raises_low_stored_interval_default(hass: HomeAssistant):
    """An entry saved with a low interval is offered the minimum as default."""
    _, result = await _start_reconfigure(hass, {**TEST_CONFIG, CONF_SCAN_INTERVAL: 15})

    schema = result["data_schema"].schema
    key = next(k for k in schema if k == CONF_SCAN_INTERVAL)
    assert key.default() == MIN_SCAN_INTERVAL


async def test_reconfigure_flow_accepts_spanish(hass: HomeAssistant):
    """Spanish is offered in reconfigure like in the user step."""
    entry, result = await _start_reconfigure(hass)

    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={**TEST_CONFIG, CONF_LANGUAGE: "es"},
        )

    assert result["reason"] == "reconfigure_successful"
    assert hass.config_entries.async_get_entry(entry.entry_id).data[CONF_LANGUAGE] == "es"


async def test_reauth_started_by_home_assistant(hass: HomeAssistant):
    """Reauth started by ConfigEntryAuthFailed receives entry data without entry_id."""
    entry = MockConfigEntry(domain=DOMAIN, data=TEST_CONFIG, entry_id="test_entry_id")
    entry.add_to_hass(hass)

    with patch(
        "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials",
        return_value=True,
    ):
        entry.async_start_reauth(hass)
        await hass.async_block_till_done()

        flows = hass.config_entries.flow.async_progress()
        assert len(flows) == 1
        assert flows[0]["step_id"] == "reauth_confirm"

        result = await hass.config_entries.flow.async_configure(
            flows[0]["flow_id"],
            user_input={CONF_USERNAME: TEST_USERNAME, CONF_PASSWORD: "new_password"},
        )

    assert result["reason"] == "reauth_successful"
    assert hass.config_entries.async_get_entry(entry.entry_id).data[CONF_PASSWORD] == "new_password"


VALIDATE = "custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials"


def _schema_key(result, name):
    """Return the schema key of a form field."""
    return next(key for key in result["data_schema"].schema if key == name)


async def test_reconfigure_form_does_not_carry_the_stored_password(hass: HomeAssistant):
    """The stored password is not sent to the browser, and the field is masked and optional."""
    _, result = await _start_reconfigure(hass)

    key = _schema_key(result, CONF_PASSWORD)
    assert isinstance(key, vol.Optional)
    assert key.default is vol.UNDEFINED
    assert not key.description
    assert TEST_PASSWORD not in repr(result["data_schema"].schema)
    assert result["data_schema"].schema[key].config["type"] == "password"


async def test_reconfigure_with_empty_password_keeps_it_and_does_not_log_in(hass: HomeAssistant):
    """A settings change with unchanged credentials needs no CSNet login."""
    entry, result = await _start_reconfigure(hass)
    new_config = {key: value for key, value in TEST_CONFIG.items() if key != CONF_PASSWORD}
    new_config[CONF_SCAN_INTERVAL] = 120

    with patch(VALIDATE, return_value=True) as validate:
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)

    assert result["reason"] == "reconfigure_successful"
    validate.assert_not_called()
    assert entry.data[CONF_PASSWORD] == TEST_PASSWORD
    assert entry.data[CONF_SCAN_INTERVAL] == 120


@pytest.mark.parametrize("change", [{CONF_PASSWORD: "new_password"}, {CONF_USERNAME: "someone_else"}])
async def test_reconfigure_with_changed_credentials_checks_them(hass: HomeAssistant, change):
    """A new username or password is checked against CSNet before it is stored."""
    entry, result = await _start_reconfigure(hass)
    new_config = {key: value for key, value in TEST_CONFIG.items() if key != CONF_PASSWORD} | change

    with patch(VALIDATE, return_value=False) as validate:
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}
    validate.assert_called_once_with(hass, new_config[CONF_USERNAME], change.get(CONF_PASSWORD, TEST_PASSWORD))
    assert entry.data == TEST_CONFIG

    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)
    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_USERNAME] == new_config[CONF_USERNAME]
    assert entry.data[CONF_PASSWORD] == change.get(CONF_PASSWORD, TEST_PASSWORD)


async def test_reconfigure_can_remove_the_temperature_override(hass: HomeAssistant):
    """Emptying the field removes the override; with no override stored the form still submits."""
    entry, result = await _start_reconfigure(hass)
    assert _schema_key(result, CONF_MAX_TEMP_OVERRIDE).description == {"suggested_value": TEST_MAX_TEMP}

    without_override = {key: value for key, value in TEST_CONFIG.items() if key not in (CONF_PASSWORD, CONF_MAX_TEMP_OVERRIDE)}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=without_override)
    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_MAX_TEMP_OVERRIDE] is None
    await hass.async_block_till_done()

    # second reconfigure, now with nothing stored
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=without_override)
    assert result["reason"] == "reconfigure_successful"


@pytest.mark.parametrize("codes", ["abc", "1;2", "-1, x"])
async def test_invalid_alarm_codes_are_refused_on_the_field(hass: HomeAssistant, codes):
    """A list that cannot be read is refused instead of being silently ignored later."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with patch(VALIDATE, return_value=True) as validate:
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG | {CONF_FILTERED_ALARM_CODES: codes})

    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["errors"] == {CONF_FILTERED_ALARM_CODES: "invalid_alarm_codes"}
    validate.assert_not_called()
    # what was typed is still there, except the password
    assert _schema_key(result, CONF_USERNAME).description == {"suggested_value": TEST_USERNAME}
    assert not _schema_key(result, CONF_PASSWORD).description


@pytest.mark.parametrize("codes", ["", "-1", "-1, 62,70", " 5 ,"])
async def test_valid_alarm_codes_are_accepted(hass: HomeAssistant, codes):
    """Empty, single and spaced lists are fine."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG | {CONF_FILTERED_ALARM_CODES: codes})
    assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_FILTERED_ALARM_CODES] == codes


async def test_a_second_entry_is_refused_by_home_assistant(hass: HomeAssistant):
    """The manifest allows one entry: Home Assistant aborts a second setup before any form."""
    MockConfigEntry(domain=DOMAIN, data=TEST_CONFIG).add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})

    assert result["type"] == data_entry_flow.FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_password_fields_are_masked_everywhere(hass: HomeAssistant):
    """Setup and reauthentication use a password field too."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["data_schema"].schema[_schema_key(result, CONF_PASSWORD)].config["type"] == "password"

    entry = MockConfigEntry(domain=DOMAIN, data=TEST_CONFIG)
    entry.add_to_hass(hass)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    assert result["data_schema"].schema[_schema_key(result, CONF_PASSWORD)].config["type"] == "password"
    assert _schema_key(result, CONF_USERNAME).default() == TEST_USERNAME


def test_every_form_field_and_error_has_a_text_in_each_language():
    """strings.json and the three translations describe the same fields and errors."""
    import json
    from pathlib import Path

    base = Path(__file__).parent.parent / "custom_components" / "csnet_home"
    reference = json.loads((base / "strings.json").read_text(encoding="utf-8"))["config"]
    fields = {CONF_USERNAME, CONF_PASSWORD, CONF_SCAN_INTERVAL, CONF_LANGUAGE, CONF_MAX_TEMP_OVERRIDE, CONF_FAN_COIL_MODEL}
    fields |= {CONF_ENABLE_ALARM_NOTIFICATIONS, CONF_FILTERED_ALARM_CODES, "power_supply", "energy_meter", "card_language", "user_agent"}
    fields |= {"energy_meter_power"}
    fields |= {"always_offer_dhw_boost", "heat_source"}
    for step in ("user", "reconfigure"):
        assert set(reference["step"][step]["data"]) == fields
        assert set(reference["step"][step]["data_description"]) == fields
    assert "invalid_alarm_codes" in reference["error"]
    assert "invalid_user_agent" in reference["error"]
    assert "power_without_meter" in reference["error"]

    def keys(node, prefix=""):
        if isinstance(node, dict):
            return {path for key, value in node.items() for path in keys(value, f"{prefix}{key}.")}
        return {prefix}

    for language in [language for language in CARD_LANGUAGES if language != "auto"]:
        translated = json.loads((base / "translations" / f"{language}.json").read_text(encoding="utf-8"))["config"]
        assert keys(translated) == keys(reference), language


async def test_alarm_code_list_can_be_emptied(hass: HomeAssistant):
    """The frontend leaves an emptied field out: that must mean "no filter", not "keep the old list"."""
    entry, result = await _start_reconfigure(hass, TEST_CONFIG | {CONF_FILTERED_ALARM_CODES: "-1, 62"})
    key = _schema_key(result, CONF_FILTERED_ALARM_CODES)
    assert key.description == {"suggested_value": "-1, 62"}
    assert key.default is vol.UNDEFINED

    emptied = {k: v for k, v in TEST_CONFIG.items() if k not in (CONF_PASSWORD, CONF_FILTERED_ALARM_CODES)}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=emptied)

    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_FILTERED_ALARM_CODES] == ""


async def test_setup_suggests_the_default_alarm_filter_and_accepts_it_emptied(hass: HomeAssistant):
    """New entries are offered -1 (communication errors) and may remove it."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert _schema_key(result, CONF_FILTERED_ALARM_CODES).description == {"suggested_value": DEFAULT_FILTERED_ALARM_CODES}

    emptied = {k: v for k, v in TEST_CONFIG.items() if k != CONF_FILTERED_ALARM_CODES}
    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=emptied)
    assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_FILTERED_ALARM_CODES] == ""


async def test_reconfigure_keeps_typed_values_after_an_error(hass: HomeAssistant):
    """Back with an error, the form shows what was typed, and still no password."""
    _, result = await _start_reconfigure(hass)
    typed = {k: v for k, v in TEST_CONFIG.items() if k != CONF_PASSWORD} | {CONF_SCAN_INTERVAL: 300, CONF_FILTERED_ALARM_CODES: "abc"}
    typed[CONF_PASSWORD] = "typed-password"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=typed)

    assert result["errors"] == {CONF_FILTERED_ALARM_CODES: "invalid_alarm_codes"}
    assert _schema_key(result, CONF_SCAN_INTERVAL).description == {"suggested_value": 300}
    assert _schema_key(result, CONF_FILTERED_ALARM_CODES).description == {"suggested_value": "abc"}
    assert not _schema_key(result, CONF_PASSWORD).description
    assert "typed-password" not in repr(result["data_schema"].schema)
    assert TEST_PASSWORD not in repr(result["data_schema"].schema)


async def test_energy_meter_is_optional_and_any_energy_sensor(hass: HomeAssistant):
    """No meter by default; any sensor entity id is stored as given; emptying the field removes it."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    key = _schema_key(result, "energy_meter")
    assert isinstance(key, vol.Optional) and key.default is vol.UNDEFINED and not key.description
    selector = result["data_schema"].schema[key]
    assert selector.config["domain"] == ["sensor"] and selector.config["device_class"] == ["energy"]

    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)
    assert result["data"]["energy_meter"] is None


async def test_energy_meter_can_be_set_and_removed_on_reconfigure(hass: HomeAssistant):
    """The chosen sensor is suggested back, and leaving the field empty removes it."""
    entry, result = await _start_reconfigure(hass)
    settings = {k: v for k, v in TEST_CONFIG.items() if k != CONF_PASSWORD}

    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings | {"energy_meter": "sensor.any_brand_energy"})
    assert result["reason"] == "reconfigure_successful"
    assert entry.data["energy_meter"] == "sensor.any_brand_energy"
    await hass.async_block_till_done()

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id})
    assert _schema_key(result, "energy_meter").description == {"suggested_value": "sensor.any_brand_energy"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings)
    assert entry.data["energy_meter"] is None


async def test_meter_power_sensor_is_optional_and_any_power_sensor(hass: HomeAssistant):
    """No power sensor by default (the one of the meter's device is used); any power sensor can be chosen."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    key = _schema_key(result, "energy_meter_power")
    assert isinstance(key, vol.Optional) and key.default is vol.UNDEFINED and not key.description
    selector = result["data_schema"].schema[key]
    assert selector.config["domain"] == ["sensor"] and selector.config["device_class"] == ["power"]

    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)
    assert result["data"]["energy_meter_power"] is None


async def test_meter_power_sensor_can_be_set_and_removed_on_reconfigure(hass: HomeAssistant):
    """A three-phase total (or a helper) is stored, suggested back, and removed when the field is emptied."""
    entry, result = await _start_reconfigure(hass)
    settings = {k: v for k, v in TEST_CONFIG.items() if k != CONF_PASSWORD} | {"energy_meter": "sensor.meter_energy"}

    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings | {"energy_meter_power": "sensor.phases_power"})
    assert result["reason"] == "reconfigure_successful"
    assert entry.data["energy_meter_power"] == "sensor.phases_power"
    await hass.async_block_till_done()

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_RECONFIGURE, "entry_id": entry.entry_id})
    assert _schema_key(result, "energy_meter_power").description == {"suggested_value": "sensor.phases_power"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings)
    assert entry.data["energy_meter_power"] is None
    assert entry.data["energy_meter"] == "sensor.meter_energy"


async def test_meter_power_sensor_needs_an_electricity_meter(hass: HomeAssistant):
    """A metered power beside an estimated energy would not add up: the form says so."""
    entry, result = await _start_reconfigure(hass)
    settings = {k: v for k, v in TEST_CONFIG.items() if k != CONF_PASSWORD}

    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings | {"energy_meter_power": "sensor.phases_power"})
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["errors"] == {"energy_meter_power": "power_without_meter"}
    assert "energy_meter_power" not in entry.data


async def test_heat_source_defaults_to_csnet_and_can_be_changed(hass: HomeAssistant):
    """The heat produced comes from CSNet by default; the integration's own measure can be chosen on reconfigure."""
    from custom_components.csnet_home.const import CONF_HEAT_SOURCE  # pylint: disable=import-outside-toplevel

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    key = _schema_key(result, CONF_HEAT_SOURCE)
    assert key.default() == "csnet"
    assert result["data_schema"].schema[key].config["options"] == ["csnet", "calculated", "auto"]
    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=TEST_CONFIG)
    assert result["data"][CONF_HEAT_SOURCE] == "csnet"

    entry, result = await _start_reconfigure(hass)
    settings = {k: v for k, v in TEST_CONFIG.items() if k != CONF_PASSWORD}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=settings | {CONF_HEAT_SOURCE: "calculated"})
    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_HEAT_SOURCE] == "calculated"


async def test_reconfigure_sets_the_card_language(hass: HomeAssistant):
    """The cards' language is a setting; it defaults to following each user's profile."""
    from custom_components.csnet_home.const import CONF_CARD_LANGUAGE  # pylint: disable=import-outside-toplevel

    entry, result = await _start_reconfigure(hass)
    defaults = {key.schema: key.default() for key in result["data_schema"].schema if hasattr(key, "default") and callable(key.default)}
    assert defaults[CONF_CARD_LANGUAGE] == "auto"
    with patch("custom_components.csnet_home.api.CSNetHomeAPI.async_validate_credentials", return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input={**TEST_CONFIG, CONF_CARD_LANGUAGE: "fr"})
    assert result["reason"] == "reconfigure_successful"
    assert hass.config_entries.async_get_entry(entry.entry_id).data[CONF_CARD_LANGUAGE] == "fr"


async def test_user_agent_is_suggested_and_the_default_is_not_stored(hass: HomeAssistant):
    """The form shows the default User-Agent; keeping it stores nothing, so a release can change the default."""
    from custom_components.csnet_home.const import CONF_USER_AGENT, DEFAULT_USER_AGENT

    entry, result = await _start_reconfigure(hass)
    assert _schema_key(result, CONF_USER_AGENT).description == {"suggested_value": DEFAULT_USER_AGENT}

    new_config = {key: value for key, value in TEST_CONFIG.items() if key != CONF_PASSWORD} | {CONF_USER_AGENT: DEFAULT_USER_AGENT}
    with patch(VALIDATE, return_value=True) as validate:
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)

    assert result["reason"] == "reconfigure_successful"
    validate.assert_not_called()
    assert entry.data[CONF_USER_AGENT] is None


async def test_custom_user_agent_is_stored_and_used_to_check_new_credentials(hass: HomeAssistant):
    """A custom User-Agent is kept, and a sign-in check made in the same step uses it."""
    from custom_components.csnet_home.const import CONF_USER_AGENT

    entry, result = await _start_reconfigure(hass)
    new_config = TEST_CONFIG | {CONF_PASSWORD: "new_password", CONF_USER_AGENT: "  my-client/1.0  "}
    with patch(VALIDATE, return_value=True) as validate:
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)

    assert result["reason"] == "reconfigure_successful"
    validate.assert_called_once_with(hass, TEST_USERNAME, "new_password", user_agent="my-client/1.0")
    assert entry.data[CONF_USER_AGENT] == "my-client/1.0"


@pytest.mark.parametrize("value", ["two\nlines", "x\u00e9", "x" * 257])
async def test_user_agent_that_is_not_a_valid_header_is_refused(hass: HomeAssistant, value):
    """A User-Agent with a line break, a non-ASCII character or an absurd length never reaches a request."""
    from custom_components.csnet_home.const import CONF_USER_AGENT

    entry, result = await _start_reconfigure(hass)
    new_config = {key: value_ for key, value_ in TEST_CONFIG.items() if key != CONF_PASSWORD} | {CONF_USER_AGENT: value}
    with patch(VALIDATE, return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], user_input=new_config)

    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["errors"] == {CONF_USER_AGENT: "invalid_user_agent"}
    assert CONF_USER_AGENT not in entry.data
