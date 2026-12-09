"""Applying findings."""

from __future__ import annotations

import copy
from collections import defaultdict
from collections.abc import Iterable
from typing import Any

from .models import Finding, TreeFinding


class SourceChangedError(ValueError):
    """The text no longer matches what was scanned."""


def _replace_spans(text: str, spans: list[tuple[int, int, str, str]]) -> str:
    """Replace ``(start, end, old, new)`` spans, checking each one first."""
    spans = sorted(spans)
    previous_end = 0
    parts: list[str] = []
    for start, end, old, new in spans:
        if start < previous_end:
            raise ValueError(f"overlapping findings at position {start}")
        if text[start:end] != old:
            raise SourceChangedError(f"expected {old!r} at position {start}")
        parts.append(text[previous_end:start])
        parts.append(new)
        previous_end = end
    parts.append(text[previous_end:])
    return "".join(parts)


def apply_findings(text: str, findings: Iterable[Finding]) -> str:
    """Return ``text`` with the given findings replaced.

    Only the matched characters change. All findings are replaced in one pass over
    the original text, so swapping two IDs needs no temporary name.
    """
    return _replace_spans(text, [(f.start, f.end, f.old, f.new) for f in findings])


def apply_tree_findings(data: Any, findings: Iterable[TreeFinding]) -> Any:
    """Return a deep copy of ``data`` with the given findings replaced."""
    result = copy.deepcopy(data)
    by_target: dict[tuple[tuple[str | int, ...], bool], list[TreeFinding]] = defaultdict(list)
    for finding in findings:
        by_target[(finding.path, finding.in_key)].append(finding)

    # Values first, then keys from the deepest path up, so renamed keys never
    # invalidate a path that is still to be visited.
    value_targets = [t for t in by_target if not t[1]]
    key_targets = sorted((t for t in by_target if t[1]), key=lambda t: len(t[0]), reverse=True)

    for path, in_key in value_targets:
        parent = _resolve(result, path[:-1])
        spans = [(f.start, f.end, f.old, f.new) for f in by_target[(path, in_key)]]
        parent[path[-1]] = _replace_spans(parent[path[-1]], spans)

    for path, in_key in key_targets:
        parent = _resolve(result, path[:-1])
        old_key = path[-1]
        spans = [(f.start, f.end, f.old, f.new) for f in by_target[(path, in_key)]]
        new_key = _replace_spans(str(old_key), spans)
        if new_key in parent and new_key != old_key:
            raise ValueError(f"key {new_key!r} already exists")
        # Rebuild the mapping so the renamed key keeps its place.
        items = [(new_key if k == old_key else k, v) for k, v in parent.items()]
        parent.clear()
        parent.update(items)
    return result


def settle_tree_findings(before: Any, current: Any, findings: Iterable[TreeFinding]) -> Any | None:
    """Carry out findings on data that someone else may have updated meanwhile.

    ``before`` is the data the findings were made on, ``current`` is what is there
    now. Home Assistant follows a rename in some settings by itself, so a place may
    read as it should already. Such a place is left alone. Every other one is set
    to what the findings make of it, whatever it holds now, which also covers an ID
    that was parked on a temporary name while two entities swapped theirs.

    Returns the new data, or None if nothing is left to do.
    """
    findings = list(findings)
    values = [finding for finding in findings if not finding.in_key]
    target = apply_tree_findings(before, values)
    result = copy.deepcopy(current)
    changed = False
    for path in dict.fromkeys(finding.path for finding in values):
        wanted = _resolve(target, path)
        parent = _resolve(result, path[:-1])
        if parent[path[-1]] != wanted:
            parent[path[-1]] = wanted
            changed = True
    keys = [
        finding
        for finding in findings
        if finding.in_key and finding.path[-1] in _resolve(result, finding.path[:-1])
    ]
    if keys:
        result = apply_tree_findings(result, keys)
        changed = True
    return result if changed else None


def _resolve(data: Any, path: tuple[str | int, ...]) -> Any:
    node = data
    for step in path:
        node = node[step]
    return node
