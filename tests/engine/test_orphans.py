"""Finding references to entities that do not exist, without crying wolf."""

from custom_components.rename_everywhere.engine.orphans import find_orphans
from custom_components.rename_everywhere.engine.planner import TextSource

EXISTING = {"light.kitchen", "sensor.outdoor", "script.good_night", "timer.laundry"}
ACTIONS = {"light.turn_on", "light.turn_off", "script.turn_on", "timer.start", "notify.phone"}
DOMAINS = {
    "light",
    "sensor",
    "script",
    "scene",
    "timer",
    "switch",
    "notify",
    "input_datetime",
    "zone",
}


def _find(texts: dict[str, str] | None = None, trees: dict | None = None) -> dict[str, list]:
    orphans = find_orphans(
        [TextSource(name, text, name.endswith(".yaml")) for name, text in (texts or {}).items()],
        trees or {},
        domains=DOMAINS,
        exists=EXISTING.__contains__,
        is_action=ACTIONS.__contains__,
    )
    return {
        orphan.entity_id: [name for name, _ in (*orphan.text_findings, *orphan.tree_findings)]
        for orphan in orphans
    }


def test_a_missing_entity_in_a_plain_value_a_list_and_a_key() -> None:
    package = (
        "automation:\n"
        "  - triggers:\n"
        "      - trigger: state\n"
        "        entity_id: light.gone\n"
        "    actions:\n"
        "      - action: light.turn_on\n"
        "        target:\n"
        "          entity_id: light.kitchen, switch.gone_too\n"
        "homeassistant:\n"
        "  customize:\n"
        "    sensor.gone_key:\n"
        "      icon: mdi:eye\n"
    )

    assert _find({"packages/a.yaml": package}) == {
        "light.gone": ["packages/a.yaml"],
        "sensor.gone_key": ["packages/a.yaml"],
        "switch.gone_too": ["packages/a.yaml"],
    }


def test_existing_entities_and_action_names_are_no_orphans() -> None:
    package = (
        "script:\n"
        "  evening:\n"
        "    sequence:\n"
        "      - action: script.not_there\n"
        "      - action: notify.phone\n"
        "      - service: light.turn_off\n"
        "        target:\n"
        "          entity_id: light.kitchen\n"
        "      - action: timer.start\n"
        "        target:\n"
        "          entity_id: timer.laundry\n"
    )

    # A call of a script that is gone is Home Assistant's to report, as an unknown action.
    assert _find({"scripts.yaml": package}) == {}


def test_inside_a_template_only_an_id_that_is_written_out_counts() -> None:
    package = (
        "template:\n"
        "  - sensor:\n"
        "      - name: A\n"
        "        state: \"{{ states('sensor.gone_quoted') | float(0) }}\"\n"
        "      - name: B\n"
        '        state: "{{ states.sensor.gone_dotted.state }}"\n'
        "      - name: C\n"
        "        state: >\n"
        "          {% for light in lights %}{{ light.entity_id }} {{ light.state }}{% endfor %}\n"
        "          {{ sensor.attributes }} {{ switch.not_a_reference }}\n"
        "      - name: D\n"
        "        state: \"{{ 'input_datetime.manual_' ~ room }}\"\n"
    )

    assert _find({"packages/t.yaml": package}) == {
        "sensor.gone_dotted": ["packages/t.yaml"],
        "sensor.gone_quoted": ["packages/t.yaml"],
    }


def test_comments_prose_globs_file_names_and_event_names_are_left_out() -> None:
    package = (
        "# the old one was sensor.commented_out\n"
        "automation: !include scene.yaml\n"
        "recorder:\n"
        "  exclude:\n"
        "    entity_globs:\n"
        "      - sensor.*_battery\n"
        "      - sensor.weather_*\n"
        "notes:\n"
        "  message: Please look at sensor.in_a_sentence soon\n"
        "  path: /local/light.svg\n"
        "triggers:\n"
        "  - trigger: event\n"
        "    event_type: timer.finished\n"
        "  - trigger: zone.left\n"
        "    target:\n"
        "      entity_id: sensor.outdoor\n"
        "conditions:\n"
        "  - condition: light.is_on\n"
    )

    assert _find({"configuration.yaml": package}) == {}


def test_a_value_that_names_something_is_not_a_reference() -> None:
    package = (
        "template:\n"
        "  - sensor:\n"
        "      - name: sensor.just_a_name\n"
        "        default_entity_id: sensor.wanted_id\n"
        "        unique_id: sensor.some_unique_id\n"
        '        state: "{{ 1 }}"\n'
    )

    assert _find({"packages/n.yaml": package}) == {}


def test_macro_files_are_searched_and_their_comments_are_not() -> None:
    macros = (
        "{# was light.old_in_comment #}\n"
        "{% macro on() %}{{ is_state('light.gone_in_macro', 'on') }}{% endmacro %}\n"
    )

    assert _find({"custom_templates/home.jinja": macros}) == {
        "light.gone_in_macro": ["custom_templates/home.jinja"]
    }


def test_dashboards_and_settings() -> None:
    dashboard = {
        "views": [
            {
                "title": "sensor.in_a_title",
                "cards": [
                    {"type": "entities", "entities": ["light.kitchen", "light.gone_card"]},
                    {
                        "type": "custom:button-card",
                        "entity": "sensor.outdoor",
                        "name": "[[[ return states['sensor.gone_js'].state + entity.state; ]]]",
                        "tap_action": {"action": "perform-action", "perform_action": "light.nope"},
                    },
                ],
            }
        ]
    }
    helper = {"entities": ["sensor.outdoor", "sensor.gone_member"], "name": "Mean"}

    assert _find(trees={"dashboard:lovelace": dashboard, "helper:1": helper}) == {
        "light.gone_card": ["dashboard:lovelace"],
        "sensor.gone_js": ["dashboard:lovelace"],
        "sensor.gone_member": ["helper:1"],
    }


def test_every_place_of_one_orphan_is_listed() -> None:
    orphans = find_orphans(
        [TextSource("a.yaml", "x:\n  entity_id: light.gone\ny:\n  entity_id: light.gone\n")],
        {"dashboard:lovelace": {"entity": "light.gone"}},
        domains=DOMAINS,
        exists=EXISTING.__contains__,
        is_action=ACTIONS.__contains__,
    )

    (orphan,) = orphans
    assert orphan.places == 3
    assert [finding.line for _, finding in orphan.text_findings] == [2, 4]


def test_nothing_to_look_for() -> None:
    assert _find({"a.yaml": "x: 1\n"}) == {}
    assert find_orphans([], {}, domains=set(), exists=bool, is_action=bool) == []
