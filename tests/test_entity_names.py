"""Entity names come from the translations: in English they are the names of before, so the entity ids stay.

Home Assistant builds a new entity's id from its device's name and its
English name. The tables below are the names the entities had before they
were translated, written out: the English translation must give them back.
"""

import json
import re
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from homeassistant.util import slugify

from custom_components.csnet_home.binary_sensor import BINARY_SENSOR_DESCRIPTIONS, CLOUD_CONNECTION_DESCRIPTION
from custom_components.csnet_home.const import CARD_LANGUAGES
from custom_components.csnet_home.heating_curve import CSNetHomeHeatingCurveSensor
from custom_components.csnet_home.sensor import (
    CALCULATED_SENSOR_DESCRIPTIONS,
    COMPRESSOR_SENSOR_DESCRIPTIONS,
    DAILY_SENSOR_DESCRIPTIONS,
    INSTALLATION_SENSOR_DESCRIPTIONS,
    KEYS_NAMED_BY_ELECTRICITY,
    _named_for_its_electricity,
)
from custom_components.csnet_home.server_energy import (
    ESTIMATED_COP_DESCRIPTIONS,
    METERED_COP_DESCRIPTIONS,
    USES,
    server_energy_descriptions,
    unit_cop_descriptions,
    unit_heat_descriptions,
)
from custom_components.csnet_home.unit_sensors import UNIT_SENSOR_DESCRIPTIONS
from tests.entity_names import english_name

COMPONENT = Path(__file__).parent.parent / "custom_components" / "csnet_home"
LANGUAGES = tuple([language for language in CARD_LANGUAGES if language != "auto"])

# The names before the translations: the English translation must give them back
INSTALLATION_NAMES = {
    "pump_speed": "Pump Speed",
    "water_flow": "Water Flow",
    "in_water_temperature": "In Water Temperature",
    "out_water_temperature": "Out Water Temperature",
    "out_water_temperature_3": "External Tank Temperature",
    "c2_water_temperature": "Circuit 2 Water Temperature",
    "heat_exchanger_water_outlet_temperature": "Heat Exchanger Water Outlet Temperature",
    "set_water_temperature": "Set Water Temperature",
    "water_pressure": "Water Pressure",
    "gas_temperature": "Gas Temperature",
    "liquid_temperature": "Liquid Temperature",
    "mix_valve_position": "Mix Valve Position",
    "external_temperature": "Outdoor Temperature",
    "mean_external_temperature": "Outdoor Average Temperature",
    "weather_temperature": "Weather Temperature",
    "central_config": "Central Config",
    "lcd_software_version": "LCD Software Version",
    "unit_model": "Unit Model",
    "central_control_enabled": "Central Control Enabled",
    "cascade_slave_mode": "Cascade Slave Mode",
    "fan_coil_compatible": "Fan Coil Compatible",
    "c1_thermostat_present": "C1 Thermostat Present",
    "c2_thermostat_present": "C2 Thermostat Present",
    "otc_heating_type_c1": "OTC Heating Type C1",
    "otc_cooling_type_c1": "OTC Cooling Type C1",
    "otc_heating_type_c2": "OTC Heating Type C2",
    "otc_cooling_type_c2": "OTC Cooling Type C2",
}

COMPRESSOR_NAMES = {
    "compressor_frequency": "Compressor Frequency",
    "compressor_current": "Compressor Current",
    "compressor_capacity": "Compressor Capacity",
    "discharge_temperature": "Discharge Temperature",
    "evaporator_temperature": "Evaporator Temperature",
    "outdoor_ambient_temperature": "Outdoor Ambient Temperature",
    "discharge_pressure": "Discharge Pressure",
    "suction_pressure": "Suction Pressure",
    "suction_pressure_correction": "Suction Pressure Correction",
    "expansion_valve_opening": "Expansion Valve Opening (EVI)",
    "ou_evo_1": "Expansion Valve Opening (EVO)",
    "outdoor_fan_rpm": "Outdoor Fan RPM",
    "operation_status": "Operation Status",
    "system_status_flags": "System Status Flags",
    "ou_code": "Outdoor Unit Code",
    "ou_capacity_code": "Outdoor Unit Capacity Code",
    "ou_pcb_software": "Outdoor Unit PCB Software",
    "secondary_discharge_temp": "Secondary Discharge Temperature",
    "secondary_suction_temp": "Secondary Suction Temperature",
    "secondary_discharge_pressure": "Secondary Discharge Pressure",
    "secondary_suction_pressure": "Secondary Suction Pressure",
    "secondary_compressor_frequency": "Secondary Compressor Frequency",
    "secondary_expansion_valve": "Secondary Expansion Valve",
    "secondary_compressor_current": "Secondary Compressor Current",
    "secondary_current": "Secondary Current",
    "secondary_superheat": "Secondary Superheat",
    "secondary_stop_code": "Secondary Stop Code",
    "secondary_retry_code": "Secondary Retry Code",
}

