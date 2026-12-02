"""Test Coordinator configuration."""

from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import UpdateFailed

from custom_components.csnet_home.const import MIN_SCAN_INTERVAL
from custom_components.csnet_home.coordinator import CSNetHomeCoordinator, indoor_units_not_applying_commands, installation_alarm_still_reported


@pytest.fixture(autouse=True)
def mock_integration_frame():
    """Mock integration frame to prevent RuntimeError in DataUpdateCoordinator."""
    with patch(
        "homeassistant.helpers.update_coordinator.DataUpdateCoordinator.__init__",
        return_value=None,
    ):
        yield


@pytest.fixture
def mock_api():
    """Mock the CSNet API."""
    with patch("custom_components.csnet_home.api.CSNetHomeAPI", autospec=True) as mock:
        yield mock


@pytest.mark.asyncio
async def test_coordinator_initialization(hass: HomeAssistant):
    """Test the initialization of the coordinator."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    assert coordinator.hass == hass
    assert coordinator.entry_id == "test"


@pytest.mark.asyncio
async def test_coordinator_update_success(hass: HomeAssistant):
    """Test a successful data update."""
    mock_api = MagicMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home", "device_status": {}},
            "sensors": [{"device_id": 1, "room_name": "Test Room"}],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value={"waterSpeed": 100, "defrost": True})
    mock_api.async_get_installation_alarms = AsyncMock(return_value={"alarms": [{"code": 42, "message": "Test alarm"}]})
    mock_api.load_translations = AsyncMock()

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)
    result = await coordinator._async_update_data()

    assert result is not None
    assert "common_data" in result
    assert "sensors" in result
    assert "installation_devices" in result["common_data"]
    assert result["common_data"]["installation_devices"] == {
        "waterSpeed": 100,
        "defrost": True,
    }
    assert "installation_alarms" in result["common_data"]
    assert result["common_data"]["installation_alarms"] == {"alarms": [{"code": 42, "message": "Test alarm"}]}
    mock_api.async_get_elements_data.assert_called_once()
    mock_api.async_get_installation_devices_data.assert_called_once()
    mock_api.async_get_installation_alarms.assert_called_once()
    mock_api.load_translations.assert_called_once()


@pytest.mark.asyncio
async def test_coordinator_update_elements_data_only(hass: HomeAssistant):
    """Test data update when only elements data is available."""
    mock_api = MagicMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home", "device_status": {}},
            "sensors": [{"device_id": 1, "room_name": "Test Room"}],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)
    mock_api.load_translations = AsyncMock()

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)
    result = await coordinator._async_update_data()

    assert result is not None
    assert "common_data" in result
    assert "sensors" in result
    assert "installation_devices" not in result["common_data"]
    assert "installation_alarms" not in result["common_data"]


@pytest.mark.asyncio
async def test_coordinator_update_no_api(hass: HomeAssistant):
    """Test data update when no API is available."""

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=None)
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


def _failing_api(logged_in=True, login_result=True, auth_failed=False):
    """Build a mock API whose elements call returns None."""
    mock_api = MagicMock()
    mock_api.logged_in = logged_in
    mock_api.auth_failed = auth_failed
    mock_api.async_login = AsyncMock(return_value=login_result)
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)
    return mock_api


@pytest.mark.asyncio
async def test_coordinator_update_no_data_raises_update_failed(hass: HomeAssistant):
    """No elements data must mark the update failed, not publish empty data."""
    mock_api = _failing_api()

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="test", api=mock_api)
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


@pytest.mark.asyncio
async def test_coordinator_login_failure_raises_update_failed(hass: HomeAssistant):
    """A transient login failure raises UpdateFailed and skips all reads."""
    mock_api = _failing_api(logged_in=False, login_result=False, auth_failed=False)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="test", api=mock_api)
    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()
    mock_api.async_get_elements_data.assert_not_called()
    mock_api.async_get_installation_devices_data.assert_not_called()


@pytest.mark.asyncio
async def test_coordinator_rejected_credentials_raise_auth_failed(hass: HomeAssistant):
    """Rejected credentials raise ConfigEntryAuthFailed so HA starts reauth."""
    mock_api = _failing_api(logged_in=False, login_result=False, auth_failed=True)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="test", api=mock_api)
    with pytest.raises(ConfigEntryAuthFailed):
        await coordinator._async_update_data()


@pytest.mark.asyncio
async def test_coordinator_session_lost_during_fetch_with_rejected_credentials(hass: HomeAssistant):
    """A fetch that re-logs in and is rejected also triggers reauth."""
    mock_api = _failing_api(logged_in=True, auth_failed=True)

    async def lose_session():
        mock_api.logged_in = False

    mock_api.load_translations = AsyncMock(side_effect=lose_session)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="test", api=mock_api)
    with pytest.raises(ConfigEntryAuthFailed):
        await coordinator._async_update_data()


def test_coordinator_scan_interval_floor(hass: HomeAssistant):
    """Intervals below the minimum are raised to MIN_SCAN_INTERVAL."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=10, entry_id="test")
    assert coordinator.update_interval == timedelta(seconds=MIN_SCAN_INTERVAL)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=120, entry_id="test")
    assert coordinator.update_interval == timedelta(seconds=120)


