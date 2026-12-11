"""A run that Home Assistant stops in the middle of.

Nothing of ours runs when the process dies, so the tests cut a run off with an
exception no handler catches. After the next start a repair must be there, and
its dialog must put everything back: files, dashboard, helpers and entity IDs.
"""

import copy
import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.rename_everywhere import jobs
from custom_components.rename_everywhere.adapters import backup
from custom_components.rename_everywhere.const import CONF_KEEP_RUNS, DOMAIN
from custom_components.rename_everywhere.jobs import INTERRUPTED_PREFIX, RenameManager
from custom_components.rename_everywhere.repairs import async_create_fix_flow

LIGHT = "light.awox_tlsr82xx"
SENSOR = "sensor.snzb_02d_temperature"
OTHER = "sensor.outdoor_temperature"
RENAMES = {LIGHT: "light.living_room_ceiling", SENSOR: "sensor.nursery_temperature"}

FILES = {
    "packages/light.yaml": (
        "automation:\n"
        "  - alias: Follow the TV\n"
        "    triggers:\n"
        "      - trigger: state\n"
        f"        entity_id: {LIGHT}\n"
        "    actions:\n"
        "      - action: light.turn_off\n"
        "        target:\n"
        f"          entity_id: {LIGHT}\n"
    ),
    "packages/climate.yaml": (
        "template:\n"
        "  - sensor:\n"
        "      - name: Copy\n"
        f"        state: \"{{{{ states('{SENSOR}') }}}}\"\n"
    ),
    "custom_templates/home.jinja": (
        f"{{% macro on() %}}{{{{ is_state('{LIGHT}', 'on') }}}}{{% endmacro %}}\n"
    ),
}
DASHBOARD = {"views": [{"cards": [{"type": "light", "entity": LIGHT}, {"entity": SENSOR}]}]}
GROUP = {
    "entities": [SENSOR, OTHER],
    "group_type": "sensor",
    "hide_members": False,
    "ignore_non_numeric": False,
    "name": "All temperatures",
    "type": "mean",
}
TEMPLATE = {
    "name": "Too warm",
    "state": "{{ states('" + SENSOR + "') | float(0) > 24 }}",
    "template_type": "binary_sensor",
}


class Crash(BaseException):
    """Home Assistant is gone. No ``except Exception`` sees this."""


class World:
    """The installation of these tests and what it looked like before a run."""

    def __init__(self, hass: HomeAssistant, config_dir: Path, entry: MockConfigEntry) -> None:
        self.hass = hass
        self.config_dir = config_dir
        self.entry = entry
        self.helpers: dict[str, MockConfigEntry] = {}

    @property
    def manager(self) -> RenameManager:
        return self.hass.data[DOMAIN]

    def files(self) -> dict[str, str]:
        return {name: (self.config_dir / name).read_bytes().decode() for name in FILES}

    async def dashboard(self) -> Any:
        return await self.hass.data[LOVELACE_DATA].dashboards[None].async_load(False)

    def jobs(self) -> list[dict]:
        root = self.config_dir / ".rename_everywhere" / "jobs"
        if not root.is_dir():
            return []
        manifests = [
            json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            for folder in root.iterdir()
        ]
        # Oldest first. The folder names sort by the second only.
        return sorted(manifests, key=lambda manifest: manifest["created"])

    def issues(self) -> list[ir.IssueEntry]:
        return [
            issue
            for (domain, issue_id), issue in ir.async_get(self.hass).issues.items()
            if domain == DOMAIN and issue_id.startswith(INTERRUPTED_PREFIX)
        ]

    async def restart(self) -> None:
        """Start the integration again, as after a restart of Home Assistant."""
        assert await self.hass.config_entries.async_reload(self.entry.entry_id)
        await self.hass.async_block_till_done()

    async def assert_as_before(self) -> None:
        assert self.files() == FILES
        assert await self.dashboard() == DASHBOARD
        assert dict(self.helpers["group"].options) == GROUP
        assert dict(self.helpers["template"].options) == TEMPLATE
        registry = er.async_get(self.hass)
        assert registry.async_get(LIGHT).unique_id == "light-1"
        assert registry.async_get(SENSOR).unique_id == "sensor-1"
        for new in RENAMES.values():
            assert registry.async_get(new) is None
        leftovers = [path.name for path in self.config_dir.rglob("*.rename-everywhere-tmp")]
        assert leftovers == []

    async def crash(self, cut: Callable[[], Any], renames: dict[str, str] | None = None) -> None:
        """Preview, then run until the cut ends the process."""
        preview = await self.manager.async_preview(renames or RENAMES)
        assert preview["ok"], preview["problems"]
        with cut(), pytest.raises(Crash):
            await self.manager.async_apply(preview["plan_id"])
        await self.hass.async_block_till_done()

    async def put_back(self, *, force: bool = False) -> dict:
        """Go through the dialog of the repair."""
        (issue,) = self.issues()
        flow = await async_create_fix_flow(self.hass, issue.issue_id, issue.data)
        flow.hass = self.hass
        form = await flow.async_step_init()
        assert (form["type"], form["step_id"]) == ("form", "confirm")
        result = await flow.async_step_confirm({})
        if force:
            assert (result["type"], result["step_id"]) == ("form", "confirm_force")
            result = await flow.async_step_confirm_force({})
        await self.hass.async_block_till_done()
        return result


