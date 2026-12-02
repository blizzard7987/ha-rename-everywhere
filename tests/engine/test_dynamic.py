"""Warnings for IDs that are built or selected at run time."""

from custom_components.rename_everywhere.engine import find_dynamic_warnings


def _kinds(text: str, entity_id: str) -> list[str]:
    return [warning.kind for warning in find_dynamic_warnings(text, entity_id)]


def test_jinja_prefix_that_would_build_the_id() -> None:
    text = "until: \"{{ states('input_datetime.heating_manual_' ~ room) }}\"\n"

    assert _kinds(text, "input_datetime.heating_manual_living_room") == ["prefix"]
    assert _kinds(text, "input_datetime.something_else") == []
    assert _kinds(text, "sensor.heating_manual_living_room") == []


def test_javascript_template_literal() -> None:
    text = "value: '[[[ return states[`sensor.room_${r}`].state; ]]]'\n"

    assert _kinds(text, "sensor.room_kitchen") == ["prefix"]
    assert _kinds(text, "sensor.hall_kitchen") == []


def test_javascript_concatenation() -> None:
    text = "value: \"[[[ return states['sensor.room_' + r].state; ]]]\"\n"

    assert _kinds(text, "sensor.room_kitchen") == ["prefix"]


def test_domain_prefix_and_suffix() -> None:
    text = "state: \"{{ is_state('binary_sensor.' ~ trigger.id ~ '_window', 'on') }}\"\n"

    assert _kinds(text, "binary_sensor.bath_window") == ["prefix", "suffix"]
    assert _kinds(text, "binary_sensor.bath_door") == ["prefix"]
    assert _kinds(text, "sensor.bath_window") == []


def test_selection_by_pattern() -> None:
    text = (
        "{% for s in states.sensor | selectattr('entity_id', 'search', '_battery_plus$') %}\n"
        "{% endfor %}\n"
    )

    assert _kinds(text, "sensor.valve_battery_plus") == ["pattern"]
    assert _kinds(text, "sensor.valve_battery") == []


def test_javascript_starts_with() -> None:
    text = "list: '[[[ return ids.filter(e => e.startsWith(\"sensor.room_\")); ]]]'\n"

    assert _kinds(text, "sensor.room_kitchen") == ["pattern"]
    assert _kinds(text, "sensor.hall") == []


def test_a_plain_reference_is_not_a_warning() -> None:
    text = "entity_id: sensor.room_kitchen\nvalue: \"{{ states('sensor.room_kitchen') }}\"\n"

    assert find_dynamic_warnings(text, "sensor.room_kitchen") == []


def test_warning_carries_line_and_snippet() -> None:
    text = "a: 1\nb: \"{{ states('sensor.room_' ~ r) }}\"\n"

    (warning,) = find_dynamic_warnings(text, "sensor.room_kitchen")

    assert warning.line == 2
    assert "sensor.room_" in warning.snippet