@pytest.mark.asyncio
async def test_coordinator_get_sensors_data(hass: HomeAssistant):
    """Test getting sensors data."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    coordinator._device_data = {
        "sensors": [{"device_id": 1, "room_name": "Test Room"}],
        "common_data": {"name": "Test Home"},
    }

    sensors = coordinator.get_sensors_data()
    assert sensors == [{"device_id": 1, "room_name": "Test Room"}]


@pytest.mark.asyncio
async def test_coordinator_get_common_data(hass: HomeAssistant):
    """Test getting common data."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    coordinator._device_data = {
        "sensors": [],
        "common_data": {"name": "Test Home", "device_status": {}},
    }

    common_data = coordinator.get_common_data()
    assert common_data == {"name": "Test Home", "device_status": {}}


@pytest.mark.asyncio
async def test_coordinator_get_installation_devices_data(hass: HomeAssistant):
    """Test getting installation devices data."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    coordinator._device_data = {
        "sensors": [],
        "common_data": {
            "name": "Test Home",
            "installation_devices": {"waterSpeed": 100, "defrost": True},
        },
    }

    installation_data = coordinator.get_installation_devices_data()
    assert installation_data == {"waterSpeed": 100, "defrost": True}


@pytest.mark.asyncio
async def test_coordinator_get_installation_devices_data_empty(hass: HomeAssistant):
    """Test getting installation devices data when not available."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    coordinator._device_data = {
        "sensors": [],
        "common_data": {"name": "Test Home"},
    }

    installation_data = coordinator.get_installation_devices_data()
    assert installation_data == {}


@pytest.mark.asyncio
async def test_coordinator_get_installation_alarms_data(hass: HomeAssistant):
    """Test getting installation alarms data."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    coordinator._device_data = {
        "sensors": [],
        "common_data": {
            "name": "Test Home",
            "installation_alarms": {"alarms": [{"code": 42, "message": "Test alarm"}]},
        },
    }

    alarms_data = coordinator.get_installation_alarms_data()
    assert alarms_data == {"alarms": [{"code": 42, "message": "Test alarm"}]}


@pytest.mark.asyncio
async def test_coordinator_get_installation_alarms_data_empty(hass: HomeAssistant):
    """Test getting installation alarms data when not available."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    coordinator._device_data = {
        "sensors": [],
        "common_data": {"name": "Test Home"},
    }

    alarms_data = coordinator.get_installation_alarms_data()
    assert alarms_data == {}


@pytest.mark.asyncio
async def test_coordinator_alarm_tracking(hass: HomeAssistant):
    """Test alarm code tracking functionality."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [
                {
                    "device_id": 123,
                    "room_id": 456,
                    "zone_id": 789,
                    "device_name": "Test Device",
                    "room_name": "Test Room",
                    "alarm_code": 42,
                    "alarm_message": "Test alarm message",
                }
            ],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    # Test that alarm codes are tracked
    await coordinator._async_update_data()

    # Verify alarm code was stored
    assert coordinator._last_alarm_codes["123-456-789"] == 42


@pytest.mark.asyncio
async def test_coordinator_alarm_clearing(hass: HomeAssistant):
    """Test alarm code clearing functionality."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [
                {
                    "device_id": 123,
                    "room_id": 456,
                    "zone_id": 789,
                    "device_name": "Test Device",
                    "room_name": "Test Room",
                    "alarm_code": 0,
                    "alarm_message": None,
                }
            ],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    # Pre-populate with an alarm
    coordinator._last_alarm_codes["123-456-789"] = 42

    await coordinator._async_update_data()

    # Verify alarm code was cleared from storage
    assert "123-456-789" not in coordinator._last_alarm_codes


