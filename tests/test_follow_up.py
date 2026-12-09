"""Following up on a rename the user made elsewhere in Home Assistant.

The entity registry tells us about the rename. A few seconds later a repair
says how many places still use the old ID, and its dialog updates them.
"""

from datetime import timedelta
from http import HTTPStatus
from pathlib import Path

import pytest
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.rename_everywhere.const import DOMAIN, PANEL_URL
from custom_components.rename_everywhere.watcher import DEBOUNCE_SECONDS

OLD = "light.awox_tlsr82xx"
NEW = "light.living_room_ceiling"
NEWER = "light.ceiling"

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
PACKAGE_FILE = "packages/light.yaml"
MACRO_FILE = "custom_templates/home.jinja"
# Two in the package (the comment does not count), one macro, one dashboard card.
PLACES = 4


@pytest.fixture
async def config_dir(hass: HomeAssistant, tmp_path: Path) -> Path:
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "light.yaml").write_bytes(PACKAGE.encode())
    (tmp_path / "custom_templates").mkdir()
    (tmp_path / "custom_templates" / "home.jinja").write_bytes(MACROS.encode())
    hass.config.config_dir = str(tmp_path)
    return tmp_path


@pytest.fixture
async def entry(hass: HomeAssistant, config_dir: Path) -> MockConfigEntry:
    """The entity, a dashboard that shows it, the repairs and the integration."""
    er.async_get(hass).async_get_or_create(
        "light", "test", "unique-1", suggested_object_id="awox_tlsr82xx"
    )
    assert await async_setup_component(hass, "lovelace", {})
    assert await async_setup_component(hass, "repairs", {})
    await (
        hass.data[LOVELACE_DATA]
        .dashboards[None]
        .async_save({"views": [{"cards": [{"type": "light", "entity": OLD}]}]})
    )
    config_entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry


def _rename(hass: HomeAssistant, old: str, new: str) -> None:
    """Rename the way the entity settings dialog does."""
    er.async_get(hass).async_update_entity(old, new_entity_id=new)


async def _wait(hass: HomeAssistant, seconds: float = DEBOUNCE_SECONDS + 1) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
    await hass.async_block_till_done()


def _issues(hass: HomeAssistant) -> list[ir.IssueEntry]:
    return [issue for (domain, _), issue in ir.async_get(hass).issues.items() if domain == DOMAIN]


async def _call(hass: HomeAssistant, action: str, **data):
    return await hass.services.async_call(DOMAIN, action, data, blocking=True, return_response=True)


def _read(config_dir: Path, name: str) -> str:
    return (config_dir / name).read_bytes().decode()


async def _dashboard_entity(hass: HomeAssistant) -> str:
    config = await hass.data[LOVELACE_DATA].dashboards[None].async_load(False)
    return config["views"][0]["cards"][0]["entity"]


# ----------------------------------------------------------------- the repair


