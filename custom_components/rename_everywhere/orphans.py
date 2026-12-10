"""Looking for references to entities that no longer exist, and rules for many renames."""

from __future__ import annotations

from typing import Any

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .adapters.files import collect_text_sources
from .adapters.lovelace import async_dashboard_titles, async_load_dashboards
from .adapters.settings import async_load_settings
from .engine.ids import split_entity_id
from .engine.orphans import Orphan, find_orphans
from .engine.pattern import Suggestion, suggest_renames
from .preview import finding_as_dict, tree_finding_as_dict

# Domains that carry entities without being a platform of an integration.
_OTHER_ENTITY_DOMAINS = frozenset(
    {
        "automation",
        "counter",
        "group",
        "input_boolean",
        "input_button",
        "input_datetime",
        "input_number",
        "input_select",
        "input_text",
        "person",
        "schedule",
        "script",
        "sun",
        "timer",
        "zone",
    }
)
MAX_SUGGESTED = 500


def _known_entity_ids(hass: HomeAssistant) -> set[str]:
    return set(er.async_get(hass).entities) | set(hass.states.async_entity_ids())


async def async_find_orphans(hass: HomeAssistant) -> dict[str, Any]:
    """Search the configuration for IDs that belong to no entity. Nothing is changed."""
    known = _known_entity_ids(hass)
    domains = (
        {platform.value for platform in Platform}
        | _OTHER_ENTITY_DOMAINS
        | {split_entity_id(entity_id)[0] for entity_id in known}
    )
    services = hass.services.async_services_internal()

    def _is_action(candidate: str) -> bool:
        domain, name = split_entity_id(candidate)
        return name in services.get(domain, {})

    dashboards, dashboards_readable = await async_load_dashboards(hass)
    settings = await async_load_settings(hass)
    trees = {**dashboards, **{name: setting.data for name, setting in settings.items()}}
    titles = async_dashboard_titles(hass)

    def _work() -> tuple[list[Orphan], list[str]]:
        sources, skipped = collect_text_sources(hass.config.config_dir)
        found = find_orphans(
            sources, trees, domains=domains, exists=known.__contains__, is_action=_is_action
        )
        return found, skipped

    orphans, skipped = await hass.async_add_executor_job(_work)

    def _source(name: str) -> dict[str, Any]:
        if name in settings:
            return {"name": name, "kind": settings[name].kind, "title": settings[name].title}
        if name in dashboards:
            return {"name": name, "kind": "dashboard", "title": titles.get(name, "")}
        return {"name": name, "kind": "file", "title": ""}

    listed: list[dict[str, Any]] = []
    for orphan in orphans:
        sources: dict[str, dict[str, Any]] = {}
        for name, finding in orphan.text_findings:
            source = sources.setdefault(name, {**_source(name), "findings": []})
            source["findings"].append(finding_as_dict(len(source["findings"]), finding))
        for name, finding in orphan.tree_findings:
            source = sources.setdefault(name, {**_source(name), "findings": []})
            source["findings"].append(tree_finding_as_dict(len(source["findings"]), finding))
        listed.append(
            {
                "entity_id": orphan.entity_id,
                "places": orphan.places,
                "sources": list(sources.values()),
            }
        )
    return {
        "orphans": listed,
        "summary": {
            "entities": len(listed),
            "places": sum(orphan.places for orphan in orphans),
        },
        "skipped_files": skipped,
        "dashboards_readable": dashboards_readable,
    }


async def async_suggest(
    hass: HomeAssistant, find: str, replace: str, *, regex: bool, domain: str | None
) -> dict[str, Any]:
    """Work out what a search-and-replace rule makes of the entities. Nothing is changed.

    Raises :class:`~.engine.pattern.PatternError` for a rule that cannot be used.
    """
    entity_ids = list(er.async_get(hass).entities)

    def _work() -> Suggestion:
        return suggest_renames(
            entity_ids, find, replace, regex=regex, domains={domain} if domain else None
        )

    # A regular expression from the user can take its time. Keep it off the event loop.
    suggestion = await hass.async_add_executor_job(_work)
    renames = dict(list(suggestion.renames.items())[:MAX_SUGGESTED])
    return {
        "renames": renames,
        "matches": len(suggestion.renames),
        "truncated": len(suggestion.renames) > len(renames),
        "invalid": [{"entity_id": old, "new": new} for old, new in suggestion.invalid],
    }
