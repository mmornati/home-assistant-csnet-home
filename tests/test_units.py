"""Accounts with several units (issue #343): each unit has its own sensors, energy and monitoring.

No recording of such an account is kept here: the second unit is made up from
the sample of a single one, with figures of its own.
"""

from __future__ import annotations

import copy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant import data_entry_flow
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from pytest_homeassistant.common import MockConfigEntry

from custom_components.csnet_home import _async_reload_once_a_unit_appears, async_remove_entry
from custom_components.csnet_home.const import CONF_UNIT_POWER_SUPPLY, DOMAIN
from custom_components.csnet_home.coordinator import CSNetHomeCoordinator
from custom_components.csnet_home.health import HealthMonitor
from custom_components.csnet_home.sensor import _remove_heat_uses_of_other_units
from custom_components.csnet_home.server_energy import METER_STORAGE_VERSION, estimated_energy_storage_key, unit_heat_storage_key
from custom_components.csnet_home.units import (
    UNITS_STORAGE_VERSION,
    UnitRoles,
    UnitView,
    async_setup_units,
    has_unit_without_sensors,
    main_unit,
    unit_power_supply,
    unit_views,
    units_storage_key,
)

from .replay import harness
from .replay.sample import Event, Sample, read_sample

SAMPLE = Path(__file__).parent / "fixtures" / "samples" / "yutaki-s-8hp-midnight-defrost.jsonl.gz"
MAIN, MAIN_DEVICE = 6996, 1709
OTHER, OTHER_DEVICE = 7100, 1800
POLLS = 150


def _other_unit(device: dict) -> dict:
    """Return a made-up second unit: a Yutaki M heating less, without a pressure sensor or a tank."""
    device = copy.deepcopy(device)
    device.update(id=OTHER_DEVICE, name="Annex")
    indoor = device["indoors"][0]
    indoor.update(id=OTHER, device=OTHER_DEVICE)
    status = indoor["heatingStatus"]
    status.update(unitModel=3, ouCapacityCode=32, waterPressure=200, unitCapacity=status["unitCapacity"] * 2 - 100, otcTypeHeatC1=1)
    status["waterFlow"] = max(0, status["waterFlow"] - 3)
    status["ouHz"] = max(0, status["ouHz"] - 10)
    status["waterOutletHPTemp"] += 2
    return device


def _other_records(unit: dict) -> dict:
    unit = copy.deepcopy(unit)
    unit["indoorId"] = OTHER
    for period in ("hourly", "daily", "monthly"):
        for record in unit.get(period) or []:
            record["capacity"]["spaceHeating"] *= 2
    return unit


def _sample(units: tuple[int, ...] = (MAIN, OTHER), meter: bool = False) -> Sample:
    """Return the sample of an account with these units, listed in an order that changes at every poll."""
    source = read_sample(SAMPLE)
    events, polls = [], 0
    for event in source.events:
        if polls > POLLS:
            break
        if event.kind == "meter":
            if meter:
                events.append(event)
            continue
        data = copy.deepcopy(event.data)
        if event.kind == "installation_devices":
            polls += 1
            both = [data["data"][0], _other_unit(data["data"][0])]
            data["data"] = [device for device in both if device["indoors"][0]["id"] in units][:: -1 if polls % 2 else 1]
        elif event.kind == "elements":
            content = data["data"]
            gateway = copy.deepcopy(content["device_status"][0]) | {"id": OTHER_DEVICE, "name": "Annex"}
            zone = copy.deepcopy(content["elements"][0]) | {"parentId": OTHER, "deviceId": OTHER_DEVICE, "deviceName": "Annex", "elementType": 5, "roomId": -1}
            content["device_status"] = [g for g in (*content["device_status"], gateway) if (OTHER if g["id"] == OTHER_DEVICE else MAIN) in units]
            content["elements"] = [z for z in (*content["elements"], zone) if z["parentId"] in units]
        elif event.kind == "energy_records":
            data["data"] = [unit for unit in (data["data"][0], _other_records(data["data"][0])) if unit["indoorId"] in units]
        events.append(Event(event.t, event.kind, data, event.values))
    header = {**source.header, "meter": {"energy": meter, "power": meter}}
    return Sample(source.path, header, events)


# The unit's own sensors: those of the zones, the account and its alarms are not
UNIT_SENSORS = ("installation-", "compressor-", "binary-", "health-", "unit-", "server_", "estimated_", "unit_")


def _unit_states(states: dict, suffix: str = "") -> dict:
    found = {}
    for unique_id, history in states.items():
        key = unique_id.removeprefix(f"{DOMAIN}-")
        if not key.startswith(UNIT_SENSORS) or "alarm" in key or key.endswith(f"-{OTHER}") is not bool(suffix):
            continue
        found[key.removesuffix(suffix)] = history
    return found


