"""The electricity meter of the settings, refused when it only repeats the integration's own figures.

A meter fed by the integration goes round in circles: a Riemann sum helper on
Instant Consumption, chosen as the meter, had Instant Consumption read back its
own value. It kept the one it had at setup for days, and the electricity of the
day grew at that rate (issue #328).
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from datetime import datetime

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir

from .const import CONF_ENERGY_METER, CONF_ENERGY_METER_POWER, DOMAIN
from .helpers import time_between

METER_LOOP_ISSUE_PREFIX = "meter_loop_"
METER_LOOP_LEARN_MORE_URL = "https://mmornati.github.io/home-assistant-csnet-home/wiki/Configuration-Guide/"

# Home Assistant's helpers that work a sensor out from others, named in their
# options. A template names its own in a text, and a helper written in YAML has
# no options to read: those are not followed.
HELPER_DOMAINS = frozenset({"derivative", "filter", "group", "integration", "min_max", "statistics", "utility_meter"})

# More than a heat pump and its backup heaters draw: a meter that rose faster
# did not measure it, its total came back after a wrong reading
METER_MAX_KW = 30.0
# What a meter may add at once whatever the time: one that counts by whole kWh
METER_MAX_STEP_KWH = 2.0


class MeterReadings:
    """Follow a meter's running total, and tell what it counted between two readings.

    A meter can read 0 for a moment, when it restarts or before it gets its
    total back. Taken for a reset, the next good reading then counted the
    whole total as used in one minute. So a drop waits for a reading that
    rises again: from below the total the meter had, it was reset; from the
    total or above, the drop was a wrong reading and is left out.
    """

    def __init__(self) -> None:
        """Initialize without any reading."""
        # what the meter counted since the first reading, wrong readings left out
        self.total = 0.0
        # whether the last reading goes on from the ones before
        self.valid = False
        # whether the last reading rose too fast: the ones before it were wrong
        self.jumped = False
        self._last: float | None = None
        self._changed_at: datetime | None = None
        # the total before a drop not explained yet
        self._before_drop: float | None = None

    def take(self, now: datetime, reading: float | None) -> float | None:
        """Return the kWh counted since the last reading, or None when it cannot tell."""
        last, before_drop = self._last, self._before_drop
        self.valid = self.jumped = False
        if reading is None:
            # the next reading starts over: what was counted meanwhile is not of this moment
            self._last = self._changed_at = self._before_drop = None
            return None
        if last is None or self._changed_at is None:
            self._last, self._changed_at, self.valid = reading, now, True
            return None
        if reading < last:
            self._last = reading
            if before_drop is None:
                self._before_drop = last
            return None
        if before_drop is not None:
            if reading == last:
                return None
            self._before_drop = None
            if reading >= before_drop:
                last = before_drop
        counted = reading - last
        hours = time_between(self._changed_at, now).total_seconds() / 3600
        self._last = reading
        if counted:
            # since the total last moved: a meter that reports once an hour adds an hour at once
            self._changed_at = now
        if counted > max(METER_MAX_STEP_KWH, METER_MAX_KW * hours):
            self.jumped = True
            return None
        self.total += counted
        self.valid = True
        return counted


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
