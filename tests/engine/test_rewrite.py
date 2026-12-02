"""Applying findings to text."""

import pytest

from custom_components.rename_everywhere.engine import Confidence, apply_findings, scan_text
from custom_components.rename_everywhere.engine.rewrite import SourceChangedError

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"

TEXT = (
    "# Küche und Wohnzimmer: der Kommentar bleibt\r\n"
    "entity_id:   light.awox_tlsr82xx   # trailing comment\r\n"
    "template: \"{{ is_state('light.awox_tlsr82xx', 'on') }}\"\r\n"
    "other: 'light.awox_tlsr82xx_2'\r\n"
)


def test_only_the_id_changes() -> None:
    result = apply_findings(TEXT, scan_text(TEXT, {OLD: NEW}))

    assert result == TEXT.replace(OLD + " ", NEW + " ").replace(f"'{OLD}',", f"'{NEW}',")
    assert "light.awox_tlsr82xx_2" in result
    assert result.count("\r\n") == TEXT.count("\r\n")
    assert "# trailing comment" in result


def test_renaming_there_and_back_restores_every_byte() -> None:
    there = apply_findings(TEXT, scan_text(TEXT, {OLD: NEW}))
    back = apply_findings(there, scan_text(there, {NEW: OLD}))

    assert back == TEXT


def test_two_ids_can_be_swapped_in_one_pass() -> None:
    text = (
        'a: light.one\nb: light.two\nc: \'{{ states("light.one") }} {{ states("light.two") }}\'\n'
    )

    result = apply_findings(
        text, scan_text(text, {"light.one": "light.two", "light.two": "light.one"})
    )

    assert result == (
        'a: light.two\nb: light.one\nc: \'{{ states("light.two") }} {{ states("light.one") }}\'\n'
    )


def test_uncertain_findings_can_be_left_out() -> None:
    text = "# light.one in a comment\na: light.one\n"
    findings = [
        f
        for f in scan_text(text, {"light.one": "light.x"})
        if f.confidence is not Confidence.UNCERTAIN
    ]

    assert apply_findings(text, findings) == "# light.one in a comment\na: light.x\n"


def test_a_changed_source_is_refused() -> None:
    findings = scan_text("a: light.one\n", {"light.one": "light.x"})

    with pytest.raises(SourceChangedError):
        apply_findings("a: light.uno\n", findings)


def test_nothing_to_apply_returns_the_text_unchanged() -> None:
    assert apply_findings(TEXT, []) == TEXT
