"""Helpers made in the interface, the energy settings and persons.

They live outside the files. A rename updates them through the component that owns
them, leaves alone what Home Assistant follows by itself, and only reports what
belongs to another integration.
"""

import copy
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.rename_everywhere.adapters.settings import _person_collection
from custom_components.rename_everywhere.const import DOMAIN
from custom_components.rename_everywhere.repairs import _source_label
from custom_components.rename_everywhere.watcher import DEBOUNCE_SECONDS
from tests.helper_cases import (
    CASES,
    HUMIDITY,
    OUTDOOR,
    RENAMED,
    TEMPERATURE,
    HelperCase,
    move_state,
    register_entities,
    value_at,
)

NEW = RENAMED[TEMPERATURE]
PACKAGE = (
    "template:\n  - sensor:\n      - name: Copy\n"
    f"        state: \"{{{{ states('{TEMPERATURE}') }}}}\"\n"
)
PACKAGE_FILE = "packages/climate.yaml"

GROUP = next(case for case in CASES if case.id == "group")
THRESHOLD = next(case for case in CASES if case.id == "threshold")
TEMPLATE = next(case for case in CASES if case.id == "template")

TRACKER = "device_tracker.pixel"
NEW_TRACKER = "device_tracker.ada_phone"


@pytest.fixture
async def config_dir(hass: HomeAssistant, tmp_path: Path) -> Path:
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / PACKAGE_FILE).write_bytes(PACKAGE.encode())
    hass.config.config_dir = str(tmp_path)
    return tmp_path


@pytest.fixture
async def setup(hass: HomeAssistant, config_dir: Path) -> er.EntityRegistry:
    """The entities, the repairs and the integration."""
    registry = register_entities(hass)
    assert await async_setup_component(hass, "repairs", {})
    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return registry


async def _helper(hass: HomeAssistant, case: HelperCase) -> MockConfigEntry:
    """Make a helper the way the interface does, and load it."""
    entry = MockConfigEntry(
        domain=case.domain, title=f"My {case.id}", options=copy.deepcopy(case.options)
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _count_option_writes(hass: HomeAssistant, entry: ConfigEntry, writes: list[dict]) -> Any:
    """Record every change of the options of one entry, whoever makes it."""
    real: Callable[..., bool] = hass.config_entries.async_update_entry

    def spy(target: ConfigEntry, **kwargs: Any) -> bool:
        if (
            target.entry_id == entry.entry_id
            and "options" in kwargs
            and dict(kwargs["options"]) != dict(target.options)
        ):
            writes.append(dict(kwargs["options"]))
        return real(target, **kwargs)

    return patch.object(hass.config_entries, "async_update_entry", spy)


async def _call(hass: HomeAssistant, action: str, **data):
    return await hass.services.async_call(DOMAIN, action, data, blocking=True, return_response=True)


async def _preview(hass: HomeAssistant, old: str = TEMPERATURE, new: str | None = None, **more):
    return await _call(hass, "preview", renames={old: new or RENAMED[old]}, **more)


def _source(preview: dict, kind: str) -> dict:
    (source,) = [source for source in preview["sources"] if source["kind"] == kind]
    return source


def _issues(hass: HomeAssistant) -> list[ir.IssueEntry]:
    return [issue for (domain, _), issue in ir.async_get(hass).issues.items() if domain == DOMAIN]


async def _wait(hass: HomeAssistant) -> None:
    async_fire_time_changed(
        hass, dt_util.utcnow() + dt_util.dt.timedelta(seconds=DEBOUNCE_SECONDS + 1)
    )
    await hass.async_block_till_done()


# -------------------------------------------------------------------- helpers


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.id)
async def test_every_helper_ends_on_the_new_id_and_is_written_once(
    recorder_mock, hass: HomeAssistant, setup: er.EntityRegistry, case: HelperCase
) -> None:
    """The acceptance test of this stage: one writer per place, never two."""
    entry = await _helper(hass, case)
    name = f"helper:{entry.entry_id}"
    # Some helpers complete their options when they are first loaded.
    original = dict(entry.options)
    writes: list[dict] = []

    with _count_option_writes(hass, entry, writes):
        preview = await _preview(hass, case.entity_id)
        source = _source(preview, "helper")
        assert (source["name"], source["title"]) == (name, f"My {case.id}")
        assert [finding["old"] for finding in source["findings"]] == [case.entity_id]

        result = await _call(hass, "apply", plan_id=preview["plan_id"])
        move_state(hass, case.entity_id, case.new_entity_id)
        await hass.async_block_till_done()

        value = value_at(entry.options, case.path)
        assert case.new_entity_id in value
        assert case.entity_id not in value
        assert len(writes) == 1
        assert result["settings_changed"] == [
            {"name": name, "kind": "helper", "title": f"My {case.id}"}
        ]
        # We write exactly where Home Assistant does not.
        assert result["settings_written"] == ([] if case.core_follows else [name])
        assert result["verified"] is True

        undone = await _call(hass, "undo", job_id=result["job_id"])
        await hass.async_block_till_done()

        assert undone["entities_not_restored"] == []
        assert dict(entry.options) == original
        assert len(writes) == 2
        assert undone["settings_restored"] == result["settings_changed"]
    assert setup.async_get(case.entity_id) is not None