@pytest.mark.asyncio
async def test_coordinator_alarm_notification(hass: HomeAssistant):
    """Test alarm notification is sent when a new alarm is detected."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [
                {
                    "device_id": 123,
                    "room_id": 456,
                    "zone_id": 789,
                    "device_name": "Test Device",
                    "room_name": "Test Room",
                    "alarm_code": 42,
                    "alarm_code_formatted": "E42",
                    "alarm_message": "Test alarm message",
                    "unit_type": "standard",
                    "alarm_origin": "Unit",
                }
            ],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    # Trigger update with new alarm
    # Patch ServiceRegistry.async_call as it's typically read-only on the instance
    with patch("homeassistant.core.ServiceRegistry.async_call", new_callable=AsyncMock) as mock_async_call:
        await coordinator._async_update_data()

        # Verify alarm code was stored
        assert coordinator._last_alarm_codes["123-456-789"] == 42

        # Verify notification service was called
        mock_async_call.assert_called_once()
        args, kwargs = mock_async_call.call_args
        # Depending on how the mock is bound, domain might be at index 0 or 1
        # In the previous failure, 'create' (arg[2]) matched 'persistent_notification' (arg[1]) failure message
        # Wait, the failure said: AssertionError: assert 'create' == 'persistent_notification'
        # which means I asserted call_args[0][1] == "persistent_notification" and it was 'create'.
        # So arg[0] was "persistent_notification" and arg[1] was "create".
        # This confirms arg[0] is DOMAIN, NOT SELF.
        # So the class-level patch on ServiceRegistry.async_call DOES NOT receive self in call_args when called on instance?
        # That's unusual but possible if HA/pytest-asyncio wraps it.

        assert args[0] == "persistent_notification"
        assert args[1] == "create"

        payload = args[2]
        assert payload["title"] == "Hitachi Device Alarm"
        assert "Device: Test Device | Room: Test Room" in payload["message"]
        assert payload["message"].splitlines()[:2] == ["**Alarm code E42**", "(Unit) Test alarm message"]
        assert payload["notification_id"] == "csnet_home_alarm_123-456-789"


@pytest.mark.asyncio
async def test_coordinator_dhw_temperature_issue(hass: HomeAssistant):
    """Test the DHW temperature enrichment issue (GH#141)."""
    mock_api = MagicMock()

    # Mock elements data returning correct temperature 48.0
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home", "device_status": {}},
            "sensors": [
                {
                    "device_id": 5684,
                    "zone_id": 3,
                    "current_temperature": 48.0,
                    "room_name": "ballon",
                }
            ],
        }
    )

    # Mock installation devices data returning weird tempDHW -67
    mock_api.async_get_installation_devices_data = AsyncMock(return_value={"data": [{"indoors": [{"heatingStatus": {"tempDHW": -67}}]}]})

    # Mock get_heating_status_from_installation_devices to return the dict directly
    mock_api.get_heating_status_from_installation_devices = MagicMock(return_value={"tempDHW": -67})

    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)
    mock_api.load_translations = AsyncMock()

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    # We need to make sure _is_valid_temperature is called
    result = await coordinator._async_update_data()

    # Verify that the temperature was NOT overwritten with -67, but kept as 48.0
    sensors = result["sensors"]
    assert len(sensors) == 1
    assert sensors[0]["current_temperature"] == 48.0


