"""Finding entity IDs in text files and in parsed data."""

from __future__ import annotations

import bisect
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import yaml

from .ids import build_pattern, is_valid_entity_id, iter_matches
from .models import Confidence, Finding, TreeFinding

# Under these keys a value shaped like an ID names an action, not an entity.
_ACTION_KEYS = frozenset({"action", "service", "perform_action"})

_JINJA_COMMENT = re.compile(r"\{#.*?#\}", re.DOTALL)


@dataclass(frozen=True, slots=True)
class _Scalar:
    start: int
    end: int
    value: str
    is_key: bool
    key: str | None


def _yaml_scalars(text: str) -> list[_Scalar] | None:
    """Return every scalar of a YAML text with its position, or None if unparsable.

    The text is only composed, never constructed, so custom tags such as
    ``!include`` and ``!secret`` need no special handling and nothing is executed.
    """
    try:
        documents = list(yaml.compose_all(text, Loader=yaml.SafeLoader))
    except yaml.YAMLError:
        return None

    scalars: list[_Scalar] = []
    seen: set[int] = set()
    stack: list[tuple[yaml.Node, bool, str | None]] = [
        (doc, False, None) for doc in documents if doc
    ]
    while stack:
        node, is_key, key = stack.pop()
        if isinstance(node, yaml.ScalarNode):
            scalars.append(
                _Scalar(node.start_mark.index, node.end_mark.index, node.value, is_key, key)
            )
            continue
        if id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key_node, value_node in node.value:
                stack.append((key_node, True, None))
                child_key = key_node.value if isinstance(key_node, yaml.ScalarNode) else None
                stack.append((value_node, False, child_key))
        elif isinstance(node, yaml.SequenceNode):
            stack.extend((item, False, key) for item in node.value)
    scalars.sort(key=lambda s: s.start)
    return scalars


def _is_id_list(value: str, entity_id: str) -> bool:
    """Return True for ``light.a, light.b`` style values that contain the ID."""
    parts = [part.strip() for part in value.split(",")]
    return len(parts) > 1 and entity_id in parts and all(is_valid_entity_id(p) for p in parts)


def _classify(value: str, entity_id: str, key: str | None, is_key: bool) -> Confidence | None:
    """Classify an ID found inside a string value. None means: not a reference."""
    whole = value.strip() == entity_id
    if whole and not is_key and key in _ACTION_KEYS:
        return None
    if whole or _is_id_list(value, entity_id):
        return Confidence.CERTAIN
    return Confidence.LIKELY


def scan_text(
    text: str,
    renames: Mapping[str, str],
    *,
    is_yaml: bool = True,
    action_calls: list[str] | None = None,
) -> list[Finding]:
    """Find every reference to the IDs in ``renames`` in one text file.

    Positions refer to ``text`` as given, so findings can be applied without the
    file ever being re-serialised. Comments, quoting and line endings stay as they are.

    A place that calls one of the IDs as an action is not a finding, because the
    action keeps its name when the entity is renamed. If ``action_calls`` is given,
    the ID of every such place is added to it, so the user can be told about them.
    """
    if not renames:
        return []
    pattern = build_pattern(renames)
    scalars = _yaml_scalars(text) if is_yaml else None
    starts = [s.start for s in scalars] if scalars else []
    comments = [m.span() for m in _JINJA_COMMENT.finditer(text)] if not is_yaml else []

    line_starts = [0, *(m.end() for m in re.finditer(r"\n", text))]
    findings: list[Finding] = []
    for start, end, doubtful in iter_matches(pattern, text):
        old = text[start:end]
        where = "text"
        key: str | None = None
        confidence: Confidence | None = Confidence.LIKELY

        if is_yaml and scalars is None:
            confidence, where = Confidence.UNCERTAIN, "text"
        elif is_yaml:
            index = bisect.bisect_right(starts, start) - 1
            scalar = scalars[index] if index >= 0 and scalars[index].end >= end else None
            if scalar is None:
                confidence, where = Confidence.UNCERTAIN, "comment"
            else:
                confidence = _classify(scalar.value, old, scalar.key, scalar.is_key)
                key = scalar.key
                if confidence is Confidence.CERTAIN:
                    where = "key" if scalar.is_key else "value"
        elif any(c_start <= start and end <= c_end for c_start, c_end in comments):
            confidence, where = Confidence.UNCERTAIN, "comment"

        if confidence is None:
            if action_calls is not None:
                action_calls.append(old)
            continue
        if doubtful and confidence is not Confidence.UNCERTAIN:
            confidence = Confidence.UNCERTAIN

        line = bisect.bisect_right(line_starts, start) - 1
        line_end = text.find("\n", start)
        snippet = text[line_starts[line] : line_end if line_end != -1 else len(text)].rstrip("\r")
        indent = len(snippet) - len(snippet.lstrip())
        findings.append(
            Finding(
                start=start,
                end=end,
                line=line + 1,
                column=start - line_starts[line] + 1,
                old=old,
                new=renames[old],
                confidence=confidence,
                where=where,
                snippet=snippet.strip(),
                offset=start - line_starts[line] - indent,
                key=key,
            )
        )
    return findings


def scan_tree(
    data: Any, renames: Mapping[str, str], *, action_calls: list[str] | None = None
) -> list[TreeFinding]:
    """Find every reference in parsed data such as a stored dashboard.

    Mapping keys are checked too: a dashboard or a helper may use an ID as a key.
    ``action_calls`` works as in :func:`scan_text`.
    """
    if not renames:
        return []
    pattern = build_pattern(renames)
    findings: list[TreeFinding] = []

    def _in_string(value: str, path: tuple[str | int, ...], key: str | None, in_key: bool) -> None:
        for start, end, doubtful in iter_matches(pattern, value):
            old = value[start:end]
            confidence = _classify(value, old, key, in_key)
            if confidence is None:
                if action_calls is not None:
                    action_calls.append(old)
                continue
            if doubtful:
                confidence = Confidence.UNCERTAIN
            cut = 0 if len(value) <= 160 else max(0, start - 60)
            findings.append(
                TreeFinding(
                    path=path,
                    in_key=in_key,
                    start=start,
                    end=end,
                    old=old,
                    new=renames[old],
                    confidence=confidence,
                    snippet=value if len(value) <= 160 else value[cut : end + 60],
                    offset=start - cut,
                )
            )

    stack: list[tuple[Any, tuple[str | int, ...], str | None]] = [(data, (), None)]
    while stack:
        node, path, key = stack.pop()
        if isinstance(node, str):
            _in_string(node, path, key, False)
        elif isinstance(node, Mapping):
            for child_key, child in node.items():
                if isinstance(child_key, str):
                    _in_string(child_key, (*path, child_key), None, True)
                stack.append(
                    (child, (*path, child_key), child_key if isinstance(child_key, str) else None)
                )
        elif isinstance(node, (list, tuple)):
            stack.extend((child, (*path, index), key) for index, child in enumerate(node))
    findings.sort(key=lambda f: (tuple(str(p) for p in f.path), f.in_key, f.start))
    return findings
