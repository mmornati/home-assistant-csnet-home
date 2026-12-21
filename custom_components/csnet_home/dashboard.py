"""Dashboard cards shipped with the integration.

The cards are plain JavaScript web components in ``frontend/``: no build step
and no third-party card is needed. Home Assistant serves the file and loads it
in every browser, so the cards appear in the dashboard "Add card" picker.

The cards do not guess entity ids (users rename them, and they depend on the
language). They ask the ``csnet_home/dashboard`` websocket command, which
answers which entity plays which role, found by the entities' unique ids.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Mapping
from pathlib import Path

import voluptuous as vol
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.start import async_at_started

from .const import CARD_LANGUAGES, CONF_CARD_LANGUAGE, CONF_ENERGY_METER_POWER, DOMAIN
from .energy_meter import comes_from_integration, usable_meter

_LOGGER = logging.getLogger(__name__)

FRONTEND_URL = f"/{DOMAIN}_frontend"
CARDS_FILE = "csnet-home-cards.js"
FRONTEND_DIR = Path(__file__).parent / "frontend"
_REGISTERED = f"{DOMAIN}_dashboard_registered"

# Zone ids of CSNet elements
CIRCUIT_ZONES = {1: (1, 5), 2: (2, 6)}
DHW_ZONE = 3
POOL_ZONE = 4

# role -> unique id, for the unit as a whole
UNIT_ROLES = {
    # whether Home Assistant reaches CSNet Manager
    "cloud_connection": f"{DOMAIN}-cloud-connection",
    # power and energy, estimated from the unit's readings
    "power": f"{DOMAIN}-installation-instant_consumption",
    "heat_power": f"{DOMAIN}-installation-heating_power",
    "cop_now": f"{DOMAIN}-installation-instant_cop",
    "energy_today": f"{DOMAIN}-installation-daily_consumption",
    "cop_today_estimated": f"{DOMAIN}-installation-daily_cop_hvac",
    "daily_cop_hvac": f"{DOMAIN}-installation-daily_cop_hvac",
    "daily_cop_dhw": f"{DOMAIN}-installation-daily_cop_dhw",
    # energy the CSNet server recorded, and the COP from the user's own meter
    "server_heat_today": f"{DOMAIN}-server_heat_today",
    "server_heat_today_heating": f"{DOMAIN}-server_heat_today_spaceheating",
    "server_heat_today_cooling": f"{DOMAIN}-server_heat_today_spacecooling",
    "server_heat_today_dhw": f"{DOMAIN}-server_heat_today_dhw",
    "server_heat_today_pool": f"{DOMAIN}-server_heat_today_swp",
    "server_heat_yesterday": f"{DOMAIN}-server_heat_yesterday",
    "server_heat_month": f"{DOMAIN}-server_heat_month",
    "server_electricity_yesterday": f"{DOMAIN}-server_electricity_yesterday",
    "server_electricity_month": f"{DOMAIN}-server_electricity_month",
    "cop_today": f"{DOMAIN}-metered_cop_today",
    "cop_yesterday": f"{DOMAIN}-metered_cop_yesterday",
    "cop_month": f"{DOMAIN}-metered_cop_month",
    "cop_last_month": f"{DOMAIN}-metered_cop_last_month",
    # without a meter, the same COPs with the estimated electricity
    "cop_today_from_estimate": f"{DOMAIN}-estimated_cop_today",
    "cop_yesterday_from_estimate": f"{DOMAIN}-estimated_cop_yesterday",
    "cop_month_from_estimate": f"{DOMAIN}-estimated_cop_month",
    "cop_last_month_from_estimate": f"{DOMAIN}-estimated_cop_last_month",
    # the heat of the unit's own heat counter, and the COPs with it
    "unit_heat_today": f"{DOMAIN}-unit_heat_today",
    "unit_heat_today_heating": f"{DOMAIN}-unit_heat_today_spaceheating",
    "unit_heat_today_cooling": f"{DOMAIN}-unit_heat_today_spacecooling",
    "unit_heat_today_dhw": f"{DOMAIN}-unit_heat_today_dhw",
    "unit_heat_today_pool": f"{DOMAIN}-unit_heat_today_swp",
    "unit_heat_yesterday": f"{DOMAIN}-unit_heat_yesterday",
    "unit_heat_month": f"{DOMAIN}-unit_heat_month",
    "unit_cop_today": f"{DOMAIN}-unit_cop_today",
    "unit_cop_yesterday": f"{DOMAIN}-unit_cop_yesterday",
    "unit_cop_month": f"{DOMAIN}-unit_cop_month",
    "unit_cop_last_month": f"{DOMAIN}-unit_cop_last_month",
    # water side
    "water_out": f"{DOMAIN}-installation-out_water_temperature",
    # outlet of the heat pump's exchanger, before the 3-way valve: the flow to the tank
    "water_out_hp": f"{DOMAIN}-installation-heat_exchanger_water_outlet_temperature",
    "water_in": f"{DOMAIN}-installation-in_water_temperature",
    "water_target": f"{DOMAIN}-installation-set_water_temperature",
    "water_c2": f"{DOMAIN}-installation-c2_water_temperature",
    "water_flow": f"{DOMAIN}-installation-water_flow",
    "water_pressure": f"{DOMAIN}-installation-water_pressure",
    "mix_valve": f"{DOMAIN}-installation-mix_valve_position",
    "pump_speed": f"{DOMAIN}-installation-pump_speed",
    "outdoor": f"{DOMAIN}-installation-external_temperature",
    "outdoor_average": f"{DOMAIN}-installation-mean_external_temperature",
    # what runs
    "operation_status": f"{DOMAIN}-compressor-operation_status",
    "compressor": f"{DOMAIN}-binary-compressor",
    "defrost": f"{DOMAIN}-binary-defrost",
    "pump_1": f"{DOMAIN}-binary-water_pump_1",
    "pump_2": f"{DOMAIN}-binary-water_pump_2",
    "pump_3": f"{DOMAIN}-binary-water_pump_3",
    "backup_heater": f"{DOMAIN}-binary-backup_heater",
    "boiler": f"{DOMAIN}-binary-boiler",
    # refrigerant circuit
    "compressor_frequency": f"{DOMAIN}-compressor-compressor_frequency",
    "compressor_current": f"{DOMAIN}-compressor-compressor_current",
    "discharge_temperature": f"{DOMAIN}-compressor-discharge_temperature",
    "evaporator_temperature": f"{DOMAIN}-compressor-evaporator_temperature",
    "discharge_pressure": f"{DOMAIN}-compressor-discharge_pressure",
    "suction_pressure": f"{DOMAIN}-compressor-suction_pressure",
    "expansion_valve": f"{DOMAIN}-compressor-expansion_valve_opening",
    "outdoor_fan_rpm": f"{DOMAIN}-compressor-outdoor_fan_rpm",
    "gas_temperature": f"{DOMAIN}-installation-gas_temperature",
    "liquid_temperature": f"{DOMAIN}-installation-liquid_temperature",
    # health
    "active_alarms": f"{DOMAIN}-active_alarm_count",
    "alarm_history": f"{DOMAIN}-installation-alarm-history",
    "central_control": f"{DOMAIN}-installation-central_control_enabled",
    "lcd_software": f"{DOMAIN}-installation-lcd_software_version",
    "indoor_board_software": f"{DOMAIN}-unit-indoor_board_software",
}

# role -> unique id, per circuit ("{n}" is the circuit number)
CIRCUIT_ROLES = {
    "demand": f"{DOMAIN}-binary-circuit_{{n}}_demand",
    "curve": f"{DOMAIN}-unit-c{{n}}_heating_curve_water_temperature",
    "curve_type": f"{DOMAIN}-installation-otc_heating_type_c{{n}}",
    "eco_offset": f"{DOMAIN}-unit-c{{n}}_eco_offset_heating",
}

# role -> unique id, for the hot water tank
DHW_ROLES = {
    # the tank being heated by the heat pump, and by its electric heater
    "heating": f"{DOMAIN}-binary-dhw_production",
    "electric_heater": f"{DOMAIN}-binary-dhw_heater",
    "mode": f"{DOMAIN}-unit-dhw_mode",
    "anti_legionella": f"{DOMAIN}-binary-dhw_anti_legionella",
}

# role -> zone sensor key, for the zone of the first circuit (the gateway is the same for all)
GATEWAY_ROLES = {"connectivity": "connectivity", "last_communication": "last_communication", "wifi_signal": "wifi_signal"}


def _zone_of(unique_id: str, prefix: str) -> tuple[str, int] | None:
    """Return (zone key, zone id) from a unique id built as ``{prefix}{device}-{room}-{zone}``."""
    if not unique_id.startswith(prefix):
        return None
    zone_key = unique_id[len(prefix) :]
    try:
        return zone_key, int(zone_key.rsplit("-", 1)[1])
    except (IndexError, ValueError):
        return None


def _meter_roles(hass: HomeAssistant) -> dict[str, str]:
    """Return the electricity meter the user chose in the settings, and its power sensor."""
    entries = hass.config_entries.async_entries(DOMAIN)
    meter = usable_meter(hass, entries[0].data) if entries else None
    if not meter:
        return {}
    roles = {"meter_energy": meter}
    power = meter_power_for(hass, entries[0].data)
    if power:
        roles["meter_power"] = power
    return roles


def meter_power_for(hass: HomeAssistant, settings: Mapping) -> str | None:
    """Return the power sensor of the electricity meter in the settings, or None without a meter.

    The power sensor the user chose, else the one found on the meter's device.
    One that comes from the integration itself is passed over.
    """
    meter = usable_meter(hass, settings)
    if not meter:
        return None
    chosen = settings.get(CONF_ENERGY_METER_POWER)
    if chosen and not comes_from_integration(hass, chosen):
        return chosen
    return meter_power_entity(hass, meter)


# One phase of a three-phase meter: "phase_a", "l1", "channel_b", "phase_1"...
_ONE_PHASE = re.compile(r"(?:^|_)(?:l[123]|(?:phase|channel)_?[abc123])(?:_|$)")


def looks_like_one_phase(entity_id: str) -> bool:
    """Return whether an entity id names a single phase of a three-phase meter."""
    return bool(_ONE_PHASE.search(entity_id.split(".", 1)[-1]))


def meter_power_entity(hass: HomeAssistant, meter: str) -> str | None:
    """Return the power sensor of the same device as an energy meter, or None.

    Meters (a smart plug, a DIN-rail meter) report energy and power side by side:
    the power sensor whose entity id shares the most words with the meter's
    ("total_active_energy" / "total_active_power") measures the same thing.
    """
    registry = er.async_get(hass)
    meter_entry = registry.async_get(meter)
    if not meter_entry or not meter_entry.device_id:
        return None

    meter_words = set(meter.split(".", 1)[-1].split("_"))

    def likeness(entity_id: str) -> tuple[int, int]:
        """Words shared with the meter's entity id, then the length of the shared start."""
        words = set(entity_id.split(".", 1)[-1].split("_"))
        start = 0
        for a, b in zip(entity_id, meter):
            if a != b:
                break
            start += 1
        return len(words & meter_words), start

    candidates = [
        entry.entity_id
        for entry in registry.entities.values()
        if entry.device_id == meter_entry.device_id
        and entry.domain == "sensor"
        and entry.disabled_by is None
        and (entry.device_class or entry.original_device_class) == "power"
        and not comes_from_integration(hass, entry.entity_id)
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda entity_id: (*likeness(entity_id), entity_id))