@pytest.mark.asyncio
async def test_coordinator_get_sensor_data_by_id(hass: HomeAssistant):
    """Test getting sensor data by unique ID."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test")
    sensor_1 = {"device_id": 1, "room_id": 10, "zone_id": 1, "name": "Sensor 1"}
    sensor_2 = {"device_id": 2, "room_id": 20, "zone_id": 2, "name": "Sensor 2"}

    coordinator._device_data = {
        "sensors": [sensor_1, sensor_2],
        "common_data": {"name": "Test Home"},
    }

    # Manually populate the lookup dictionary since we're bypassing _async_update_data
    coordinator._sensors_by_id = {(s["device_id"], s["room_id"], s["zone_id"]): s for s in coordinator._device_data["sensors"]}

    assert coordinator.get_sensor_data_by_id(1, 10, 1) == sensor_1
    assert coordinator.get_sensor_data_by_id(2, 20, 2) == sensor_2
    assert coordinator.get_sensor_data_by_id(3, 30, 3) is None


@pytest.mark.asyncio
async def test_coordinator_filtered_alarm_code_skipped(hass: HomeAssistant):
    """Test that filtered alarm codes (default: -1) are skipped from notifications."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [
                {
                    "device_id": 123,
                    "room_id": 456,
                    "zone_id": 789,
                    "device_name": "Test Device",
                    "room_name": "Test Room",
                    "alarm_code": -1,
                    "alarm_message": "System/Communication Error",
                    "unit_type": "standard",
                }
            ],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)

    # Default: filtered_alarm_codes = "-1" which should filter out alarm_code -1
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    with patch("homeassistant.core.ServiceRegistry.async_call", new_callable=AsyncMock) as mock_async_call:
        await coordinator._async_update_data()

        # Verify alarm code was stored (tracking still happens)
        assert coordinator._last_alarm_codes["123-456-789"] == -1

        # Verify NO notification was sent (filtered)
        mock_async_call.assert_not_called()


@pytest.mark.asyncio
async def test_coordinator_filtered_alarm_codes_custom(hass: HomeAssistant):
    """Test that custom filtered alarm codes are respected."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [
                {
                    "device_id": 123,
                    "room_id": 456,
                    "zone_id": 789,
                    "device_name": "Test Device",
                    "room_name": "Test Room",
                    "alarm_code": -5,
                    "alarm_message": "Communication Error",
                    "unit_type": "standard",
                }
            ],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)

    # Custom filtered codes: -5 should be filtered
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", filtered_alarm_codes="-5,-10", api=mock_api)

    with patch("homeassistant.core.ServiceRegistry.async_call", new_callable=AsyncMock) as mock_async_call:
        await coordinator._async_update_data()

        # Verify NO notification was sent (filtered)
        mock_async_call.assert_not_called()


@pytest.mark.asyncio
async def test_coordinator_disabled_alarm_notifications(hass: HomeAssistant):
    """Test that disabled alarm notifications suppress all notifications."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [
                {
                    "device_id": 123,
                    "room_id": 456,
                    "zone_id": 789,
                    "device_name": "Test Device",
                    "room_name": "Test Room",
                    "alarm_code": 42,
                    "alarm_code_formatted": "E42",
                    "alarm_message": "Real Alarm",
                    "unit_type": "standard",
                }
            ],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(return_value=None)

    # Disable all alarm notifications
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", enable_alarm_notifications=False, api=mock_api)

    with patch("homeassistant.core.ServiceRegistry.async_call", new_callable=AsyncMock) as mock_async_call:
        await coordinator._async_update_data()

        # Verify NO notification was sent (disabled)
        mock_async_call.assert_not_called()


@pytest.mark.asyncio
async def test_coordinator_parse_filtered_alarm_codes(hass: HomeAssistant):
    """Test parsing of comma-separated alarm codes."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", filtered_alarm_codes="-1,-2,10,20")

    assert coordinator._filtered_alarm_codes == {-1, -2, 10, 20}


@pytest.mark.asyncio
async def test_coordinator_parse_filtered_alarm_codes_empty(hass: HomeAssistant):
    """Test parsing empty alarm codes string."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", filtered_alarm_codes="")

    assert coordinator._filtered_alarm_codes == set()


@pytest.mark.asyncio
async def test_coordinator_parse_filtered_alarm_codes_invalid(hass: HomeAssistant):
    """Test parsing invalid alarm codes string."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", filtered_alarm_codes="abc,def")

    assert coordinator._filtered_alarm_codes == set()


@pytest.mark.asyncio
async def test_coordinator_installation_alarm_filtered(hass: HomeAssistant):
    """Test that installation alarms with filtered codes are suppressed."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(
        return_value={
            "data": [
                {
                    "id": 123,
                    "code": -1,
                    "unitId": 456,
                    "recoveredAtString": "1980-01-01 00:00:00",
                }
            ]
        }
    )

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    with patch("homeassistant.core.ServiceRegistry.async_call", new_callable=AsyncMock) as mock_async_call:
        await coordinator._async_update_data()

        # Verify NO notification was sent (filtered)
        mock_async_call.assert_not_called()