@pytest.fixture
async def world(hass: HomeAssistant, tmp_path: Path) -> World:
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    for name, text in FILES.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_bytes(text.encode())
    hass.config.config_dir = str(tmp_path)

    registry = er.async_get(hass)
    registry.async_get_or_create("light", "test", "light-1", suggested_object_id="awox_tlsr82xx")
    registry.async_get_or_create(
        "sensor", "test", "sensor-1", suggested_object_id="snzb_02d_temperature"
    )
    registry.async_get_or_create(
        "sensor", "test", "sensor-2", suggested_object_id="outdoor_temperature"
    )
    assert await async_setup_component(hass, "lovelace", {})
    assert await async_setup_component(hass, "repairs", {})
    await hass.data[LOVELACE_DATA].dashboards[None].async_save(copy.deepcopy(DASHBOARD))

    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    made = World(hass, tmp_path, entry)
    for key, domain, options in (("group", "group", GROUP), ("template", "template", TEMPLATE)):
        helper = MockConfigEntry(domain=domain, title=key, options=copy.deepcopy(options))
        helper.add_to_hass(hass)
        assert await hass.config_entries.async_setup(helper.entry_id)
        made.helpers[key] = helper
    await hass.async_block_till_done()
    return made


# ----------------------------------------------------------------- the cuts


def at_step(step: str) -> Callable[[], Any]:
    """Cut the run off right after its log says that this step has begun."""
    real = RenameManager._mark

    async def mark(self, folder, manifest, name):
        await real(self, folder, manifest, name)
        if name == step:
            raise Crash

    return lambda: patch.object(RenameManager, "_mark", mark)


def on_call(
    target: Any, name: str, number: int, counts: Callable[..., bool] = lambda *a, **k: True
):
    """Cut the run off when a function is called for the ``number``-th time."""

    @contextmanager
    def cut() -> Iterator[None]:
        real = getattr(target, name)
        calls = 0

        def wrapper(*args, **kwargs):
            nonlocal calls
            if counts(*args, **kwargs):
                calls += 1
                if calls == number:
                    raise Crash
            return real(*args, **kwargs)

        with patch.object(target, name, wrapper):
            yield

    return cut


def before_the_log_says_done() -> Any:
    real = backup.write_manifest

    def write(folder, manifest):
        if manifest["status"] == backup.STATUS_DONE:
            raise Crash
        return real(folder, manifest)

    return patch.object(backup, "write_manifest", write)


# The twelve steps of a run as the plan counts them, each cut right after it began,
# and the steps that do several things cut between two of them.
STEPS = [
    ("01_lock", at_step(jobs.STEP_LOCK), False),
    ("02_sources_checked", at_step(jobs.STEP_SOURCES), False),
    ("03_ids_checked", at_step(jobs.STEP_PRECHECK), False),
    ("04_backup", at_step(jobs.STEP_BACKUP), False),
    ("04_backup_half_written", on_call(backup, "backup_file", 2), False),
    ("05_log_says_begun", at_step(jobs.STEP_BEGUN), False),
    ("06_files", at_step(jobs.STEP_FILES), False),
    ("06_files_half_written", on_call(backup, "write_text", 2), True),
    ("07_configuration_check", at_step(jobs.STEP_CONFIG_CHECK), True),
    ("08_registry", at_step(jobs.STEP_REGISTRY), True),
    (
        "08_registry_one_of_two_renamed",
        on_call(
            er.EntityRegistry,
            "async_update_entity",
            2,
            lambda *args, **kwargs: "new_entity_id" in kwargs,
        ),
        True,
    ),
    ("09_dashboards", at_step(jobs.STEP_DASHBOARDS), True),
    ("09_settings", at_step(jobs.STEP_SETTINGS), True),
    ("09_settings_one_of_two_saved", on_call(jobs, "async_save_setting", 2), True),
    ("10_reload", at_step(jobs.STEP_RELOAD), True),
    ("10_reload_under_way", on_call(jobs, "async_reload_all", 1), True),
    ("11_verify", at_step(jobs.STEP_VERIFY), True),
    ("11_verify_under_way", on_call(jobs, "async_collect", 1), True),
    ("12_before_the_log_says_done", before_the_log_says_done, True),
]


