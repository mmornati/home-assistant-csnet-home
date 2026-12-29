"""Set the integration up on the recorded answers of CSNet Manager, with parts missing or null.

Only the transport is replaced: the parsing, the coordinator and the platforms
are the real ones.
"""

import asyncio
import copy
import gzip
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import Context
from homeassistant.exceptions import Unauthorized
from pytest_homeassistant.common import MockConfigEntry, MockUser

from custom_components.csnet_home import MAX_RELOADS_FOR_UNIT_STATUS
from custom_components.csnet_home.api import CSNetHomeAPI, without_empty_fields
from custom_components.csnet_home.const import DOMAIN

SAMPLE = Path(__file__).parent / "fixtures" / "samples" / "yutaki-s-8hp-midnight-defrost.jsonl.gz"


@pytest.fixture
def answers():
    """Return what CSNet answers, by request; a test changes it before or between polls."""
    found = {"installation alarms": {"data": []}}
    with gzip.open(SAMPLE, "rt") as lines:
        for line in lines:
            record = json.loads(line)
            if record.get("kind") in ("elements", "installation_devices"):
                found.setdefault(record["kind"].replace("_", " "), record["data"])
            if len(found) == 3:
                return found
    raise AssertionError("the sample has no elements or installation devices answer")


@pytest.fixture
async def entry(hass, answers):
    """Return an entry whose client gets the answers above without any request."""

    async def get_json(_api, _url, _headers, description, **_kwargs):
        return copy.deepcopy(answers.get(description))

    async def login(api):
        api.logged_in = True
        return True

    config_entry = MockConfigEntry(domain=DOMAIN, data={CONF_USERNAME: "user", CONF_PASSWORD: "pass"})
    config_entry.add_to_hass(hass)
    with (
        patch.object(CSNetHomeAPI, "_async_get_json", get_json),
        patch.object(CSNetHomeAPI, "_async_ensure_session", AsyncMock(return_value=True)),
        patch.object(CSNetHomeAPI, "async_login", login),
        patch.object(CSNetHomeAPI, "load_translations", AsyncMock()),
    ):
        yield config_entry
        if config_entry.state is ConfigEntryState.LOADED:
            await hass.config_entries.async_unload(config_entry.entry_id)
        await hass.async_block_till_done()


async def _set_up(hass, entry):
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED


async def _poll(hass, entry):
    await entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()


def _entity_ids(hass) -> set[str]:
    return {state.entity_id for state in hass.states.async_all()}


def _heating_status(answers) -> dict:
    return answers["installation devices"]["data"][0]["indoors"][0]["heatingStatus"]


async def test_entities_left_out_by_a_failed_first_request_are_added(hass, entry, answers):
    """The unit's status missing at setup: its entities come with the first poll that has it."""
    await _set_up(hass, entry)
    complete = _entity_ids(hass)
    await hass.config_entries.async_unload(entry.entry_id)

    devices = answers.pop("installation devices")
    await _set_up(hass, entry)
    first = entry.runtime_data.coordinator
    await _poll(hass, entry)
    # still missing: nothing to reload for
    assert entry.runtime_data.coordinator is first

    answers["installation devices"] = devices
    await _poll(hass, entry)
    second = entry.runtime_data.coordinator
    assert second is not first
    assert entry.state is ConfigEntryState.LOADED
    assert _entity_ids(hass) == complete
    assert not [state.entity_id for state in hass.states.async_all() if state.state == "unavailable"]

    # once is enough
    await _poll(hass, entry)
    assert entry.runtime_data.coordinator is second


async def test_a_complete_setup_is_never_reloaded(hass, entry):
    """With the unit's status there at setup, no poll reloads the entry."""
    await _set_up(hass, entry)
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        await _poll(hass, entry)
    reload.assert_not_called()


async def test_reloads_for_the_unit_status_are_limited(hass, entry, answers):
    """A CSNet that fails at every start does not make the integration sign in again for ever."""
    devices = answers.pop("installation devices")
    await _set_up(hass, entry)
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        for _ in range(MAX_RELOADS_FOR_UNIT_STATUS + 2):
            answers["installation devices"] = devices
            await _poll(hass, entry)
            await _poll(hass, entry)
            answers.pop("installation devices")
            assert await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()
    assert reload.call_count == MAX_RELOADS_FOR_UNIT_STATUS