async def _replay(hass, freezer, monkeypatch, sample, **options) -> tuple[dict, object]:
    """Replay a sample; return every entity's states through the polls and the result."""
    states: dict[str, list] = {}
    unload = hass.config_entries.async_unload
    poll = harness.Poll

    def keep(*args):
        for entry in er.async_get(hass).entities.values():
            state = hass.states.get(entry.entity_id)
            states.setdefault(entry.unique_id, []).append(state.state if state else None)
        return poll(*args)

    async def keep_devices(entry_id):
        states["devices"] = {device.name for device in dr.async_entries_for_config_entry(dr.async_get(hass), entry_id)}
        return await unload(entry_id)

    monkeypatch.setattr(harness, "Poll", keep)
    monkeypatch.setattr(hass.config_entries, "async_unload", keep_devices)
    result = await harness.replay_sample(hass, freezer, sample, **options)
    assert not result.errors
    return states, result


@pytest.fixture(name="alone")
async def _alone(hass, freezer, monkeypatch, request):
    """Return the states of one unit alone on its account."""
    with monkeypatch.context() as patched:
        states, _result = await _replay(hass, freezer, patched, _sample((request.param,)), heat_source=request.getfixturevalue("source"))
    for entry in hass.config_entries.async_entries(DOMAIN):
        await hass.config_entries.async_remove(entry.entry_id)
    return request.param, states


# What the main unit always had, and the other one does not get: it has no circuit 2, tank or pressure sensor, and the weather is the account's
_NOT_FOR_THE_OTHER_UNIT = {
    "water_pressure",
    "weather_temperature",
    "c2_water_temperature",
    "mix_valve_position",
    "c2_thermostat_present",
    "otc_heating_type_c2",
    "otc_cooling_type_c2",
    "daily_cop_dhw",
}


@pytest.mark.parametrize("source", ["csnet", "calculated"])
@pytest.mark.parametrize("alone", [MAIN, OTHER], indirect=True)
async def test_a_unit_shows_the_same_with_another_one_on_the_account(hass, freezer, monkeypatch, alone, source):
    """Every sensor of a unit has the states it would have if the unit were alone, at every poll."""
    unit, expected = alone
    suffix = "" if unit == MAIN else f"-{OTHER}"
    states, _result = await _replay(hass, freezer, monkeypatch, _sample(), heat_source=source)
    expected, found = _unit_states(expected), _unit_states(states, suffix)
    missing = set(expected) - set(found)
    if unit == MAIN:
        assert not missing
    else:
        assert {"installation-water_pressure", "installation-c2_water_temperature", "installation-weather_temperature"} <= missing
        # nor any sensor that had no value all along
        reported = {key for key in missing if set(expected[key]) != {"unknown"}}
        assert reported <= {f"installation-{key}" for key in _NOT_FOR_THE_OTHER_UNIT}
    assert {key: found[key] for key in found} == {key: expected[key] for key in found}
    assert len(found) > 50
    assert {"System-Controller", "System-Controller Annex", "Compressor Outdoor Unit", "Compressor Outdoor Unit Annex"} <= states["devices"]


async def test_the_heat_of_csnet_is_split_by_unit(hass, freezer, monkeypatch):
    """The heat of a unit no longer includes the other unit's."""
    states, _result = await _replay(hass, freezer, monkeypatch, _sample(), heat_source="csnet")
    heat, other = (float(states[f"{DOMAIN}-server_heat_yesterday{suffix}"][-1]) for suffix in ("", f"-{OTHER}"))
    assert heat > 0
    assert other == 2 * heat


async def test_a_meter_is_divided_into_the_heat_of_every_unit(hass, freezer, monkeypatch):
    """The user's meter may count both units: beside it the main unit keeps the whole heat, the other one its own and an estimate."""
    states, _result = await _replay(hass, freezer, monkeypatch, _sample(meter=True), heat_source="csnet")
    assert float(states[f"{DOMAIN}-server_heat_yesterday"][-1]) * 2 == float(states[f"{DOMAIN}-server_heat_yesterday-{OTHER}"][-1]) * 3
    assert f"{DOMAIN}-metered_cop_month" in states
    assert f"{DOMAIN}-estimated_cop_month" not in states
    assert f"{DOMAIN}-estimated_cop_month-{OTHER}" in states
    assert f"{DOMAIN}-metered_cop_month-{OTHER}" not in states


