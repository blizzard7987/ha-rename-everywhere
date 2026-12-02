"""The page in the sidebar."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import DOMAIN, PANEL_URL_PATH

PANEL_ELEMENT = "rename-everywhere-panel"
STATIC_URL = f"/{DOMAIN}/frontend"
MODULE_FILE = "rename-everywhere-panel.js"
_STATIC_REGISTERED = f"{DOMAIN}_static_registered"


async def async_register_panel(hass: HomeAssistant, *, show_in_sidebar: bool = True) -> None:
    """Serve the page's files and register the page, for administrators.

    Without an entry in the sidebar the page stays available at its address.
    """
    folder = Path(__file__).parent / "frontend"
    if not hass.data.get(_STATIC_REGISTERED):
        # A static path stays for as long as Home Assistant runs; register it once.
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(folder), cache_headers=False)]
        )
        hass.data[_STATIC_REGISTERED] = True

    def _stamp() -> int:
        try:
            return int((folder / MODULE_FILE).stat().st_mtime)
        except OSError:
            return 0

    integration = await async_get_integration(hass, DOMAIN)
    stamp = await hass.async_add_executor_job(_stamp)
    await panel_custom.async_register_panel(
        hass,
        webcomponent_name=PANEL_ELEMENT,
        frontend_url_path=PANEL_URL_PATH,
        # Version and file time in the address make browsers fetch the new file
        # after an update instead of showing a cached one.
        module_url=f"{STATIC_URL}/{MODULE_FILE}?v={integration.version}-{stamp}",
        sidebar_title="Rename Everywhere" if show_in_sidebar else None,
        sidebar_icon="mdi:rename" if show_in_sidebar else None,
        require_admin=True,
        config={"version": str(integration.version)},
    )


def async_remove_panel(hass: HomeAssistant) -> None:
    """Take the page out of the sidebar."""
    frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
