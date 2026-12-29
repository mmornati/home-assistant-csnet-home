"""Helper functions for CSNet Home integration."""

import logging
from datetime import datetime, timedelta

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


def ensure_order_accepted(accepted) -> None:
    """Raise the error Home Assistant shows when CSNet Manager did not accept an order.

    Without it the action looked successful: the entity kept its value and only
    the log said why. After a timeout nobody knows whether the unit got the
    order, so the text says it was not confirmed rather than refused.
    """
    if not accepted:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="order_not_confirmed")


def order_not_possible(reason: str, **placeholders: str) -> ServiceValidationError:
    """Return the error for an order the integration does not send; `reason` is its key in the translations."""
    return ServiceValidationError(translation_domain=DOMAIN, translation_key=reason, translation_placeholders=placeholders or None)


def time_between(start: datetime, end: datetime) -> timedelta:
    """Return the time that really went by between two moments.

    Python subtracts two local times as the clock on the wall shows them: when
    the clocks go back, 02:59 to 02:00 a minute later is -59 minutes, and the
    energy of that minute was taken off the totals.
    """
    return dt_util.as_utc(end) - dt_util.as_utc(start)


def firmware_version(value):
    """Return a firmware value as the string the device registry needs, or None.

    Home Assistant 2026.12 raises TypeError for a non-string sw_version
    instead of converting it, so a number from CSNet must not reach it.
    """
    if value is None or value == "":
        return None
    return value if isinstance(value, str) else str(value)


def status_flags(value) -> int | None:
    """Return systemStatus2Flags as its 16 bits, or None when it is not a reading.

    CSNet sends the flags as a signed 16-bit number: once the unit sets
    bit 15, they arrive negative (-8148 for 0xE02C, issue #329). -1 is the
    marker CSNet uses for a value it does not have, not every bit set.
    """
    if not isinstance(value, int) or isinstance(value, bool) or value == -1 or not -0x8000 <= value <= 0xFFFF:
        return None
    return value & 0xFFFF


def poll_brought_readings(coordinator) -> bool:
    """Return whether the coordinator's last poll brought new readings.

    False after a failed poll, also while the coordinator keeps the last
    readings on the entities: what adds up over time must not count old
    values as new ones.
    """
    return getattr(coordinator, "last_update_success", True) is not False and getattr(coordinator, "kept_last_readings", False) is not True


def find_indoor_unit(installation_devices_data, indoor_id=None):
    """Return the indoor unit a zone belongs to, from installation devices data.

    Searches data[].indoors[] of every device for the indoor whose ``id`` is
    ``indoor_id`` (the ``parent_id`` of a zone). Falls back to the first indoor
    unit (data[0].indoors[0]) when ``indoor_id`` is None or matches no unit.

    Args:
        installation_devices_data: The installation devices API response
        indoor_id: The indoor unit id, or None for the first indoor unit

    Returns:
        dict or None: the indoor unit dictionary, or None if there is none
    """
    if not isinstance(installation_devices_data, dict):
        return None

    data_array = installation_devices_data.get("data", [])
    if not isinstance(data_array, list):
        return None

    if indoor_id is not None:
        for device in data_array:
            indoors_array = device.get("indoors", []) if isinstance(device, dict) else []
            if not isinstance(indoors_array, list):
                continue
            for indoor in indoors_array:
                if isinstance(indoor, dict) and indoor.get("id") is not None and str(indoor.get("id")) == str(indoor_id):
                    return indoor

        _LOGGER.debug("Indoor unit %s not found in installation devices data, using the first unit", indoor_id)

    if len(data_array) > 0 and isinstance(data_array[0], dict):
        indoors_array = data_array[0].get("indoors", [])
        if isinstance(indoors_array, list) and len(indoors_array) > 0 and isinstance(indoors_array[0], dict):
            return indoors_array[0]

    return None


def extract_indoor_data(installation_devices_data, key, indoor_id=None):
    """Extract one section (heatingStatus, heatingSetting...) of an indoor unit.

    Navigates through: data[].indoors[id == indoor_id].{key}, falling back to
    data[0].indoors[0].{key} (see ``find_indoor_unit``).

    Args:
        installation_devices_data: The installation devices API response
        key: The key to extract (e.g., "heatingStatus", "heatingSetting")
        indoor_id: The indoor unit id, or None for the first indoor unit

    Returns:
        dict or None: The extracted dictionary, or None if not found
    """
    if not installation_devices_data:
        return None

    # Try direct access first (if already extracted)
    value = installation_devices_data.get(key)
    if value:
        return value

    indoor = find_indoor_unit(installation_devices_data, indoor_id)
    if indoor is not None:
        return indoor.get(key, {})

    return None


def extract_heating_status(installation_devices_data, indoor_id=None):
    """Extract heatingStatus from installation devices data structure.

    Args:
        installation_devices_data: The installation devices API response
        indoor_id: The indoor unit id, or None for the first indoor unit

    Returns:
        dict or None: heatingStatus dictionary, or None if not found
    """
    return extract_indoor_data(installation_devices_data, "heatingStatus", indoor_id)


def zone_key(sensor_data):
    """Return a stable identifier for a CSNet zone.

    CSNet lets users rename rooms, so the room name cannot identify a zone.
    The (device, room id, element type) triple stays the same across renames
    and matches the coordinator's ``get_sensor_data_by_id`` lookup.
    """
    return f"{sensor_data.get('device_id')}-{sensor_data.get('room_id')}-{sensor_data.get('zone_id')}"


def zone_device_identifier(sensor_data):
    """Return the device registry identifier for a zone's device."""
    return f"zone-{zone_key(sensor_data)}"


def legacy_zone_device_identifier(sensor_data):
    """Return the name-based device identifier used before 2.11."""
    return f"{sensor_data.get('device_name', 'Unknown')}-{sensor_data.get('room_name', 'Unknown')}"


# heatingStatus.unitModel of the Yutaki S80, which needs centralConfig "Total" whatever its LCD software
YUTAKI_S80_UNIT_MODEL = 2
# heatingStatus.centralConfig from this value on is "Total": CSNet commands are applied
CENTRAL_CONFIG_TOTAL = 3
# LCD software from which units other than the S80 apply CSNet commands without "Total"
LCD_SOFT_CENTRAL_OK = 0x0222


def _as_int(value):
    """Return value when it is an int (not a bool), otherwise None."""
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def is_central_control_enabled(heating_status):
    """Tell whether the unit applies the commands CSNet Home sends it.

    Same rule as isCentralWellConfigured() of the CSNet web app, which hides
    the controls and shows "the central command setting is not set to Total"
    when it is false.

    Returns True or False, or None when heating_status does not say: no
    data yet, no centralConfig in it, or an lcdSoft of 0. The web app counts
    that 0 as "fine" (not known yet, while the unit's wizard runs or it
    restarts), but CSNet sends it for a poll or two on units with a real
    version too, so a unit not set to Total would come and go.
    """
    if not isinstance(heating_status, dict):
        return None
    central_config = _as_int(heating_status.get("centralConfig"))
    if central_config is None:
        return None
    if central_config >= CENTRAL_CONFIG_TOTAL:
        return True
    if _as_int(heating_status.get("unitModel")) != YUTAKI_S80_UNIT_MODEL:
        lcd_soft = _as_int(heating_status.get("lcdSoft"))
        if lcd_soft == 0:
            return None
        if lcd_soft is not None and lcd_soft >= LCD_SOFT_CENTRAL_OK:
            return True
    return False
