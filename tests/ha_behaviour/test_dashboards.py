"""Storage-mode dashboards can be read and written through the Lovelace component."""

from homeassistant.components.lovelace.const import (
    EVENT_LOVELACE_UPDATED,
    LOVELACE_DATA,
    MODE_STORAGE,
)
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"


async def test_storage_dashboard_round_trip(hass: HomeAssistant) -> None:
    """Load a dashboard, change an entity ID in it, save it, and see the update event."""
    assert await async_setup_component(hass, "lovelace", {})
    await hass.async_block_till_done()

    dashboard = hass.data[LOVELACE_DATA].dashboards[None]
    assert dashboard.mode == MODE_STORAGE

    await dashboard.async_save(
        {"views": [{"title": "Home", "cards": [{"type": "entities", "entities": [OLD]}]}]}
    )

    events: list[dict] = []
    hass.bus.async_listen(EVENT_LOVELACE_UPDATED, lambda e: events.append(dict(e.data)))

    config = await dashboard.async_load(False)
    assert config["views"][0]["cards"][0]["entities"] == [OLD]

    config["views"][0]["cards"][0]["entities"] = [NEW]
    await dashboard.async_save(config)
    await hass.async_block_till_done()

    reloaded = await dashboard.async_load(True)
    assert reloaded["views"][0]["cards"][0]["entities"] == [NEW]
    assert events == [{"url_path": None}]
