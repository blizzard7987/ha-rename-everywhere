"""Finding references in YAML and template files."""

from custom_components.rename_everywhere.engine import Confidence, scan_text

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"
RENAMES = {OLD: NEW}

CONFIG = """\
# Ceiling light: light.awox_tlsr82xx
automation:
  - alias: Test
    triggers:
      - trigger: state
        entity_id: light.awox_tlsr82xx
    conditions:
      - condition: template
        value_template: "{{ is_state('light.awox_tlsr82xx', 'on') }}"
    actions:
      - action: light.turn_on
        target:
          entity_id:
            - light.awox_tlsr82xx
            - light.awox_tlsr82xx_2
      - action: light.toggle
        data:
          entity_id: light.awox_tlsr82xx, light.other
homeassistant:
  customize:
    light.awox_tlsr82xx:
      friendly_name: Ceiling
"""


def _by_line(findings):
    return {f.line: f for f in findings}


def test_finds_every_kind_of_reference() -> None:
    findings = _by_line(scan_text(CONFIG, RENAMES))

    assert sorted(findings) == [1, 6, 9, 14, 18, 21]
    assert findings[1].confidence is Confidence.UNCERTAIN
    assert findings[1].where == "comment"
    assert findings[6].confidence is Confidence.CERTAIN
    assert findings[6].where == "value"
    assert findings[9].confidence is Confidence.LIKELY
    assert findings[14].confidence is Confidence.CERTAIN
    assert findings[18].confidence is Confidence.CERTAIN
    assert findings[21].confidence is Confidence.CERTAIN
    assert findings[21].where == "key"


def test_positions_point_at_the_id() -> None:
    for finding in scan_text(CONFIG, RENAMES):
        assert CONFIG[finding.start : finding.end] == OLD
        assert finding.new == NEW
        assert OLD in finding.snippet


def test_a_longer_id_is_not_mistaken_for_a_shorter_one() -> None:
    text = "entity_id: sensor.temp_2\nother: sensor.temp\n"

    findings = scan_text(text, {"sensor.temp": "sensor.temperature"})

    assert [f.line for f in findings] == [2]


def test_an_action_is_not_a_reference() -> None:
    text = "- action: light.turn_on\n  target:\n    entity_id: light.turn_on\n"

    findings = scan_text(text, {"light.turn_on": "light.x"})

    assert [f.line for f in findings] == [3]


def test_states_dot_spelling_is_found() -> None:
    text = (
        'a: "{{ states.light.awox_tlsr82xx.state }}"\n'
        'b: "{{ other.light.awox_tlsr82xx }}"\n'
        'c: "{{ mystates.light.awox_tlsr82xx }}"\n'
    )

    findings = scan_text(text, RENAMES)

    assert [f.line for f in findings] == [1]
    assert findings[0].confidence is Confidence.LIKELY


def test_something_that_looks_like_a_file_name_is_uncertain() -> None:
    findings = scan_text("path: backups/light.awox_tlsr82xx.yaml\n", RENAMES)

    assert [f.confidence for f in findings] == [Confidence.UNCERTAIN]


def test_unparsable_yaml_gives_only_uncertain_findings() -> None:
    text = "a: [unclosed\n  entity_id: light.awox_tlsr82xx\n"

    findings = scan_text(text, RENAMES)

    assert [f.confidence for f in findings] == [Confidence.UNCERTAIN]


def test_custom_tags_do_not_break_the_scan() -> None:
    text = "automation: !include automations.yaml\nkey: !secret api\nlight: light.awox_tlsr82xx\n"

    findings = scan_text(text, RENAMES)

    assert [f.confidence for f in findings] == [Confidence.CERTAIN]


def test_template_files_know_their_comments() -> None:
    text = "{# old: light.awox_tlsr82xx #}\n{% set on = is_state('light.awox_tlsr82xx', 'on') %}\n"

    findings = scan_text(text, RENAMES, is_yaml=False)

    assert [f.confidence for f in findings] == [Confidence.UNCERTAIN, Confidence.LIKELY]


def test_several_ids_in_one_pass() -> None:
    text = "a: light.one\nb: light.two\nc: light.three\n"

    findings = scan_text(text, {"light.one": "light.eins", "light.two": "light.zwei"})

    assert [(f.old, f.new) for f in findings] == [
        ("light.one", "light.eins"),
        ("light.two", "light.zwei"),
    ]


def test_no_renames_no_findings() -> None:
    assert scan_text(CONFIG, {}) == []
