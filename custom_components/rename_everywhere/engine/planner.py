"""Building a rename plan over many files and applying it safely.

A plan is the preview: it lists every place that would change, checks that the new
IDs are allowed, and remembers a fingerprint of every source. Applying a plan
refuses any source that changed since the plan was made.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from .dynamic import find_dynamic_warnings
from .ids import is_valid_entity_id, split_entity_id
from .models import Confidence, DynamicWarning, Finding, TreeFinding
from .rewrite import SourceChangedError, apply_findings, apply_tree_findings
from .scan import scan_text, scan_tree


@dataclass(frozen=True, slots=True)
class TextSource:
    """A text file to search: a YAML file or a template file."""

    name: str
    text: str
    is_yaml: bool = True


@dataclass(frozen=True, slots=True)
class Problem:
    """A reason the requested renames cannot be carried out as given."""

    code: str
    entity_id: str
    detail: str = ""


@dataclass(frozen=True, slots=True)
class TextChange:
    """Everything found in one text source."""

    name: str
    digest: str
    findings: tuple[Finding, ...]
    warnings: tuple[tuple[str, DynamicWarning], ...] = ()
    """Pairs of the entity ID concerned and the place that may build it."""
    action_calls: int = 0
    """Places that call one of the IDs as an action. They stay as they are."""


@dataclass(frozen=True, slots=True)
class TreeChange:
    """Everything found in one piece of parsed data."""

    name: str
    digest: str
    findings: tuple[TreeFinding, ...]
    action_calls: int = 0


@dataclass(frozen=True, slots=True)
class Plan:
    """The preview of a rename."""

    renames: Mapping[str, str]
    problems: tuple[Problem, ...] = ()
    text_changes: tuple[TextChange, ...] = ()
    tree_changes: tuple[TreeChange, ...] = ()
    _by_name: dict[str, TextChange | TreeChange] = field(default_factory=dict, repr=False)

    @property
    def ok(self) -> bool:
        """True if the renames themselves are allowed."""
        return not self.problems

    def count(self, confidence: Confidence | None = None) -> int:
        """Count findings, optionally of one confidence only."""
        findings = [
            finding
            for change in (*self.text_changes, *self.tree_changes)
            for finding in change.findings
        ]
        if confidence is None:
            return len(findings)
        return sum(finding.confidence is confidence for finding in findings)

    @property
    def warning_count(self) -> int:
        """Number of places that may build one of the IDs at run time."""
        return sum(len(change.warnings) for change in self.text_changes)

    @property
    def action_call_count(self) -> int:
        """Number of places that call one of the IDs as an action and stay as they are."""
        return sum(c.action_calls for c in (*self.text_changes, *self.tree_changes))

    def change_for(self, name: str) -> TextChange | TreeChange | None:
        """Return the change recorded for a source, if it has one."""
        return self._by_name.get(name)


def text_digest(text: str) -> str:
    """Fingerprint of a text source."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tree_digest(data: Any) -> str:
    """Fingerprint of parsed data, independent of key order."""
    canonical = json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def check_renames(
    renames: Mapping[str, str],
    known_entity_ids: Collection[str] | None = None,
    *,
    already_renamed: bool = False,
) -> list[Problem]:
    """Check that every rename is allowed.

    ``known_entity_ids`` are the IDs that exist today. With them we can tell whether
    a new ID is already taken. An ID that is itself being renamed away in the same
    plan counts as free, which is what makes swaps and chains possible.

    With ``already_renamed`` the entities carry their new IDs already and only the
    references are left to do. Then the picture is the other way round: the new ID
    has to exist, the old one must be free, and several old IDs may lead to one
    entity, because it may have been renamed more than once.
    """
    problems: list[Problem] = []
    targets: dict[str, str] = {}
    for old, new in renames.items():
        if not is_valid_entity_id(old):
            problems.append(Problem("invalid_old_id", old))
            continue
        if not is_valid_entity_id(new):
            problems.append(Problem("invalid_new_id", old, new))
            continue
        if old == new:
            problems.append(Problem("same_id", old))
            continue
        if split_entity_id(old)[0] != split_entity_id(new)[0]:
            problems.append(Problem("domain_changed", old, new))
            continue
        if new in targets and not already_renamed:
            problems.append(Problem("duplicate_target", old, new))
            continue
        targets[new] = old
        if known_entity_ids is None:
            continue
        if already_renamed:
            if old in known_entity_ids:
                problems.append(Problem("old_id_in_use", old))
            if new not in known_entity_ids:
                problems.append(Problem("target_missing", old, new))
        else:
            if old not in known_entity_ids:
                problems.append(Problem("unknown_entity", old))
            if new in known_entity_ids and new not in renames:
                problems.append(Problem("target_exists", old, new))
    return problems


