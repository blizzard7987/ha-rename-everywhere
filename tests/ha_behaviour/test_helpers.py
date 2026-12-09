"""Which settings Home Assistant updates on its own when an entity is renamed.

Rename Everywhere writes only what Home Assistant leaves on the old ID. It finds
that out while it runs, so it works on every version. These tests record what the
installed version does: if one fails after an update of Home Assistant, the
behaviour changed, and the table in ``tests/helper_cases.py`` and the plan need a
look.
"""

import copy

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.rename_everywhere.adapters.settings import _person_collection
from tests.helper_cases import CASES, RENAMED, TEMPERATURE, HelperCase, register_entities, value_at


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.id)
async def test_which_helper_options_core_follows(
    recorder_mock, hass: HomeAssistant, case: HelperCase
) -> None:
    registry = register_entities(hass)
    entry = MockConfigEntry(domain=case.domain, title=case.id, options=copy.deepcopy(case.options))
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    registry.async_update_entity(case.entity_id, new_entity_id=case.new_entity_id)
    await hass.async_block_till_done()

    value = value_at(entry.options, case.path)
    assert (case.new_entity_id in value) is case.core_follows
    assert (case.entity_id in value) is not case.core_follows


async def test_core_does_not_update_the_energy_settings(recorder_mock, hass: HomeAssistant) -> None:
    from homeassistant.components.energy.data import async_get_manager

    registry = register_entities(hass)
    assert await async_setup_component(hass, "energy", {})
    manager = await async_get_manager(hass)
    await manager.async_update({"device_consumption": [{"stat_consumption": TEMPERATURE}]})

    registry.async_update_entity(TEMPERATURE, new_entity_id=RENAMED[TEMPERATURE])
    await hass.async_block_till_done()

    assert manager.data["device_consumption"] == [{"stat_consumption": TEMPERATURE}]


async def test_core_does_not_follow_a_renamed_tracker_in_a_person(hass: HomeAssistant) -> None:
    registry = er.async_get(hass)
    registry.async_get_or_create("device_tracker", "test", "phone", suggested_object_id="pixel")
    assert await async_setup_component(hass, "person", {})
    collection = _person_collection(hass)
    assert collection is not None
    person = await collection.async_create_item(
        {"name": "Ada", "device_trackers": ["device_tracker.pixel"]}
    )

    registry.async_update_entity("device_tracker.pixel", new_entity_id="device_tracker.ada_phone")
    await hass.async_block_till_done()

    assert collection.data[person["id"]]["device_trackers"] == ["device_tracker.pixel"]