async def test_a_helper_counts_as_a_place_next_to_the_files(
    hass: HomeAssistant, setup: er.EntityRegistry, config_dir: Path
) -> None:
    entry = await _helper(hass, GROUP)

    preview = await _preview(hass)

    assert preview["summary"]["places"] == 2
    assert {source["kind"] for source in preview["sources"]} == {"file", "helper"}

    result = await _call(hass, "apply", plan_id=preview["plan_id"])

    assert result["places_changed"] == 2
    assert result["places_left"] == 0
    assert entry.options["entities"] == [NEW, OUTDOOR]
    assert NEW in (config_dir / PACKAGE_FILE).read_text(encoding="utf-8")


async def test_a_helper_that_is_switched_off_is_updated_too(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    """Home Assistant follows only loaded helpers. The others are left to us."""
    entry = MockConfigEntry(
        domain=THRESHOLD.domain, title="Warm", options=copy.deepcopy(THRESHOLD.options)
    )
    entry.add_to_hass(hass)

    preview = await _preview(hass)
    result = await _call(hass, "apply", plan_id=preview["plan_id"])

    assert entry.options["entity_id"] == NEW
    assert result["settings_written"] == [f"helper:{entry.entry_id}"]


async def test_a_place_left_out_on_purpose_stays(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    entry = await _helper(hass, GROUP)
    name = f"helper:{entry.entry_id}"

    preview = await _preview(hass)
    result = await _call(hass, "apply", plan_id=preview["plan_id"], skip={name: [0]})

    assert entry.options["entities"] == GROUP.options["entities"]
    assert result["settings_changed"] == []
    assert result["places_left"] == 1
    assert result["verified"] is True


async def test_a_place_home_assistant_follows_changes_even_if_left_out(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    """Unticking cannot hold back what Home Assistant does on its own."""
    entry = await _helper(hass, THRESHOLD)
    name = f"helper:{entry.entry_id}"

    preview = await _preview(hass)
    result = await _call(hass, "apply", plan_id=preview["plan_id"], skip={name: [0]})
    await hass.async_block_till_done()

    assert entry.options["entity_id"] == NEW
    assert result["settings_written"] == []
    assert result["places_left"] == 0
    assert result["verified"] is True


async def test_a_helper_edited_after_the_preview_stops_the_run(
    hass: HomeAssistant, setup: er.EntityRegistry, config_dir: Path
) -> None:
    entry = await _helper(hass, GROUP)
    preview = await _preview(hass)
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "entities": [TEMPERATURE, HUMIDITY]}
    )

    with pytest.raises(HomeAssistantError) as error:
        await _call(hass, "apply", plan_id=preview["plan_id"])

    assert error.value.translation_key == "source_changed"
    assert setup.async_get(TEMPERATURE) is not None
    assert (config_dir / PACKAGE_FILE).read_bytes().decode() == PACKAGE


async def test_a_setting_that_cannot_be_saved_puts_everything_back(
    hass: HomeAssistant, setup: er.EntityRegistry, config_dir: Path
) -> None:
    group = await _helper(hass, GROUP)
    threshold = await _helper(hass, THRESHOLD)
    # A real entity takes its state along. The stand-in here has none to leave behind.
    hass.states.async_remove(TEMPERATURE)
    preview = await _preview(hass)

    with (
        patch(
            "custom_components.rename_everywhere.jobs.async_save_setting",
            side_effect=RuntimeError("no"),
        ),
        pytest.raises(HomeAssistantError) as error,
    ):
        await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    assert error.value.translation_key == "setting_failed"
    assert setup.async_get(TEMPERATURE) is not None
    assert setup.async_get(NEW) is None
    assert (config_dir / PACKAGE_FILE).read_bytes().decode() == PACKAGE
    assert dict(group.options) == GROUP.options
    # Home Assistant followed this one forth and back again.
    assert dict(threshold.options) == THRESHOLD.options
    history = await _call(hass, "history")
    assert history["jobs"][0]["status"] == "rolled_back"


async def test_undo_refuses_a_helper_that_was_edited_since(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    entry = await _helper(hass, GROUP)
    preview = await _preview(hass)
    result = await _call(hass, "apply", plan_id=preview["plan_id"])
    move_state(hass, TEMPERATURE, NEW)
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "entities": [NEW, HUMIDITY]}
    )

    with pytest.raises(HomeAssistantError) as error:
        await _call(hass, "undo", job_id=result["job_id"])

    assert error.value.translation_key == "undo_conflict"
    assert error.value.translation_placeholders == {"sources": "My group"}
    assert setup.async_get(NEW) is not None

    await _call(hass, "undo", job_id=result["job_id"], force=True)

    assert dict(entry.options) == GROUP.options
    assert setup.async_get(TEMPERATURE) is not None


