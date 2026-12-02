"""Config flow for Rename Everywhere."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback

from .const import CONF_SHOW_IN_SIDEBAR, DOMAIN, PANEL_URL


class RenameEverywhereConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the single Rename Everywhere entry."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Create the entry once the user confirms."""
        if user_input is not None:
            return self.async_create_entry(title="Rename Everywhere", data={})
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> RenameEverywhereOptionsFlow:
        """Return the flow behind the Configure button."""
        return RenameEverywhereOptionsFlow()


class RenameEverywhereOptionsFlow(OptionsFlow):
    """Choose whether the page has an entry in the sidebar."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the one setting and store it."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        shown = self.config_entry.options.get(CONF_SHOW_IN_SIDEBAR, True)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({vol.Required(CONF_SHOW_IN_SIDEBAR, default=shown): bool}),
            description_placeholders={"page": PANEL_URL},
        )
