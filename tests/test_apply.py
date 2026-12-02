"""Applying a previewed rename, rolling back on failure, and undoing it."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.rename_everywhere.const import DOMAIN

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"

PACKAGE = (
    "# Ceiling light: light.awox_tlsr82xx\n"
    "automation:\n"
    "  - alias: Follow the TV\n"
    "    triggers:\n"
    "      - trigger: state\n"
    "        entity_id: light.awox_tlsr82xx\n"
    "    actions:\n"
    "      - action: light.turn_on\n"
    "        target:\n"
    "          entity_id: \"{{ 'light.awox_tlsr82xx' }}\"\n"
)
MACROS = "{% macro on() %}{{ is_state('light.awox_tlsr82xx', 'on') }}{% endmacro %}\n"
UNTOUCHED = "sensor:\n  - platform: time_date\n"

PACKAGE_FILE = "packages/light.yaml"
MACRO_FILE = "custom_templates/home.jinja"
DASHBOARD = "dashboard:lovelace"


@pytest.fixture
async def config_dir(hass: HomeAssistant, tmp_path: Path) -> Path:
    """A configuration folder with a package, a macro file and an unrelated file."""
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "light.yaml").write_bytes(PACKAGE.encode())
    (tmp_path / "packages" / "other.yaml").write_bytes(UNTOUCHED.encode())
    (tmp_path / "custom_templates").mkdir()
    (tmp_path / "custom_templates" / "home.jinja").write_bytes(MACROS.encode())
    hass.config.config_dir = str(tmp_path)
    return tmp_path


@pytest.fixture
async def setup(hass: HomeAssistant, config_dir: Path) -> None:
    """Register the entity, a dashboard and the integration."""
    er.async_get(hass).async_get_or_create(
        "light", "test", "unique-1", suggested_object_id="awox_tlsr82xx"
    )
    assert await async_setup_component(hass, "lovelace", {})
    await _dashboard(hass).async_save({"views": [{"cards": [{"type": "light", "entity": OLD}]}]})
    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _dashboard(hass: HomeAssistant):
    return hass.data[LOVELACE_DATA].dashboards[None]


async def _dashboard_entity(hass: HomeAssistant) -> str:
    config = await _dashboard(hass).async_load(False)
    return config["views"][0]["cards"][0]["entity"]


async def _call(hass: HomeAssistant, action: str, **data):
    return await hass.services.async_call(DOMAIN, action, data, blocking=True, return_response=True)


async def _plan(hass: HomeAssistant, **renames: str) -> str:
    result = await _call(hass, "preview", renames=renames or {OLD: NEW})
    return result["plan_id"]


def _read(config_dir: Path, name: str) -> str:
    return (config_dir / name).read_bytes().decode()


def _manifest(config_dir: Path, job_id: str) -> dict:
    path = config_dir / ".rename_everywhere" / "jobs" / job_id / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


async def _assert_untouched(hass: HomeAssistant, config_dir: Path) -> None:
    assert _read(config_dir, PACKAGE_FILE) == PACKAGE
    assert _read(config_dir, MACRO_FILE) == MACROS
    assert er.async_get(hass).async_get(OLD) is not None
    assert er.async_get(hass).async_get(NEW) is None
    assert await _dashboard_entity(hass) == OLD


# ---------------------------------------------------------------------- apply


async def test_apply_changes_files_registry_and_dashboard(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    result = await _call(hass, "apply", plan_id=await _plan(hass))

    assert result["status"] == "done"
    assert result["places_changed"] == 4
    # The comment is left; a second search finds exactly that one place.
    assert result["places_left"] == 1
    assert result["verified"] is True
    assert sorted(result["files_changed"]) == [MACRO_FILE, PACKAGE_FILE]
    assert result["dashboards_changed"] == [DASHBOARD]
    assert result["entities_renamed"] == [[OLD, NEW]]

    package = _read(config_dir, PACKAGE_FILE)
    # The comment is an uncertain place and stays as it is unless asked for.
    assert package == PACKAGE.replace(OLD, NEW).replace(
        f"# Ceiling light: {NEW}", f"# Ceiling light: {OLD}"
    )
    assert _read(config_dir, MACRO_FILE) == MACROS.replace(OLD, NEW)
    assert _read(config_dir, "packages/other.yaml") == UNTOUCHED

    registry = er.async_get(hass)
    assert registry.async_get(OLD) is None
    assert registry.async_get(NEW).unique_id == "unique-1"
    assert await _dashboard_entity(hass) == NEW


async def test_apply_keeps_a_backup_and_a_manifest(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    result = await _call(hass, "apply", plan_id=await _plan(hass))

    folder = config_dir / ".rename_everywhere" / "jobs" / result["job_id"]
    assert (folder / "files" / PACKAGE_FILE).read_bytes().decode() == PACKAGE
    assert (folder / "files" / MACRO_FILE).read_bytes().decode() == MACROS
    stored = json.loads((folder / "dashboards" / "0.json").read_text(encoding="utf-8"))
    assert stored["name"] == DASHBOARD
    assert stored["config"]["views"][0]["cards"][0]["entity"] == OLD

    manifest = _manifest(config_dir, result["job_id"])
    assert manifest["status"] == "done"
    assert manifest["renames"] == {OLD: NEW}
    assert manifest["registry_steps"] == [[OLD, NEW]]
    assert {entry["name"] for entry in manifest["files"]} == {PACKAGE_FILE, MACRO_FILE}


async def test_apply_can_include_uncertain_places(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    result = await _call(hass, "apply", plan_id=await _plan(hass), include_uncertain=True)

    assert result["places_changed"] == 5
    assert result["places_left"] == 0
    assert result["verified"] is True
    assert _read(config_dir, PACKAGE_FILE) == PACKAGE.replace(OLD, NEW)


async def test_apply_leaves_skipped_places_alone(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    preview = await _call(hass, "preview", entity_id=OLD, new_entity_id=NEW)
    package = next(s for s in preview["sources"] if s["name"] == PACKAGE_FILE)
    template = next(f for f in package["findings"] if "{{" in f["snippet"])

    result = await _call(
        hass,
        "apply",
        plan_id=preview["plan_id"],
        skip={PACKAGE_FILE: [template["index"]], DASHBOARD: [0]},
    )

    assert result["places_changed"] == 2
    assert result["dashboards_changed"] == []
    text = _read(config_dir, PACKAGE_FILE)
    assert f"entity_id: {NEW}\n" in text
    assert f"\"{{{{ '{OLD}' }}}}\"" in text
    assert await _dashboard_entity(hass) == OLD


async def test_a_plan_can_only_be_applied_once(hass: HomeAssistant, setup: None) -> None:
    plan_id = await _plan(hass)
    await _call(hass, "apply", plan_id=plan_id)

    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "apply", plan_id=plan_id)
    assert err.value.translation_key == "unknown_plan"


async def test_apply_refuses_a_plan_with_problems(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    er.async_get(hass).async_get_or_create("light", "test", "unique-2", suggested_object_id="hall")
    plan_id = await _plan(hass, **{OLD: "light.hall"})

    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "apply", plan_id=plan_id)

    assert err.value.translation_key == "plan_has_problems"
    await _assert_untouched(hass, config_dir)


# ----------------------------------------------------------- nothing half done


async def test_a_file_edited_after_the_preview_stops_everything(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    plan_id = await _plan(hass)
    edited = MACROS + "{# edited #}\n"
    (config_dir / MACRO_FILE).write_bytes(edited.encode())

    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "apply", plan_id=plan_id)

    assert err.value.translation_key == "source_changed"
    assert _read(config_dir, PACKAGE_FILE) == PACKAGE
    assert _read(config_dir, MACRO_FILE) == edited
    assert er.async_get(hass).async_get(OLD) is not None
    assert await _dashboard_entity(hass) == OLD
    assert not (config_dir / ".rename_everywhere").exists()


async def test_a_dashboard_edited_after_the_preview_stops_everything(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    plan_id = await _plan(hass)
    await _dashboard(hass).async_save(
        {"title": "Edited", "views": [{"cards": [{"type": "light", "entity": OLD}]}]}
    )

    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "apply", plan_id=plan_id)

    assert err.value.translation_key == "source_changed"
    await _assert_untouched(hass, config_dir)


async def test_new_configuration_errors_put_the_files_back(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    plan_id = await _plan(hass)
    checks = iter([["an old error"], ["an old error", "a new error"]])

    async def _errors(_hass: HomeAssistant) -> list[str]:
        return next(checks)

    with (
        patch("custom_components.rename_everywhere.jobs.async_config_errors", _errors),
        pytest.raises(HomeAssistantError) as err,
    ):
        await _call(hass, "apply", plan_id=plan_id)

    assert err.value.translation_key == "config_check_failed"
    assert err.value.translation_placeholders == {"errors": "a new error"}
    await _assert_untouched(hass, config_dir)
    (job,) = (await _call(hass, "history"))["jobs"]
    assert job["status"] == "rolled_back"


async def test_errors_that_were_there_before_do_not_block(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    plan_id = await _plan(hass)

    async def _errors(_hass: HomeAssistant) -> list[str]:
        return ["an old error"]

    with patch("custom_components.rename_everywhere.jobs.async_config_errors", _errors):
        result = await _call(hass, "apply", plan_id=plan_id)

    assert result["status"] == "done"


async def test_a_failing_registry_puts_the_files_back(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    plan_id = await _plan(hass)

    with (
        patch.object(
            er.async_get(hass), "async_update_entity", side_effect=ValueError("not allowed")
        ),
        pytest.raises(HomeAssistantError) as err,
    ):
        await _call(hass, "apply", plan_id=plan_id)

    assert err.value.translation_key == "rename_failed"
    await _assert_untouched(hass, config_dir)


async def test_a_failing_dashboard_puts_registry_and_files_back(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    plan_id = await _plan(hass)

    with (
        patch.object(_dashboard(hass), "async_save", side_effect=RuntimeError("disk full")),
        pytest.raises(HomeAssistantError) as err,
    ):
        await _call(hass, "apply", plan_id=plan_id)

    assert err.value.translation_key == "dashboard_failed"
    await _assert_untouched(hass, config_dir)
    (job,) = (await _call(hass, "history"))["jobs"]
    assert job["status"] == "rolled_back"


# ----------------------------------------------------------------------- undo


async def test_undo_puts_everything_back(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    applied = await _call(hass, "apply", plan_id=await _plan(hass), include_uncertain=True)

    result = await _call(hass, "undo", job_id=applied["job_id"])

    assert result["status"] == "undone"
    assert sorted(result["files_restored"]) == [MACRO_FILE, PACKAGE_FILE]
    assert result["dashboards_restored"] == [DASHBOARD]
    assert result["entities_not_restored"] == []
    await _assert_untouched(hass, config_dir)
    assert er.async_get(hass).async_get(OLD).unique_id == "unique-1"
    assert _manifest(config_dir, applied["job_id"])["status"] == "undone"


async def test_a_run_can_only_be_undone_once(hass: HomeAssistant, setup: None) -> None:
    applied = await _call(hass, "apply", plan_id=await _plan(hass))
    await _call(hass, "undo", job_id=applied["job_id"])

    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "undo", job_id=applied["job_id"])
    assert err.value.translation_key == "job_not_undoable"


async def test_undo_refuses_to_overwrite_later_edits(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    applied = await _call(hass, "apply", plan_id=await _plan(hass))
    edited = _read(config_dir, PACKAGE_FILE) + "# my later edit\n"
    (config_dir / PACKAGE_FILE).write_bytes(edited.encode())

    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "undo", job_id=applied["job_id"])

    assert err.value.translation_key == "undo_conflict"
    assert err.value.translation_placeholders == {"sources": PACKAGE_FILE}
    assert _read(config_dir, PACKAGE_FILE) == edited
    assert _read(config_dir, MACRO_FILE) == MACROS.replace(OLD, NEW)
    assert er.async_get(hass).async_get(NEW) is not None
    assert await _dashboard_entity(hass) == NEW


async def test_undo_with_force_restores_the_backup(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    applied = await _call(hass, "apply", plan_id=await _plan(hass))
    (config_dir / PACKAGE_FILE).write_bytes(b"# rewritten\n")
    await _dashboard(hass).async_save({"views": []})

    await _call(hass, "undo", job_id=applied["job_id"], force=True)

    await _assert_untouched(hass, config_dir)


@pytest.mark.parametrize("job_id", ["20260101-000000-abcd", "../../secrets", "a/b", ""])
async def test_undo_of_an_unknown_run(hass: HomeAssistant, setup: None, job_id: str) -> None:
    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "undo", job_id=job_id)
    assert err.value.translation_key == "unknown_job"


# ----------------------------------------------------------------------- swap


async def test_two_entities_can_swap_ids_and_swap_back(
    hass: HomeAssistant, setup: None, config_dir: Path
) -> None:
    registry = er.async_get(hass)
    registry.async_get_or_create("light", "test", "left", suggested_object_id="left")
    registry.async_get_or_create("light", "test", "right", suggested_object_id="right")
    scene = "scene:\n  - name: Both\n    entities:\n      light.left: on\n      light.right: off\n"
    (config_dir / "scenes.yaml").write_bytes(scene.encode())

    plan_id = await _plan(hass, **{"light.left": "light.right", "light.right": "light.left"})
    applied = await _call(hass, "apply", plan_id=plan_id)

    assert registry.async_get("light.left").unique_id == "right"
    assert registry.async_get("light.right").unique_id == "left"
    assert _read(config_dir, "scenes.yaml") == (
        "scene:\n  - name: Both\n    entities:\n      light.right: on\n      light.left: off\n"
    )
    assert len(applied["entities_renamed"]) == 3
    assert applied["verified"] is None

    await _call(hass, "undo", job_id=applied["job_id"])

    assert registry.async_get("light.left").unique_id == "left"
    assert registry.async_get("light.right").unique_id == "right"
    assert _read(config_dir, "scenes.yaml") == scene
    assert not [e for e in registry.entities if "rename_tmp" in e]


# -------------------------------------------------------------------- history


async def test_history_lists_runs_newest_first(hass: HomeAssistant, setup: None) -> None:
    first = await _call(hass, "apply", plan_id=await _plan(hass))
    second = await _call(hass, "apply", plan_id=await _plan(hass, **{NEW: "light.sofa"}))

    jobs = (await _call(hass, "history"))["jobs"]

    assert {job["job_id"] for job in jobs} == {first["job_id"], second["job_id"]}
    assert [job["job_id"] for job in jobs] == sorted((j["job_id"] for j in jobs), reverse=True)
    assert all(job["status"] == "done" for job in jobs)
