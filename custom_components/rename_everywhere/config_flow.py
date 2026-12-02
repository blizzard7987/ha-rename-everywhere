"""Config flow for Rename Everywhere."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN


class RenameEverywhereConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the single Rename Everywhere entry."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Create the entry once the user confirms."""
        if user_input is not None:
            return self.async_create_entry(title="Rename Everywhere", data={})
        return self.async_show_form(step_id="user")
