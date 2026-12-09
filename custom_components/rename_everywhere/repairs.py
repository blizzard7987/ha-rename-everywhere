"""The repair shown after an entity was renamed elsewhere.

The dialog says what was renamed and how many places still use an old ID, and
updates them on submit. It runs the same steps as the page: backup, files,
configuration check, dashboards, reload.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import data_entry_flow
from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN, PANEL_URL

MAX_LISTED = 12


class FollowUpRepairFlow(RepairsFlow):
    """Update the places that still use the old ID of a renamed entity."""

    def __init__(self, batch_id: str) -> None:
        self._batch_id = batch_id
        self._plan_id: str | None = None

    async def async_step_init(
        self, user_input: dict[str, str] | None = None
    ) -> data_entry_flow.FlowResult:
        """Go straight to the summary."""
        return await self._async_confirm(None)

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> data_entry_flow.FlowResult:
        """Show what would change and, once confirmed, change it."""
        return await self._async_confirm(user_input)

    async def async_step_confirm_partial(
        self, user_input: dict[str, str] | None = None
    ) -> data_entry_flow.FlowResult:
        """The same, with a word about the places that are left for the user."""
        return await self._async_confirm(user_input)

    async def _async_confirm(self, user_input: dict[str, str] | None) -> data_entry_flow.FlowResult:
        manager = self.hass.data.get(DOMAIN)
        watcher = manager.watcher if manager is not None else None
        if watcher is None:
            return self.async_abort(reason="not_loaded")

        if user_input is not None and self._plan_id is not None:
            try:
                await manager.async_apply(self._plan_id)
            except HomeAssistantError as err:
                return self.async_abort(
                    reason="failed", description_placeholders={"error": str(err)}
                )
            return self.async_create_entry(data={})

        renames = watcher.async_batch_renames(self._batch_id)
        response = await manager.async_preview(renames, already_renamed=True) if renames else None
        summary = response["summary"] if response else {}
        places = summary.get("certain", 0) + summary.get("likely", 0)
        if response is None or not response["ok"] or not places:
            # Someone was quicker: edited by hand, renamed back, or the ID is in use again.
            await watcher.async_scan()
            return self.async_abort(reason="nothing_left")

        self._plan_id = response["plan_id"]
        left = summary["uncertain"] or summary["warnings"] or summary["notices"]
        return self.async_show_form(
            step_id="confirm_partial" if left else "confirm",
            data_schema=vol.Schema({}),
            description_placeholders=_placeholders(response, places, self.hass.config.language),
        )


# The dialog text comes from the translations, the names of the places in it
# are built here.
_WORDS = {
    "en": {
        "dashboard": "dashboard “{title}”",
        "dashboard_default": "the default dashboard",
        "helper": "helper “{title}”",
        "energy": "the energy settings",
        "person": "person “{title}”",
    },
    "de": {
        "dashboard": "Dashboard „{title}“",
        "dashboard_default": "Standard-Dashboard",
        "helper": "Helfer „{title}“",
        "energy": "Energie-Einstellungen",
        "person": "Person „{title}“",
    },
}


def _source_label(source: dict[str, Any], language: str) -> str:
    """Name a place the way a reader of the dialog knows it."""
    kind, title = source["kind"], source.get("title") or ""
    if kind == "file":
        return f"`{source['name']}`"
    words = _WORDS.get(language.split("-")[0].lower(), _WORDS["en"])
    if kind == "dashboard" and not title:
        return words["dashboard_default"]
    return words.get(kind, "{title}").format(title=title)


def _placeholders(response: dict[str, Any], places: int, language: str) -> dict[str, str]:
    """Numbers and lists for the dialog text."""
    per_rename: dict[str, int] = {}
    sources: list[str] = []
    for source in response["sources"]:
        found = [f for f in source["findings"] if f["confidence"] != "uncertain"]
        if found:
            sources.append(_source_label(source, language))
        for finding in found:
            per_rename[finding["old"]] = per_rename.get(finding["old"], 0) + 1

    lines = [
        f"- `{old}` → `{new}` ({per_rename[old]})"
        for old, new in response["renames"].items()
        if old in per_rename
    ]
    if len(lines) > MAX_LISTED:
        lines = [*lines[:MAX_LISTED], f"- … (+{len(lines) - MAX_LISTED})"]
    listed = sources[:MAX_LISTED]
    if len(sources) > MAX_LISTED:
        listed.append(f"… (+{len(sources) - MAX_LISTED})")

    summary = response["summary"]
    return {
        "renames": "\n".join(lines),
        "places": str(places),
        "sources": ", ".join(listed),
        "uncertain": str(summary["uncertain"]),
        "warnings": str(summary["warnings"]),
        "notices": str(summary["notices"]),
        "page": PANEL_URL,
    }


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, str | int | float | None] | None
) -> RepairsFlow:
    """Create the dialog for one of our repairs."""
    batch_id = str((data or {}).get("batch") or issue_id)
    return FollowUpRepairFlow(batch_id)
