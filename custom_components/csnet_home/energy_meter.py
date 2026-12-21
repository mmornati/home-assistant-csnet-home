"""The electricity meter of the settings, refused when it only repeats the integration's own figures.

A meter fed by the integration goes round in circles: a Riemann sum helper on
Instant Consumption, chosen as the meter, had Instant Consumption read back its
own value. It kept the one it had at setup for days, and the electricity of the
day grew at that rate (issue #328).
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir

from .const import CONF_ENERGY_METER, CONF_ENERGY_METER_POWER, DOMAIN

METER_LOOP_ISSUE_PREFIX = "meter_loop_"
METER_LOOP_LEARN_MORE_URL = "https://mmornati.github.io/home-assistant-csnet-home/wiki/Configuration-Guide/"

# Home Assistant's helpers that work a sensor out from others, named in their
# options. A template names its own in a text, and a helper written in YAML has
# no options to read: those are not followed.
HELPER_DOMAINS = frozenset({"derivative", "filter", "group", "integration", "min_max", "statistics", "utility_meter"})


def _helper_sources(hass: HomeAssistant, registry: er.EntityRegistry, entry: er.RegistryEntry) -> Iterator[str]:
    """Yield the entities a helper's sensor is worked out from."""
    if entry.platform not in HELPER_DOMAINS or not entry.config_entry_id:
        return
    config_entry = hass.config_entries.async_get_entry(entry.config_entry_id)
    if config_entry is None:
        return
    for value in config_entry.options.values():
        for item in value if isinstance(value, (list, tuple)) else (value,):
            # an entity id, or the registry's own id of the entity
            entity_id = er.async_resolve_entity_id(registry, item) if isinstance(item, str) else None
            if entity_id:
                yield entity_id


def comes_from_integration(hass: HomeAssistant, entity_id: str) -> bool:
    """Return whether a sensor is one of the integration's own, or a helper built on one, through any number of helpers."""
    registry = er.async_get(hass)
    seen: set[str] = set()
    to_check = [entity_id]
    while to_check:
        current = to_check.pop()
        entry = registry.async_get(current)
        if current in seen or entry is None:
            continue
        seen.add(current)
        if entry.platform == DOMAIN:
            return True
        to_check.extend(_helper_sources(hass, registry, entry))
    return False


def looped_meter_fields(hass: HomeAssistant, settings: Mapping) -> list[str]:
    """Return the meter settings whose sensor comes from the integration itself."""
    return [field for field in (CONF_ENERGY_METER, CONF_ENERGY_METER_POWER) if settings.get(field) and comes_from_integration(hass, settings[field])]


def usable_meter(hass: HomeAssistant, settings: Mapping) -> str | None:
    """Return the electricity meter of the settings, or None without one or when it comes from the integration itself."""
    meter = settings.get(CONF_ENERGY_METER)
    return meter if meter and not comes_from_integration(hass, meter) else None


@callback
def async_update_meter_loop_issue(hass: HomeAssistant, entry) -> None:
    """Tell the user when a sensor of the meter settings is ignored, or take the message back."""
    issue_id = f"{METER_LOOP_ISSUE_PREFIX}{entry.entry_id}"
    looped = looped_meter_fields(hass, entry.data)
    if not looped:
        ir.async_delete_issue(hass, DOMAIN, issue_id)
        return
    ir.async_create_issue(
        hass,
        DOMAIN,
        issue_id,
        is_fixable=False,
        is_persistent=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="meter_loop",
        translation_placeholders={"sensors": ", ".join(f"`{entity_id}`" for entity_id in dict.fromkeys(entry.data[field] for field in looped))},
        learn_more_url=METER_LOOP_LEARN_MORE_URL,
    )
