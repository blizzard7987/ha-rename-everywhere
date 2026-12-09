"""Reading and writing storage-mode dashboards through the Lovelace component.

Nothing here touches ``.storage`` directly. The Lovelace objects used are internal
to Home Assistant, so every access is guarded: if they change, dashboards are
reported as unavailable instead of breaking the whole preview.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

SOURCE_PREFIX = "dashboard:"
DEFAULT_DASHBOARD = "lovelace"


def async_get_storage_dashboards(hass: HomeAssistant) -> dict[str, Any] | None:
    """Return ``{source name: dashboard object}`` for storage-mode dashboards.

    None means dashboards cannot be reached at all.
    """
    try:
        from homeassistant.components.lovelace.const import (
            LOVELACE_DATA,
            MODE_STORAGE,
        )
    except ImportError:
        return None

    data = hass.data.get(LOVELACE_DATA)
    if data is None:
        return None
    try:
        return {
            f"{SOURCE_PREFIX}{url_path or DEFAULT_DASHBOARD}": dashboard
            for url_path, dashboard in data.dashboards.items()
            if dashboard.mode == MODE_STORAGE
        }
    except AttributeError:
        return None


def async_dashboard_titles(hass: HomeAssistant) -> dict[str, str]:
    """Return the titles of the storage-mode dashboards that carry one.

    The default dashboard has none, its name is up to the language of the reader.
    """
    titles: dict[str, str] = {}
    for name, dashboard in (async_get_storage_dashboards(hass) or {}).items():
        config = getattr(dashboard, "config", None)
        title = config.get("title") if isinstance(config, Mapping) else None
        if title:
            titles[name] = str(title)
    return titles


async def async_load_dashboard(dashboard: Any) -> Any | None:
    """Return the stored config of one dashboard, or None if it has none."""
    from homeassistant.components.lovelace.const import ConfigNotFound

    try:
        return await dashboard.async_load(False)
    except ConfigNotFound:
        return None


async def async_load_dashboards(hass: HomeAssistant) -> tuple[dict[str, Any], bool]:
    """Return ``{source name: config}`` for every storage-mode dashboard.

    The second value is False if dashboards could not be read at all.
    """
    dashboards = async_get_storage_dashboards(hass)
    if dashboards is None:
        return {}, False

    configs: dict[str, Any] = {}
    for name, dashboard in dashboards.items():
        try:
            config = await async_load_dashboard(dashboard)
        except Exception:  # internal API: never let one dashboard break the preview
            _LOGGER.warning("Could not read %s", name, exc_info=True)
            continue
        if config is not None:
            configs[name] = config
    return configs, True
