"""Places that call an ID as an action are left alone - and counted, so we can say so."""

from custom_components.rename_everywhere.engine import scan_text, scan_tree
from custom_components.rename_everywhere.engine.planner import TextSource, build_plan

RENAMES = {"script.notify": "script.tell_everyone"}

PACKAGE = """\
automation:
  - alias: Door
    actions:
      - action: script.notify
      - service: script.notify
      - action: script.turn_on
        target:
          entity_id: script.notify
      - action: light.turn_on
"""


def test_action_calls_are_counted_and_not_findings() -> None:
    calls: list[str] = []

    findings = scan_text(PACKAGE, RENAMES, action_calls=calls)

    assert [f.line for f in findings] == [8]
    assert calls == ["script.notify", "script.notify"]


def test_action_calls_in_a_dashboard_are_counted() -> None:
    dashboard = {
        "views": [
            {
                "cards": [
                    {"tap_action": {"action": "perform-action", "perform_action": "script.notify"}},
                    {"entity": "script.notify"},
                ]
            }
        ]
    }
    calls: list[str] = []

    findings = scan_tree(dashboard, RENAMES, action_calls=calls)

    assert [f.path[-1] for f in findings] == ["entity"]
    assert calls == ["script.notify"]


def test_counting_is_optional() -> None:
    assert [f.line for f in scan_text(PACKAGE, RENAMES)] == [8]


def test_the_plan_reports_action_calls_per_source() -> None:
    only_calls = "script:\n  wrapper:\n    sequence:\n      - action: script.notify\n"

    plan = build_plan(
        RENAMES,
        [TextSource("packages/door.yaml", PACKAGE), TextSource("scripts.yaml", only_calls)],
        {"dashboard:lovelace": {"cards": [{"perform_action": "script.notify"}]}},
    )

    assert plan.action_call_count == 4
    assert plan.count() == 1
    # A source with nothing but action calls is listed, so the user sees the number.
    assert plan.change_for("scripts.yaml").action_calls == 1
    assert plan.change_for("scripts.yaml").findings == ()
    assert plan.change_for("dashboard:lovelace").action_calls == 1
