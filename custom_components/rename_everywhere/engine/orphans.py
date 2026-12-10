"""Finding references to entities that do not exist.

The search for a rename looks for IDs it was given. Here nothing is given: every
text is searched for anything shaped like an entity ID, and what does not exist is
reported. That invites false alarms, because much of a configuration looks like an
entity ID without being one: action names, file names, attributes of a template
variable. So this errs on the quiet side. A place is reported only where an
entity ID is clearly meant: as a whole value, in a list of IDs, as a key, or
written out in quotes or after ``states.`` inside a template.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from .ids import is_valid_entity_id, split_entity_id
from .models import Confidence, Finding, TreeFinding
from .planner import TextSource
from .scan import scan_text, scan_tree

# Object IDs that are file endings or attributes of a state object, as in
# ``scene.yaml`` or ``light.entity_id`` for a template variable named ``light``.
_NOT_OBJECT_IDS = frozenset(
    {
        "attributes",
        "context",
        "css",
        "db",
        "domain",
        "entity_id",
        "gif",
        "html",
        "jinja",
        "jpeg",
        "jpg",
        "js",
        "json",
        "last_changed",
        "last_reported",
        "last_updated",
        "log",
        "md",
        "mp3",
        "mp4",
        "name",
        "object_id",
        "png",
        "py",
        "state",
        "state_with_unit",
        "svg",
        "txt",
        "wav",
        "yaml",
        "yml",
    }
)
# Names of events that share their first part with an entity domain.
_NOT_ENTITY_IDS = frozenset(
    {
        "timer.cancelled",
        "timer.changed",
        "timer.finished",
        "timer.paused",
        "timer.restarted",
        "timer.started",
    }
)
# Under these keys a whole value names something, it does not point at an entity.
# ``trigger: zone.left`` and ``condition: light.is_on`` name a kind of trigger or
# condition, in the way an action is named.
_NAMING_KEYS = frozenset(
    {
        "alias",
        "condition",
        "default_entity_id",
        "description",
        "event_type",
        "friendly_name",
        "id",
        "name",
        "platform",
        "title",
        "trigger",
        "unique_id",
    }
)
_STATES_PREFIX = "states."


@dataclass(frozen=True, slots=True)
class Orphan:
    """An entity ID that is used somewhere and belongs to no entity."""

    entity_id: str
    text_findings: tuple[tuple[str, Finding], ...]
    """Pairs of source name and place, for files."""
    tree_findings: tuple[tuple[str, TreeFinding], ...]
    """The same for dashboards and settings."""

    @property
    def places(self) -> int:
        return len(self.text_findings) + len(self.tree_findings)


def _strings(data: Any) -> Iterable[str]:
    stack = [data]
    while stack:
        node = stack.pop()
        if isinstance(node, str):
            yield node
        elif isinstance(node, Mapping):
            stack.extend(key for key in node if isinstance(key, str))
            stack.extend(node.values())
        elif isinstance(node, (list, tuple)):
            stack.extend(node)


def _written_out(text: str, start: int, end: int) -> bool:
    """Tell whether an ID inside other text is spelled out as one.

    That is the case in quotes, ``'light.kitchen'``, and after ``states.``.
    """
    before = text[start - 1] if start else ""
    after = text[end] if end < len(text) else ""
    if before in "'\"" and after == before:
        return True
    return text[max(0, start - len(_STATES_PREFIX)) : start] == _STATES_PREFIX


def _last_key(path: tuple[str | int, ...]) -> str | None:
    return next((step for step in reversed(path) if isinstance(step, str)), None)


def find_orphans(
    texts: Iterable[TextSource],
    trees: Mapping[str, Any],
    *,
    domains: Collection[str],
    exists: Callable[[str], bool],
    is_action: Callable[[str], bool],
) -> list[Orphan]:
    """Return every ID that is used as an entity and does not exist.

    ``domains`` are the entity domains to look for, ``exists`` tells whether an ID
    belongs to an entity, and ``is_action`` whether it is the name of an action,
    such as ``light.turn_on``.
    """
    texts = list(texts)
    if not domains:
        return []
    alternatives = "|".join(sorted(map(re.escape, domains), key=len, reverse=True))
    shape = re.compile(rf"(?<![A-Za-z0-9_])(?:{alternatives})\.[a-z0-9_]+(?![A-Za-z0-9_])")

    seen: set[str] = set()
    for source in texts:
        seen.update(shape.findall(source.text))
    for data in trees.values():
        for value in _strings(data):
            seen.update(shape.findall(value))
    candidates = {
        candidate: candidate
        for candidate in seen
        if is_valid_entity_id(candidate)
        and candidate not in _NOT_ENTITY_IDS
        and split_entity_id(candidate)[1] not in _NOT_OBJECT_IDS
        and not exists(candidate)
        and not is_action(candidate)
    }
    if not candidates:
        return []

    in_texts: dict[str, list[tuple[str, Finding]]] = {}
    for source in texts:
        for finding in scan_text(source.text, candidates, is_yaml=source.is_yaml):
            certain = finding.confidence is Confidence.CERTAIN
            if certain and finding.where == "value" and finding.key in _NAMING_KEYS:
                continue
            likely = finding.confidence is Confidence.LIKELY
            if certain or (likely and _written_out(source.text, finding.start, finding.end)):
                in_texts.setdefault(finding.old, []).append((source.name, finding))

    in_trees: dict[str, list[tuple[str, TreeFinding]]] = {}
    for name, data in trees.items():
        for finding in scan_tree(data, candidates):
            certain = finding.confidence is Confidence.CERTAIN
            if certain and not finding.in_key and _last_key(finding.path) in _NAMING_KEYS:
                continue
            likely = finding.confidence is Confidence.LIKELY
            end = finding.offset + len(finding.old)
            if certain or (likely and _written_out(finding.snippet, finding.offset, end)):
                in_trees.setdefault(finding.old, []).append((name, finding))

    return [
        Orphan(entity_id, tuple(in_texts.get(entity_id, ())), tuple(in_trees.get(entity_id, ())))
        for entity_id in sorted(set(in_texts) | set(in_trees))
    ]