@pytest.mark.parametrize(
    ("cut", "changed"), [(cut, changed) for _, cut, changed in STEPS], ids=[s[0] for s in STEPS]
)
async def test_a_crash_at_any_step_leads_to_a_repair_that_puts_everything_back(
    hass: HomeAssistant, world: World, cut: Callable[[], Any], changed: bool
) -> None:
    await world.crash(cut)

    # The run left its log behind, still marked as under way.
    (manifest,) = world.jobs()
    assert manifest["status"] == "in_progress"
    assert (world.files() != FILES) is changed

    await world.restart()

    (issue,) = world.issues()
    assert issue.is_fixable
    assert issue.translation_key == "interrupted_run"
    assert issue.issue_id == f"{INTERRUPTED_PREFIX}{manifest['job_id']}"
    assert LIGHT in issue.translation_placeholders["renames"]

    result = await world.put_back()

    assert result["type"] == "create_entry"
    await world.assert_as_before()
    assert world.issues() == []
    (manifest,) = world.jobs()
    assert (manifest["status"], manifest["interrupted"]) == ("rolled_back", True)

    # And the same rename goes through afterwards.
    preview = await world.manager.async_preview(RENAMES)
    done = await world.manager.async_apply(preview["plan_id"])
    assert done["status"] == "done"
    assert done["places_changed"] == 8
    assert er.async_get(hass).async_get(RENAMES[LIGHT]).unique_id == "light-1"


async def test_a_crash_while_two_entities_swap_their_ids(hass: HomeAssistant, world: World) -> None:
    """One of them is parked on a temporary ID when Home Assistant stops."""
    swap = {SENSOR: OTHER, OTHER: SENSOR}
    cut = on_call(
        er.EntityRegistry,
        "async_update_entity",
        2,
        lambda *args, **kwargs: "new_entity_id" in kwargs,
    )

    await world.crash(cut, swap)
    assert er.async_get(hass).async_get(SENSOR) is None

    await world.restart()
    await world.put_back()

    registry = er.async_get(hass)
    assert registry.async_get(SENSOR).unique_id == "sensor-1"
    assert registry.async_get(OTHER).unique_id == "sensor-2"
    assert [entity_id for entity_id in registry.entities if "rename_tmp" in entity_id] == []
    assert world.files() == FILES
    assert dict(world.helpers["group"].options) == GROUP


async def test_the_repair_comes_back_at_every_start_until_it_is_dealt_with(world: World) -> None:
    await world.crash(at_step(jobs.STEP_REGISTRY))

    await world.restart()
    await world.restart()

    assert len(world.issues()) == 1


async def test_the_page_can_put_an_interrupted_run_back_as_well(
    hass: HomeAssistant, world: World
) -> None:
    await world.crash(at_step(jobs.STEP_SETTINGS))
    await world.restart()
    (manifest,) = world.jobs()

    history = await hass.services.async_call(
        DOMAIN, "history", {}, blocking=True, return_response=True
    )
    assert (history["jobs"][0]["status"], history["jobs"][0]["interrupted"]) == (
        "in_progress",
        True,
    )

    result = await hass.services.async_call(
        DOMAIN, "undo", {"job_id": manifest["job_id"]}, blocking=True, return_response=True
    )
    await hass.async_block_till_done()

    assert result["status"] == "rolled_back"
    await world.assert_as_before()
    assert world.issues() == []


async def test_something_edited_since_the_crash_is_asked_about(world: World) -> None:
    await world.crash(at_step(jobs.STEP_REGISTRY))
    edited = world.config_dir / "packages/light.yaml"
    edited.write_text(edited.read_text(encoding="utf-8") + "# my note\n", encoding="utf-8")
    await world.restart()

    result = await world.put_back(force=True)

    assert result["type"] == "create_entry"
    await world.assert_as_before()


async def test_the_dialog_says_when_the_run_was_put_back_meanwhile(world: World) -> None:
    await world.crash(at_step(jobs.STEP_FILES))
    await world.restart()
    (issue,) = world.issues()
    (manifest,) = world.jobs()
    flow = await async_create_fix_flow(world.hass, issue.issue_id, issue.data)
    flow.hass = world.hass
    await world.manager.async_undo(manifest["job_id"])

    result = await flow.async_step_confirm({})

    assert (result["type"], result["reason"]) == ("abort", "already_done")
    assert world.issues() == []


