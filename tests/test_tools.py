"""The two tools next to renaming: looking for orphans and renaming by a rule."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.const import MAJOR_VERSION, MINOR_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.rename_everywhere.const import DOMAIN
from tests.helper_cases import HUMIDITY, RENAMED, TEMPERATURE, move_state, register_entities

PACKAGE = (
    "automation:\n"
    "  - alias: Warm\n"
    "    triggers:\n"
    "      - trigger: numeric_state\n"
    f"        entity_id: {TEMPERATURE}\n"
    "        above: 24\n"
    "    actions:\n"
    "      - action: light.turn_on\n"
    "        target:\n"
    "          entity_id: light.removed_long_ago\n"
    "template:\n"
    "  - sensor:\n"
    "      - name: Felt\n"
    "        state: \"{{ states('sensor.never_existed') }}\"\n"
)
PACKAGE_FILE = "packages/climate.yaml"


@pytest.fixture
async def setup(hass: HomeAssistant, tmp_path: Path) -> er.EntityRegistry:
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / PACKAGE_FILE).write_bytes(PACKAGE.encode())
    hass.config.config_dir = str(tmp_path)
    registry = register_entities(hass)
    hass.services.async_register("light", "turn_on", lambda call: None)
    assert await async_setup_component(hass, "lovelace", {})
    await (
        hass.data[LOVELACE_DATA]
        .dashboards[None]
        .async_save({"views": [{"cards": [{"entity": TEMPERATURE}, {"entity": "switch.sold"}]}]})
    )
    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return registry


async def _call(hass: HomeAssistant, action: str, **data):
    return await hass.services.async_call(DOMAIN, action, data, blocking=True, return_response=True)


# -------------------------------------------------------------------- orphans


async def test_orphans_lists_what_points_at_no_entity(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    helper = MockConfigEntry(
        domain="group",
        title="Mean",
        options={
            "entities": [TEMPERATURE, "sensor.given_away"],
            "group_type": "sensor",
            "hide_members": False,
            "ignore_non_numeric": False,
            "name": "Mean",
            "type": "mean",
        },
    )
    helper.add_to_hass(hass)

    result = await _call(hass, "orphans")

    assert result["summary"] == {"entities": 4, "places": 4}
    found = {
        orphan["entity_id"]: [(source["kind"], source["title"]) for source in orphan["sources"]]
        for orphan in result["orphans"]
    }
    assert found == {
        "light.removed_long_ago": [("file", "")],
        "sensor.given_away": [("helper", "Mean")],
        "sensor.never_existed": [("file", "")],
        "switch.sold": [("dashboard", "")],
    }
    (place,) = result["orphans"][0]["sources"][0]["findings"]
    assert (place["line"], place["confidence"]) == (10, "certain")


async def test_an_orphan_is_given_to_an_entity_with_a_follow_up(
    hass: HomeAssistant, setup: er.EntityRegistry, tmp_path: Path
) -> None:
    """The way out of an orphan is the same as after a rename made elsewhere."""
    preview = await _call(
        hass, "preview", renames={"sensor.never_existed": HUMIDITY}, already_renamed=True
    )
    assert preview["ok"]
    await _call(hass, "apply", plan_id=preview["plan_id"])

    assert f"states('{HUMIDITY}')" in (tmp_path / PACKAGE_FILE).read_text(encoding="utf-8")
    left = await _call(hass, "orphans")
    assert "sensor.never_existed" not in [orphan["entity_id"] for orphan in left["orphans"]]


async def test_undoing_such_a_follow_up_raises_no_repair(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    """Nobody renamed anything here, so nothing is open after the undo."""
    preview = await _call(
        hass, "preview", renames={"sensor.never_existed": HUMIDITY}, already_renamed=True
    )
    result = await _call(hass, "apply", plan_id=preview["plan_id"])

    await _call(hass, "undo", job_id=result["job_id"])
    await hass.async_block_till_done()

    assert (await _call(hass, "pending"))["batches"] == []


async def test_orphans_changes_nothing(
    hass: HomeAssistant, setup: er.EntityRegistry, tmp_path: Path
) -> None:
    await _call(hass, "orphans")

    assert (tmp_path / PACKAGE_FILE).read_bytes().decode() == PACKAGE
    assert not (tmp_path / ".rename_everywhere").exists()


# ---------------------------------------------------------------------- rules


async def test_suggest_turns_a_rule_into_renames(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    result = await _call(hass, "suggest", find="snzb_02d_", replace="nursery_")

    assert result == {
        "renames": {
            HUMIDITY: "sensor.nursery_humidity",
            TEMPERATURE: "sensor.nursery_temperature",
        },
        "matches": 2,
        "truncated": False,
        "invalid": [],
    }


async def test_suggest_with_a_regular_expression_and_a_domain(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    result = await _call(
        hass, "suggest", find=r"^(\w+)_plug$", replace=r"plug_\1", regex=True, domain="switch"
    )

    assert result["renames"] == {"switch.heater_plug": "switch.plug_heater"}


async def test_suggest_refuses_a_rule_it_cannot_use(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    with pytest.raises(ServiceValidationError) as error:
        await _call(hass, "suggest", find="(", regex=True)

    assert error.value.translation_key == "invalid_pattern"


async def test_the_renames_of_a_rule_go_through_preview_and_apply(
    hass: HomeAssistant, setup: er.EntityRegistry, tmp_path: Path
) -> None:
    suggested = await _call(hass, "suggest", find="snzb_02d_", replace="nursery_")

    preview = await _call(hass, "preview", renames=suggested["renames"])
    assert preview["ok"]
    result = await _call(hass, "apply", plan_id=preview["plan_id"])

    assert sorted(result["entities_renamed"]) == sorted(
        [list(pair) for pair in suggested["renames"].items()]
    )
    assert "entity_id: sensor.nursery_temperature" in (tmp_path / PACKAGE_FILE).read_text(
        encoding="utf-8"
    )
    assert setup.async_get(HUMIDITY) is None


# -------------------------------------------------- areas and voice assistants


async def test_an_area_that_uses_the_sensor_is_reported(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    ar.async_get(hass).async_create("Nursery", temperature_entity_id=TEMPERATURE)
    notice = {
        "kind": "area",
        "domain": "area",
        "integration": "",
        "title": "Nursery",
        "entity_ids": [TEMPERATURE],
        "places": 1,
    }

    preview = await _call(hass, "preview", renames={TEMPERATURE: RENAMED[TEMPERATURE]})
    assert preview["notices"] == [notice]

    result = await _call(hass, "apply", plan_id=preview["plan_id"])
    move_state(hass, TEMPERATURE, RENAMED[TEMPERATURE])
    await hass.async_block_till_done()

    # Home Assistant follows a rename in its areas from 2026.12 on.
    follows = (MAJOR_VERSION, MINOR_VERSION) >= (2026, 12)
    assert result["notices_left"] == ([] if follows else [notice])


async def test_a_voice_assistant_that_uses_the_entity_is_reported(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    pipelines = [
        SimpleNamespace(
            name="Home",
            conversation_engine="conversation.home_assistant",
            stt_engine=TEMPERATURE,
            tts_engine=TEMPERATURE,
            wake_word_entity=None,
        ),
        SimpleNamespace(
            name="Other",
            conversation_engine="conversation.home_assistant",
            stt_engine=None,
            tts_engine=None,
        ),
    ]
    # The real component needs packages a plain test environment does not have,
    # so a stand-in takes its place for the one function that is used.
    hass.config.components.add("assist_pipeline")
    stand_in = SimpleNamespace(async_get_pipelines=lambda hass: pipelines)
    with patch.dict(sys.modules, {"homeassistant.components.assist_pipeline": stand_in}):
        preview = await _call(hass, "preview", renames={TEMPERATURE: RENAMED[TEMPERATURE]})

    assert preview["notices"] == [
        {
            "kind": "assistant",
            "domain": "assist_pipeline",
            "integration": "",
            "title": "Home",
            "entity_ids": [TEMPERATURE],
            "places": 1,
        }
    ]
