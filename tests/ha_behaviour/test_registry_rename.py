"""Renaming an entity in the registry."""

from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import entity_registry as er

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"


async def test_rename_event_carries_old_and_new_id(hass: HomeAssistant) -> None:
    """The registry event tells us both IDs, which is what the repair flow needs."""
    registry = er.async_get(hass)
    entry = registry.async_get_or_create(
        "light", "test", "unique-1", suggested_object_id="awox_tlsr82xx"
    )
    assert entry.entity_id == OLD

    events: list[dict] = []

    def _collect(event: Event) -> None:
        events.append(dict(event.data))

    hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _collect)

    registry.async_update_entity(OLD, new_entity_id=NEW)
    await hass.async_block_till_done()

    assert registry.async_get(OLD) is None
    assert registry.async_get(NEW) is not None

    updates = [e for e in events if e["action"] == "update"]
    assert len(updates) == 1
    assert updates[0]["entity_id"] == NEW
    assert updates[0]["old_entity_id"] == OLD


async def test_renaming_only_the_name_carries_no_old_id(hass: HomeAssistant) -> None:
    """A display-name change must not be mistaken for an ID change."""
    registry = er.async_get(hass)
    entry = registry.async_get_or_create("light", "test", "unique-2", suggested_object_id="lamp")

    events: list[dict] = []
    hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, lambda e: events.append(dict(e.data)))

    registry.async_update_entity(entry.entity_id, name="Reading lamp")
    await hass.async_block_till_done()

    updates = [e for e in events if e["action"] == "update"]
    assert len(updates) == 1
    assert "old_entity_id" not in updates[0]
