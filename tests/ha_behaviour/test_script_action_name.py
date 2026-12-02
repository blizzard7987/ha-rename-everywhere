"""A script's action name comes from its key, not from its entity ID.

``action: script.notify`` keeps working after the script entity is renamed, because
the action is registered under the key the script has in the configuration. That is
why the engine never rewrites an ID that stands under ``action:``.
"""

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component


async def test_action_name_survives_an_entity_rename(hass: HomeAssistant) -> None:
    assert await async_setup_component(
        hass,
        "script",
        {"script": {"notify_all": {"alias": "Notify all", "sequence": []}}},
    )
    await hass.async_block_till_done()
    assert hass.services.has_service("script", "notify_all")

    registry = er.async_get(hass)
    assert registry.async_get("script.notify_all") is not None
    registry.async_update_entity("script.notify_all", new_entity_id="script.tell_everyone")
    await hass.async_block_till_done()

    assert hass.states.get("script.tell_everyone") is not None
    assert hass.services.has_service("script", "notify_all")
    assert not hass.services.has_service("script", "tell_everyone")