async def test_a_single_unit_has_no_view(hass, freezer, monkeypatch):
    """Nothing changes for an account with one unit: no entity carries the unit's id."""
    states, _result = await _replay(hass, freezer, monkeypatch, _sample((MAIN,)))
    assert not [unique_id for unique_id in states if unique_id.endswith(f"-{MAIN}")]
    assert "System-Controller" in states["devices"]


def test_roles_stay_when_units_come_and_go():
    """The main unit stays the main one, unless its gateway was replaced."""
    roles = UnitRoles()
    assert roles.assign(["4", "9"])
    assert (roles.main, roles.others) == ("4", ["9"])
    assert not roles.assign(["9", "4"])
    # a unit with a lower id does not take the sensors over
    assert roles.assign(["2", "4", "9"])
    assert (roles.main, roles.others) == ("4", ["9", "2"])
    # the main one is missing from an answer: the others keep their own sensors
    assert not roles.assign(["9", "2"])
    # replaced: CSNet gives the new gateway new ids
    assert roles.assign(["9", "12"])
    assert (roles.main, roles.others) == ("12", ["9", "2"])

    # CSNet still names the main one: it is not replaced, its status is only missing
    roles = UnitRoles("4", ["9"])
    assert roles.assign(["9", "12"], known={"4", "9", "12"})
    assert (roles.main, roles.others) == ("4", ["9", "12"])

    # with one unit there is nothing to tell apart, nor to remember
    single = UnitRoles()
    assert not single.assign(["7"])
    assert single.main is None


@pytest.mark.parametrize("stored", [None, [], {"main": 4, "others": []}, {"main": "4"}])
def test_unreadable_roles_are_assigned_again(stored):
    """What cannot be read counts as nothing stored."""
    assert UnitRoles.from_stored(stored).as_stored() == {"main": None, "others": []}


def _device(device_id: int, indoor_id: int, name: str = "Unit", **indoor) -> dict:
    return {"id": device_id, "name": name, "indoors": [{"id": indoor_id, "heatingStatus": {"ouHz": indoor_id}, **indoor}]}


def _coordinator(*devices) -> SimpleNamespace:
    answer, records = {"data": list(devices)}, [{"indoorId": 1}, {"indoorId": 2}]
    zones = [{"parent_id": 1, "zone_id": 5}, {"parent_id": 2, "zone_id": 3}]
    return SimpleNamespace(
        answer=answer,
        get_installation_devices_data=lambda: answer,
        get_sensors_data=lambda: zones,
        get_server_energy=lambda: records,
        health=HealthMonitor(),
        async_update_units_health=lambda: None,
        estimated_energy="of the coordinator",
    )


async def _views(hass, coordinator, options=None, entry=None):
    entry = entry or MockConfigEntry(domain=DOMAIN, data={"power_supply": "single_phase"}, options=options or {})
    await async_setup_units(hass, entry, coordinator)
    return entry, unit_views(coordinator)


async def test_each_view_has_the_data_of_its_unit(hass):
    """A view filters the data about units, keeps its own counters and passes the rest on."""
    coordinator = _coordinator(_device(10, 1, "House"), _device(20, 2, "Annex"))
    _entry, (main, other) = await _views(hass, coordinator)
    assert main_unit(coordinator) is main
    assert (main.is_main, other.is_main, other.name) == (True, False, "Annex")
    assert [d["indoors"][0]["id"] for d in other.get_installation_devices_data()["data"]] == [2]
    assert other.get_sensors_data() == [{"parent_id": 2, "zone_id": 3}]
    assert other.get_server_energy() == [{"indoorId": 2}]
    assert other.get_server_energy() is other.get_server_energy()
    assert main.health is not other.health
    # a counter is never the one of another unit
    assert other.estimated_energy is None
    assert other.answer is coordinator.answer
    # left out of an answer, a unit shows nothing rather than the other one's readings
    coordinator.get_installation_devices_data = lambda: {"data": [_device(10, 1)]}
    assert other.get_installation_devices_data() == {}


async def test_units_in_cascade_stay_one(hass):
    """Units in cascade work as one: their sensors stay as they were."""
    coordinator = _coordinator(_device(10, 1, cascadeMaster=True), _device(20, 2, slaveOfCascade=True))
    _entry, views = await _views(hass, coordinator)
    assert views == [coordinator]
    assert not has_unit_without_sensors(coordinator)


async def test_units_with_the_same_name_are_told_apart(hass):
    """Two devices named alike in CSNet get the id of their unit in their name."""
    _entry, views = await _views(hass, _coordinator(_device(10, 1, "Yutaki"), _device(20, 2, "yutaki")))
    assert [view.name for view in views] == ["Yutaki 1", "yutaki 2"]