def build_plan(
    renames: Mapping[str, str],
    texts: Iterable[TextSource] = (),
    trees: Mapping[str, Any] | None = None,
    known_entity_ids: Collection[str] | None = None,
    *,
    already_renamed: bool = False,
) -> Plan:
    """Search every source and return the preview. Nothing is changed."""
    problems = tuple(check_renames(renames, known_entity_ids, already_renamed=already_renamed))
    valid = {
        old: new
        for old, new in renames.items()
        if is_valid_entity_id(old) and is_valid_entity_id(new) and old != new
    }

    text_changes: list[TextChange] = []
    for source in texts:
        calls: list[str] = []
        findings = scan_text(source.text, valid, is_yaml=source.is_yaml, action_calls=calls)
        warnings = tuple(
            (old, warning) for old in valid for warning in find_dynamic_warnings(source.text, old)
        )
        if findings or warnings or calls:
            text_changes.append(
                TextChange(
                    source.name, text_digest(source.text), tuple(findings), warnings, len(calls)
                )
            )

    tree_changes: list[TreeChange] = []
    for name, data in (trees or {}).items():
        calls = []
        findings = scan_tree(data, valid, action_calls=calls)
        if findings or calls:
            tree_changes.append(TreeChange(name, tree_digest(data), tuple(findings), len(calls)))

    by_name: dict[str, TextChange | TreeChange] = {c.name: c for c in text_changes}
    by_name.update({c.name: c for c in tree_changes})
    return Plan(dict(renames), problems, tuple(text_changes), tuple(tree_changes), by_name)


def select(
    findings: Iterable[Finding | TreeFinding],
    *,
    include_uncertain: bool = False,
    skip: Collection[tuple[Any, ...]] = (),
) -> list[Any]:
    """Pick the findings to apply.

    Uncertain findings are left out unless asked for. ``skip`` holds the keys of
    findings the user unticked; see :func:`finding_key`.
    """
    return [
        finding
        for finding in findings
        if (include_uncertain or finding.confidence is not Confidence.UNCERTAIN)
        and finding_key(finding) not in skip
    ]


def finding_key(finding: Finding | TreeFinding) -> tuple[Any, ...]:
    """A stable key for one finding within its source."""
    if isinstance(finding, TreeFinding):
        return (*finding.path, finding.in_key, finding.start)
    return (finding.start,)


def apply_text_change(
    change: TextChange,
    text: str,
    *,
    include_uncertain: bool = False,
    skip: Collection[tuple[Any, ...]] = (),
) -> str:
    """Return the new text for one source, refusing a source that changed."""
    if text_digest(text) != change.digest:
        raise SourceChangedError(f"{change.name} changed since the plan was made")
    return apply_findings(
        text, select(change.findings, include_uncertain=include_uncertain, skip=skip)
    )


def apply_tree_change(
    change: TreeChange,
    data: Any,
    *,
    include_uncertain: bool = False,
    skip: Collection[tuple[Any, ...]] = (),
) -> Any:
    """Return the new data for one source, refusing a source that changed."""
    if tree_digest(data) != change.digest:
        raise SourceChangedError(f"{change.name} changed since the plan was made")
    return apply_tree_findings(
        data, select(change.findings, include_uncertain=include_uncertain, skip=skip)
    )
