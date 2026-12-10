"""Renaming many entities by one rule.

The rule works on the part after the dot. The domain of an entity cannot change,
so it is never part of the search and never part of the result.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable
from dataclasses import dataclass

from .ids import is_valid_entity_id, split_entity_id

MAX_PATTERN_LENGTH = 200


class PatternError(ValueError):
    """The rule itself cannot be used."""


@dataclass(frozen=True, slots=True)
class Suggestion:
    """What a rule makes of the given entities."""

    renames: dict[str, str]
    """Old ID to new ID, for every entity the rule changes into a valid ID."""
    invalid: tuple[tuple[str, str], ...]
    """Old ID and what the rule made of it, where that is not a valid ID."""


def suggest_renames(
    entity_ids: Iterable[str],
    find: str,
    replace: str,
    *,
    regex: bool = False,
    domains: Collection[str] | None = None,
) -> Suggestion:
    """Apply a search-and-replace rule to the object IDs of the given entities.

    As plain text every occurrence of ``find`` is replaced. With ``regex`` the rule
    is a regular expression in Python's syntax, and ``replace`` may refer to its
    groups with ``\\1`` or ``\\g<name>``. ``domains`` limits the rule to some domains.
    """
    if not find:
        raise PatternError("the search text is empty")
    if len(find) > MAX_PATTERN_LENGTH or len(replace) > MAX_PATTERN_LENGTH:
        raise PatternError(f"the rule is longer than {MAX_PATTERN_LENGTH} characters")
    if regex:
        try:
            pattern = re.compile(find)
        except re.error as err:
            raise PatternError(str(err)) from err

    renames: dict[str, str] = {}
    invalid: list[tuple[str, str]] = []
    for entity_id in sorted(set(entity_ids)):
        domain, object_id = split_entity_id(entity_id)
        if domains and domain not in domains:
            continue
        if regex:
            try:
                new_object_id = pattern.sub(replace, object_id)
            except (re.error, IndexError) as err:
                raise PatternError(str(err)) from err
        else:
            new_object_id = object_id.replace(find, replace)
        if new_object_id == object_id:
            continue
        new = f"{domain}.{new_object_id}"
        if is_valid_entity_id(new):
            renames[entity_id] = new
        else:
            invalid.append((entity_id, new))
    return Suggestion(renames, tuple(invalid))
