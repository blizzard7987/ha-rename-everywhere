"""Configuration check and reload."""

from __future__ import annotations

import asyncio
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.check_config import async_check_ha_config_file

_LOGGER = logging.getLogger(__name__)

RELOAD_OK = "ok"
RELOAD_FAILED = "failed"
RELOAD_SKIPPED = "skipped"

# Reloaded besides every integration's own ``reload`` action.
_EXTRA_RELOADS = (
    ("homeassistant", "reload_core_config"),
    ("homeassistant", "reload_custom_templates"),
    ("frontend", "reload_themes"),
)
# ``notify.reload`` is left out, as Home Assistant's own "reload all" does.
_NOT_RELOADED = {"notify"}


async def async_config_errors(hass: HomeAssistant) -> list[str]:
    """Run Home Assistant's configuration check and return its error messages."""
    result = await async_check_ha_config_file(hass)
    return [error.message for error in result.errors]


async def async_reload_all(hass: HomeAssistant) -> tuple[str, list[str]]:
    """Reload everything that can be reloaded without a restart.

    This does what ``homeassistant.reload_all`` does, with two differences that
    matter after a rename: an action that does not exist is left out instead of
    failing the whole reload, and one integration that fails does not hide the
    others. ``homeassistant.reload_all`` also refuses to run while the
    configuration has any error, including errors that were there before and have
    nothing to do with the rename - which would leave automations running with
    the old IDs.

    Returns the state and the actions that failed.
    """
    services = hass.services.async_services_internal()
    calls = [
        (domain, "reload")
        for domain, domain_services in services.items()
        if "reload" in domain_services and domain not in _NOT_RELOADED
    ]
    calls.extend(
        (domain, service)
        for domain, service in _EXTRA_RELOADS
        if service in services.get(domain, {})
    )

    results = await asyncio.gather(
        *(hass.services.async_call(domain, service, blocking=True) for domain, service in calls),
        return_exceptions=True,
    )
    failed: list[str] = []
    for (domain, service), result in zip(calls, results, strict=True):
        if isinstance(result, BaseException):
            _LOGGER.warning(
                "Reloading with %s.%s failed after a rename: %s", domain, service, result
            )
            failed.append(f"{domain}.{service}")
    return (RELOAD_FAILED if failed else RELOAD_OK), sorted(failed)