@callback
def dashboard_entities(hass: HomeAssistant) -> dict:
    """Return which entity plays which role, for the cards. Disabled entities are left out."""
    registry = er.async_get(hass)
    by_unique_id = {entry.unique_id: entry.entity_id for entry in registry.entities.values() if entry.platform == DOMAIN and entry.disabled_by is None}

    def found(roles: dict[str, str], **fmt) -> dict[str, str]:
        result = {}
        for role, unique_id in roles.items():
            entity_id = by_unique_id.get(unique_id.format(**fmt) if fmt else unique_id)
            if entity_id:
                result[role] = entity_id
        return result

    zones: dict[int, tuple[str, str]] = {}  # zone id -> (zone key, climate entity id)
    water_heaters: dict[int, str] = {}
    for unique_id, entity_id in by_unique_id.items():
        zone = _zone_of(unique_id, f"{DOMAIN}-climate-")
        if zone:
            zones.setdefault(zone[1], (zone[0], entity_id))
            continue
        for kind, zone_id in (("water-heater", DHW_ZONE), ("swimming-pool", POOL_ZONE)):
            zone = _zone_of(unique_id, f"{DOMAIN}-{kind}-")
            if zone and zone[1] == zone_id:
                water_heaters.setdefault(zone_id, entity_id)

    circuits = []
    for circuit, zone_ids in CIRCUIT_ZONES.items():
        zone_id = next((z for z in zone_ids if z in zones), None)
        if zone_id is None:
            continue
        zone_key, climate = zones[zone_id]
        circuits.append(
            {
                "circuit": circuit,
                "zone_id": zone_id,
                # 5/6: the circuit is controlled on its water temperature, not on a room
                "water_control": zone_id in (5, 6),
                "climate": climate,
                "current_temperature": by_unique_id.get(f"{DOMAIN}-zone-{zone_key}-current_temperature"),
                **found(CIRCUIT_ROLES, n=circuit),
            }
        )

    gateway = {}
    for zone_key, _ in zones.values():
        gateway = {
            role: by_unique_id[f"{DOMAIN}-zone-{zone_key}-{key}"] for role, key in GATEWAY_ROLES.items() if f"{DOMAIN}-zone-{zone_key}-{key}" in by_unique_id
        }
        if gateway:
            break

    dhw = None
    if DHW_ZONE in water_heaters:
        dhw = {"water_heater": water_heaters[DHW_ZONE], **found(DHW_ROLES)}

    unit = found(UNIT_ROLES)
    # one set of period COPs: the metered ones, or else the estimated ones
    for period in ("today", "yesterday", "month", "last_month"):
        estimated = unit.pop(f"cop_{period}_from_estimate", None)
        if estimated and f"cop_{period}" not in unit:
            unit[f"cop_{period}"] = estimated

    return {
        "unit": {**unit, **_meter_roles(hass)},
        "circuits": circuits,
        "dhw": dhw,
        "pool": {"water_heater": water_heaters[POOL_ZONE]} if POOL_ZONE in water_heaters else None,
        "gateway": gateway,
        **_card_language(hass),
    }