UNIT_SENSOR_NAMES = {
    "c1_eco_offset_heating": "Circuit 1 eco offset (heating)",
    "c2_eco_offset_heating": "Circuit 2 eco offset (heating)",
    "indoor_board_software": "Indoor board software",
    "dhw_mode": "DHW mode",
    "dhw_anti_legionella_temperature": "DHW anti-legionella temperature",
    "c1_fan_speed_actual": "Circuit 1 fan speed (actual)",
    "c2_fan_speed_actual": "Circuit 2 fan speed (actual)",
    "primary_water_flow": "Primary water flow",
    "cascade_units_enabled": "Cascade units enabled",
    "cascade_units_working": "Cascade units working",
    "cascade_units_required": "Cascade units required",
}

BINARY_SENSOR_NAMES = {
    "compressor": "Compressor",
    "defrost": "Defrost",
    "water_pump_1": "Water pump 1",
    "water_pump_2": "Water pump 2",
    "water_pump_3": "Water pump 3",
    "circuit_1_demand": "Circuit 1 demand",
    "circuit_2_demand": "Circuit 2 demand",
    "dhw_production": "DHW production",
    "dhw_heater": "DHW electric heater",
    "dhw_recirculation": "DHW recirculation",
    "dhw_anti_legionella": "DHW anti-legionella",
    "backup_heater": "Backup heater",
    "boiler": "Boiler",
    "smart_function_input": "Smart function input",
    "forced_off": "Forced off",
    "cloud_connection": "CSNet Manager connection",
}

# Named by where their electricity comes from, "(metered)" or "(estimated)"
CALCULATED_NAMES = {
    "instant_consumption": "Electricity power",
    "heating_power": "Heat power (calculated)",
    "instant_cop": "COP instant",
    "daily_consumption": "Electricity today",
    "daily_cop_hvac": "COP today heating/cooling",
    "daily_cop_dhw": "COP today hot water",
}
NOT_BY_ELECTRICITY = ("heating_power",)

OLD_USES = {"spaceHeating": "space heating", "spaceCooling": "space cooling", "dhw": "hot water", "swp": "pool"}
PERIODS = {"today": "today", "yesterday": "yesterday", "month": "this month", "last_month": "last month"}


def _cases():
    """Return (id, platform, entity or description, name before, device name before, device name now)."""
    system = ("System Controller", "System-Controller")
    cases = []
    for d in INSTALLATION_SENSOR_DESCRIPTIONS:
        cases.append((d.key, "sensor", d, INSTALLATION_NAMES[d.key], *system))
    for d in COMPRESSOR_SENSOR_DESCRIPTIONS:
        cases.append((d.key, "sensor", d, COMPRESSOR_NAMES[d.key], "Compressor Outdoor Unit", "Compressor Outdoor Unit"))
    for meter, source in (("sensor.meter", "metered"), (None, "estimated")):
        for d in (*CALCULATED_SENSOR_DESCRIPTIONS.values(), *DAILY_SENSOR_DESCRIPTIONS.values()):
            old = CALCULATED_NAMES[d.key] if d.key in NOT_BY_ELECTRICITY else f"{CALCULATED_NAMES[d.key]} ({source})"
            cases.append((f"{d.key}-{source}", "sensor", _named_for_its_electricity(d, meter), old, *system))
    for d in UNIT_SENSOR_DESCRIPTIONS:
        cases.append((d.key, "sensor", d, UNIT_SENSOR_NAMES[d.key], *system))
    for d in (*BINARY_SENSOR_DESCRIPTIONS, CLOUD_CONNECTION_DESCRIPTION):
        cases.append((d.key, "binary_sensor", d, BINARY_SENSOR_NAMES[d.key], *system))
    for heat, kwargs in (("csnet", {}), ("calculated", {"heat_label": "calculated"}), ("auto", {"heat_label": "auto"})):
        for electricity in ("metered", "estimated"):
            uses = None if heat == "csnet" else list(USES)
            for d in server_energy_descriptions(None, uses, electricity=electricity, **kwargs):
                if d.kind == "input":
                    span = "this month" if d.span == "month" else d.span
                    old = f"Electricity {span} ({electricity})"
                elif d.use:
                    old = f"Heat today {OLD_USES[d.use]} ({heat})"
                else:
                    old = f"Heat {'this month' if d.span == 'month' else d.span} ({heat})"
                cases.append((f"{d.key}-{heat}-{electricity}", "sensor", d, old, *system))
    for d in unit_heat_descriptions():
        cases.append((d.key, "sensor", d, f"Heat {'this month' if d.span == 'month' else d.span} (unit counter)", *system))
    for source, descriptions in (("metered", METERED_COP_DESCRIPTIONS), ("estimated", ESTIMATED_COP_DESCRIPTIONS)):
        for d in descriptions:
            cases.append((d.key, "sensor", d, f"COP {PERIODS[d.span]} ({source})", *system))
    for electricity in ("metered", "estimated"):
        for d in unit_cop_descriptions(electricity):
            cases.append((f"{d.key}-{electricity}", "sensor", d, f"COP {PERIODS[d.span]} (unit counter, {electricity})", *system))
    for circuit in (1, 2):
        curve = CSNetHomeHeatingCurveSensor(MagicMock(), circuit, {}, None, lambda: None)
        cases.append((f"heating_curve_{circuit}", "sensor", curve, f"Circuit {circuit} heating curve water temperature", *system))
    return cases


