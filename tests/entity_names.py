"""The English names of the entities, as Home Assistant builds them from the translations."""

import json
from pathlib import Path

from homeassistant.helpers.typing import UNDEFINED

TRANSLATIONS = Path(__file__).parent.parent / "custom_components" / "csnet_home" / "translations"


def translations(language: str = "en") -> dict:
    """Return a translation file of the integration."""
    return json.loads((TRANSLATIONS / f"{language}.json").read_text(encoding="utf-8"))


def english_name(entity_or_description, platform: str = "sensor") -> str | None:
    """Return the English name of an entity or a description, its placeholders filled in.

    A name given in the code wins, as in Home Assistant; else the name is the
    translation of its translation_key.
    """
    target = entity_or_description
    if hasattr(target, "_attr_name"):
        return target._attr_name  # pylint: disable=protected-access
    description = getattr(target, "entity_description", target)
    key = getattr(target, "translation_key", None) or getattr(description, "translation_key", None)
    if key is None:
        name = getattr(description, "name", None)
        return None if name is UNDEFINED else name
    # an entity's own placeholders, else its description's
    placeholders = getattr(target, "translation_placeholders", None) or {}
    name = translations()["entity"][platform][key]["name"]
    return name.format(**placeholders)