def _card_language(hass: HomeAssistant) -> dict[str, str]:
    """Return the language chosen for the cards in the settings, unless they follow each user's profile."""
    entries = hass.config_entries.async_entries(DOMAIN)
    language = entries[0].data.get(CONF_CARD_LANGUAGE) if entries else None
    return {"language": language} if language in CARD_LANGUAGES and language != "auto" else {}


def _lovelace_resources(hass: HomeAssistant):
    """Return the storage-mode Lovelace resources collection, or None (YAML mode, no Lovelace)."""
    lovelace = hass.data.get("lovelace")
    resources = getattr(lovelace, "resources", None) if lovelace is not None else None
    if resources is None and isinstance(lovelace, Mapping):
        resources = lovelace.get("resources")
    if resources is None or not hasattr(resources, "async_create_item"):
        return None
    return resources


async def _async_card_resources(resources) -> list[dict]:
    """Return the resources that load the cards, whatever their ``?v=`` and relative or absolute."""
    if not getattr(resources, "loaded", True):
        await resources.async_load()
        resources.loaded = True
    base_url = f"{FRONTEND_URL}/{CARDS_FILE}"
    return [item for item in (resources.async_items() or []) if isinstance(item.get("url"), str) and item["url"].split("?", 1)[0].endswith(base_url)]


