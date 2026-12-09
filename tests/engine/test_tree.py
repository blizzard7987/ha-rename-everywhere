"""Finding and replacing references in parsed data such as stored dashboards."""

from custom_components.rename_everywhere.engine import (
    Confidence,
    apply_tree_findings,
    scan_tree,
    settle_tree_findings,
)

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"

DASHBOARD = {
    "views": [
        {
            "title": "Home",
            "cards": [
                {"type": "entities", "entities": [OLD, "light.awox_tlsr82xx_2"]},
                {
                    "type": "custom:button-card",
                    "entity": OLD,
                    "tap_action": {
                        "action": "perform-action",
                        "perform_action": "light.toggle",
                        "target": {"entity_id": OLD},
                    },
                    "custom_fields": {
                        "state": "[[[ return states['light.awox_tlsr82xx'].state; ]]]"
                    },
                    "styles": {OLD: {"color": "red"}},
                },
            ],
        }
    ]
}


def test_finds_values_snippets_and_keys() -> None:
    findings = scan_tree(DASHBOARD, {OLD: NEW})

    assert len(findings) == 5
    assert sum(f.confidence is Confidence.CERTAIN for f in findings) == 4
    assert sum(f.confidence is Confidence.LIKELY for f in findings) == 1
    assert sum(f.in_key for f in findings) == 1


def test_apply_changes_a_copy_and_keeps_key_order() -> None:
    result = apply_tree_findings(DASHBOARD, scan_tree(DASHBOARD, {OLD: NEW}))
    card = result["views"][0]["cards"][1]

    assert result["views"][0]["cards"][0]["entities"] == [NEW, "light.awox_tlsr82xx_2"]
    assert card["entity"] == NEW
    assert card["tap_action"]["target"]["entity_id"] == NEW
    assert card["tap_action"]["perform_action"] == "light.toggle"
    assert card["custom_fields"]["state"] == f"[[[ return states['{NEW}'].state; ]]]"
    assert list(card["styles"]) == [NEW]
    assert list(card) == list(DASHBOARD["views"][0]["cards"][1])
    assert DASHBOARD["views"][0]["cards"][1]["entity"] == OLD


def test_an_action_value_is_not_a_reference() -> None:
    data = {"tap_action": {"perform_action": "light.turn_on"}, "entity": "light.turn_on"}

    findings = scan_tree(data, {"light.turn_on": "light.x"})

    assert [f.path for f in findings] == [("entity",)]


def test_there_and_back_gives_the_original() -> None:
    there = apply_tree_findings(DASHBOARD, scan_tree(DASHBOARD, {OLD: NEW}))
    back = apply_tree_findings(there, scan_tree(there, {NEW: OLD}))

    assert back == DASHBOARD


def test_settling_leaves_a_place_that_someone_else_updated() -> None:
    before = {"entity_id": OLD, "entities": [OLD, "sensor.other"]}
    findings = scan_tree(before, {OLD: NEW})
    followed = {"entity_id": NEW, "entities": [OLD, "sensor.other"]}

    assert settle_tree_findings(before, followed, findings) == {
        "entity_id": NEW,
        "entities": [NEW, "sensor.other"],
    }
    assert followed["entities"] == [OLD, "sensor.other"]
    assert (
        settle_tree_findings(
            before, {"entity_id": NEW, "entities": [NEW, "sensor.other"]}, findings
        )
        is None
    )


def test_settling_only_touches_the_given_findings() -> None:
    before = {"a": OLD, "b": OLD}
    (first, _second) = scan_tree(before, {OLD: NEW})

    assert settle_tree_findings(before, dict(before), [first]) == {"a": NEW, "b": OLD}


def test_settling_replaces_an_id_parked_on_a_temporary_name() -> None:
    before = {"entity_id": OLD, "state": "{{ states('" + OLD + "') }}"}
    findings = scan_tree(before, {OLD: NEW})
    parked = {"entity_id": OLD + "_rename_tmp", "state": before["state"]}

    assert settle_tree_findings(before, parked, findings) == {
        "entity_id": NEW,
        "state": "{{ states('" + NEW + "') }}",
    }


def test_settling_renames_a_key_that_is_still_there() -> None:
    before = {"names": {OLD: "Lamp"}}
    findings = scan_tree(before, {OLD: NEW})

    assert settle_tree_findings(before, {"names": {OLD: "Lamp"}}, findings) == {
        "names": {NEW: "Lamp"}
    }
    assert settle_tree_findings(before, {"names": {NEW: "Lamp"}}, findings) is None
