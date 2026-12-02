"""Rename Everywhere: rename entity IDs and update every reference."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_register_admin_service

from .const import DOMAIN
from .preview import async_build_preview

SERVICE_PREVIEW = "preview"
ATTR_ENTITY_ID = "entity_id"
ATTR_NEW_ENTITY_ID = "new_entity_id"
ATTR_RENAMES = "renames"

PREVIEW_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_ENTITY_ID): cv.string,
        vol.Optional(ATTR_NEW_ENTITY_ID): cv.string,
        vol.Optional(ATTR_RENAMES): vol.Schema({cv.string: cv.string}),
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Rename Everywhere from a config entry."""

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
        return await async_build_preview(hass, renames)

    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_PREVIEW,
        _preview,
        schema=PREVIEW_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the config entry."""
    hass.services.async_remove(DOMAIN, SERVICE_PREVIEW)
    return True