@pytest.mark.asyncio
async def test_coordinator_installation_alarm_not_filtered(hass: HomeAssistant):
    """Test that installation alarms not in filter list are sent."""
    mock_api = MagicMock()
    mock_api.load_translations = AsyncMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Test Home"},
            "sensors": [],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(return_value=None)
    mock_api.async_get_installation_alarms = AsyncMock(
        return_value={
            "data": [
                {
                    "id": 123,
                    "code": 42,
                    "unitId": 456,
                    "recoveredAtString": "1980-01-01 00:00:00",
                }
            ]
        }
    )
    mock_api.translate_alarm = MagicMock(return_value="Test Alarm")

    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=30, entry_id="test", api=mock_api)

    with patch("homeassistant.core.ServiceRegistry.async_call", new_callable=AsyncMock) as mock_async_call:
        await coordinator._async_update_data()

        # Verify notification WAS sent (not filtered)
        mock_async_call.assert_called_once()
        args, kwargs = mock_async_call.call_args
        assert args[0] == "persistent_notification"
        assert args[1] == "create"
        assert "123" in args[2]["notification_id"]


@pytest.mark.asyncio
@pytest.mark.parametrize(("installations", "warns"), [([{"id": 1}], False), ([{"id": 1}, {"id": 2}], True), (None, False)])
async def test_installations_are_read_once_and_several_are_reported(hass, hass_storage, caplog, installations, warns):
    """One answer is enough for the life of the coordinator, a failed request is sent again three times at most; a warning when there are several."""
    api = MagicMock()
    api.logged_in = True
    api.async_get_elements_data = AsyncMock(side_effect=lambda: {"sensors": [], "common_data": {"name": "Home"}})
    api.async_get_installation_devices_data = AsyncMock(return_value={})
    api.async_get_installation_alarms = AsyncMock(return_value={"data": []})
    api.async_get_power_data = AsyncMock(return_value=None)
    api.async_get_installations = AsyncMock(return_value=installations)
    api.load_translations = AsyncMock()
    hass.services = MagicMock()
    hass.services.async_call = AsyncMock()
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="test", api=api)

    for _ in range(5):
        await coordinator._async_update_data()

    assert api.async_get_installations.await_count == (3 if installations is None else 1)
    assert caplog.text.count("default one only") == (1 if warns else 0)
    assert coordinator.get_installations() == installations
    assert ("installations" in caplog.text and "default one only" in caplog.text) is warns


# --- whether an alarm of the installation alarm list is still going on ---

NOT_RECOVERED = "1980-01-01 00:00:00"
NOW_MS = 1_795_983_772_316


def _zone(parent_id=6996, alarm_code=0):
    return {"parent_id": parent_id, "alarm_code": alarm_code, "alarm_unit": {"yutaki": True, "model_code": None, "iu_address": None}}


def _gateway(silent_minutes):
    return {"lastComm": NOW_MS - silent_minutes * 60_000, "currentTimeMillis": NOW_MS}