async def test_a_unit_missing_at_setup_is_noticed(hass):
    """A unit that shows up later is told, so that the entry is loaded again for its entities."""
    coordinator = _coordinator(_device(10, 1), _device(20, 2))
    entry, _all = await _views(hass, coordinator)
    assert not has_unit_without_sensors(coordinator)
    both = coordinator.answer["data"]
    coordinator.answer["data"] = both[:1]
    _entry, views = await _views(hass, coordinator, entry=entry)
    assert [view.indoor_id for view in views] == ["1"]
    assert isinstance(views[0], UnitView)
    assert not has_unit_without_sensors(coordinator)
    coordinator.answer["data"] = both
    assert has_unit_without_sensors(coordinator)


@pytest.mark.parametrize("left_out", ["status", "device"])
async def test_an_incomplete_first_answer_does_not_give_the_sensors_to_the_other_unit(hass, left_out):
    """The main unit is still the one listed first when CSNet leaves it out of the very first poll."""
    house, annex = _device(10, 1), _device(20, 2)
    partial = _device(10, 1)
    partial["indoors"][0]["heatingStatus"] = {}
    coordinator = _coordinator(*([partial, annex] if left_out == "status" else [annex]))
    entry, views = await _views(hass, coordinator)
    assert views == [coordinator]
    coordinator.answer["data"] = [house, annex]
    # the entry is loaded again, and only now are the roles given
    assert has_unit_without_sensors(coordinator)
    _entry, views = await _views(hass, coordinator, entry=entry)
    assert [(view.indoor_id, view.is_main) for view in views] == [("1", True), ("2", False)]


async def test_the_monitoring_of_the_main_unit_starts_from_its_own_readings(hass):
    """The first poll comes before the views: what it gave of the first unit listed is not kept for the main one."""
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    await Store(hass, UNITS_STORAGE_VERSION, units_storage_key(entry.entry_id)).async_save({"main": "4", "others": ["2"]})
    coordinator = CSNetHomeCoordinator(hass, 60, entry.entry_id, False, "", api=SimpleNamespace(), config_entry=entry)
    devices = {"data": [_device(20, 2, "Annex"), _device(40, 4, "House")]}
    for device, pressure in zip(devices["data"], (80, 224), strict=True):
        device["indoors"][0]["heatingStatus"] = {"waterPressure": pressure, "waterFlow": 10, "ouHz": 30}
    coordinator._device_data = {"sensors": [], "common_data": {"device_status": {20: {}, 40: {}}, "installation_devices": devices}}
    coordinator._update_health(devices)
    await async_setup_units(hass, entry, coordinator)
    checks = {view.indoor_id: view.health.supported for view in unit_views(coordinator)}
    assert "pressure_low" in checks["2"]
    assert "pressure_low" not in checks["4"]


async def test_the_heating_curves_are_not_asked_of_another_unit(hass):
    """Those options are the main unit's: while it is missing, the form does not show the other one's circuits."""
    coordinator = _coordinator(_device(10, 1), _device(20, 2))
    entry, _all = await _views(hass, coordinator)
    coordinator.answer["data"] = coordinator.answer["data"][1:]
    await _views(hass, coordinator, entry=entry)
    entry.add_to_hass(hass)
    entry.runtime_data = SimpleNamespace(coordinator=coordinator)
    menu = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(menu["flow_id"], {"next_step_id": "heating_curves"})
    assert (result["type"], result["reason"]) == (data_entry_flow.FlowResultType.ABORT, "not_loaded")


async def test_the_entry_is_loaded_again_once_for_a_new_unit(hass):
    """One reload for a unit that appears, and none while a sample is being recorded."""
    coordinator = _coordinator(_device(10, 1))
    entry, _all = await _views(hass, coordinator)
    entry.mock_state(hass, ConfigEntryState.LOADED)
    listeners = []
    coordinator.async_add_listener = lambda listener: listeners.append(listener) or (lambda: None)
    api = SimpleNamespace(sample_recorder=None)
    entry.runtime_data = SimpleNamespace(coordinator=coordinator, api=api)
    _async_reload_once_a_unit_appears(hass, entry)
    with patch.object(hass.config_entries, "async_schedule_reload") as reload:
        listeners[0]()
        reload.assert_not_called()
        coordinator.answer["data"].append(_device(20, 2))
        api.sample_recorder = object()
        listeners[0]()
        reload.assert_not_called()
        api.sample_recorder = None
        listeners[0]()
        listeners[0]()
        reload.assert_called_once_with(entry.entry_id)