async def _async_sync_lovelace_resource(hass: HomeAssistant, version: str) -> bool:
    """Keep a storage-mode Lovelace resource pointing at the current card version.

    Returns True when a storage-mode Lovelace resource is synced so callers can
    skip ``add_extra_js_url``: loading the same module from both ``index.html``
    and Lovelace resources races with Home Assistant's scoped custom element
    registry polyfill on warm mobile WebView caches (Android Companion App).
    """
    resources = _lovelace_resources(hass)
    if resources is None:
        return False

    try:
        target_url = f"{FRONTEND_URL}/{CARDS_FILE}?v={version}"
        existing = await _async_card_resources(resources)

        if existing:
            first = existing[0]
            if first.get("url") != target_url or first.get("type") != "module":
                await resources.async_update_item(first["id"], {"res_type": "module", "url": target_url})
            if hasattr(resources, "async_delete_item"):
                for duplicate in existing[1:]:
                    await resources.async_delete_item(duplicate["id"])
        else:
            await resources.async_create_item({"res_type": "module", "url": target_url})
        return True
    except Exception as err:  # pylint: disable=broad-except
        _LOGGER.debug("Could not sync Lovelace resource for %s: %s", DOMAIN, err)
        return False


async def async_restore_lovelace_resource(hass: HomeAssistant) -> None:
    """Put the cards' Lovelace resource back if it is gone.

    Removing the last entry deletes it, and ``async_setup`` does not run again
    when the integration is added back without a restart. Before Lovelace is
    there (a normal start), ``async_register_dashboard`` takes care of it.
    """
    version = hass.data.get(_REGISTERED)
    if version and hass.data.get("lovelace") is not None:
        await _async_sync_lovelace_resource(hass, version)


