"""Renaming many entities by one search-and-replace rule."""

import pytest

from custom_components.rename_everywhere.engine.pattern import PatternError, suggest_renames

ENTITIES = [
    "sensor.sonoff_snzb_02d_kitchen_temperature",
    "sensor.sonoff_snzb_02d_kitchen_humidity",
    "sensor.sonoff_snzb_02d_bath_temperature",
    "binary_sensor.sonoff_snzb_02d_bath_battery_low",
    "light.kitchen",
    "sensor.sensor_1",
]


def test_plain_text_replaces_every_occurrence_after_the_dot() -> None:
    found = suggest_renames(ENTITIES, "sonoff_snzb_02d_", "")

    assert found.renames == {
        "binary_sensor.sonoff_snzb_02d_bath_battery_low": "binary_sensor.bath_battery_low",
        "sensor.sonoff_snzb_02d_bath_temperature": "sensor.bath_temperature",
        "sensor.sonoff_snzb_02d_kitchen_humidity": "sensor.kitchen_humidity",
        "sensor.sonoff_snzb_02d_kitchen_temperature": "sensor.kitchen_temperature",
    }
    assert found.invalid == ()


def test_the_domain_is_neither_searched_nor_changed() -> None:
    found = suggest_renames(ENTITIES, "sensor", "probe")

    assert found.renames == {"sensor.sensor_1": "sensor.probe_1"}


def test_a_regular_expression_can_move_parts_around() -> None:
    found = suggest_renames(
        ENTITIES, r"^sonoff_snzb_02d_(\w+?)_(temperature|humidity)$", r"\2_\1", regex=True
    )

    assert found.renames == {
        "sensor.sonoff_snzb_02d_bath_temperature": "sensor.temperature_bath",
        "sensor.sonoff_snzb_02d_kitchen_humidity": "sensor.humidity_kitchen",
        "sensor.sonoff_snzb_02d_kitchen_temperature": "sensor.temperature_kitchen",
    }


def test_plain_text_is_not_read_as_a_regular_expression() -> None:
    assert suggest_renames(["sensor.a_b"], ".", "x").renames == {}
    assert suggest_renames(["sensor.a_b"], ".", "x", regex=True).renames == {
        "sensor.a_b": "sensor.xxx"
    }


def test_the_rule_can_be_limited_to_domains() -> None:
    found = suggest_renames(ENTITIES, "sonoff_snzb_02d_", "", domains={"binary_sensor"})

    assert list(found.renames) == ["binary_sensor.sonoff_snzb_02d_bath_battery_low"]


def test_a_result_that_is_no_valid_id_is_listed_and_not_offered() -> None:
    found = suggest_renames(["light.kitchen", "light.kitchen_2"], "kitchen", "Küche")

    assert found.renames == {}
    assert found.invalid == (
        ("light.kitchen", "light.Küche"),
        ("light.kitchen_2", "light.Küche_2"),
    )
    assert suggest_renames(["light.kitchen"], "kitchen", "").invalid == (
        ("light.kitchen", "light."),
    )


@pytest.mark.parametrize(
    ("find", "replace", "regex"),
    [
        ("", "x", False),
        ("(", "x", True),
        (r"(\w+)", r"\2", True),
        ("a" * 201, "", False),
    ],
)
def test_a_rule_that_cannot_be_used_is_refused(find: str, replace: str, regex: bool) -> None:
    with pytest.raises(PatternError):
        suggest_renames(ENTITIES, find, replace, regex=regex)
