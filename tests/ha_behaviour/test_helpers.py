"""Which helpers Home Assistant updates on its own when a source entity is renamed.

Helpers that core already follows must be left alone by Rename Everywhere.
Helpers that core does not follow are ours to update.
"""

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

OLD = "sensor.snzb_02d_temperature"
NEW = "sensor.nursery_temperature"


def _register_source(hass: HomeAssistant) -> er.EntityRegistry:
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor", "test", "unique-1", suggested_object_id="snzb_02d_temperature"
    )
    hass.states.async_set(OLD, "20.5")
    return registry


async def test_core_updates_a_threshold_helper(hass: HomeAssistant) -> None:
    registry = _register_source(hass)
    entry = MockConfigEntry(
        domain="threshold",
        title="Too warm",
        options={
            "entity_id": OLD,
            "hysteresis": 0.0,
            "lower": None,
            "name": "Too warm",
            "upper": 24.0,
        },
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    registry.async_update_entity(OLD, new_entity_id=NEW)
    await hass.async_block_till_done()

    assert entry.options["entity_id"] == NEW


async def test_core_does_not_update_a_template_helper(hass: HomeAssistant) -> None:
    registry = _register_source(hass)
    template = "{{ states('" + OLD + "') | float(0) > 24 }}"
    entry = MockConfigEntry(
        domain="template",
        title="Too warm (template)",
        options={
            "name": "Too warm (template)",
            "state": template,
            "template_type": "binary_sensor",
        },
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    registry.async_update_entity(OLD, new_entity_id=NEW)
    await hass.async_block_till_done()

    assert OLD in entry.options["state"]
    assert NEW not in entry.options["state"]


async def test_core_does_not_update_a_group_helper(hass: HomeAssistant) -> None:
    registry = _register_source(hass)
    entry = MockConfigEntry(
        domain="group",
        title="All temperatures",
        options={
            "entities": [OLD],
            "group_type": "sensor",
            "hide_members": False,
            "ignore_non_numeric": False,
            "name": "All temperatures",
            "type": "mean",
        },
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    registry.async_update_entity(OLD, new_entity_id=NEW)
    await hass.async_block_till_done()

    assert entry.options["entities"] == [OLD]
