"""Every finding says where its match starts inside the snippet shown to the user."""

from custom_components.rename_everywhere.engine import scan_text, scan_tree

OLD = "light.old"
RENAMES = {OLD: "light.new"}


def _at(finding) -> str:
    return finding.snippet[finding.offset : finding.offset + len(finding.old)]


def test_offset_in_an_indented_line() -> None:
    text = "automation:\n  - triggers:\n      - entity_id: light.old\n"

    (finding,) = scan_text(text, RENAMES)

    assert finding.snippet == "- entity_id: light.old"
    assert _at(finding) == OLD


def test_each_match_on_one_line_has_its_own_offset() -> None:
    text = "value: \"{{ states('light.old') if is_state('light.old', 'on') }}\"\r\n"

    first, second = scan_text(text, RENAMES)

    assert _at(first) == OLD
    assert _at(second) == OLD
    assert first.offset < second.offset
    assert first.snippet == second.snippet


def test_offset_in_a_template_file() -> None:
    text = "{% macro on() %}\n    {{ is_state('light.old', 'on') }}\n{% endmacro %}\n"

    (finding,) = scan_text(text, RENAMES, is_yaml=False)

    assert _at(finding) == OLD


def test_offset_in_parsed_data() -> None:
    data = {"cards": [{"entity": OLD}, {"content": f"Now: {{{{ states('{OLD}') }}}}"}]}

    findings = scan_tree(data, RENAMES)

    assert len(findings) == 2
    assert all(_at(finding) == OLD for finding in findings)


def test_offset_in_a_long_value_that_is_cut_for_display() -> None:
    long = "x" * 300 + f" states['{OLD}'] " + "y" * 300

    (finding,) = scan_tree({"card": long}, RENAMES)

    assert len(finding.snippet) < len(long)
    assert _at(finding) == OLD
