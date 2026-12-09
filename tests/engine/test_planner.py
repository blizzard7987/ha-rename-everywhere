"""Planning a rename over several sources."""

import pytest

from custom_components.rename_everywhere.engine import Confidence
from custom_components.rename_everywhere.engine.planner import (
    TextSource,
    apply_text_change,
    apply_tree_change,
    build_plan,
    check_renames,
    finding_key,
)
from custom_components.rename_everywhere.engine.rewrite import SourceChangedError

KNOWN = {"light.one", "light.two", "light.three", "sensor.room_kitchen"}

PACKAGE = (
    "# light.one switches with the TV\n"
    "automation:\n"
    "  - alias: Follow\n"
    "    triggers:\n"
    "      - trigger: state\n"
    "        entity_id: light.one\n"
    "    actions:\n"
    "      - action: light.turn_on\n"
    "        target:\n"
    "          entity_id: \"{{ 'light.one' if is_state('light.two', 'off') else 'light.two' }}\"\n"
)
MACROS = "{% macro room(r) %}{{ states('sensor.room_' ~ r) }}{% endmacro %}\n"
DASHBOARD = {"views": [{"cards": [{"type": "light", "entity": "light.one"}]}]}


def _codes(renames, known=KNOWN):
    return [problem.code for problem in check_renames(renames, known)]


def test_a_plain_rename_is_allowed() -> None:
    assert _codes({"light.one": "light.ceiling"}) == []


@pytest.mark.parametrize(
    ("renames", "code"),
    [
        ({"light.one": "light.Ceiling"}, "invalid_new_id"),
        ({"Light.one": "light.ceiling"}, "invalid_old_id"),
        ({"light.one": "light.one"}, "same_id"),
        ({"light.one": "switch.one"}, "domain_changed"),
        ({"light.one": "light.two"}, "target_exists"),
        ({"light.gone": "light.ceiling"}, "unknown_entity"),
        ({"light.one": "light.x", "light.two": "light.x"}, "duplicate_target"),
    ],
)
def test_problems(renames, code) -> None:
    assert _codes(renames) == [code]


def test_swaps_and_chains_are_allowed() -> None:
    assert _codes({"light.one": "light.two", "light.two": "light.one"}) == []
    assert _codes({"light.one": "light.two", "light.two": "light.new"}) == []


def test_without_a_registry_only_the_shape_is_checked() -> None:
    assert _codes({"light.gone": "light.two"}, known=None) == []


def _codes_after(renames: dict[str, str]) -> list[str]:
    return [p.code for p in check_renames(renames, KNOWN, already_renamed=True)]


def test_after_a_rename_the_new_id_exists_and_the_old_one_is_free() -> None:
    assert _codes_after({"light.gone": "light.two"}) == []


def test_after_a_rename_an_old_id_in_use_is_a_problem() -> None:
    """Its references point at an entity again, they must not be redirected."""
    assert _codes_after({"light.one": "light.two"}) == ["old_id_in_use"]


def test_after_a_rename_the_entity_must_exist() -> None:
    assert _codes_after({"light.gone": "light.nowhere"}) == ["target_missing"]


def test_after_two_renames_both_old_ids_lead_to_the_same_entity() -> None:
    renames = {"light.first_id": "light.two", "light.second_id": "light.two"}
    assert _codes_after(renames) == []

    text = "entity_id:\n  - light.first_id\n  - light.second_id\n"
    plan = build_plan(
        renames, [TextSource("a.yaml", text)], known_entity_ids=KNOWN, already_renamed=True
    )
    (change,) = plan.text_changes
    assert apply_text_change(change, text) == "entity_id:\n  - light.two\n  - light.two\n"


def test_plan_collects_findings_from_every_source() -> None:
    plan = build_plan(
        {"light.one": "light.ceiling", "sensor.room_kitchen": "sensor.kitchen"},
        texts=[
            TextSource("packages/light.yaml", PACKAGE),
            TextSource("macros.jinja", MACROS, False),
        ],
        trees={"dashboard": DASHBOARD},
        known_entity_ids=KNOWN,
    )

    assert plan.ok
    assert plan.count() == 4
    assert plan.count(Confidence.CERTAIN) == 2
    assert plan.count(Confidence.LIKELY) == 1
    assert plan.count(Confidence.UNCERTAIN) == 1
    assert plan.warning_count == 1
    assert [c.name for c in plan.text_changes] == ["packages/light.yaml", "macros.jinja"]
    assert [c.name for c in plan.tree_changes] == ["dashboard"]


def test_a_source_without_findings_is_not_listed() -> None:
    plan = build_plan({"light.one": "light.ceiling"}, texts=[TextSource("a.yaml", "x: 1\n")])

    assert plan.text_changes == ()
    assert plan.change_for("a.yaml") is None


def test_apply_leaves_comments_alone_by_default() -> None:
    plan = build_plan({"light.one": "light.ceiling"}, texts=[TextSource("p.yaml", PACKAGE)])
    change = plan.change_for("p.yaml")

    result = apply_text_change(change, PACKAGE)

    assert result.startswith("# light.one switches with the TV\n")
    assert "entity_id: light.ceiling\n" in result
    assert "'light.ceiling' if is_state('light.two'" in result


def test_apply_can_include_comments_and_skip_single_places() -> None:
    plan = build_plan({"light.one": "light.ceiling"}, texts=[TextSource("p.yaml", PACKAGE)])
    change = plan.change_for("p.yaml")
    template_finding = next(f for f in change.findings if f.confidence is Confidence.LIKELY)

    result = apply_text_change(
        change, PACKAGE, include_uncertain=True, skip={finding_key(template_finding)}
    )

    assert result.startswith("# light.ceiling switches with the TV\n")
    assert "'light.one' if is_state" in result


def test_a_source_that_changed_since_the_plan_is_refused() -> None:
    plan = build_plan(
        {"light.one": "light.ceiling"},
        texts=[TextSource("p.yaml", PACKAGE)],
        trees={"dashboard": DASHBOARD},
    )

    with pytest.raises(SourceChangedError):
        apply_text_change(plan.change_for("p.yaml"), PACKAGE + "# edited\n")
    with pytest.raises(SourceChangedError):
        apply_tree_change(plan.change_for("dashboard"), {"views": []})


def test_tree_change_is_applied() -> None:
    plan = build_plan({"light.one": "light.ceiling"}, trees={"dashboard": DASHBOARD})

    result = apply_tree_change(plan.change_for("dashboard"), DASHBOARD)

    assert result["views"][0]["cards"][0]["entity"] == "light.ceiling"