async def test_each_unit_has_its_power_supply(hass):
    """The settings have the main unit's power supply, the options those of the others."""
    coordinator = _coordinator(_device(10, 1), _device(20, 2))
    entry, (main, other) = await _views(hass, coordinator, {CONF_UNIT_POWER_SUPPLY: {"2": "three_phase"}})
    assert unit_power_supply(entry, main) == "single_phase"
    assert unit_power_supply(entry, other) == "three_phase"
    assert unit_power_supply(MockConfigEntry(domain=DOMAIN, data={}), other) == "auto"


async def test_the_options_ask_for_the_power_supply_of_the_other_units(hass):
    """The step is offered with several units only, and keeps the other options."""
    coordinator = _coordinator(_device(10, 1, "House"), _device(20, 2, "Annex"))
    entry, _views_of_units = await _views(hass, coordinator, {"c2_gradient": 1.2})
    entry.add_to_hass(hass)
    menu = await hass.config_entries.options.async_init(entry.entry_id)
    assert "unit_power_supply" not in menu["menu_options"]

    entry.runtime_data = SimpleNamespace(coordinator=coordinator)
    menu = await hass.config_entries.options.async_init(entry.entry_id)
    form = await hass.config_entries.options.async_configure(menu["flow_id"], {"next_step_id": "unit_power_supply"})
    assert [str(key) for key in form["data_schema"].schema] == ["Annex"]
    assert form["description_placeholders"] == {"main": "House"}
    with patch("custom_components.csnet_home.async_setup_entry", return_value=True):
        result = await hass.config_entries.options.async_configure(form["flow_id"], {"Annex": "three_phase"})
        await hass.async_block_till_done()
    assert result["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert entry.options == {"c2_gradient": 1.2, CONF_UNIT_POWER_SUPPLY: {"2": "three_phase"}}


async def test_removing_the_entry_removes_what_is_stored_for_each_unit(hass, hass_storage):
    """No counter of any unit is left behind."""
    entry, _all = await _views(hass, _coordinator(_device(10, 1), _device(20, 2)))
    for stored_as in (entry.entry_id, f"{entry.entry_id}-2"):
        for key in (estimated_energy_storage_key, unit_heat_storage_key):
            await Store(hass, METER_STORAGE_VERSION, key(stored_as)).async_save({"kwh": 1})
    assert await Store(hass, UNITS_STORAGE_VERSION, units_storage_key(entry.entry_id)).async_load() == {"main": "1", "others": ["2"]}
    await async_remove_entry(hass, entry)
    assert not [key for key in hass_storage if entry.entry_id in key]


def _heat_records(unit: int, **capacity) -> dict:
    return {"indoorId": unit, "monthly": [{"time": {"year": 2026, "month": 12}, "capacity": capacity, "input": {}}]}


async def test_the_main_unit_loses_the_heat_sensors_of_a_use_only_another_unit_has(hass):
    """The cooling of the other unit gave the main one a sensor, left unavailable once each has its own records."""
    coordinator = _coordinator(_device(10, 1), _device(20, 2))
    entry, (main, other) = await _views(hass, coordinator)
    entry.add_to_hass(hass)
    registry = er.async_get(hass)

    def left(key):
        return registry.async_get_or_create("sensor", DOMAIN, f"{DOMAIN}-{key}", config_entry=entry).entity_id

    stale = [left("server_heat_today_spacecooling"), left("unit_heat_today_spacecooling")]
    kept = [left("server_heat_today"), left("server_heat_today_spaceheating"), left("server_heat_today_dhw"), left("server_heat_today_spacecooling-2")]
    in_use = left("unit_heat_today_swp")
    hass.states.async_set(in_use, "1")

    # records not read yet: nothing can be told
    coordinator.get_server_energy = lambda: None
    _remove_heat_uses_of_other_units(hass, main)
    assert all(registry.async_get(entity_id) for entity_id in stale)

    records = [_heat_records(1, spaceHeating=100, dhw=5), _heat_records(2, spaceHeating=50, spaceCooling=40)]
    coordinator.get_server_energy = lambda: records
    _remove_heat_uses_of_other_units(hass, other)
    _remove_heat_uses_of_other_units(hass, coordinator)
    # beside a meter the main unit has the heat of all units, cooling included
    main.heat_of_all_units = True
    _remove_heat_uses_of_other_units(hass, main)
    assert all(registry.async_get(entity_id) for entity_id in stale)

    main.heat_of_all_units = False
    _remove_heat_uses_of_other_units(hass, main)
    assert not [entity_id for entity_id in stale if registry.async_get(entity_id)]
    assert all(registry.async_get(entity_id) for entity_id in (*kept, in_use))
