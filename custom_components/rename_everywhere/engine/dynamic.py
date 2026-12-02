"""Places that build or select an entity ID while they run.

``'sensor.' ~ room ~ '_temperature'`` never contains the full ID, so a plain search
cannot find it and nothing here can be rewritten safely. What we can do is notice
that such a place would produce, or would select, the entity being renamed, and
show it to the user.
"""

from __future__ import annotations

import bisect
import re

from .ids import split_entity_id
from .models import DynamicWarning

_QUOTE = "'\"`"
# A literal that is glued to something else: Jinja "~", JavaScript "+" or "${".
_JOIN_AFTER = re.compile(rf"\s*[{_QUOTE}]?\s*(?:~|\+)|\$\{{")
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
    """Return places that may build or select ``entity_id`` at run time."""
    domain, object_id = split_entity_id(entity_id)
    line_starts = [0, *(m.end() for m in re.finditer(r"\n", text))]
    warnings: dict[tuple[int, str], DynamicWarning] = {}

    def _add(position: int, kind: str) -> None:
        line = bisect.bisect_right(line_starts, position) - 1
        line_end = text.find("\n", position)
        snippet = text[line_starts[line] : line_end if line_end != -1 else len(text)].strip()
        warnings.setdefault(
            (line, kind),
            DynamicWarning(
                line=line + 1,
                column=position - line_starts[line] + 1,
                kind=kind,
                snippet=snippet,
            ),
        )

    # "domain.partial" glued to something that follows.
    for match in re.finditer(rf"(?<![A-Za-z0-9_.]){re.escape(domain)}\.([a-z0-9_]*)", text):
        partial = match.group(1)
        if partial == object_id or not object_id.startswith(partial):
            continue
        if _JOIN_AFTER.match(text, match.end()):
            _add(match.start(), "prefix")

    # Something glued to a literal that ends the object ID.
    for match in _FRAGMENT.finditer(text):
        fragment = match.group(0)
        if len(fragment) < _MIN_SUFFIX or fragment == object_id:
            continue
        if not object_id.endswith(fragment):
            continue
        if not _JOIN_BEFORE.search(text, max(0, match.start() - 6), match.start()):
            continue
        # If the same line names the domain it glues together and it is a
        # different one, the result can never be this entity.
        line = bisect.bisect_right(line_starts, match.start()) - 1
        line_end = text.find("\n", match.start())
        line_text = text[line_starts[line] : line_end if line_end != -1 else len(text)]
        glued_domains = {m.group(1) for m in _GLUED_DOMAIN.finditer(line_text)}
        if glued_domains and domain not in glued_domains:
            continue
        _add(match.start(), "suffix")

    # Selections by pattern that would pick this entity today.
    for match in _PATTERN_CALL.finditer(text):
        function, argument = match.group(1), match.group(2)
        if _selects(function.lower(), argument, entity_id):
            _add(match.start(2), "pattern")

    return sorted(warnings.values(), key=lambda w: (w.line, w.column))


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
