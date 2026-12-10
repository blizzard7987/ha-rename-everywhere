"""Data the engine hands back."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Confidence(StrEnum):
    """How sure we are that a match is a real reference to the entity."""

    CERTAIN = "certain"
    """The whole value is the ID, or it stands in a list of IDs."""

    LIKELY = "likely"
    """The ID stands inside a template, a script snippet or other text."""

    UNCERTAIN = "uncertain"
    """A comment, or a file we could not parse. Left alone unless asked for."""


@dataclass(frozen=True, slots=True)
class Finding:
    """One place in a text file where an entity ID stands."""

    start: int
    end: int
    line: int
    column: int
    old: str
    new: str
    confidence: Confidence
    where: str
    """``value``, ``key``, ``text`` or ``comment``."""
    snippet: str
    """The line the match is on, for display."""
    offset: int = 0
    """Where the match starts inside ``snippet``."""
    key: str | None = None
    """The YAML key the value belongs to, where that is known."""


@dataclass(frozen=True, slots=True)
class TreeFinding:
    """One place in parsed data (a stored dashboard, helper options)."""

    path: tuple[str | int, ...]
    """Keys and list indexes leading to the string."""
    in_key: bool
    """True if the ID is a mapping key at ``path`` rather than a value."""
    start: int
    end: int
    old: str
    new: str
    confidence: Confidence
    snippet: str
    offset: int = 0
    """Where the match starts inside ``snippet``."""


@dataclass(frozen=True, slots=True)
class DynamicWarning:
    """A place that may build or select the entity ID while it runs.

    These cannot be rewritten safely. They are shown so the user can check them.
    """

    line: int
    column: int
    kind: str
    """``prefix``, ``suffix`` or ``pattern``."""
    snippet: str
