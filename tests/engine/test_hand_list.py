"""The engine against a list made by hand.

For ten entity IDs every line of the fixture configuration that mentions the ID was
looked up with a plain text search and judged by reading it - without the engine:

* ``certain``: the ID is the whole value, or an item in a list of IDs
* ``likely``: the ID stands inside a template, a piece of JavaScript or other text
* ``uncertain``: the ID stands in a comment
* not to be touched: the ID is the name of an action being called

The ten were picked to cover the hard cases: comments, the ``states.domain.name``
spelling, JavaScript in a dashboard, macro files, a description text, and scripts that
are both called as an action and referred to as an entity.
"""

import pathlib

import pytest

from custom_components.rename_everywhere.engine import scan_text

CONFIG = pathlib.Path(__file__).parent.parent / "fixtures" / "config"

ANWESENHEIT = "packages/anwesenheit.yaml"
HEIZUNG = "packages/heizung.yaml"
LICHT = "packages/licht.yaml"
DASHBOARD = "dashboard.yaml"
SCRIPTS = "scripts.yaml"
ZUHAUSE = "custom_templates/zuhause.jinja"
RAUMFARBEN = "custom_templates/raumfarben.jinja"

C, L, U = "certain", "likely", "uncertain"

# entity ID -> file -> line -> what a reader makes of it
EXPECTED: dict[str, dict[str, dict[int, str]]] = {
    "binary_sensor.eingangstuer": {
        ANWESENHEIT: {155: C, 208: C, 221: L},
    },
    "switch.dreamview_t1_dreamview": {
        LICHT: {46: U, 492: U},
    },
    "light.alle_lichter": {
        ANWESENHEIT: {46: U, 53: C, 301: C},
    },
    "script.melden": {
        SCRIPTS: {53: L},
    },
    "sensor.sonoff_snzb_02d_badezimmer_luftfeuchtigkeit": {
        RAUMFARBEN: {32: L},
        ZUHAUSE: {56: L},
        DASHBOARD: {532: C, 534: L, 760: C},
    },
    "light.awox_tlsr82xx": {
        ANWESENHEIT: {120: C, 125: C},
        LICHT: {275: C},
    },
    "zone.home": {
        ANWESENHEIT: {34: C, 38: U, 109: C, 160: C, 162: L, 166: U, 171: C, 186: C},
        HEIZUNG: {296: L, 430: C, 446: C, 468: C},
    },
    "light.dreamview_t1": {
        DASHBOARD: {1325: C, 1342: C},
        LICHT: {44: U, 121: U, 137: C, 146: C, 182: C, 203: C, 219: C, 502: C, 507: C},
    },
    "script.heizung_anwenden": {
        ANWESENHEIT: {8: U},
        HEIZUNG: {532: U, 625: U, 663: L},
    },
    "input_boolean.heizung_urlaub": {
        ZUHAUSE: {195: L},
        DASHBOARD: {102: C, 114: C, 119: C, 123: C, 135: C, 138: C, 1053: C, 1063: L},
        HEIZUNG: {244: U, 299: L, 370: L, 592: C, 675: C},
    },
}

# Lines that mention the ID as the action being called. The action's name comes from
# the script's key and survives a rename of the entity, so these must stay.
NOT_TO_BE_TOUCHED: dict[str, dict[str, list[int]]] = {
    "script.melden": {SCRIPTS: [81]},
    "script.heizung_anwenden": {
        DASHBOARD: [200],
        HEIZUNG: [419, 437, 449, 471, 529, 595, 610, 723, 766, 780],
    },
}


def _files() -> dict[str, str]:
    paths = [*CONFIG.rglob("*.yaml"), *CONFIG.rglob("*.jinja")]
    return {p.relative_to(CONFIG).as_posix(): p.read_bytes().decode("utf-8") for p in paths}


@pytest.mark.parametrize("entity_id", sorted(EXPECTED))
def test_the_engine_finds_what_a_reader_finds(entity_id: str) -> None:
    renames = {entity_id: entity_id + "_renamed"}
    found: dict[str, dict[int, str]] = {}
    calls: list[str] = []
    for name, text in _files().items():
        is_yaml = name.endswith(".yaml")
        for finding in scan_text(text, renames, is_yaml=is_yaml, action_calls=calls):
            lines = found.setdefault(name, {})
            assert finding.line not in lines, f"two findings on {name}:{finding.line}"
            lines[finding.line] = finding.confidence.value

    assert found == EXPECTED[entity_id]
    left_alone = NOT_TO_BE_TOUCHED.get(entity_id, {})
    assert len(calls) == sum(len(lines) for lines in left_alone.values())


@pytest.mark.parametrize("entity_id", sorted(NOT_TO_BE_TOUCHED))
def test_the_lines_left_alone_really_mention_the_id(entity_id: str) -> None:
    """Guards the list itself: a line number that drifted would hide a miss."""
    files = _files()
    for name, lines in NOT_TO_BE_TOUCHED[entity_id].items():
        text = files[name].splitlines()
        for line in lines:
            assert entity_id in text[line - 1], f"{name}:{line}"


def test_the_list_covers_every_mention() -> None:
    """Every line that mentions one of the ten IDs is in one of the two lists."""
    files = _files()
    for entity_id in EXPECTED:
        listed = {
            (name, line)
            for source in (EXPECTED, NOT_TO_BE_TOUCHED)
            for name, lines in source.get(entity_id, {}).items()
            for line in lines
        }
        mentioned = {
            (name, number)
            for name, text in files.items()
            for number, line in enumerate(text.splitlines(), start=1)
            if entity_id in line
        }
        assert mentioned == listed, entity_id