async def test_a_crash_while_following_up_keeps_the_new_id(
    hass: HomeAssistant, world: World
) -> None:
    """The entity was renamed by the user. Only the places go back."""
    registry = er.async_get(hass)
    registry.async_update_entity(SENSOR, new_entity_id=RENAMES[SENSOR])
    preview = await world.manager.async_preview({SENSOR: RENAMES[SENSOR]}, already_renamed=True)
    with at_step(jobs.STEP_RELOAD)(), pytest.raises(Crash):
        await world.manager.async_apply(preview["plan_id"])
    assert world.files() != FILES

    await world.restart()
    await world.put_back()

    assert world.files() == FILES
    assert dict(world.helpers["group"].options) == GROUP
    assert registry.async_get(RENAMES[SENSOR]).unique_id == "sensor-1"
    assert registry.async_get(SENSOR) is None


async def test_an_error_nobody_expects_gets_its_repair_right_away(world: World) -> None:
    """Not a crash, but the run did not finish and did not put itself back either."""
    preview = await world.manager.async_preview(RENAMES)
    with (
        patch.object(jobs, "async_reload_all", side_effect=RuntimeError("boom")),
        pytest.raises(RuntimeError),
    ):
        await world.manager.async_apply(preview["plan_id"])

    assert len(world.issues()) == 1
    await world.put_back()
    await world.assert_as_before()


async def test_a_refused_run_leaves_no_trace(hass: HomeAssistant, world: World) -> None:
    """The entity is gone by the time the preview is applied."""
    preview = await world.manager.async_preview(RENAMES)
    er.async_get(hass).async_remove(LIGHT)

    with pytest.raises(HomeAssistantError) as error:
        await world.manager.async_apply(preview["plan_id"])

    assert error.value.translation_key == "plan_has_problems"
    assert world.jobs() == []
    assert not (world.config_dir / ".rename_everywhere").exists()
    assert world.files() == FILES
    await world.restart()
    assert world.issues() == []


# ---------------------------------------------------------------- retention


async def test_only_the_newest_runs_keep_their_backup(hass: HomeAssistant, world: World) -> None:
    hass.config_entries.async_update_entry(world.entry, options={CONF_KEEP_RUNS: 2})
    await hass.async_block_till_done()
    assert world.manager.keep_runs == 2

    kept: list[str] = []
    for _ in range(2):
        preview = await world.manager.async_preview(RENAMES)
        done = await world.manager.async_apply(preview["plan_id"])
        undone = await world.manager.async_undo(done["job_id"])
        kept.append(undone["job_id"])
    preview = await world.manager.async_preview(RENAMES)
    last = await world.manager.async_apply(preview["plan_id"])

    assert [job["job_id"] for job in world.jobs()] == [kept[1], last["job_id"]]


def test_a_run_that_never_finished_is_never_pruned(tmp_path: Path) -> None:
    for job_id, status in (
        ("20261201-100000-aaaa", "in_progress"),
        ("20261202-100000-bbbb", "done"),
        ("20261203-100000-cccc", "undone"),
        ("20261204-100000-dddd", "rolled_back"),
    ):
        backup.write_manifest(
            backup.job_dir(tmp_path, job_id), {"job_id": job_id, "status": status}
        )

    removed = backup.prune_jobs(tmp_path, 1)

    assert sorted(removed) == ["20261202-100000-bbbb", "20261203-100000-cccc"]
    left = sorted(path.name for path in (tmp_path / backup.JOBS_FOLDER).iterdir())
    assert left == ["20261201-100000-aaaa", "20261204-100000-dddd"]


def test_runs_begun_within_one_second_are_told_apart_by_their_start(tmp_path: Path) -> None:
    for job_id, created in (
        ("20261201-100000-ffff", "2026-12-01T10:00:00.100000+00:00"),
        ("20261201-100000-0000", "2026-12-01T10:00:00.900000+00:00"),
    ):
        backup.write_manifest(
            backup.job_dir(tmp_path, job_id),
            {"job_id": job_id, "status": "done", "created": created},
        )

    assert [m["job_id"] for m in backup.list_manifests(tmp_path)] == [
        "20261201-100000-0000",
        "20261201-100000-ffff",
    ]
    assert backup.prune_jobs(tmp_path, 1) == ["20261201-100000-ffff"]


def test_what_a_write_that_never_finished_left_behind_is_removed(tmp_path: Path) -> None:
    (tmp_path / "a.yaml").write_text("a: 1\n", encoding="utf-8")
    leftover = tmp_path / "a.yaml.rename-everywhere-tmp"
    leftover.write_text("a: 2\n", encoding="utf-8")

    backup.remove_temporary(tmp_path, "a.yaml")
    backup.remove_temporary(tmp_path, "a.yaml")

    assert not leftover.exists()
    assert (tmp_path / "a.yaml").read_text(encoding="utf-8") == "a: 1\n"