@pytest.mark.parametrize(
    ("alarm", "zones", "gateways", "active"),
    [
        # CSNet never fills in the end date: the unit's zones say whether it goes on
        ({"code": 18, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone(alarm_code=18)], {}, True),
        ({"code": 18, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone(alarm_code=0)], {}, False),
        # another code on the unit does not keep this one going
        ({"code": 18, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone(alarm_code=70)], {}, False),
        # the zone of another unit does not count when the alarm's unit is known
        ({"code": 18, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone(alarm_code=0), _zone(parent_id=1, alarm_code=18)], {}, False),
        # an alarm of a unit without zones: any zone reporting the code
        ({"code": 18, "unitId": 1706, "recoveredAtString": NOT_RECOVERED}, [_zone(alarm_code=18)], {}, True),
        # a real end date ends it
        ({"code": 18, "unitId": 6996, "recoveredAtString": "2025-10-31 13:00:00"}, [_zone(alarm_code=18)], {}, False),
        # without readings, as CSNet lists it
        ({"code": 18, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [], {}, True),
        # a lost connection lasts while a gateway stays silent
        ({"code": -1, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone()], {7: _gateway(1)}, False),
        ({"code": -1, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone()], {7: _gateway(1), 8: _gateway(30)}, True),
        ({"code": -1, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone()], {7: {"lastComm": None}}, True),
        ({"code": -1, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}, [_zone()], {}, True),
    ],
)
def test_installation_alarm_still_reported(alarm, zones, gateways, active):
    """An alarm goes on while the installation still reports it."""
    assert installation_alarm_still_reported(alarm, zones, gateways) is active


def test_coordinator_installation_alarm_active_reads_its_data():
    """The coordinator answers with its last readings."""
    coordinator = CSNetHomeCoordinator.__new__(CSNetHomeCoordinator)
    coordinator._device_data = {"sensors": [_zone(alarm_code=18)], "common_data": {"device_status": {7: _gateway(1)}}}
    assert coordinator.installation_alarm_active({"code": 18, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}) is True
    assert coordinator.installation_alarm_active({"code": -1, "unitId": 6996, "recoveredAtString": NOT_RECOVERED}) is False
    assert coordinator.installation_alarm_active(None) is False


def _central_control_api(heating_status_by_indoor):
    """Return a mock API whose installation devices data has these indoor units."""
    mock_api = MagicMock()
    mock_api.async_get_elements_data = AsyncMock(
        return_value={
            "common_data": {"name": "Home"},
            "sensors": [{"device_id": 1, "parent_id": 1706, "device_name": "Hitachi PAC", "room_name": "Etage"}],
        }
    )
    mock_api.async_get_installation_devices_data = AsyncMock(
        return_value={"data": [{"indoors": [{"id": indoor_id, "heatingStatus": status} for indoor_id, status in heating_status_by_indoor.items()]}]}
    )
    mock_api.async_get_installation_alarms = AsyncMock(return_value={"alarms": []})
    mock_api.load_translations = AsyncMock()
    return mock_api


@pytest.mark.asyncio
async def test_central_control_issue_raised_then_cleared(hass: HomeAssistant):
    """A unit not set to Total raises a repair issue, removed once it applies commands."""
    status = {"centralConfig": 2, "unitModel": 2, "lcdSoft": 0x0300}
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="entry1", api=_central_control_api({1706: status}))

    with patch("custom_components.csnet_home.coordinator.ir") as ir_mock:
        await coordinator._async_update_data()
        ir_mock.async_create_issue.assert_called_once()
        args, kwargs = ir_mock.async_create_issue.call_args
        assert args[1:] == ("csnet_home", "central_control_entry1")
        assert kwargs["translation_key"] == "central_control_not_total"
        assert kwargs["translation_placeholders"] == {"units": "Hitachi PAC"}
        assert kwargs["is_fixable"] is False
        ir_mock.async_delete_issue.assert_not_called()

        # a poll where CSNet sends lcdSoft 0 neither clears nor raises it
        status.update(unitModel=0, lcdSoft=0)
        await coordinator._async_update_data()
        ir_mock.async_delete_issue.assert_not_called()
        assert ir_mock.async_create_issue.call_count == 1

        status["centralConfig"] = 3
        await coordinator._async_update_data()
        ir_mock.async_delete_issue.assert_called_once_with(hass, "csnet_home", "central_control_entry1")
        assert ir_mock.async_create_issue.call_count == 1


@pytest.mark.asyncio
async def test_central_control_issue_untouched_without_data(hass: HomeAssistant):
    """A poll whose data has no centralConfig neither raises nor clears the issue."""
    coordinator = CSNetHomeCoordinator(hass=hass, update_interval=60, entry_id="entry1", api=_central_control_api({1706: {"unitModel": 0}}))

    with patch("custom_components.csnet_home.coordinator.ir") as ir_mock:
        await coordinator._async_update_data()
        ir_mock.async_create_issue.assert_not_called()
        ir_mock.async_delete_issue.assert_not_called()


def test_indoor_units_not_applying_commands():
    """Every indoor unit of every device is checked."""
    data = {
        "data": [
            {"indoors": [{"id": 1, "heatingStatus": {"centralConfig": 3}}, {"id": 2, "heatingStatus": {"centralConfig": 1, "unitModel": 2}}]},
            {"indoors": [{"id": 3, "heatingStatus": {}}]},
        ]
    }
    assert indoor_units_not_applying_commands(data) == [2]
    assert indoor_units_not_applying_commands({"data": [{"indoors": [{"id": 1, "heatingStatus": {"centralConfig": 3}}]}]}) == []
    assert indoor_units_not_applying_commands({}) is None
    assert indoor_units_not_applying_commands(None) is None
    assert indoor_units_not_applying_commands({"data": [{"indoors": [{"id": 1, "heatingStatus": {}}]}]}) is None