async def test_history_names_the_settings_of_a_run(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    entry = await _helper(hass, TEMPLATE)
    preview = await _preview(hass)
    await _call(hass, "apply", plan_id=preview["plan_id"])

    history = await _call(hass, "history")

    assert history["jobs"][0]["settings"] == [
        {"name": f"helper:{entry.entry_id}", "kind": "helper", "title": "My template"}
    ]


async def test_two_entities_swap_their_ids_with_helpers_on_both(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    """Home Assistant loses track when IDs pass through a temporary name. We do not."""
    for entity_id in (TEMPERATURE, OUTDOOR):
        hass.states.async_remove(entity_id)
    group = await _helper(hass, GROUP)
    threshold = await _helper(hass, THRESHOLD)

    preview = await _call(hass, "preview", renames={TEMPERATURE: OUTDOOR, OUTDOOR: TEMPERATURE})
    result = await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    assert group.options["entities"] == [OUTDOOR, TEMPERATURE]
    assert threshold.options["entity_id"] == OUTDOOR
    assert setup.async_get(TEMPERATURE).unique_id == "unique-2"

    await _call(hass, "undo", job_id=result["job_id"])
    await hass.async_block_till_done()

    assert dict(group.options) == GROUP.options
    assert dict(threshold.options) == THRESHOLD.options
    assert setup.async_get(TEMPERATURE).unique_id == "unique-0"


# ------------------------------------------------------- other integrations


async def test_settings_of_other_integrations_are_reported_and_left_alone(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    custom = MockConfigEntry(
        domain="better_thermostat",
        title="Nursery heating",
        data={"thermostat": [{"trv": "climate.nursery_trv"}], "temperature_sensor": TEMPERATURE},
        options={"outdoor_sensor": OUTDOOR, "window_sensors": [TEMPERATURE]},
    )
    custom.add_to_hass(hass)
    core = MockConfigEntry(
        domain="homekit",
        title="Bridge",
        data={"name": "Bridge", "port": 21063},
        options={"filter": {"include_entities": [TEMPERATURE, HUMIDITY]}},
    )
    core.add_to_hass(hass)
    before = (dict(custom.data), dict(custom.options), dict(core.options))

    preview = await _preview(hass)

    assert preview["summary"]["notices"] == 2
    assert preview["notices"] == [
        {
            "kind": "integration",
            "domain": "better_thermostat",
            "integration": "better_thermostat",
            "title": "Nursery heating",
            "entity_ids": [TEMPERATURE],
            "places": 2,
        },
        {
            "kind": "integration",
            "domain": "homekit",
            "integration": "HomeKit Bridge",
            "title": "Bridge",
            "entity_ids": [TEMPERATURE],
            "places": 1,
        },
    ]
    # They are not places the run will change.
    assert preview["summary"]["places"] == 1
    assert {source["kind"] for source in preview["sources"]} == {"file"}

    result = await _call(hass, "apply", plan_id=preview["plan_id"])

    assert (dict(custom.data), dict(custom.options), dict(core.options)) == before
    assert result["verified"] is True
    assert [notice["domain"] for notice in result["notices_left"]] == [
        "better_thermostat",
        "homekit",
    ]


async def test_the_own_entry_and_unrelated_entries_raise_no_notice(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    other = MockConfigEntry(domain="met", title="Home", data={"latitude": 48.2, "name": "Home"})
    other.add_to_hass(hass)

    preview = await _preview(hass)

    assert preview["notices"] == []


# --------------------------------------------------------------------- energy


async def test_energy_settings_follow_and_come_back(
    recorder_mock, hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    from homeassistant.components.energy.data import async_get_manager

    assert await async_setup_component(hass, "energy", {})
    manager = await async_get_manager(hass)
    prefs = {
        "energy_sources": [{"type": "solar", "stat_energy_from": TEMPERATURE}],
        "device_consumption": [
            {"stat_consumption": TEMPERATURE, "name": "Nursery"},
            {"stat_consumption": OUTDOOR},
        ],
    }
    await manager.async_update(copy.deepcopy(prefs))
    await hass.async_block_till_done()

    preview = await _preview(hass)

    source = _source(preview, "energy")
    assert source["name"] == "energy"
    assert [finding["confidence"] for finding in source["findings"]] == ["certain", "certain"]

    result = await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    assert manager.data["energy_sources"][0]["stat_energy_from"] == NEW
    assert [d["stat_consumption"] for d in manager.data["device_consumption"]] == [NEW, OUTDOOR]
    assert result["settings_changed"] == [{"name": "energy", "kind": "energy", "title": ""}]
    assert result["verified"] is True

    await _call(hass, "undo", job_id=result["job_id"])
    await hass.async_block_till_done()

    assert manager.data["energy_sources"] == prefs["energy_sources"]
    assert manager.data["device_consumption"] == prefs["device_consumption"]


# -------------------------------------------------------------------- persons


async def test_a_person_follows_a_renamed_tracker_and_comes_back(
    hass: HomeAssistant, setup: er.EntityRegistry
) -> None:
    setup.async_get_or_create("device_tracker", "test", "phone", suggested_object_id="pixel")
    assert await async_setup_component(hass, "person", {})
    collection = _person_collection(hass)
    person = await collection.async_create_item(
        {"name": "Ada", "device_trackers": [TRACKER, "device_tracker.watch"]}
    )
    await hass.async_block_till_done()

    preview = await _preview(hass, TRACKER, NEW_TRACKER)

    source = _source(preview, "person")
    assert (source["name"], source["title"]) == (f"person:{person['id']}", "Ada")

    result = await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    assert collection.data[person["id"]]["device_trackers"] == [
        NEW_TRACKER,
        "device_tracker.watch",
    ]
    assert collection.data[person["id"]]["name"] == "Ada"

    await _call(hass, "undo", job_id=result["job_id"])
    await hass.async_block_till_done()

    assert collection.data[person["id"]]["device_trackers"] == [TRACKER, "device_tracker.watch"]


# ------------------------------------------------------ renamed elsewhere


async def test_a_rename_elsewhere_raises_a_repair_for_a_helper(
    hass: HomeAssistant, setup: er.EntityRegistry, config_dir: Path
) -> None:
    (config_dir / PACKAGE_FILE).write_text("{}\n", encoding="utf-8")
    entry = await _helper(hass, GROUP)

    setup.async_update_entity(TEMPERATURE, new_entity_id=NEW)
    move_state(hass, TEMPERATURE, NEW)
    await _wait(hass)

    (issue,) = _issues(hass)
    assert issue.translation_placeholders == {"old": TEMPERATURE, "new": NEW, "places": "1"}

    preview = await _preview(hass, already_renamed=True)
    await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    assert entry.options["entities"] == [NEW, OUTDOOR]
    assert _issues(hass) == []


async def test_a_rename_elsewhere_raises_nothing_where_home_assistant_follows(
    hass: HomeAssistant, setup: er.EntityRegistry, config_dir: Path
) -> None:
    (config_dir / PACKAGE_FILE).write_text("{}\n", encoding="utf-8")
    entry = await _helper(hass, THRESHOLD)

    setup.async_update_entity(TEMPERATURE, new_entity_id=NEW)
    move_state(hass, TEMPERATURE, NEW)
    await _wait(hass)

    assert entry.options["entity_id"] == NEW
    assert _issues(hass) == []


async def test_a_rename_elsewhere_raises_nothing_for_another_integration_alone(
    hass: HomeAssistant, setup: er.EntityRegistry, config_dir: Path
) -> None:
    (config_dir / PACKAGE_FILE).write_text("{}" + chr(10), encoding="utf-8")
    other = MockConfigEntry(domain="homekit", title="Bridge", options={"entities": [TEMPERATURE]})
    other.add_to_hass(hass)

    setup.async_update_entity(TEMPERATURE, new_entity_id=NEW)
    move_state(hass, TEMPERATURE, NEW)
    await _wait(hass)

    assert _issues(hass) == []
    assert other.options["entities"] == [TEMPERATURE]


# ------------------------------------------------------------------ dialog


@pytest.mark.parametrize(
    ("source", "english", "german"),
    [
        ({"kind": "file", "name": "packages/a.yaml", "title": ""}, "`packages/a.yaml`", None),
        (
            {"kind": "dashboard", "name": "dashboard:lovelace", "title": ""},
            "the default dashboard",
            "Standard-Dashboard",
        ),
        (
            {"kind": "dashboard", "name": "dashboard:admin", "title": "Admin"},
            "dashboard “Admin”",
            "Dashboard „Admin“",
        ),
        (
            {"kind": "helper", "name": "helper:01", "title": "Too warm"},
            "helper “Too warm”",
            "Helfer „Too warm“",
        ),
        (
            {"kind": "energy", "name": "energy", "title": ""},
            "the energy settings",
            "Energie-Einstellungen",
        ),
        ({"kind": "person", "name": "person:ada", "title": "Ada"}, "person “Ada”", "Person „Ada“"),
    ],
)
def test_the_dialog_names_places_the_way_a_reader_knows_them(
    source: dict, english: str, german: str | None
) -> None:
    assert _source_label(source, "en") == english
    assert _source_label(source, "fr") == english
    assert _source_label(source, "de") == (german or english)
    assert _source_label(source, "de-AT") == (german or english)
