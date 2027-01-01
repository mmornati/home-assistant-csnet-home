"""Coordinator Class to centralise all data fetching from CSNet Home."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .alarm_codes import ALARM_DETAIL_FIELDS, AlarmDetails, AlarmUnit, alarm_markdown, unit_alarm_code
from .api import set_alarm_fields
from .cloud_connection import CloudConnection
from .const import DOMAIN, MIN_SCAN_INTERVAL
from .health import HealthMonitor, HealthSettings, health_sample
from .helpers import extract_indoor_data, is_central_control_enabled
from .units import UnitView

if TYPE_CHECKING:
    from .api import CSNetHomeAPI

_LOGGER = logging.getLogger(__name__)

# The alarm list of an installation rarely changes: ask for it less often than the readings
ALARM_POLL_SECONDS = 300
ALARM_STORAGE_VERSION = 1
# The server adds to its energy records once an hour
SERVER_ENERGY_POLL_SECONDS = 900
# After a request for them failed, they are asked for again this much later
INSTALLATIONS_MAX_ATTEMPTS = 3
SERVER_ENERGY_RETRY_SECONDS = 300
# Failed polls in a row through which the last readings stay on the entities.
# CSNet Manager has short stalls: one or two missed polls must not turn every
# entity unavailable. The connection sensor reports each failed poll all the same.
KEPT_FAILED_POLLS = 2
# CSNet needs a moment to apply an order: a read sent right after a write can
# still return the old value
WRITE_REFRESH_DELAY_SECONDS = 2.0
ZONE_ALARM_NOTIFICATION_PREFIX = "csnet_home_alarm_"
INSTALLATION_ALARM_NOTIFICATION_PREFIX = "csnet_home_inst_alarm_"
# CSNet sends this end date for every alarm of the list: it never fills in when one ended
ALARM_NOT_RECOVERED = "1980-01-01 00:00:00"
# The code of "the gateway stopped talking to the server"
CONNECTION_LOST_CODE = -1
# A gateway silent for longer than this is offline (as the connectivity sensor reads it)
GATEWAY_SILENT_MS = 10 * 60 * 1000


# The texts of the alarm notifications, in the language of the entry
NOTIFICATION_TEXTS = {
    "en": {
        "device_alarm": "Hitachi Device Alarm",
        "installation_alarm": "CSNet Home Installation Alarm",
        "device_room": "Device: {device} | Room: {room}",
        "unit": "Unit: {device} ({unit_id})",
        "unit_id": "Unit ID: {unit_id}",
        "since": "Since: {since}",
        "alarm_id": "Installation Alarm ID: {alarm_id}",
    },
    "fr": {
        "device_alarm": "Alarme de l'appareil Hitachi",
        "installation_alarm": "Alarme de l'installation CSNet Home",
        "device_room": "Appareil : {device} | Pièce : {room}",
        "unit": "Unité : {device} ({unit_id})",
        "unit_id": "ID de l'unité : {unit_id}",
        "since": "Depuis : {since}",
        "alarm_id": "ID de l'alarme d'installation : {alarm_id}",
    },
    "es": {
        "device_alarm": "Alarma del equipo Hitachi",
        "installation_alarm": "Alarma de la instalación CSNet Home",
        "device_room": "Equipo: {device} | Estancia: {room}",
        "unit": "Unidad: {device} ({unit_id})",
        "unit_id": "ID de unidad: {unit_id}",
        "since": "Desde: {since}",
        "alarm_id": "ID de alarma de la instalación: {alarm_id}",
    },
    "pl": {
        "device_alarm": "Alarm urządzenia Hitachi",
        "installation_alarm": "Alarm instalacji CSNet Home",
        "device_room": "Urządzenie: {device} | Pomieszczenie: {room}",
        "unit": "Jednostka: {device} ({unit_id})",
        "unit_id": "ID jednostki: {unit_id}",
        "since": "Od: {since}",
        "alarm_id": "ID alarmu instalacji: {alarm_id}",
    },
    "de": {
        "device_alarm": "Hitachi-Gerätealarm",
        "installation_alarm": "CSNet Home-Anlagenalarm",
        "device_room": "Gerät: {device} | Raum: {room}",
        "unit": "Gerät: {device} ({unit_id})",
        "unit_id": "Geräte-ID: {unit_id}",
        "since": "Seit: {since}",
        "alarm_id": "Anlagenalarm-ID: {alarm_id}",
    },
    "it": {
        "device_alarm": "Allarme dispositivo Hitachi",
        "installation_alarm": "Allarme installazione CSNet Home",
        "device_room": "Dispositivo: {device} | Stanza: {room}",
        "unit": "Unità: {device} ({unit_id})",
        "unit_id": "ID unità: {unit_id}",
        "since": "Dal: {since}",
        "alarm_id": "ID allarme installazione: {alarm_id}",
    },
    "nl": {
        "device_alarm": "Alarm Hitachi-apparaat",
        "installation_alarm": "Installatiealarm CSNet Home",
        "device_room": "Apparaat: {device} | Ruimte: {room}",
        "unit": "Unit: {device} ({unit_id})",
        "unit_id": "Unit-ID: {unit_id}",
        "since": "Sinds: {since}",
        "alarm_id": "ID installatiealarm: {alarm_id}",
    },
    "pt": {
        "device_alarm": "Alarme do dispositivo Hitachi",
        "installation_alarm": "Alarme da instalação CSNet Home",
        "device_room": "Dispositivo: {device} | Divisão: {room}",
        "unit": "Unidade: {device} ({unit_id})",
        "unit_id": "ID da unidade: {unit_id}",
        "since": "Desde: {since}",
        "alarm_id": "ID do alarme da instalação: {alarm_id}",
    },
}


def notification_text(language: str | None, key: str, **values) -> str:
    """Return a text of the alarm notifications in a language, in English when there is none."""
    texts = NOTIFICATION_TEXTS.get(language or "", NOTIFICATION_TEXTS["en"])
    return texts.get(key, NOTIFICATION_TEXTS["en"][key]).format(**values)


CENTRAL_CONTROL_ISSUE_PREFIX = "central_control_"
CENTRAL_CONTROL_LEARN_MORE_URL = (
    "https://mmornati.github.io/home-assistant-csnet-home/wiki/Troubleshooting/#commands-are-ignored-central-control-not-set-to-total"
)


def indoor_units_not_applying_commands(installation_devices_data) -> list | None:
    """Return the ids of the indoor units not set to "Total", which may ignore CSNet commands.

    None when no indoor unit says either way, so a poll without the data
    neither raises nor clears the repair issue.
    """
    if not isinstance(installation_devices_data, dict):
        return None
    devices = installation_devices_data.get("data")
    if not isinstance(devices, list):
        return None
    known = False
    blocked = []
    for device in devices:
        indoors = device.get("indoors") if isinstance(device, dict) else None
        if not isinstance(indoors, list):
            continue
        for indoor in indoors:
            if not isinstance(indoor, dict):
                continue
            enabled = is_central_control_enabled(indoor.get("heatingStatus"))
            if enabled is None:
                continue
            known = True
            if not enabled:
                blocked.append(indoor.get("id"))
    return blocked if known else None


def installation_alarm_list(answer) -> list | None:
    """Return the alarms of an answer from CSNet, or None when it carries no alarm list."""
    if not isinstance(answer, dict):
        return None
    data = answer.get("data")
    alarms = answer.get("alarms")
    if isinstance(data, list) and data:
        return data
    if isinstance(alarms, list):
        return alarms
    return data if isinstance(data, list) else None


def _gateway_silent(status: dict) -> bool:
    """Return True when a gateway has not talked to the server for more than ten minutes."""
    last_comm = status.get("lastComm")
    now = status.get("currentTimeMillis")
    if not isinstance(last_comm, (int, float)) or not isinstance(now, (int, float)):
        return True
    return now - last_comm > GATEWAY_SILENT_MS


def _zone_reports(sensor: dict, code) -> bool:
    """Return True when a zone reports the alarm code now."""
    current = sensor.get("alarm_code")
    if not current:
        return False
    unit = AlarmUnit.from_csnet(sensor.get("alarm_unit"))
    return current in (code, unit_alarm_code(code, unit))


def installation_alarm_still_reported(alarm: dict, sensors: list | None, device_status: dict | None) -> bool:
    """Return True when an alarm of the installation alarm list is still going on.

    CSNet never fills in the end date of an alarm (it stays 1980-01-01), so the
    list alone says every alarm is still going on. What the installation reports
    now tells: an alarm of the unit lasts while one of its zones reports the
    code, a lost connection while a gateway stays silent. Without these readings
    (CSNet unreachable), the alarm is taken as going on, as CSNet lists it.
    """
    recovered = alarm.get("recoveredAtString")
    if recovered and recovered != ALARM_NOT_RECOVERED:
        return False
    code = alarm.get("code")
    if code == CONNECTION_LOST_CODE:
        statuses = [status for status in (device_status or {}).values() if isinstance(status, dict)]
        return not statuses or any(_gateway_silent(status) for status in statuses)
    zones = [sensor for sensor in sensors or [] if isinstance(sensor, dict)]
    if not zones:
        return True
    # the zones of the unit the alarm comes from, or all of them when none is known
    own = [sensor for sensor in zones if sensor.get("parent_id") == alarm.get("unitId")]
    return any(_zone_reports(sensor, code) for sensor in own or zones)


def _has_day_records(energy) -> bool:
    """Return True when the energy records hold an hourly or a daily record of some indoor unit."""
    return isinstance(energy, list) and any(isinstance(unit, dict) and (unit.get("hourly") or unit.get("daily")) for unit in energy)


def alarm_storage_key(entry_id: str) -> str:
    """Return the storage key of the alarms an entry has already notified."""
    return f"{DOMAIN}.notified_alarms.{entry_id}"


@dataclass
class CSNetHomeData:
    """What a loaded config entry keeps in ``entry.runtime_data``."""

    api: CSNetHomeAPI
    coordinator: CSNetHomeCoordinator


CSNetHomeConfigEntry = ConfigEntry[CSNetHomeData]


class CSNetHomeCoordinator(DataUpdateCoordinator):
    """Coordinator to fetch all sensor data from the cloud API."""

    def __init__(
        self,
        hass: HomeAssistant,
        update_interval: int,
        entry_id: str,
        enable_alarm_notifications: bool = True,
        filtered_alarm_codes: str = "-1",
        *,
        api: CSNetHomeAPI | None = None,
        config_entry: ConfigEntry | None = None,
    ):
        """Initialize the coordinator for one config entry and the API client it reads from."""
        _LOGGER.debug("Configuring CSNetHome Coordinator")
        self.hass = hass
        self.entry_id = entry_id
        self.api = api
        if update_interval < MIN_SCAN_INTERVAL:
            _LOGGER.warning(
                "Scan interval of %s s is below the %s s minimum, using %s s",
                update_interval,
                MIN_SCAN_INTERVAL,
                MIN_SCAN_INTERVAL,
            )
            update_interval = MIN_SCAN_INTERVAL
        self.update_interval = timedelta(seconds=update_interval)
        self._device_data = {"sensors": [], "common_data": {}}
        self._sensors_by_id = {}
        self._last_alarm_codes: dict[str, int] = {}
        self._notified_installation_alarm_ids: set[int] = set()
        # Last alarm list CSNet answered with, when it was asked, and whether it still has to be processed
        self._installation_alarms_data = None
        self._installation_alarms_fetched_at: float | None = None
        self._installation_alarms_pending = False
        # Alarms that must not be notified again: the user dismissed the
        # notification, or they appeared while notifications were off. Stored,
        # because Home Assistant drops all notifications on a restart and the
        # ones still wanted are created again then.
        self._dismissed_installation_alarm_ids: set = set()
        self._dismissed_zone_alarm_codes: dict[str, int] = {}
        self._alarm_store = Store(hass, ALARM_STORAGE_VERSION, alarm_storage_key(entry_id))
        self._alarm_state_loaded = False
        # Energy records of the server: last good answer and when it was asked for
        self._server_energy = None
        # The account's installations: asked for once, to tell when there are several
        self._installations = None
        self._installations_attempts = 0
        self._server_energy_fetched_at: float | None = None
        # the energy records are read in the background: a slow answer never delays the readings
        self._server_energy_task: asyncio.Task | None = None
        # whether an answer without records was logged (once, until records come back)
        self._server_energy_emptied_logged = False
        self._cancel_refresh_after_write: CALLBACK_TYPE | None = None
        self._saved_alarm_state: dict | None = None
        self._enable_alarm_notifications = enable_alarm_notifications
        self._filtered_alarm_codes = self._parse_filtered_alarm_codes(filtered_alarm_codes)
        # How the polls of CSNet Manager went, for the connection sensor
        self.connection = CloudConnection()
        # True while the entities show the readings of an earlier poll, because the last one failed
        self.kept_last_readings = False
        # Signs of trouble found in the unit's readings, for the monitoring binary sensors
        self.health = HealthMonitor(HealthSettings.from_options(getattr(config_entry, "options", None) or {}))
        # A view per unit for an account with several (see units.py); empty with a single unit
        self.unit_views: list[UnitView] = []
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_method=self._async_update_data,
            update_interval=self.update_interval,
            config_entry=config_entry,
        )

    def _parse_filtered_alarm_codes(self, codes_string: str) -> set[int]:
        """Parse comma-separated alarm codes string into a set of integers."""
        if not codes_string:
            return set()
        try:
            return {int(code.strip()) for code in codes_string.split(",") if code.strip()}
        except ValueError:
            _LOGGER.warning("Invalid alarm codes format: %s, defaulting to empty set", codes_string)
            return set()

    async def _async_update_data(self):
        """Fetch data for all sensors, and note how the poll went for the connection sensor.

        A poll that fails right after one that worked keeps the last readings,
        for KEPT_FAILED_POLLS polls in a row at most: the entities stay
        available through a short stall of CSNet Manager. After that the poll
        fails for Home Assistant too and the entities turn unavailable.
        Refused credentials and errors of the integration itself always fail it.
        """
        problems = getattr(self.api, "problems", None)
        if isinstance(problems, dict):
            problems.clear()
        try:
            data = await self._async_fetch_data()
        except ConfigEntryAuthFailed:
            self.kept_last_readings = False
            self.connection.record_failure(dt_util.now(), {}, rejected=True)
            raise
        except Exception as err:
            problems = getattr(self.api, "problems", None)
            self.connection.record_failure(dt_util.now(), dict(problems) if isinstance(problems, dict) else {})
            failed = self.connection.failed_polls_in_a_row
            self.kept_last_readings = isinstance(err, UpdateFailed) and getattr(self, "data", None) is not None and failed <= KEPT_FAILED_POLLS
            if not self.kept_last_readings:
                raise
            _LOGGER.info("Poll of CSNet Manager failed (%s); keeping the last readings (failed poll %s of %s kept)", err, failed, KEPT_FAILED_POLLS)
            return self.data
        self.kept_last_readings = False
        response = getattr(self.api, "response_seconds", None)
        self.connection.record_success(dt_util.now(), response.get("elements") if isinstance(response, dict) else None)
        return data

    async def _async_fetch_data(self):
        """Fetch data for all sensors."""

        _LOGGER.debug("Fetching all CSNet Home sensor data from API.")

        cloud_api = self.api
        if not cloud_api:
            raise UpdateFailed("No CSNet API instance found")

        # Ensure login is valid before launching parallel tasks to avoid race conditions
        # with multiple concurrent login attempts.
        if not cloud_api.logged_in and not await cloud_api.async_login():
            self._raise_login_failure(cloud_api)

        async def fetch_elements_chain():
            # ensure translations are loaded before elements to enrich alarm messages
            await cloud_api.load_translations()
            # Fetch elements data and alarms
            elements = await cloud_api.async_get_elements_data()
            alarms = await self._async_get_installation_alarms(cloud_api)
            return elements, alarms

        # The server's energy records: read in the background when due (cached; never fails or delays the poll)
        self._schedule_server_energy(cloud_api)

        # Run independent fetch operations in parallel
        # 1. Elements chain (translations -> elements -> alarms)
        # 2. Installation devices data (independent)
        results = await asyncio.gather(
            fetch_elements_chain(),
            cloud_api.async_get_installation_devices_data(),
            self._async_read_installations(cloud_api),
        )

        elements_data, installation_alarms_data = results[0]
        installation_devices_data = results[1]

        if elements_data is None:
            # Keep the last known data and mark entities unavailable instead of
            # showing stale values as if they were current
            if not cloud_api.logged_in:
                self._raise_login_failure(cloud_api)
            raise UpdateFailed("CSNet Manager returned no data")

        # Update internal data
        self._update_internal_data(elements_data, installation_devices_data, installation_alarms_data)

        # Enrich sensor data
        self._enrich_sensor_data(cloud_api, installation_devices_data)
        self._describe_zone_alarms(cloud_api, installation_devices_data)

        self._update_central_control_issue(installation_devices_data)
        self._update_health(installation_devices_data)

        await self._async_load_alarm_state()

        # Handle alarm notifications
        await self._handle_alarm_notifications()

        # Handle installation-level alarms
        await self._handle_installation_alarms(cloud_api)

        await self._async_save_alarm_state()

        return self._device_data

    def _update_central_control_issue(self, installation_devices_data) -> None:
        """Raise a repair issue while a unit is not set to Total, remove it once CSNet reports it is."""
        blocked = indoor_units_not_applying_commands(installation_devices_data)
        if blocked is None:
            return
        issue_id = f"{CENTRAL_CONTROL_ISSUE_PREFIX}{self.entry_id}"
        try:
            if blocked:
                ir.async_create_issue(
                    self.hass,
                    DOMAIN,
                    issue_id,
                    is_fixable=False,
                    is_persistent=False,
                    severity=ir.IssueSeverity.WARNING,
                    translation_key="central_control_not_total",
                    translation_placeholders={"units": self._indoor_unit_names(blocked)},
                    learn_more_url=CENTRAL_CONTROL_LEARN_MORE_URL,
                )
            else:
                ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not update the central control repair issue: %s", exc)

    def _update_health(self, installation_devices_data) -> None:
        """Give the monitoring of each unit its status of this poll."""
        statuses = (self._device_data.get("common_data") or {}).get("device_status") or {}
        if not self.unit_views:
            self._update_unit_health(self.health, statuses, installation_devices_data)
        for unit in self.unit_views:
            self._update_view_health(unit, statuses)

    def async_update_units_health(self) -> None:
        """Give the monitoring of each unit the poll made before their views."""
        statuses = (self._device_data.get("common_data") or {}).get("device_status") or {}
        for unit in self.unit_views:
            self._update_view_health(unit, statuses)

    def _update_view_health(self, unit: UnitView, statuses: dict) -> None:
        # each unit has its own gateway
        own = {key: status for key, status in statuses.items() if key == unit.device_id}
        self._update_unit_health(unit.health, own, unit.get_installation_devices_data())

    @staticmethod
    def _update_unit_health(health: HealthMonitor, statuses: dict, installation_devices_data) -> None:
        """Give a monitoring the unit status of this poll, unless the gateway went silent: CSNet then repeats old values."""
        heard = [
            status["currentTimeMillis"] - status["lastComm"] <= GATEWAY_SILENT_MS
            for status in statuses.values()
            if isinstance(status, dict) and isinstance(status.get("lastComm"), (int, float)) and isinstance(status.get("currentTimeMillis"), (int, float))
        ]
        if heard and not any(heard):
            return
        heating_status = extract_indoor_data(installation_devices_data, "heatingStatus")
        health.update(health_sample(heating_status, dt_util.utcnow().timestamp()))

    def _indoor_unit_names(self, indoor_ids) -> str:
        """Return the names CSNet gives the indoor units (their zones' device name), joined."""
        names_by_id = {str(sensor.get("parent_id")): sensor.get("device_name") for sensor in self._device_data.get("sensors", []) if sensor.get("device_name")}
        names = []
        for indoor_id in indoor_ids:
            name = names_by_id.get(str(indoor_id))
            if name is None and len(names_by_id) == 1:
                # one unit only: its zones may not carry the indoor id
                name = next(iter(names_by_id.values()))
            name = str(name or indoor_id)
            if name not in names:
                names.append(name)
        return ", ".join(names)

    async def _async_get_installation_alarms(self, cloud_api):
        """Return the installation alarms, asking CSNet at most every ALARM_POLL_SECONDS.

        Between two requests, and when a request fails or answers without an
        alarm list, the last answer is kept: that must not look like "no alarms".
        """
        now = time.monotonic()
        fetched_at = self._installation_alarms_fetched_at
        if fetched_at is not None and now - fetched_at < ALARM_POLL_SECONDS:
            return self._installation_alarms_data

        data = await cloud_api.async_get_installation_alarms()
        if installation_alarm_list(data) is None:
            # asked again on the next poll
            return self._installation_alarms_data

        self._installation_alarms_data = data
        self._installation_alarms_fetched_at = now
        # stays set until the alarms were processed, also when this poll fails later on
        self._installation_alarms_pending = True
        return data

    @callback
    def async_schedule_refresh_after_write(self) -> None:
        """Read the data again shortly after an order was sent, without blocking the caller.

        Several orders in a row give one refresh, after the last of them.
        """
        self.async_cancel_refresh_after_write()

        @callback
        def _refresh(_now) -> None:
            self._cancel_refresh_after_write = None
            # not async_request_refresh: its 10 s cooldown would delay a second
            # read-back that follows a first one closely
            self.hass.async_create_task(self.async_refresh())

        self._cancel_refresh_after_write = async_call_later(self.hass, WRITE_REFRESH_DELAY_SECONDS, _refresh)

    @callback
    def async_cancel_refresh_after_write(self) -> None:
        """Drop a refresh that is still waiting (on unload)."""
        if self._cancel_refresh_after_write is not None:
            self._cancel_refresh_after_write()
            self._cancel_refresh_after_write = None

    def _schedule_server_energy(self, cloud_api) -> None:
        """Start reading the energy records in the background, unless a read is under way or not due.

        When records arrive, the entities hear of it at once: the sensors that
        need them (heat, period COPs) are added then, not at the next poll.
        """
        if self._server_energy_task is not None and not self._server_energy_task.done():
            return
        if not self._server_energy_due():
            return

        async def read() -> None:
            if await self._async_update_server_energy(cloud_api):
                self.async_update_listeners()

        name = f"{DOMAIN} energy records"
        entry = getattr(self, "config_entry", None)
        if entry is not None:
            # cancelled when the entry unloads
            self._server_energy_task = entry.async_create_background_task(self.hass, read(), name)
        else:
            self._server_energy_task = self.hass.async_create_background_task(read(), name)

    def _server_energy_due(self) -> bool:
        """Return whether the energy records should be read again."""
        fetched_at = self._server_energy_fetched_at
        return fetched_at is None or time.monotonic() - fetched_at >= SERVER_ENERGY_POLL_SECONDS

    async def _async_update_server_energy(self, cloud_api) -> bool:
        """Read the server's energy records at most every SERVER_ENERGY_POLL_SECONDS; return True when new ones arrived.

        The last answer is kept between requests and when a request fails. A
        failure here never fails the poll: the readings do not depend on it.
        An answer without any hourly or daily record, as CSNet sends while it
        has lost touch with the unit's IOT module, does not replace records
        read before: the heat would drop to 0 and the COPs with it.
        """
        if not self._server_energy_due():
            return False
        now = time.monotonic()
        try:
            data = await cloud_api.async_get_power_data()
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not read the energy records: %s", exc)
            data = None
        emptied = isinstance(data, list) and _has_day_records(self._server_energy) and not _has_day_records(data)
        if emptied and not self._server_energy_emptied_logged:
            _LOGGER.warning("CSNet Manager sent no hourly or daily energy records; the last ones are kept until it sends them again")
            self._server_energy_emptied_logged = True
        if not isinstance(data, list) or emptied:
            # not on every poll: an account this request never works for must not pay for it each minute
            self._server_energy_fetched_at = now - (SERVER_ENERGY_POLL_SECONDS - SERVER_ENERGY_RETRY_SECONDS)
            return False
        if self._server_energy_emptied_logged and _has_day_records(data):
            _LOGGER.info("CSNet Manager sends the hourly and daily energy records again")
            self._server_energy_emptied_logged = False
        self._server_energy = data
        self._server_energy_fetched_at = now
        return True

    async def _async_read_installations(self, cloud_api) -> None:
        """Read the account's installations once; never fails the poll.

        A request that fails is sent again on the next polls, a few times at most.
        """
        if self._installations is not None or self._installations_attempts >= INSTALLATIONS_MAX_ATTEMPTS:
            return
        self._installations_attempts += 1
        try:
            installations = await cloud_api.async_get_installations()
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not read the installations: %s", exc)
            return
        if not isinstance(installations, list):
            return
        self._installations = installations
        if len(installations) > 1:
            _LOGGER.warning(
                "This CSNet Manager account has %s installations. The integration shows the account's default one only; "
                "the diagnostics download of the integration helps adding support for the others",
                len(installations),
            )

    def get_installations(self):
        """Return the account's installations (a list), or None if they could not be read."""
        return self._installations

    def get_server_energy(self):
        """Return the server's energy records (a list per indoor unit), or None if never read."""
        return self._server_energy

    def async_invalidate_installation_alarms(self) -> None:
        """Ask CSNet for the alarm list again on the next poll (after an alarm was deleted)."""
        self._installation_alarms_fetched_at = None

    def _alarm_state(self) -> dict:
        """Return the alarms that must not be notified again, in the form they are stored."""
        return {
            "dismissed_installation_alarm_ids": sorted(self._dismissed_installation_alarm_ids, key=str),
            "dismissed_zone_alarm_codes": dict(self._dismissed_zone_alarm_codes),
        }

    async def _async_load_alarm_state(self) -> None:
        """Load once the alarms that were dismissed before the last restart."""
        if self._alarm_state_loaded:
            return
        self._alarm_state_loaded = True
        try:
            stored = await self._alarm_store.async_load()
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not load the notified alarms: %s", exc)
            return
        if not isinstance(stored, dict):
            return
        ids = stored.get("dismissed_installation_alarm_ids")
        if isinstance(ids, list):
            self._dismissed_installation_alarm_ids.update(i for i in ids if isinstance(i, (int, str)) and not isinstance(i, bool))
        codes = stored.get("dismissed_zone_alarm_codes")
        if isinstance(codes, dict):
            for key, code in codes.items():
                if isinstance(code, int) and not isinstance(code, bool):
                    self._dismissed_zone_alarm_codes.setdefault(key, code)
        self._saved_alarm_state = self._alarm_state()

    async def _async_save_alarm_state(self) -> None:
        """Store the alarms that must not be notified again, when they changed."""
        state = self._alarm_state()
        if state == self._saved_alarm_state:
            return
        try:
            await self._alarm_store.async_save(state)
        except Exception as exc:  # pylint: disable=broad-except
            _LOGGER.debug("Could not save the notified alarms: %s", exc)
            return
        self._saved_alarm_state = state

    @callback
    def async_track_dismissed_notifications(self) -> CALLBACK_TYPE:
        """Follow which alarm notifications the user dismisses; returns the function that stops it."""
        return persistent_notification.async_register_callback(self.hass, self._async_notifications_updated)

    @callback
    def _async_notifications_updated(self, update_type, notifications) -> None:
        """Remember the alarms whose notification was dismissed."""
        if update_type != persistent_notification.UpdateType.REMOVED:
            return
        changed = False
        notified_by_text = {str(alarm_id): alarm_id for alarm_id in self._notified_installation_alarm_ids}
        for notification_id in notifications:
            if notification_id.startswith(INSTALLATION_ALARM_NOTIFICATION_PREFIX):
                alarm_id = notified_by_text.get(notification_id[len(INSTALLATION_ALARM_NOTIFICATION_PREFIX) :])
                if alarm_id is not None and alarm_id not in self._dismissed_installation_alarm_ids:
                    self._dismissed_installation_alarm_ids.add(alarm_id)
                    changed = True
            elif notification_id.startswith(ZONE_ALARM_NOTIFICATION_PREFIX):
                key = notification_id[len(ZONE_ALARM_NOTIFICATION_PREFIX) :]
                code = self._last_alarm_codes.get(key)
                if code is not None and self._dismissed_zone_alarm_codes.get(key) != code:
                    self._dismissed_zone_alarm_codes[key] = code
                    changed = True
        if changed:
            self.hass.async_create_task(self._async_save_alarm_state())

    @staticmethod
    def _raise_login_failure(cloud_api):
        """Raise the exception matching why the CSNet login failed."""
        if getattr(cloud_api, "auth_failed", False) is True:
            raise ConfigEntryAuthFailed("CSNet Manager rejected the credentials")
        raise UpdateFailed("Could not log in to CSNet Manager")

    def _update_internal_data(self, elements_data, installation_devices_data, installation_alarms_data):
        """Update internal data structures with fetched data."""
        if elements_data:
            self._device_data = elements_data
        else:
            self._device_data = {"sensors": [], "common_data": {}}

        # Update fast lookup dictionary (enrichment changes these same dicts in place)
        self._sensors_by_id = {(s.get("device_id"), s.get("room_id"), s.get("zone_id")): s for s in self._device_data.get("sensors", [])}

        # Add installation devices data to common_data
        if installation_devices_data and self._device_data.get("common_data"):
            self._device_data["common_data"]["installation_devices"] = installation_devices_data

        # Add installation alarms data to common_data
        if installation_alarms_data is not None and self._device_data.get("common_data"):
            self._device_data["common_data"]["installation_alarms"] = installation_alarms_data

    def _enrich_sensor_data(self, cloud_api, installation_devices_data):
        """Enrich sensor data with correct temperatures from installation devices data."""
        # This fixes issue #137: water heater (zone_id 3) and water circuits (zone_id 5, 6)
        # need temperatures from heatingStatus, not from elements API
        if not (installation_devices_data and self._device_data.get("sensors")):
            return

        try:
            for sensor in self._device_data["sensors"]:
                # Each zone reads the heatingStatus of its own indoor unit
                heating_status = cloud_api.get_heating_status_from_installation_devices(installation_devices_data, sensor.get("parent_id"))
                if not heating_status:
                    continue

                zone_id = sensor.get("zone_id")
                # For zone_id 3 (DHW/water heater), use tempDHW from heatingStatus
                if zone_id == 3:
                    temp_dhw = heating_status.get("tempDHW")
                    if self._is_valid_temperature(temp_dhw):
                        sensor["current_temperature"] = temp_dhw
                        _LOGGER.debug(
                            "Enriched zone_id 3 (DHW) current_temperature: %s",
                            temp_dhw,
                        )
                # For zone_id 4 (swimming pool), use tempSWP from heatingStatus
                elif zone_id == 4:
                    temp_swp = heating_status.get("tempSWP")
                    if self._is_valid_temperature(temp_swp):
                        sensor["current_temperature"] = temp_swp
                        _LOGGER.debug("Enriched zone_id 4 (SWP) current_temperature: %s", temp_swp)
                # For zone_id 5 (C1_WATER), use waterOutletHPTemp from heatingStatus
                # BUT: elementType 5 can also represent HEAT elements (parentName "Heat")
                # Only enrich if it's actually a water circuit, not a heat circuit
                elif zone_id == 5:
                    room_name = sensor.get("room_name", "").lower()
                    # Skip enrichment for HEAT elements (parentName "Heat")
                    # Only enrich actual water circuits
                    if "heat" not in room_name:
                        temp_c1_water = heating_status.get("waterOutletHPTemp")
                        if self._is_valid_temperature(temp_c1_water):
                            sensor["current_temperature"] = temp_c1_water
                            _LOGGER.debug(
                                "Enriched zone_id 5 (C1_WATER) current_temperature: %s",
                                temp_c1_water,
                            )
                    else:
                        _LOGGER.debug(
                            "Skipping enrichment for zone_id 5 with room_name '%s' (HEAT element, not water circuit)",
                            sensor.get("room_name"),
                        )
                # For zone_id 6 (C2_WATER), use waterOutlet2Temp from heatingStatus
                elif zone_id == 6:
                    temp_c2_water = heating_status.get("waterOutlet2Temp")
                    if self._is_valid_temperature(temp_c2_water):
                        sensor["current_temperature"] = temp_c2_water
                        _LOGGER.debug(
                            "Enriched zone_id 6 (C2_WATER) current_temperature: %s",
                            temp_c2_water,
                        )
        except Exception as exc:
            _LOGGER.error("Error enriching sensor data: %s", exc)

    @staticmethod
    def _alarm_unit(cloud_api, sensor: dict | None, unit_id, installation_devices_data) -> AlarmUnit:
        """Return the unit an alarm comes from, with its model when CSNet gave the unit's heatingStatus."""
        heating_status = None
        if installation_devices_data:
            heating_status = cloud_api.get_heating_status_from_installation_devices(installation_devices_data, unit_id)
        return AlarmUnit.from_csnet((sensor or {}).get("alarm_unit"), heating_status)

    def _describe_zone_alarms(self, cloud_api, installation_devices_data):
        """Describe the alarm of each zone again, now that the model of its unit is known."""
        if not installation_devices_data:
            return
        for sensor in self._device_data.get("sensors", []):
            code = sensor.get("alarm_code")
            if not code:
                continue
            unit = self._alarm_unit(cloud_api, sensor, sensor.get("parent_id"), installation_devices_data)
            details = cloud_api.describe_alarm(code, unit)
            if isinstance(details, AlarmDetails):
                set_alarm_fields(sensor, details, unit)

    def describe_installation_alarm(self, alarm: dict) -> AlarmDetails | None:
        """Return what an alarm of the installation alarm list means for the unit it comes from."""
        if not isinstance(alarm, dict) or self.api is None:
            return None
        unit_id = alarm.get("unitId")
        sensor = next((s for s in self._device_data.get("sensors", []) if s.get("parent_id") == unit_id), None)
        unit = self._alarm_unit(self.api, sensor, unit_id, self.get_installation_devices_data())
        details = self.api.describe_alarm(alarm.get("code"), unit)
        return details if isinstance(details, AlarmDetails) else None

    def installation_alarm_active(self, alarm: dict) -> bool:
        """Return True when an installation alarm is still going on (see installation_alarm_still_reported)."""
        if not isinstance(alarm, dict):
            return False
        device_status = self._device_data.get("common_data", {}).get("device_status")
        return installation_alarm_still_reported(alarm, self._device_data.get("sensors"), device_status)

    def installation_alarm_unit_name(self, alarm: dict) -> str | None:
        """Return the name of the device an installation alarm comes from, when a zone of it is known."""
        unit_id = alarm.get("unitId") if isinstance(alarm, dict) else None
        for sensor in self._device_data.get("sensors", []):
            if sensor.get("parent_id") == unit_id:
                return sensor.get("device_name")
        return None

    async def _handle_alarm_notifications(self):
        """Raise notification if new alarm codes appear.

        The codes are followed with notifications off too: a stored code that
        was never cleared would hide the same alarm when it comes back.
        """
        try:
            for sensor in self._device_data.get("sensors", []):
                key = f"{sensor.get('device_id')}-{sensor.get('room_id')}-{sensor.get('zone_id')}"
                alarm_code = sensor.get("alarm_code")
                if alarm_code is None or alarm_code == 0:
                    # clear last stored to allow future notifications
                    self._last_alarm_codes.pop(key, None)
                    self._dismissed_zone_alarm_codes.pop(key, None)
                    continue
                if self._dismissed_zone_alarm_codes.get(key, alarm_code) != alarm_code:
                    # the dismissed alarm was replaced by another one
                    self._dismissed_zone_alarm_codes.pop(key, None)

                if alarm_code in self._filtered_alarm_codes:
                    _LOGGER.debug("Skipping notification for filtered alarm code: %s", alarm_code)
                    # Still track the alarm code to avoid repeated processing on next poll
                    self._last_alarm_codes[key] = alarm_code
                    continue

                prev_code = self._last_alarm_codes.get(key)
                if prev_code != alarm_code:
                    # store and notify
                    self._last_alarm_codes[key] = alarm_code
                    if not self._enable_alarm_notifications:
                        # seen with notifications off: not notified when they are turned on
                        self._dismissed_zone_alarm_codes[key] = alarm_code
                        continue
                    if self._dismissed_zone_alarm_codes.get(key) == alarm_code:
                        continue
                    title = self._text("device_alarm")
                    context = [self._text("device_room", device=sensor.get("device_name"), room=sensor.get("room_name"))]
                    details = sensor.get("alarm_details") or {
                        "code": alarm_code,
                        "code_display": sensor.get("alarm_code_formatted") or str(alarm_code),
                        "description": sensor.get("alarm_message"),
                        "origin": sensor.get("alarm_origin") or None,
                        "check_points": None,
                        "troubleshooting_urls": [],
                    }
                    message = self._alarm_message(details, alarm_code, context)
                    await self.hass.services.async_call(
                        "persistent_notification",
                        "create",
                        {
                            "title": title,
                            "message": message,
                            "notification_id": f"{ZONE_ALARM_NOTIFICATION_PREFIX}{key}",
                        },
                        blocking=False,
                    )
        except Exception as exc:  # pragma: no cover - do not fail updates on notify
            _LOGGER.debug("Alarm notification handling error: %s", exc)

    def _text(self, key: str, **values) -> str:
        """Return a text of the alarm notifications in the language of the entry."""
        return notification_text(getattr(self.api, "preferred_language", None), key, **values)

    def _alarm_message(self, details: dict | None, code, context: list[str]) -> str:
        """Return the text of an alarm notification: what the alarm means, then where it comes from."""
        translations = getattr(self.api, "translations", None)
        translations = translations if isinstance(translations, dict) else {}
        if not isinstance(details, dict) or set(details) != set(ALARM_DETAIL_FIELDS):
            return "\n".join([f"**Code {code}**", *context])
        return alarm_markdown(AlarmDetails(**details), translations, context)

    async def _handle_installation_alarms(self, api):
        """Notify each new alarm of the installation alarm list once.

        Only runs on a new alarm list from CSNet: forgetting alarms because a
        request failed would notify every one of them again on the next poll.
        """
        if not self._installation_alarms_pending:
            return
        self._installation_alarms_pending = False
        alarms = installation_alarm_list(self._installation_alarms_data) or []

        current_active_ids = set()

        for alarm in alarms:
            if not isinstance(alarm, dict):
                continue
            # A new alarm of the list is notified even when it already ended (it can
            # last less than a poll): CSNet keeps it open with its 1980 end date
            if alarm.get("recoveredAtString") != ALARM_NOT_RECOVERED:
                continue

            alarm_id = alarm.get("id")
            if not isinstance(alarm_id, (int, str)) or isinstance(alarm_id, bool):
                continue

            code = alarm.get("code")

            if code in self._filtered_alarm_codes:
                _LOGGER.debug("Skipping notification for filtered installation alarm code: %s", code)
                continue

            current_active_ids.add(alarm_id)

            if alarm_id in self._notified_installation_alarm_ids:
                continue

            # New active alarm found. Seen with notifications off, it is not
            # notified when they are turned on later.
            self._notified_installation_alarm_ids.add(alarm_id)
            if not self._enable_alarm_notifications:
                self._dismissed_installation_alarm_ids.add(alarm_id)
                continue
            if alarm_id in self._dismissed_installation_alarm_ids:
                continue

            unit_id = alarm.get("unitId")
            details = self.describe_installation_alarm(alarm)
            device = self.installation_alarm_unit_name(alarm)
            context = [self._text("unit", device=device, unit_id=unit_id) if device else self._text("unit_id", unit_id=unit_id)]
            if alarm.get("createdAtString"):
                context.append(self._text("since", since=alarm.get("createdAtString")))
            context.append(self._text("alarm_id", alarm_id=alarm_id))
            message = self._alarm_message(details.as_dict() if details else None, code, context)

            await self.hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "title": self._text("installation_alarm"),
                    "message": message,
                    "notification_id": f"{INSTALLATION_ALARM_NOTIFICATION_PREFIX}{alarm_id}",
                },
                blocking=False,
            )

        # Clean up notified IDs for alarms that are no longer active
        # We only keep IDs that are currently active
        self._notified_installation_alarm_ids = self._notified_installation_alarm_ids.intersection(current_active_ids)
        self._dismissed_installation_alarm_ids = self._dismissed_installation_alarm_ids.intersection(current_active_ids)

    def get_sensors_data(self):
        """Return the list of sensor data."""

        return self._device_data["sensors"]

    def get_sensor_data_by_id(self, device_id, room_id, zone_id):
        """Return sensor data by unique ID combination (O(1) lookup)."""
        return self._sensors_by_id.get((device_id, room_id, zone_id))

    def get_common_data(self):
        """Return common data shared between all sensors."""

        return self._device_data["common_data"]

    def get_installation_devices_data(self):
        """Return installation devices data."""

        return self._device_data.get("common_data", {}).get("installation_devices", {})

    def get_installation_alarms_data(self):
        """Return installation alarms data."""

        return self._device_data.get("common_data", {}).get("installation_alarms", {})

    def _is_valid_temperature(self, value):
        """Validate if temperature value is reasonable."""
        if value is None:
            return False
        if isinstance(value, (int, float)) and value < -20:
            return False
        return True
