"""The page in the sidebar."""

from pathlib import Path

from homeassistant.components.frontend import DATA_PANELS
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.rename_everywhere.const import DOMAIN
from custom_components.rename_everywhere.panel import MODULE_FILE, PANEL_URL_PATH, STATIC_URL

BUNDLE = Path(__file__).parent.parent / "custom_components" / DOMAIN / "frontend" / MODULE_FILE


async def _entry(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def test_the_built_page_is_in_the_repository() -> None:
    """Home Assistant installs the folder as it is; the built file must be part of it."""
    assert BUNDLE.is_file()
    assert "rename-everywhere-panel" in BUNDLE.read_text(encoding="utf-8")


async def test_the_page_is_added_for_administrators_and_removed_again(
    hass: HomeAssistant, hass_client: ClientSessionGenerator
) -> None:
    assert await async_setup_component(hass, "frontend", {})
    entry = await _entry(hass)

    panel = hass.data[DATA_PANELS][PANEL_URL_PATH]
    assert panel.require_admin is True
    assert panel.sidebar_title == "Rename Everywhere"
    module_url = panel.config["_panel_custom"]["module_url"]
    assert module_url.startswith(f"{STATIC_URL}/{MODULE_FILE}?v=")

    client = await hass_client()
    response = await client.get(module_url)
    assert response.status == 200
    assert "rename-everywhere-panel" in await response.text()

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert PANEL_URL_PATH not in hass.data[DATA_PANELS]

    # Setting it up again must not fail on the files that are already served.
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert PANEL_URL_PATH in hass.data[DATA_PANELS]


async def test_without_the_frontend_the_actions_still_work(hass: HomeAssistant) -> None:
    await _entry(hass)

    assert hass.services.has_service(DOMAIN, "preview")
    assert PANEL_URL_PATH not in hass.data.get(DATA_PANELS, {})
