"""Places that build or select an entity ID while they run.

``'sensor.' ~ room ~ '_temperature'`` never contains the full ID, so a plain search
cannot find it and nothing here can be rewritten safely. What we can do is work out
which IDs such a place can produce, notice when the entity being renamed is one of
them, and show the place to the user.
"""

from __future__ import annotations

import bisect
import re

from .ids import split_entity_id
from .models import DynamicWarning

_QUOTE = "'\"`"
_JOIN = re.compile(r"\s*(?:~|\+)\s*")
# An expression between two joins: a variable, an attribute, a filter chain.
_HOLE = re.compile(rf"[^~+{_QUOTE},)\]}}\n]+")
_LITERAL_IN_BACKTICKS = re.compile(r"[^`$\n]*")
_JOIN_BEFORE = re.compile(rf"(?:(?:~|\+)\s*[{_QUOTE}]|\}})$")
_FRAGMENT = re.compile(r"[a-z0-9_]+")
# "domain." or "domain.partial" followed by a join, to learn which domain a line builds.
_GLUED_DOMAIN = re.compile(
    rf"(?<![A-Za-z0-9_.])([a-z_]+)\.[a-z0-9_]*(?:\s*[{_QUOTE}]?\s*(?:~|\+)|\$\{{)"
)
# selectattr('entity_id', 'search', '_battery$'), .startsWith('sensor.x'), and so on.
_PATTERN_CALL = re.compile(
    rf"(search|match|startswith|endswith|startsWith|endsWith|includes)[{_QUOTE}]?\s*[,(]\s*[{_QUOTE}]([^{_QUOTE}\n]{{2,120}})[{_QUOTE}]"
)
_MIN_SUFFIX = 3


def find_dynamic_warnings(text: str, entity_id: str) -> list[DynamicWarning]:
    """Return places that may build or select ``entity_id`` at run time.

    Kinds:

    ``prefix``   a concatenation whose fixed parts fit this entity
    ``domain``   a concatenation that fixes only the domain, so it fits every
                 entity of that domain
    ``suffix``   something glued to a literal that ends this entity's ID, on a
                 line that does not say which domain it builds
    ``pattern``  a selection by pattern that picks this entity today
    """
    domain, object_id = split_entity_id(entity_id)
    line_starts = [0, *(m.end() for m in re.finditer(r"\n", text))]
    warnings: dict[tuple[int, str], DynamicWarning] = {}

    def _line_of(position: int) -> tuple[int, str]:
        line = bisect.bisect_right(line_starts, position) - 1
        line_end = text.find("\n", position)
        return line, text[line_starts[line] : line_end if line_end != -1 else len(text)]

    def _add(position: int, kind: str) -> None:
        line, line_text = _line_of(position)
        warnings.setdefault(
            (line, kind),
            DynamicWarning(
                line=line + 1,
                column=position - line_starts[line] + 1,
                kind=kind,
                snippet=line_text.strip(),
            ),
        )

    # Concatenations that start with "domain." or "domain.partial".
    for match in re.finditer(rf"(?<![A-Za-z0-9_.]){re.escape(domain)}\.([a-z0-9_]*)", text):
        partial = match.group(1)
        if partial == object_id or not object_id.startswith(partial):
            continue
        chain = _chain_after(text, match.end())
        if chain is None:
            continue
        pattern, has_fixed_part = chain
        if re.fullmatch(re.escape(match.group(0)) + pattern, entity_id):
            _add(match.start(), "prefix" if partial or has_fixed_part else "domain")

    # Something glued to a literal that ends the object ID, on a line that does not
    # name the domain. Lines that do are covered by the chain logic above.
    for match in _FRAGMENT.finditer(text):
        fragment = match.group(0)
        if len(fragment) < _MIN_SUFFIX or fragment == object_id:
            continue
        if not object_id.endswith(fragment):
            continue
        if not _JOIN_BEFORE.search(text, max(0, match.start() - 6), match.start()):
            continue
        if _GLUED_DOMAIN.search(_line_of(match.start())[1]):
            continue
        _add(match.start(), "suffix")

    # Selections by pattern that would pick this entity today.
    for match in _PATTERN_CALL.finditer(text):
        function, argument = match.group(1), match.group(2)
        if _selects(function.lower(), argument, entity_id):
            _add(match.start(2), "pattern")

    return sorted(warnings.values(), key=lambda w: (w.line, w.column))


def _chain_after(text: str, position: int) -> tuple[str, bool] | None:
    """Describe what a concatenation appends after ``position``.

    Returns a regular expression for the appended part and whether it contains any
    fixed text, or None if nothing is appended (the literal is not part of a
    concatenation).
    """
    parts: list[str] = []
    has_fixed_part = False

    if text.startswith("${", position):  # JavaScript template literal
        while text.startswith("${", position):
            end = text.find("}", position)
            if end == -1:
                return None
            parts.append(".*")
            literal = _LITERAL_IN_BACKTICKS.match(text, end + 1)
            position = literal.end()
            if literal.group(0):
                parts.append(re.escape(literal.group(0)))
                has_fixed_part = True
        return "".join(parts), has_fixed_part

    if position >= len(text) or text[position] not in _QUOTE:
        return None
    position += 1
    while (join := _JOIN.match(text, position)) is not None:
        position = join.end()
        if position < len(text) and text[position] in _QUOTE:
            end = text.find(text[position], position + 1)
            if end == -1:
                break
            literal = text[position + 1 : end]
            if "\n" in literal:
                break
            if literal:
                parts.append(re.escape(literal))
                has_fixed_part = True
            position = end + 1
        else:
            hole = _HOLE.match(text, position)
            if hole is None:
                break
            parts.append(".*")
            position = hole.end()
    if not parts:
        return None
    return "".join(parts), has_fixed_part


def _selects(function: str, argument: str, entity_id: str) -> bool:
    if argument == entity_id:
        return False  # a plain reference, found by the normal scan
    if function == "startswith":
        return entity_id.startswith(argument)
    if function == "endswith":
        return entity_id.endswith(argument)
    if function == "includes":
        return argument in entity_id
    try:
        pattern = re.compile(argument)
    except re.error:
        return False
    found = pattern.match(entity_id) if function == "match" else pattern.search(entity_id)
    return found is not None
