"""Recognising entity IDs in text."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator

# Same shape Home Assistant accepts: lower-case letters, digits and underscores on
# both sides of one dot, no leading, trailing or double underscores.
_VALID = re.compile(r"^(?!.+__)(?!_)[\da-z_]+(?<!_)\.(?!_)[\da-z_]+(?<!_)$")

_WORD = "A-Za-z0-9_"
_STATES_PREFIX = "states."


def is_valid_entity_id(value: str) -> bool:
    """Return True if the value is a well-formed entity ID."""
    return bool(_VALID.match(value))


def split_entity_id(entity_id: str) -> tuple[str, str]:
    """Split an entity ID into domain and object ID."""
    domain, _, object_id = entity_id.partition(".")
    return domain, object_id


def build_pattern(entity_ids: Iterable[str]) -> re.Pattern[str]:
    """Build one pattern that finds any of the given IDs as a whole word.

    Longer IDs come first so that ``sensor.temp_2`` is never read as ``sensor.temp``.
    """
    ordered = sorted(set(entity_ids), key=len, reverse=True)
    alternatives = "|".join(re.escape(entity_id) for entity_id in ordered)
    return re.compile(rf"(?<![{_WORD}])(?:{alternatives})(?![{_WORD}])")


def iter_matches(pattern: re.Pattern[str], text: str) -> Iterator[tuple[int, int, bool]]:
    """Yield ``(start, end, doubtful)`` for every occurrence of an ID.

    An ID right after a dot is part of a longer dotted name and is skipped, with one
    exception: the template spelling ``states.light.kitchen``.

    ``doubtful`` is True when something dotted follows the ID, as in a file name.
    """
    for match in pattern.finditer(text):
        start, end = match.span()
        after_states = False
        if start and text[start - 1] == ".":
            prefix_start = start - len(_STATES_PREFIX)
            if prefix_start < 0 or text[prefix_start:start] != _STATES_PREFIX:
                continue
            if prefix_start and (
                text[prefix_start - 1].isalnum() or text[prefix_start - 1] in "_."
            ):
                continue
            after_states = True
        followed_by_name = (
            end + 1 < len(text)
            and text[end] == "."
            and (text[end + 1].isalnum() or text[end + 1] == "_")
        )
        yield start, end, followed_by_name and not after_states
