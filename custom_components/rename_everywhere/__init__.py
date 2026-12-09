"""Rename Everywhere: rename entity IDs and update every reference."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service

from .const import CONF_SHOW_IN_SIDEBAR, DOMAIN
from .jobs import RenameManager
from .watcher import RenameWatcher, async_forget

SERVICE_PREVIEW = "preview"
SERVICE_APPLY = "apply"
SERVICE_UNDO = "undo"
SERVICE_HISTORY = "history"
SERVICE_PENDING = "pending"
SERVICES = (SERVICE_PREVIEW, SERVICE_APPLY, SERVICE_UNDO, SERVICE_HISTORY, SERVICE_PENDING)

ATTR_ENTITY_ID = "entity_id"
ATTR_NEW_ENTITY_ID = "new_entity_id"
ATTR_RENAMES = "renames"
ATTR_ALREADY_RENAMED = "already_renamed"
ATTR_PLAN_ID = "plan_id"
ATTR_INCLUDE_UNCERTAIN = "include_uncertain"
ATTR_SKIP = "skip"
ATTR_JOB_ID = "job_id"
ATTR_FORCE = "force"

PREVIEW_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.string,
        vol.Optional(ATTR_NEW_ENTITY_ID): cv.string,
        vol.Optional(ATTR_RENAMES): vol.Schema({cv.string: cv.string}),
        vol.Optional(ATTR_ALREADY_RENAMED, default=False): cv.boolean,
    }
)
APPLY_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_PLAN_ID): cv.string,
        vol.Optional(ATTR_INCLUDE_UNCERTAIN, default=False): cv.boolean,
        vol.Optional(ATTR_SKIP): vol.Schema({cv.string: [cv.positive_int]}),
    }
)
UNDO_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_JOB_ID): cv.string,
        vol.Optional(ATTR_FORCE, default=False): cv.boolean,
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Rename Everywhere from a config entry."""
    manager = RenameManager(hass)
    hass.data[DOMAIN] = manager
    watcher = RenameWatcher(hass, manager)
    manager.watcher = watcher
    await watcher.async_start()
    entry.async_on_unload(watcher.async_stop)

    async def _preview(call: ServiceCall) -> ServiceResponse:
        renames = dict(call.data.get(ATTR_RENAMES) or {})
        if ATTR_ENTITY_ID in call.data or ATTR_NEW_ENTITY_ID in call.data:
            if ATTR_ENTITY_ID not in call.data or ATTR_NEW_ENTITY_ID not in call.data:
                raise ServiceValidationError(
                    translation_domain=DOMAIN, translation_key="both_ids_needed"
                )
            renames[call.data[ATTR_ENTITY_ID]] = call.data[ATTR_NEW_ENTITY_ID]
        if not renames:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_do")
        return await manager.async_preview(renames, already_renamed=call.data[ATTR_ALREADY_RENAMED])

    async def _apply(call: ServiceCall) -> ServiceResponse:
        return await manager.async_apply(
            call.data[ATTR_PLAN_ID],
            include_uncertain=call.data[ATTR_INCLUDE_UNCERTAIN],
            skip=call.data.get(ATTR_SKIP),
        )

    async def _undo(call: ServiceCall) -> ServiceResponse:
        return await manager.async_undo(call.data[ATTR_JOB_ID], force=call.data[ATTR_FORCE])

    async def _history(call: ServiceCall) -> ServiceResponse:
        return await manager.async_history()

    async def _pending(call: ServiceCall) -> ServiceResponse:
        return await watcher.async_pending()

    for name, handler, schema, response in (
        (SERVICE_PREVIEW, _preview, PREVIEW_SCHEMA, SupportsResponse.ONLY),
        (SERVICE_APPLY, _apply, APPLY_SCHEMA, SupportsResponse.OPTIONAL),
        (SERVICE_UNDO, _undo, UNDO_SCHEMA, SupportsResponse.OPTIONAL),
        (SERVICE_HISTORY, _history, vol.Schema({}), SupportsResponse.ONLY),
        (SERVICE_PENDING, _pending, vol.Schema({}), SupportsResponse.ONLY),
    ):
        async_register_admin_service(
            hass, DOMAIN, name, handler, schema=schema, supports_response=response
        )

    # The page needs the frontend. Without it the actions above still work.
    if "frontend" in hass.config.components:
        from .panel import async_register_panel

        await async_register_panel(
            hass, show_in_sidebar=entry.options.get(CONF_SHOW_IN_SIDEBAR, True)
        )
    entry.async_on_unload(entry.add_update_listener(_async_options_changed))
    return True


async def _async_options_changed(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Set the entry up again so the sidebar follows the new setting."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the config entry."""
    for name in SERVICES:
        hass.services.async_remove(DOMAIN, name)
    hass.data.pop(DOMAIN, None)
    if "frontend" in hass.config.components:
        from .panel import async_remove_panel

        async_remove_panel(hass)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Take the open repairs along when the integration is removed."""
    await async_forget(hass)
