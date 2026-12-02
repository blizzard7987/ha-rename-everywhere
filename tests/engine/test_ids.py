"""Recognising entity IDs."""

import pytest

from custom_components.rename_everywhere.engine import is_valid_entity_id, split_entity_id


@pytest.mark.parametrize(
    "value",
    ["light.kitchen", "sensor.temp_2", "input_boolean.heating_off", "binary_sensor.a1"],
)
def test_valid_ids(value: str) -> None:
    assert is_valid_entity_id(value)


@pytest.mark.parametrize(
    "value",
    [
        "light",
        "light.",
        ".kitchen",
        "Light.kitchen",
        "light.Kitchen",
        "light.kitchen lamp",
        "light._kitchen",
        "light.kitchen_",
        "light.kit__chen",
        "light.kitchen.ceiling",
        "light.küche",
    ],
)
def test_invalid_ids(value: str) -> None:
    assert not is_valid_entity_id(value)


def test_split() -> None:
    assert split_entity_id("light.kitchen_ceiling") == ("light", "kitchen_ceiling")
