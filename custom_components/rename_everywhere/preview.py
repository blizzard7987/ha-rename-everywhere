"""Building the preview of a rename from the running Home Assistant."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .adapters.files import collect_text_sources
from .adapters.lovelace import async_dashboard_titles, async_load_dashboards
from .adapters.settings import Notice, async_find_notices, async_load_settings
from .engine.ids import is_valid_entity_id
from .engine.models import Confidence, Finding, TreeFinding
from .engine.planner import Plan, Problem, build_plan


@dataclass(frozen=True, slots=True)
class Preview:
    """A plan together with what we learned while collecting the sources."""

    plan: Plan
    problems: tuple[Problem, ...]
    skipped_files: tuple[str, ...]
    dashboards_readable: bool
    already_renamed: bool = False
    """The entities carry their new IDs already, only the references are left."""
    settings: Mapping[str, tuple[str, str]] = field(default_factory=dict)
    """Kind and title of every helper, energy or person source in the plan."""
    dashboard_titles: Mapping[str, str] = field(default_factory=dict)
    notices: tuple[Notice, ...] = ()
    """Settings of other integrations that hold an old ID. They stay as they are."""


async def async_collect(
    hass: HomeAssistant, renames: Mapping[str, str], *, already_renamed: bool = False
) -> Preview:
    """Search the configuration. Nothing is changed.

    Reading files and searching runs in an executor. With ``already_renamed`` the
    renames have happened in the registry and only the references are looked for.
    """
    registry = er.async_get(hass)
    in_registry = set(registry.entities)
    known = in_registry | set(hass.states.async_entity_ids())

    dashboards, dashboards_readable = await async_load_dashboards(hass)
    settings = await async_load_settings(hass)
    trees = {**dashboards, **{name: setting.data for name, setting in settings.items()}}
    searchable = {
        old: new
        for old, new in renames.items()
        if is_valid_entity_id(old) and is_valid_entity_id(new) and old != new
    }
    notices = await async_find_notices(hass, searchable)

    def _work() -> tuple[Plan, list[str]]:
        sources, skipped = collect_text_sources(hass.config.config_dir)
        plan = build_plan(renames, sources, trees, known, already_renamed=already_renamed)
        return plan, skipped

    plan, skipped = await hass.async_add_executor_job(_work)

    problems = list(plan.problems)
    # Entities defined in YAML without a unique ID exist as a state but cannot be
    # renamed through the registry.
    if not already_renamed:
        problems.extend(
            Problem("not_in_registry", old)
            for old in renames
            if old in known and old not in in_registry
        )
    return Preview(
        plan,
        tuple(problems),
        tuple(skipped),
        dashboards_readable,
        already_renamed,
        settings={
            change.name: (settings[change.name].kind, settings[change.name].title)
            for change in plan.tree_changes
            if change.name in settings
        },
        notices=tuple(notices),
        dashboard_titles=async_dashboard_titles(hass),
    )


def as_response(preview: Preview, plan_id: str | None = None) -> dict[str, Any]:
    """Turn a preview into plain data for the action response and the panel.

    Every finding carries its ``index`` within its source. The apply action takes
    these indexes to leave single places untouched.
    """
    plan = preview.plan
    sources: list[dict[str, Any]] = []
    for change in plan.text_changes:
        sources.append(
            {
                "name": change.name,
                "kind": "file",
                "title": "",
                "action_calls": change.action_calls,
                "findings": [finding_as_dict(i, f) for i, f in enumerate(change.findings)],
                "warnings": [
                    {
                        "entity_id": entity_id,
                        "line": warning.line,
                        "kind": warning.kind,
                        "snippet": warning.snippet,
                    }
                    for entity_id, warning in change.warnings
                ],
            }
        )
    for change in plan.tree_changes:
        kind, title = preview.settings.get(
            change.name, ("dashboard", preview.dashboard_titles.get(change.name, ""))
        )
        sources.append(
            {
                "name": change.name,
                "kind": kind,
                "title": title,
                "action_calls": change.action_calls,
                "findings": [tree_finding_as_dict(i, f) for i, f in enumerate(change.findings)],
                "warnings": [],
            }
        )
    return {
        "plan_id": plan_id,
        "ok": not preview.problems,
        "already_renamed": preview.already_renamed,
        "renames": dict(plan.renames),
        "problems": [
            {"code": p.code, "entity_id": p.entity_id, "detail": p.detail} for p in preview.problems
        ],
        "summary": {
            "places": plan.count(),
            "certain": plan.count(Confidence.CERTAIN),
            "likely": plan.count(Confidence.LIKELY),
            "uncertain": plan.count(Confidence.UNCERTAIN),
            "warnings": plan.warning_count,
            "action_calls": plan.action_call_count,
            "sources": len(sources),
            "notices": len(preview.notices),
        },
        "sources": sources,
        "notices": [notice_as_dict(notice) for notice in preview.notices],
        "skipped_files": list(preview.skipped_files),
        "dashboards_readable": preview.dashboards_readable,
    }


def notice_as_dict(notice: Notice) -> dict[str, Any]:
    """Turn a notice about another integration into plain data."""
    return {
        "kind": notice.kind,
        "domain": notice.domain,
        "integration": notice.integration,
        "title": notice.title,
        "entity_ids": list(notice.entity_ids),
        "places": notice.places,
    }


def finding_as_dict(index: int, finding: Finding) -> dict[str, Any]:
    return {
        "index": index,
        "line": finding.line,
        "column": finding.column,
        "old": finding.old,
        "new": finding.new,
        "confidence": finding.confidence.value,
        "where": finding.where,
        "snippet": finding.snippet,
        "offset": finding.offset,
    }


def tree_finding_as_dict(index: int, finding: TreeFinding) -> dict[str, Any]:
    return {
        "index": index,
        "path": [str(step) for step in finding.path],
        "in_key": finding.in_key,
        "old": finding.old,
        "new": finding.new,
        "confidence": finding.confidence.value,
        "snippet": finding.snippet,
        "offset": finding.offset,
    }
