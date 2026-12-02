"""Run the engine over a real configuration.

By default this uses the excerpts in ``tests/fixtures/config``: parts of a real
configuration with names of people, places, network devices and coordinates replaced.
Set ``RENAME_EVERYWHERE_CORPUS`` to a folder holding a whole configuration plus an
``entitaeten.md`` entity list (``entity_id | name | area`` per line) to run it there.
"""

import os
import pathlib
import re

from custom_components.rename_everywhere.engine import Confidence, apply_findings, scan_text

FIXTURES = pathlib.Path(__file__).parent.parent / "fixtures" / "config"
CORPUS = os.environ.get("RENAME_EVERYWHERE_CORPUS") or str(FIXTURES)


def _files() -> dict[pathlib.Path, str]:
    root = pathlib.Path(CORPUS)
    paths = [*root.rglob("*.yaml"), *root.rglob("*.jinja")]
    return {p: p.read_bytes().decode("utf-8") for p in sorted(paths)}


def _entities() -> list[str]:
    text = (pathlib.Path(CORPUS) / "entitaeten.md").read_text(encoding="utf-8")
    return re.findall(r"^([a-z_]+\.[a-z0-9_]+) \|", text, flags=re.MULTILINE)


def test_every_file_parses_so_nothing_falls_back_to_uncertain() -> None:
    entities = _entities()
    renames = {e: e + "_renamed" for e in entities}
    for path, text in _files().items():
        is_yaml = path.suffix == ".yaml"
        findings = scan_text(text, renames, is_yaml=is_yaml)
        in_code = [f for f in findings if f.where != "comment"]
        assert all(f.confidence is not Confidence.UNCERTAIN for f in in_code), path.name


def test_renaming_everything_and_back_restores_every_byte() -> None:
    entities = _entities()
    there = {e: e + "_renamed" for e in entities}
    back = {new: old for old, new in there.items()}
    total = 0
    for path, text in _files().items():
        is_yaml = path.suffix == ".yaml"
        findings = scan_text(text, there, is_yaml=is_yaml)
        total += len(findings)
        renamed = apply_findings(text, findings)
        # The only places an old ID may survive are direct action calls such as
        # "action: script.notify". That name comes from the script's key, not from
        # its entity ID, so it must stay as it is.
        for old in {f.old for f in findings}:
            for left in re.finditer(rf"(?<![\w.]){re.escape(old)}(?!\w)", renamed):
                line_start = renamed.rfind("\n", 0, left.start()) + 1
                before = renamed[line_start : left.start()]
                assert re.search(r"(action|service|perform_action)\s*:\s*['\"]?$", before), (
                    path.name,
                    old,
                    before,
                )
        restored = apply_findings(renamed, scan_text(renamed, back, is_yaml=is_yaml))
        assert restored == text, path.name
    assert total > 0
