"""Building the preview of a rename from the running Home Assistant."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .adapters.files import collect_text_sources
from .adapters.lovelace import async_load_dashboards
from .engine.models import Confidence, Finding, TreeFinding
from .engine.planner import Plan, Problem, build_plan


async def async_build_preview(hass: HomeAssistant, renames: Mapping[str, str]) -> dict[str, Any]:
    """Search the configuration and return the preview as plain data.

    Nothing is changed. Reading files and searching runs in an executor.
    """
    registry = er.async_get(hass)
    in_registry = set(registry.entities)
    known = in_registry | set(hass.states.async_entity_ids())

    dashboards, dashboards_readable = await async_load_dashboards(hass)

    def _work() -> tuple[Plan, list[str]]:
        sources, skipped = collect_text_sources(hass.config.config_dir)
        return build_plan(renames, sources, dashboards, known), skipped

    plan, skipped = await hass.async_add_executor_job(_work)

    problems = list(plan.problems)
    # Entities defined in YAML without a unique ID exist as a state but cannot be
    # renamed through the registry.
    problems.extend(
        Problem("not_in_registry", old)
        for old in renames
        if old in known and old not in in_registry
    )
    return _as_response(plan, problems, skipped, dashboards_readable)


def _as_response(
    plan: Plan, problems: list[Problem], skipped: list[str], dashboards_readable: bool
) -> dict[str, Any]:
    sources: list[dict[str, Any]] = []
    for change in plan.text_changes:
        sources.append(
            {
                "name": change.name,
                "kind": "file",
                "findings": [_finding(f) for f in change.findings],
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
                "findings": [_tree_finding(f) for f in change.findings],
                "warnings": [],
            }
        )
    return {
        "ok": not problems,
        "renames": dict(plan.renames),
        "problems": [
            {"code": p.code, "entity_id": p.entity_id, "detail": p.detail} for p in problems
        ],
        "summary": {
            "places": plan.count(),
            "certain": plan.count(Confidence.CERTAIN),
            "likely": plan.count(Confidence.LIKELY),
            "uncertain": plan.count(Confidence.UNCERTAIN),
            "warnings": plan.warning_count,
            "sources": len(sources),
        },
        "sources": sources,
        "skipped_files": skipped,
        "dashboards_readable": dashboards_readable,
    }


def _finding(finding: Finding) -> dict[str, Any]:
    return {
        "line": finding.line,
        "column": finding.column,
        "old": finding.old,
        "new": finding.new,
        "confidence": finding.confidence.value,
        "where": finding.where,
        "snippet": finding.snippet,
    }


def _tree_finding(finding: TreeFinding) -> dict[str, Any]:
    return {
        "path": [str(step) for step in finding.path],
        "in_key": finding.in_key,
        "old": finding.old,
        "new": finding.new,
        "confidence": finding.confidence.value,
        "snippet": finding.snippet,
    }