CASES = _cases()


@pytest.mark.parametrize(("platform", "target", "old", "old_device", "device"), [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_english_names_are_the_names_of_before(platform, target, old, old_device, device):
    """The English translation gives the name of before, and the entity id built from it stays the same."""
    name = english_name(target, platform)
    assert name == old
    assert slugify(f"{device} {name}") == slugify(f"{old_device} {old}")


def _strings(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _files() -> dict[str, dict]:
    files = {"strings.json": _strings(COMPONENT / "strings.json")}
    files.update({f"{language}.json": _strings(COMPONENT / "translations" / f"{language}.json") for language in LANGUAGES})
    return files


def _used_keys() -> set[tuple[str, str]]:
    """Return the (platform, translation_key) pairs of the entities, found in the objects and in the code."""
    used = {(platform, getattr(target, "translation_key", None) or target.entity_description.translation_key) for _, platform, target, *_ in CASES}
    # the literal keys of the code too, for entities this test does not build
    platform_of = {"binary_sensor.py": "binary_sensor"}
    for path in COMPONENT.glob("*.py"):
        if path.name in ("config_flow.py", "coordinator.py", "energy_meter.py", "helpers.py"):  # selector, repair issue and error translations, not entities
            continue
        for key in re.findall(r'translation_key\s*=\s*"([a-z0-9_]+)"', path.read_text(encoding="utf-8")):
            # these get "_metered" or "_estimated" before Home Assistant sees them (the cases above check both)
            if path.name == "sensor.py" and key in KEYS_NAMED_BY_ELECTRICITY:
                continue
            used.add((platform_of.get(path.name, "sensor"), key))
    return used


def test_every_translation_key_has_a_name_in_every_file():
    """Each translation_key of the code has its name in strings.json and in the four languages."""
    used = _used_keys()
    assert len(used) > 90
    for file_name, data in _files().items():
        missing = sorted(f"{platform}.{key}" for platform, key in used if "name" not in data.get("entity", {}).get(platform, {}).get(key, {}))
        assert not missing, f"{file_name} lacks {missing}"


def _entity_strings(data: dict) -> dict[str, str]:
    """Return every entity string of a file, by its path."""
    flat = {}

    def walk(node, path):
        for key, value in node.items():
            if isinstance(value, dict):
                walk(value, f"{path}.{key}")
            else:
                flat[f"{path}.{key}"] = value

    walk(data.get("entity", {}), "entity")
    return flat


def test_the_languages_have_the_same_entity_strings_and_placeholders():
    """Same keys in the four languages and strings.json, the same placeholders, and no links."""
    files = {name: _entity_strings(data) for name, data in _files().items()}
    reference = files["en.json"]
    for name, strings in files.items():
        assert set(strings) == set(reference), name
        for path, text in strings.items():
            assert sorted(re.findall(r"{(\w+)}", text)) == sorted(re.findall(r"{(\w+)}", reference[path])), (name, path)
            assert "http" not in text and "www." not in text, (name, path)
    assert files["strings.json"] == reference


@pytest.mark.parametrize("language", ["fr", "es", "pl"])
def test_the_sources_are_translated(language):
    """Where the heat or the electricity comes from is written in the language; CSNet stays CSNet."""
    names = [text for path, text in _entity_strings(_files()[f"{language}.json"]).items() if path.endswith(".name")]
    assert not [n for n in names if re.search(r"\{\w+\}", n) and "{circuit}" not in n and "{number}" not in n]
    english = re.compile(r"\b(metered|estimated|calculated|unit counter|csnet)\b")
    assert not [n for n in names if english.search(n)]
    assert any("(CSNet)" in n for n in names)
