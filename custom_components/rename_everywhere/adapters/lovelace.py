"""Reading storage-mode dashboards through the Lovelace component.

Nothing here touches ``.storage`` directly. The Lovelace objects used are internal
to Home Assistant, so every access is guarded: if they change, dashboards are
reported as unavailable instead of breaking the whole preview.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

SOURCE_PREFIX = "dashboard:"
DEFAULT_DASHBOARD = "lovelace"


async def async_load_dashboards(hass: HomeAssistant) -> tuple[dict[str, Any], bool]:
    """Return ``{source name: config}`` for every storage-mode dashboard.

    The second value is False if dashboards could not be read at all.
    """
    try:
        from homeassistant.components.lovelace.const import (
            LOVELACE_DATA,
            MODE_STORAGE,
            ConfigNotFound,
        )
    except ImportError:
        return {}, False

    data = hass.data.get(LOVELACE_DATA)
    if data is None:
        return {}, False

    dashboards: dict[str, Any] = {}
    try:
        items = list(data.dashboards.items())
    except AttributeError:
        return {}, False

    for url_path, dashboard in items:
        try:
            if dashboard.mode != MODE_STORAGE:
                continue
            config = await dashboard.async_load(False)
        except ConfigNotFound:
            continue
        except Exception:  # internal API: never let one dashboard break the preview
            _LOGGER.warning("Could not read dashboard %s", url_path, exc_info=True)
            continue
        dashboards[f"{SOURCE_PREFIX}{url_path or DEFAULT_DASHBOARD}"] = config
    return dashboards, True