async def test_a_sample_recording_is_not_cut_short(hass, entry, answers):
    """The reload waits for the end of a recording, which an unload would stop."""
    devices = answers.pop("installation devices")
    await _set_up(hass, entry)
    answers["installation devices"] = devices
    entry.runtime_data.api.sample_recorder = MagicMock()
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        await _poll(hass, entry)
        reload.assert_not_called()
        entry.runtime_data.api.sample_recorder = None
        await _poll(hass, entry)
        reload.assert_called_once_with(entry.entry_id)


async def test_null_fields_do_not_break_the_platforms(hass, entry, answers, caplog):
    """Every field of the unit's status sent as null, but one: the entities are set up without an error."""
    status = _heating_status(answers)
    for key in status:
        if key != "unitModel":
            status[key] = None
    await _set_up(hass, entry)
    await _poll(hass, entry)
    assert hass.states.async_all("climate")
    assert hass.states.async_all("sensor")
    assert not [record.getMessage() for record in caplog.records if record.levelname == "ERROR"]


async def test_a_zone_without_a_set_point_keeps_the_others(hass, entry, answers):
    """A water circuit whose set point is null failed the whole poll."""
    elements = answers["elements"]["data"]["elements"]
    elements[0] |= {"elementType": 5, "settingTemperature": None}
    answers["elements"]["data"]["device_status"] = None
    await _set_up(hass, entry)
    sensors = entry.runtime_data.coordinator.get_sensors_data()
    assert len(sensors) == len(elements)
    assert sensors[0]["setting_temperature"] is None


def test_without_empty_fields_keeps_the_rest():
    """Only the nulls go; zero, False and answers of another shape stay as they are."""
    answer = {"data": [None, {"indoors": None}, {"indoors": [None, {"id": 1, "heatingStatus": {"a": None, "b": 0, "c": False}, "heatingSetting": None}]}]}
    assert without_empty_fields(answer)["data"][2]["indoors"][1] == {"id": 1, "heatingStatus": {"b": 0, "c": False}, "heatingSetting": None}
    for other in (None, [], {"data": "x"}, {}):
        assert without_empty_fields(other) == other


async def test_a_closed_client_does_not_sign_in_again(hass):
    """A poll that goes on after the unload must not open a session nobody closes."""
    api = CSNetHomeAPI(hass, "user", "pass")
    await api.close()
    with patch("custom_components.csnet_home.api.aiohttp.ClientSession") as session:
        assert await api.async_get_elements_data() is None
        assert await api.async_set_silent_mode(1, 1, True) is False
    session.assert_not_called()
    assert api.auth_rejections == 0
    assert api.login_backoff_remaining == 0


async def test_closing_during_a_login_does_not_count_as_a_failure(hass):
    """The login cut by the unload fails, which says nothing about CSNet."""
    api = CSNetHomeAPI(hass, "user", "pass")
    started, go_on = asyncio.Event(), asyncio.Event()

    async def slow_login():
        started.set()
        await go_on.wait()
        return False

    with patch.object(api, "_async_do_login", slow_login):
        login = asyncio.create_task(api.async_login())
        await started.wait()
        await api.close()
        go_on.set()
        assert await login is False
    assert api.login_backoff_remaining == 0


@pytest.mark.parametrize(
    ("service", "data"),
    [("delete_alarm", {"alarm_id": 17}), ("start_sample_recording", {}), ("stop_sample_recording", {})],
)
async def test_services_are_for_administrators(hass, entry, service, data):
    """A user without administrator rights cannot delete an alarm at CSNet or write files."""
    await _set_up(hass, entry)
    user = MockUser(groups=[]).add_to_hass(hass)
    with (
        patch.object(CSNetHomeAPI, "async_delete_alarm", AsyncMock(return_value=True)) as delete_alarm,
        pytest.raises(Unauthorized),
    ):
        await hass.services.async_call(DOMAIN, service, data, blocking=True, context=Context(user_id=user.id))
    delete_alarm.assert_not_awaited()
    assert entry.runtime_data.api.sample_recorder is None


@pytest.mark.parametrize("is_owner", [True, None])
async def test_administrators_and_automations_delete_alarms(hass, entry, is_owner):
    """An administrator may, and so may an automation, which has no user."""
    await _set_up(hass, entry)
    entry.runtime_data.api.installation_id = 4242
    context = Context(user_id=MockUser(is_owner=True).add_to_hass(hass).id) if is_owner else Context()
    with patch.object(CSNetHomeAPI, "async_delete_alarm", AsyncMock(return_value=True)) as delete_alarm:
        await hass.services.async_call(DOMAIN, "delete_alarm", {"alarm_id": 17}, blocking=True, context=context)
    delete_alarm.assert_awaited_once_with(4242, 17)
