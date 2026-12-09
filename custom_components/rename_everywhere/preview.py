"""Building the preview of a rename from the running Home Assistant."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .adapters.files import collect_text_sources
from .adapters.lovelace import async_load_dashboards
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

    def _work() -> tuple[Plan, list[str]]:
        sources, skipped = collect_text_sources(hass.config.config_dir)
        plan = build_plan(renames, sources, dashboards, known, already_renamed=already_renamed)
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
    return Preview(plan, tuple(problems), tuple(skipped), dashboards_readable, already_renamed)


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
                "action_calls": change.action_calls,
                "findings": [_finding(i, f) for i, f in enumerate(change.findings)],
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
        sources.append(
            {
                "name": change.name,
                "kind": "dashboard",
                "action_calls": change.action_calls,
                "findings": [_tree_finding(i, f) for i, f in enumerate(change.findings)],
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
        },
        "sources": sources,
        "skipped_files": list(preview.skipped_files),
        "dashboards_readable": preview.dashboards_readable,
    }


def _finding(index: int, finding: Finding) -> dict[str, Any]:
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


def _tree_finding(index: int, finding: TreeFinding) -> dict[str, Any]:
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
