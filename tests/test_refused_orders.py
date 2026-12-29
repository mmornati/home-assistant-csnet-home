"""An order CSNet Manager does not accept fails the action, instead of only being logged.

The integration is set up on recorded answers and the orders go through Home
Assistant's services and the real write queue: only the HTTP post is replaced.
"""

import json
import re
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from custom_components.csnet_home import api as api_module
from custom_components.csnet_home.const import CARD_LANGUAGES, DOMAIN
from custom_components.csnet_home.helpers import ensure_order_accepted
from tests.test_robust_setup import _set_up, answers, entry  # noqa: F401 pylint: disable=unused-import

COMPONENT = Path(__file__).parent.parent / "custom_components" / "csnet_home"
CIRCUIT = "climate"
TANK = "water_heater"


def _answer(status, text="refused"):
    """Return what session.post gives: an answer of CSNet Manager."""
    response = MagicMock(status=status, text=AsyncMock(return_value=text))
    response.url.path = "/data/indoor/heat_setting"
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=response)
    context.__aexit__ = AsyncMock(return_value=False)
    return context


@pytest.fixture
async def post(hass, entry, answers):  # noqa: F811
    """Set the integration up and return the mock every order ends in."""
    # the recorded unit has no hot water tank: add one, like its first circuit
    zones = answers["elements"]["data"]["elements"]
    zones.append({**zones[0], "elementType": 3, "parentName": "DHW", "settingTemperature": 50.0, "currentTemperature": 48.0})
    await _set_up(hass, entry)
    api = entry.runtime_data.api
    api.session = MagicMock(closed=False, close=AsyncMock())
    api.session.post = MagicMock(return_value=_answer(500))
    with patch.object(api_module, "WRITE_SPACING_SECONDS", 0):
        yield api.session.post


def _first(hass, platform):
    return next(state for state in hass.states.async_all(platform) if state.state != "unavailable")


ORDERS = [
    (CIRCUIT, "set_temperature", {"temperature": 21}),
    (CIRCUIT, "set_hvac_mode", {"hvac_mode": "off"}),
    (CIRCUIT, "turn_off", {}),
    (CIRCUIT, "set_preset_mode", {"preset_mode": "eco"}),
    (TANK, "set_temperature", {"temperature": 45}),
    (TANK, "set_operation_mode", {"operation_mode": "off"}),
]


@pytest.mark.parametrize(("platform", "service", "data"), ORDERS)
async def test_a_refused_order_fails_and_changes_nothing(hass, post, platform, service, data):
    """The user sees an error, and the entity keeps what the unit has."""
    before = _first(hass, platform)
    with pytest.raises(HomeAssistantError) as error:
        await hass.services.async_call(platform, service, {"entity_id": before.entity_id, **data}, blocking=True)

    assert error.value.translation_key == "order_not_confirmed"
    assert "did not confirm" in str(error.value)
    post.assert_called_once()
    after = hass.states.get(before.entity_id)
    assert (after.state, after.attributes) == (before.state, before.attributes)


@pytest.mark.parametrize(("platform", "service", "data"), ORDERS)
async def test_an_accepted_order_does_not_fail(hass, post, platform, service, data):
    """The same orders go through when CSNet accepts them."""
    post.return_value = _answer(200, "{}")
    await hass.services.async_call(platform, service, {"entity_id": _first(hass, platform).entity_id, **data}, blocking=True)
    post.assert_called_once()


async def test_a_timeout_is_an_error_too(hass, post):
    """No answer in time: the order may have arrived, so it is said to be unconfirmed."""
    post.side_effect = TimeoutError
    with pytest.raises(HomeAssistantError, match="did not confirm"):
        await hass.services.async_call(CIRCUIT, "turn_off", {"entity_id": _first(hass, CIRCUIT).entity_id}, blocking=True)


@pytest.mark.parametrize(
    ("alarm_id", "installation", "error", "key", "sent"),
    [
        ("abc", 1, ServiceValidationError, "alarm_id_not_valid", 0),
        (None, 1, ServiceValidationError, "alarm_id_not_valid", 0),
        (12, None, ServiceValidationError, "installation_not_known", 0),
        (12, 1, HomeAssistantError, "order_not_confirmed", 1),
    ],
)
async def test_an_alarm_that_is_not_deleted_fails_the_action(hass, entry, post, alarm_id, installation, error, key, sent):  # noqa: F811
    """delete_alarm says why nothing was deleted."""
    entry.runtime_data.api.installation_id = installation
    with pytest.raises(error) as raised:
        await hass.services.async_call(DOMAIN, "delete_alarm", {} if alarm_id is None else {"alarm_id": alarm_id}, blocking=True)
    assert raised.value.translation_key == key
    assert post.call_count == sent


def test_an_accepted_order_raises_nothing():
    """Only what CSNet did not accept is an error."""
    ensure_order_accepted(True)


def test_every_error_is_in_every_language():
    """Each error the code raises has its text in the eight languages, with the same placeholders."""
    code = "\n".join(path.read_text(encoding="utf-8") for path in COMPONENT.glob("*.py"))
    used = {"order_not_confirmed", *re.findall(r'order_not_possible\("([a-z_]+)"', code)}
    files = ["strings.json", *(f"translations/{language}.json" for language in CARD_LANGUAGES if language != "auto")]
    texts = {name: json.loads((COMPONENT / name).read_text(encoding="utf-8"))["exceptions"] for name in files}
    assert len(files) == 9
    assert texts["strings.json"] == texts["translations/en.json"]
    for name, errors in texts.items():
        assert set(errors) == used, name
        for key, error in errors.items():
            assert re.findall(r"{(\w+)}", error["message"]) == re.findall(r"{(\w+)}", texts["strings.json"][key]["message"]), (name, key)