async def test_rename_elsewhere_raises_a_repair_with_the_place_count(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    _rename(hass, OLD, NEW)
    await hass.async_block_till_done()
    # Not at once: a series of renames should end up together.
    assert _issues(hass) == []

    await _wait(hass)

    (issue,) = _issues(hass)
    assert issue.translation_key == "follow_up_one"
    assert issue.translation_placeholders == {"old": OLD, "new": NEW, "places": str(PLACES)}
    assert issue.is_fixable
    assert not issue.is_persistent


async def test_no_repair_when_nothing_uses_the_old_id(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    er.async_get(hass).async_get_or_create("switch", "test", "plug", suggested_object_id="plug")
    _rename(hass, "switch.plug", "switch.coffee_machine")
    await _wait(hass)

    assert _issues(hass) == []


async def test_a_series_of_renames_ends_up_in_one_repair(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path
) -> None:
    registry = er.async_get(hass)
    lines = ["group:", "  all_plugs:", "    entities:"]
    for number in range(10):
        registry.async_get_or_create(
            "switch", "test", f"plug-{number}", suggested_object_id=f"plug_{number}"
        )
        lines.append(f"      - switch.plug_{number}")
    (config_dir / "packages" / "plugs.yaml").write_bytes(("\n".join(lines) + "\n").encode())

    for number in range(10):
        _rename(hass, f"switch.plug_{number}", f"switch.kitchen_plug_{number}")
        # Less than the waiting time lies between two renames.
        await _wait(hass, DEBOUNCE_SECONDS - 2)
        assert _issues(hass) == []
    await _wait(hass)

    (issue,) = _issues(hass)
    assert issue.translation_key == "follow_up_many"
    assert issue.translation_placeholders == {"count": "10", "places": "10"}


async def test_a_later_rename_gets_its_own_repair(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path
) -> None:
    """Ignoring one repair must not hide the next one."""
    er.async_get(hass).async_get_or_create("switch", "test", "plug", suggested_object_id="plug")
    (config_dir / "packages" / "plug.yaml").write_bytes(
        b"group:\n  plugs:\n    entities:\n      - switch.plug\n"
    )
    _rename(hass, OLD, NEW)
    await _wait(hass)
    _rename(hass, "switch.plug", "switch.coffee_machine")
    await _wait(hass)

    assert sorted(issue.translation_placeholders["old"] for issue in _issues(hass)) == [
        OLD,
        "switch.plug",
    ]


async def test_renaming_back_closes_the_repair(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    assert len(_issues(hass)) == 1

    _rename(hass, NEW, OLD)
    await _wait(hass)

    assert _issues(hass) == []


async def test_renaming_on_moves_the_repair_to_the_latest_id(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    _rename(hass, NEW, NEWER)
    await _wait(hass)

    (issue,) = _issues(hass)
    assert issue.translation_placeholders == {"old": OLD, "new": NEWER, "places": str(PLACES)}


async def test_old_id_in_use_again_closes_the_repair(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """A replacement device under the old ID: the references are right again."""
    _rename(hass, OLD, NEW)
    await _wait(hass)
    assert len(_issues(hass)) == 1

    er.async_get(hass).async_get_or_create(
        "light", "test", "replacement", suggested_object_id="awox_tlsr82xx"
    )
    await _wait(hass)

    assert _issues(hass) == []


async def test_removing_the_renamed_entity_closes_the_repair(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)

    er.async_get(hass).async_remove(NEW)
    await _wait(hass)

    assert _issues(hass) == []


async def test_editing_by_hand_closes_the_repair_on_the_next_look(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)

    (config_dir / PACKAGE_FILE).write_bytes(PACKAGE.replace(OLD, NEW).encode())
    (config_dir / MACRO_FILE).write_bytes(MACROS.replace(OLD, NEW).encode())
    await (
        hass.data[LOVELACE_DATA]
        .dashboards[None]
        .async_save({"views": [{"cards": [{"type": "light", "entity": NEW}]}]})
    )
    assert (await _call(hass, "pending"))["batches"] == []
    assert _issues(hass) == []


# ------------------------------------------------------------------ own runs


async def test_own_runs_raise_no_repair(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    """Even when a place is left out on purpose and keeps the old ID."""
    plan = await _call(hass, "preview", entity_id=OLD, new_entity_id=NEW)
    result = await _call(hass, "apply", plan_id=plan["plan_id"], skip={MACRO_FILE: [0]})
    assert result["places_left"] == 2
    await _wait(hass)
    assert _issues(hass) == []

    await _call(hass, "undo", job_id=result["job_id"])
    await _wait(hass)
    assert _issues(hass) == []
    assert er.async_get(hass).async_get(OLD) is not None


async def test_an_own_run_moves_an_open_repair_along(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    """Renamed elsewhere first, then renamed on with the page."""
    _rename(hass, OLD, NEW)
    await _wait(hass)

    plan = await _call(hass, "preview", entity_id=NEW, new_entity_id=NEWER)
    await _call(hass, "apply", plan_id=plan["plan_id"])
    await _wait(hass)

    (issue,) = _issues(hass)
    assert issue.translation_placeholders == {"old": OLD, "new": NEWER, "places": str(PLACES)}


# ------------------------------------------------------------- fixing it


async def _fix(hass: HomeAssistant, hass_client, issue_id: str) -> tuple[dict, dict]:
    """Open the repair's dialog and submit it, as the frontend does."""
    client = await hass_client()
    response = await client.post(
        "/api/repairs/issues/fix", json={"handler": DOMAIN, "issue_id": issue_id}
    )
    assert response.status == HTTPStatus.OK
    form = await response.json()
    if form["type"] != "form":
        return form, {}
    response = await client.post(f"/api/repairs/issues/fix/{form['flow_id']}", json={})
    assert response.status == HTTPStatus.OK
    await hass.async_block_till_done()
    return form, await response.json()


async def test_the_dialog_updates_the_places_and_closes_the_repair(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path, hass_client
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    (issue,) = _issues(hass)

    form, done = await _fix(hass, hass_client, issue.issue_id)

    # One place is a comment, so the dialog says what it leaves alone.
    assert form["step_id"] == "confirm_partial"
    assert form["description_placeholders"] == {
        "renames": f"- `{OLD}` → `{NEW}` ({PLACES})",
        "places": str(PLACES),
        "sources": f"`{MACRO_FILE}`, `{PACKAGE_FILE}`, the default dashboard",
        "uncertain": "1",
        "warnings": "0",
        "notices": "0",
        "page": PANEL_URL,
    }
    assert done["type"] == "create_entry"

    assert _read(config_dir, PACKAGE_FILE) == PACKAGE.replace(OLD, NEW).replace(
        f"# Ceiling light: {NEW}", f"# Ceiling light: {OLD}"
    )
    assert _read(config_dir, MACRO_FILE) == MACROS.replace(OLD, NEW)
    assert await _dashboard_entity(hass) == NEW
    assert er.async_get(hass).async_get(NEW).unique_id == "unique-1"

    assert _issues(hass) == []
    await _wait(hass)
    # The comment still names the old ID. That is no reason for a new repair.
    assert _issues(hass) == []

    (job,) = (await _call(hass, "history"))["jobs"]
    assert job["status"] == "done"
    assert job["already_renamed"] is True
    assert job["renames"] == {OLD: NEW}
    assert job["places"] == PLACES


async def test_the_dialog_follows_a_rename_made_twice(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path, hass_client
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    _rename(hass, NEW, NEWER)
    await _wait(hass)
    (issue,) = _issues(hass)

    _, done = await _fix(hass, hass_client, issue.issue_id)

    assert done["type"] == "create_entry"
    assert _read(config_dir, MACRO_FILE) == MACROS.replace(OLD, NEWER)
    assert await _dashboard_entity(hass) == NEWER


async def test_the_dialog_says_so_when_nothing_is_left(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path, hass_client
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    (issue,) = _issues(hass)
    (config_dir / PACKAGE_FILE).write_bytes(b"automation: []\n")
    (config_dir / MACRO_FILE).write_bytes(b"\n")
    await hass.data[LOVELACE_DATA].dashboards[None].async_save({"views": []})

    form, _ = await _fix(hass, hass_client, issue.issue_id)

    assert form["type"] == "abort"
    assert form["reason"] == "nothing_left"
    assert _issues(hass) == []


async def test_a_failed_run_changes_nothing_and_keeps_the_repair(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path, hass_client
) -> None:
    """The file is edited between opening the dialog and submitting it."""
    _rename(hass, OLD, NEW)
    await _wait(hass)
    (issue,) = _issues(hass)

    client = await hass_client()
    response = await client.post(
        "/api/repairs/issues/fix", json={"handler": DOMAIN, "issue_id": issue.issue_id}
    )
    form = await response.json()
    edited = PACKAGE + "# edited in between\n"
    (config_dir / PACKAGE_FILE).write_bytes(edited.encode())
    response = await client.post(f"/api/repairs/issues/fix/{form['flow_id']}", json={})
    done = await response.json()

    assert done["type"] == "abort"
    assert done["reason"] == "failed"
    assert _read(config_dir, PACKAGE_FILE) == edited
    assert _read(config_dir, MACRO_FILE) == MACROS
    assert len(_issues(hass)) == 1


async def test_undoing_a_follow_up_run_reopens_the_repair(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path, hass_client
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    (issue,) = _issues(hass)
    await _fix(hass, hass_client, issue.issue_id)
    (job,) = (await _call(hass, "history"))["jobs"]

    result = await _call(hass, "undo", job_id=job["job_id"])
    await _wait(hass, 1)

    assert sorted(result["files_restored"]) == [MACRO_FILE, PACKAGE_FILE]
    assert _read(config_dir, PACKAGE_FILE) == PACKAGE
    # The entity keeps the ID the user gave it.
    assert er.async_get(hass).async_get(NEW) is not None
    (reopened,) = _issues(hass)
    assert reopened.translation_placeholders == {"old": OLD, "new": NEW, "places": str(PLACES)}


# ------------------------------------------------------------------ the page


async def test_pending_lists_what_waits_and_leaves_out_what_was_ignored(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    assert (await _call(hass, "pending"))["batches"] == []

    _rename(hass, OLD, NEW)
    await _wait(hass)
    (issue,) = _issues(hass)

    (batch,) = (await _call(hass, "pending"))["batches"]
    assert batch["id"] == issue.issue_id
    assert batch["renames"] == {OLD: NEW}
    assert batch["places"] == {OLD: PLACES}

    ir.async_ignore_issue(hass, DOMAIN, issue.issue_id, True)
    assert (await _call(hass, "pending"))["batches"] == []


async def test_the_page_can_follow_up_with_single_places_left_out(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)

    plan = await _call(hass, "preview", renames={OLD: NEW}, already_renamed=True)
    assert plan["ok"] is True
    assert plan["already_renamed"] is True
    result = await _call(hass, "apply", plan_id=plan["plan_id"], skip={MACRO_FILE: [0]})

    assert result["already_renamed"] is True
    assert result["entities_renamed"] == []
    assert result["places_changed"] == PLACES - 1
    assert _read(config_dir, MACRO_FILE) == MACROS
    # What the user left out on purpose does not come back as a repair.
    await _wait(hass)
    assert _issues(hass) == []
    assert (await _call(hass, "pending"))["batches"] == []


async def test_following_up_is_refused_while_the_old_id_exists(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    plan = await _call(hass, "preview", renames={OLD: NEW}, already_renamed=True)

    assert plan["ok"] is False
    assert sorted(problem["code"] for problem in plan["problems"]) == [
        "old_id_in_use",
        "target_missing",
    ]


# ----------------------------------------------------------- restart, removal


async def test_open_renames_come_back_after_a_restart(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    (issue,) = _issues(hass)
    await _wait(hass, 2)  # lets the delayed save happen

    assert await hass.config_entries.async_unload(entry.entry_id)
    # Home Assistant does not keep this kind of repair over a restart.
    ir.async_delete_issue(hass, DOMAIN, issue.issue_id)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    (again,) = _issues(hass)
    assert again.issue_id == issue.issue_id
    assert again.translation_placeholders == {"old": OLD, "new": NEW, "places": str(PLACES)}


async def test_removing_the_integration_removes_its_repairs(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    _rename(hass, OLD, NEW)
    await _wait(hass)
    await _wait(hass, 2)
    assert len(_issues(hass)) == 1

    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()

    assert _issues(hass) == []


async def test_the_dialog_is_short_when_every_place_can_be_changed(
    hass: HomeAssistant, entry: MockConfigEntry, config_dir: Path, hass_client
) -> None:
    er.async_get(hass).async_get_or_create("switch", "test", "plug", suggested_object_id="plug")
    (config_dir / "packages" / "plug.yaml").write_bytes(
        b"group:\n  plugs:\n    entities:\n      - switch.plug\n"
    )
    _rename(hass, "switch.plug", "switch.coffee_machine")
    await _wait(hass)
    (issue,) = _issues(hass)

    form, done = await _fix(hass, hass_client, issue.issue_id)

    assert form["step_id"] == "confirm"
    assert done["type"] == "create_entry"
    assert _read(config_dir, "packages/plug.yaml").endswith("- switch.coffee_machine\n")