async def async_remove_lovelace_resource(hass: HomeAssistant) -> None:
    """Delete the Lovelace resources of the cards: once the integration is removed, they point to nothing."""
    resources = _lovelace_resources(hass)
    if resources is None or not hasattr(resources, "async_delete_item"):
        return

    try:
        for item in await _async_card_resources(resources):
            await resources.async_delete_item(item["id"])
    except Exception as err:  # pylint: disable=broad-except
        _LOGGER.debug("Could not remove Lovelace resource for %s: %s", DOMAIN, err)


async def async_register_dashboard(hass: HomeAssistant, version: str) -> None:
    """Serve the cards, load them in the browsers and register the websocket command; once per start."""
    if hass.data.get(_REGISTERED):
        return
    hass.data[_REGISTERED] = version

    # imported here: these components are only needed when the frontend runs
    from homeassistant.components import websocket_api  # pylint: disable=import-outside-toplevel

    @websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/dashboard"})
    @callback
    def ws_dashboard(hass: HomeAssistant, connection, msg) -> None:
        connection.send_result(msg["id"], dashboard_entities(hass))

    websocket_api.async_register_command(hass, ws_dashboard)

    if "frontend" not in hass.config.components or not hasattr(hass, "http") or hass.http is None:
        _LOGGER.debug("No frontend: the dashboard cards are not served")
        return
    from homeassistant.components.frontend import add_extra_js_url  # pylint: disable=import-outside-toplevel
    from homeassistant.components.http import StaticPathConfig  # pylint: disable=import-outside-toplevel

    await hass.http.async_register_static_paths([StaticPathConfig(FRONTEND_URL, str(FRONTEND_DIR), True)])
    # the version makes browsers fetch the new file after an update
    card_url = f"{FRONTEND_URL}/{CARDS_FILE}?v={version}"

    if hass.data.get("lovelace") is not None:
        if not await _async_sync_lovelace_resource(hass, version):
            add_extra_js_url(hass, card_url)
    else:

        async def _on_started(_hass: HomeAssistant) -> None:
            if not await _async_sync_lovelace_resource(hass, version):
                add_extra_js_url(hass, card_url)

        async_at_started(hass, _on_started)
