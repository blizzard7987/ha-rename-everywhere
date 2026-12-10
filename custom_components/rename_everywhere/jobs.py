"""Previewing, applying and undoing renames.

Applying follows a fixed order and can put everything back at every step:

1. Work out the new state of every file and dashboard. A source that changed
   since the preview stops the run before anything is written.
2. Back up every source that will change.
3. Write the files, then run Home Assistant's configuration check. New errors
   put the files back.
4. Rename the entities in the registry.
5. Save the dashboards, then the helpers, the energy settings and the persons.
   Home Assistant follows a rename in some of these by itself, so they are
   read again here and only what still holds an old ID is written.
6. Reload.

A run can also follow a rename the user made elsewhere. Then step 4 has happened
already and the rest is the same.

Every run keeps a log in its folder, the manifest. It is written when the run
begins and again before every step, with the name of that step. If Home
Assistant stops in the middle, the log is still marked as in progress at the next
start. A repair then offers to put everything back, which works from what is
found on disk and in the registry and not from the step the log names.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import secrets
from collections.abc import Mapping
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util

from .adapters import backup
from .adapters.lovelace import async_get_storage_dashboards, async_load_dashboard
from .adapters.registry import RegistryRenameError, async_rename_entities, async_revert_steps
from .adapters.settings import (
    Setting,
    async_load_setting,
    async_save_setting,
    is_setting,
)
from .adapters.system import RELOAD_OK, RELOAD_SKIPPED, async_config_errors, async_reload_all
from .const import DEFAULT_KEEP_RUNS, DOMAIN
from .engine.models import TreeFinding
from .engine.planner import (
    Plan,
    apply_text_change,
    apply_tree_change,
    check_renames,
    finding_key,
    select,
    text_digest,
    tree_digest,
)
from .engine.rewrite import SourceChangedError, settle_tree_findings
from .preview import Preview, as_response, async_collect, notice_as_dict

if TYPE_CHECKING:
    from .watcher import RenameWatcher

_LOGGER = logging.getLogger(__name__)

SETTINGS_GROUP = "settings"
# Renaming back right after a rename can find the old ID still on its way out.
REVERT_TRIES = 10
REVERT_PAUSE = 0.2

# The steps of a run in their order. The run log names the one that was reached.
STEP_LOCK = "lock"
STEP_SOURCES = "sources"
STEP_PRECHECK = "precheck"
STEP_BACKUP = "backup"
STEP_BEGUN = "begun"
STEP_FILES = "files"
STEP_CONFIG_CHECK = "config_check"
STEP_REGISTRY = "registry"
STEP_DASHBOARDS = "dashboards"
STEP_SETTINGS = "settings"
STEP_RELOAD = "reload"
STEP_VERIFY = "verify"
# Up to and including the backup nothing in the configuration has changed.
STEPS_WITHOUT_CHANGES = frozenset({STEP_LOCK, STEP_SOURCES, STEP_PRECHECK, STEP_BACKUP})

ISSUE_INTERRUPTED = "interrupted_run"
INTERRUPTED_PREFIX = "interrupted_"

PLAN_LIFETIME = timedelta(hours=24)
MAX_PLANS = 20
MANIFEST_VERSION = 1


def _error(key: str, **placeholders: str) -> HomeAssistantError:
    return HomeAssistantError(
        translation_domain=DOMAIN, translation_key=key, translation_placeholders=placeholders
    )


class RenameManager:
    """Holds the previews and runs one rename at a time."""

    def __init__(self, hass: HomeAssistant, keep_runs: int = DEFAULT_KEEP_RUNS) -> None:
        self.hass = hass
        self.keep_runs = keep_runs
        self._plans: dict[str, tuple[datetime, Preview]] = {}
        self._lock = asyncio.Lock()
        self._own_steps: set[tuple[str, str]] = set()
        self.watcher: RenameWatcher | None = None

    @callback
    def _note_own_step(self, old: str, new: str) -> None:
        self._own_steps.add((old, new))

    @callback
    def async_take_own_step(self, old: str, new: str) -> bool:
        """Tell whether a rename seen in the registry was made by a run of ours."""
        if (old, new) in self._own_steps:
            self._own_steps.discard((old, new))
            return True
        return False

    # ----------------------------------------------------------------- preview

    async def async_preview(
        self, renames: Mapping[str, str], *, already_renamed: bool = False
    ) -> dict[str, Any]:
        """Search the configuration and remember the result for a later apply."""
        preview = await async_collect(self.hass, renames, already_renamed=already_renamed)
        now = dt_util.utcnow()
        self._plans = {
            plan_id: (created, stored)
            for plan_id, (created, stored) in self._plans.items()
            if now - created < PLAN_LIFETIME
        }
        while len(self._plans) >= MAX_PLANS:
            del self._plans[next(iter(self._plans))]
        plan_id = secrets.token_hex(8)
        self._plans[plan_id] = (now, preview)
        return as_response(preview, plan_id)

    # ------------------------------------------------------------------- apply

    async def async_apply(
        self,
        plan_id: str,
        *,
        include_uncertain: bool = False,
        skip: Mapping[str, list[int]] | None = None,
    ) -> dict[str, Any]:
        """Carry out a previewed rename."""
        async with self._lock:
            stored = self._plans.get(plan_id)
            if stored is None or dt_util.utcnow() - stored[0] >= PLAN_LIFETIME:
                raise _error("unknown_plan")
            preview = stored[1]
            if preview.problems:
                raise _error("plan_has_problems")
            self._own_steps.clear()
            # The run log starts with the run, so a crash at any point leaves a trace.
            job_id = backup.new_job_id(dt_util.now())
            folder = backup.job_dir(self.hass.config.config_dir, job_id)
            manifest: dict[str, Any] = {
                "version": MANIFEST_VERSION,
                "job_id": job_id,
                "created": dt_util.utcnow().isoformat(),
                "status": backup.STATUS_IN_PROGRESS,
                "renames": dict(preview.plan.renames),
                "already_renamed": preview.already_renamed,
                # The renames a repair is open for. Undoing the run opens it again.
                "watched": [
                    old
                    for old, new in preview.plan.renames.items()
                    if self.watcher is not None and self.watcher.async_is_watching(old, new)
                ],
                "places": 0,
                "files": [],
                "dashboards": [],
                "settings": [],
                "registry_steps": [],
                "entities": {},
            }
            await self._mark(folder, manifest, STEP_LOCK)
            try:
                result = await self._apply(
                    preview.plan,
                    include_uncertain,
                    skip or {},
                    preview.already_renamed,
                    folder,
                    manifest,
                )
            except Exception:
                if manifest["step"] in STEPS_WITHOUT_CHANGES:
                    # Refused before anything was changed: there is no run to keep.
                    await self.hass.async_add_executor_job(backup.remove_job, folder)
                elif manifest["status"] == backup.STATUS_IN_PROGRESS:
                    # Failed in a way nothing here expects. Offer the way back now
                    # and not only after the next start.
                    self._async_raise_interrupted(manifest)
                raise
            del self._plans[plan_id]
            if self.watcher is not None:
                self.watcher.async_resolved(dict(preview.plan.renames))
            return result

    async def _apply(
        self,
        plan: Plan,
        include_uncertain: bool,
        skip: Mapping[str, list[int]],
        already_renamed: bool,
        folder: Path,
        manifest: dict[str, Any],
    ) -> dict[str, Any]:
        hass = self.hass
        config_dir = hass.config.config_dir
        job_id = manifest["job_id"]

        def _skip_keys(name: str, findings: tuple[Any, ...]) -> set[tuple[Any, ...]]:
            indexes = set(skip.get(name, ()))
            return {finding_key(f) for i, f in enumerate(findings) if i in indexes}

        # 1. New state of every source. Nothing is written yet.
        await self._mark(folder, manifest, STEP_SOURCES)
        places = 0

        def _new_texts() -> dict[str, str]:
            nonlocal places
            texts: dict[str, str] = {}
            for change in plan.text_changes:
                if not change.findings:
                    continue
                current = backup.read_text(config_dir, change.name)
                keys = _skip_keys(change.name, change.findings)
                new = apply_text_change(
                    change, current, include_uncertain=include_uncertain, skip=keys
                )
                if new != current:
                    texts[change.name] = new
                    places += len(
                        select(change.findings, include_uncertain=include_uncertain, skip=keys)
                    )
            return texts

        try:
            texts = await hass.async_add_executor_job(_new_texts)
        except (SourceChangedError, OSError, UnicodeDecodeError) as err:
            raise _error("source_changed", source=str(err)) from err

        dashboards = async_get_storage_dashboards(hass) or {}
        boards: dict[str, tuple[Any, Any, Any]] = {}
        # Settings: the state before the run and the places chosen in it.
        settings: dict[str, tuple[Setting, list[TreeFinding]]] = {}
        for change in plan.tree_changes:
            if not change.findings:
                continue
            if is_setting(change.name):
                setting = await async_load_setting(hass, change.name)
                if setting is None or tree_digest(setting.data) != change.digest:
                    raise _error("source_changed", source=change.name)
                chosen = select(
                    change.findings,
                    include_uncertain=include_uncertain,
                    skip=_skip_keys(change.name, change.findings),
                )
                if chosen:
                    settings[change.name] = (setting, chosen)
                    places += len(chosen)
                continue
            dashboard = dashboards.get(change.name)
            current = await async_load_dashboard(dashboard) if dashboard is not None else None
            if current is None:
                raise _error("source_changed", source=change.name)
            keys = _skip_keys(change.name, change.findings)
            try:
                new = apply_tree_change(
                    change, current, include_uncertain=include_uncertain, skip=keys
                )
            except SourceChangedError as err:
                raise _error("source_changed", source=str(err)) from err
            if new != current:
                boards[change.name] = (dashboard, current, new)
                places += len(
                    select(change.findings, include_uncertain=include_uncertain, skip=keys)
                )

        # The IDs may have changed since the preview: checked again right before the run.
        await self._mark(folder, manifest, STEP_PRECHECK)
        registry = er.async_get(hass)
        known = set(registry.entities) | set(hass.states.async_entity_ids())
        if check_renames(plan.renames, known, already_renamed=already_renamed):
            raise _error("plan_has_problems")
        errors_before = set(await async_config_errors(hass)) if texts else set()

        # 2. Backup. The run log gets everything a roll back after a crash needs.
        manifest.update(
            {
                "places": places,
                "files": [
                    {
                        "name": name,
                        "before": plan.change_for(name).digest,
                        "after": text_digest(new),
                    }
                    for name, new in texts.items()
                ],
                "dashboards": [
                    {"name": name, "before": tree_digest(before), "after": tree_digest(after)}
                    for name, (_, before, after) in boards.items()
                ],
                "settings": [
                    {
                        "name": name,
                        "kind": setting.kind,
                        "title": setting.title,
                        "before": tree_digest(setting.data),
                        "after": None,
                    }
                    for name, (setting, _) in settings.items()
                ],
                # The registry's own ID of every entity: it stays when the entity ID
                # changes, so the way back does not depend on how far the run got.
                "entities": {}
                if already_renamed
                else {
                    old: entry.id
                    for old in plan.renames
                    if (entry := registry.async_get(old)) is not None
                },
            }
        )
        await self._mark(folder, manifest, STEP_BACKUP)

        def _prepare() -> None:
            for name in texts:
                backup.backup_file(folder, config_dir, name)
            for index, (name, (_, before, _after)) in enumerate(boards.items()):
                backup.backup_data(folder, index, name, before)
            for index, (name, (setting, _)) in enumerate(settings.items()):
                backup.backup_data(folder, index, name, setting.data, SETTINGS_GROUP)

        try:
            await hass.async_add_executor_job(_prepare)
        except OSError as err:
            raise _error("write_failed", detail=str(err)) from err
        await self._mark(folder, manifest, STEP_BEGUN)

        def _restore_files() -> None:
            for name in texts:
                backup.restore_file(folder, config_dir, name)

        async def _roll_back(steps: list[tuple[str, str]]) -> None:
            stuck = async_revert_steps(hass, steps, self._note_own_step)
            for _ in range(REVERT_TRIES):
                if not stuck:
                    break
                await asyncio.sleep(REVERT_PAUSE)
                stuck = async_revert_steps(hass, list(reversed(stuck)), self._note_own_step)
            if stuck:
                _LOGGER.error("Could not rename back during roll back: %s", stuck)
                manifest["entities_not_restored"] = [list(step) for step in stuck]
            await self._restore_settings(
                {name: setting.data for name, (setting, _) in settings.items()}
            )
            await hass.async_add_executor_job(_restore_files)
            await self._finish(folder, manifest, backup.STATUS_ROLLED_BACK)

        # 3. Files, then the configuration check.
        def _write_files() -> None:
            for name, new in texts.items():
                backup.write_text(config_dir, name, new)

        await self._mark(folder, manifest, STEP_FILES)
        try:
            await hass.async_add_executor_job(_write_files)
        except OSError as err:
            await _roll_back([])
            raise _error("write_failed", detail=str(err)) from err

        await self._mark(folder, manifest, STEP_CONFIG_CHECK)
        if texts:
            new_errors = [e for e in await async_config_errors(hass) if e not in errors_before]
            if new_errors:
                await _roll_back([])
                raise _error("config_check_failed", errors="\n".join(new_errors[:5]))

        # 4. Registry. Nothing to do when the user renamed the entities already.
        await self._mark(folder, manifest, STEP_REGISTRY)
        try:
            steps = (
                []
                if already_renamed
                else async_rename_entities(hass, plan.renames, self._note_own_step)
            )
        except RegistryRenameError as err:
            await _roll_back(err.done)
            raise _error("rename_failed", detail=str(err)) from err
        manifest["registry_steps"] = [list(step) for step in steps]

        # 5. Dashboards.
        await self._mark(folder, manifest, STEP_DASHBOARDS)
        saved: list[tuple[Any, Any]] = []
        try:
            for dashboard, before, after in boards.values():
                await dashboard.async_save(after)
                saved.append((dashboard, before))
        except Exception as err:
            for dashboard, before in reversed(saved):
                try:
                    await dashboard.async_save(before)
                except Exception:
                    _LOGGER.exception("Could not restore a dashboard during roll back")
            await _roll_back(steps)
            raise _error("dashboard_failed", detail=str(err)) from err

        # Helpers, energy, persons. Home Assistant may have followed the rename
        # in some of them just now; what it did is left alone.
        await self._mark(folder, manifest, STEP_SETTINGS)
        written: list[str] = []
        try:
            if settings:
                await asyncio.sleep(0)
            for name, (before, chosen) in settings.items():
                current = await async_load_setting(hass, name)
                if current is None:
                    raise LookupError(f"{name} is gone")
                new = settle_tree_findings(before.data, current.data, chosen)
                if new is not None:
                    await async_save_setting(hass, name, new)
                    written.append(name)
        except Exception as err:
            for dashboard, before in reversed(saved):
                try:
                    await dashboard.async_save(before)
                except Exception:
                    _LOGGER.exception("Could not restore a dashboard during roll back")
            await _roll_back(steps)
            raise _error("setting_failed", detail=str(err)) from err

        # 6. Reload.
        await self._mark(folder, manifest, STEP_RELOAD)
        reload_state, reload_failed = (
            await async_reload_all(hass) if texts else (RELOAD_SKIPPED, [])
        )
        manifest["reload"] = reload_state

        # 7. Search again: only the places that were left out on purpose may remain.
        # With a swap every new ID is also an old one, so a second search says nothing.
        await self._mark(folder, manifest, STEP_VERIFY)
        places_left = plan.count() - places
        verified: bool | None = None
        notices_left: list[dict[str, Any]] | None = None
        if not set(plan.renames) & set(plan.renames.values()):
            try:
                again = await async_collect(hass, plan.renames, already_renamed=already_renamed)
            except Exception:
                # The run itself is complete. Do not lose it over the check.
                _LOGGER.exception("Could not search again after the rename")
            else:
                found = again.plan.count()
                notices_left = [notice_as_dict(notice) for notice in again.notices]
                # Fewer is fine: Home Assistant follows some helpers whatever was chosen.
                verified = found <= places_left
                if not verified:
                    _LOGGER.warning(
                        "After the rename %s places still use an old ID, expected %s",
                        found,
                        places_left,
                    )
                places_left = found
        # What the settings look like now, so an undo can tell a later change.
        for index, name in enumerate(settings):
            left = await async_load_setting(hass, name)
            manifest["settings"][index]["after"] = (
                tree_digest(left.data) if left is not None else None
            )
        manifest["places_left"] = places_left
        manifest["verified"] = verified
        await self._finish(folder, manifest, backup.STATUS_DONE)

        return {
            "job_id": job_id,
            "status": backup.STATUS_DONE,
            "already_renamed": already_renamed,
            "places_changed": places,
            "places_left": places_left,
            "verified": verified,
            "warnings": plan.warning_count,
            "files_changed": list(texts),
            "dashboards_changed": list(boards),
            "settings_changed": [
                {"name": name, "kind": setting.kind, "title": setting.title}
                for name, (setting, _) in settings.items()
            ],
            "settings_written": written,
            "notices_left": notices_left,
            "entities_renamed": [list(step) for step in steps],
            "reload": reload_state,
            "reload_failed": reload_failed,
            "restart_recommended": bool(texts) and reload_state != RELOAD_OK,
        }

    # -------------------------------------------------------------------- undo

    async def async_undo(self, job_id: str, *, force: bool = False) -> dict[str, Any]:
        """Put everything back that a run changed."""
        async with self._lock:
            hass = self.hass
            config_dir = hass.config.config_dir
            try:
                folder = backup.job_dir(config_dir, job_id)
            except ValueError as err:
                raise _error("unknown_job") from err
            manifest = await hass.async_add_executor_job(backup.read_manifest, folder)
            if manifest is None:
                raise _error("unknown_job")
            if manifest["status"] not in (backup.STATUS_DONE, backup.STATUS_IN_PROGRESS):
                raise _error("job_not_undoable", status=manifest["status"])
            # A run that never finished: Home Assistant stopped in the middle of it.
            interrupted = manifest["status"] == backup.STATUS_IN_PROGRESS

            # A source is ours to restore if it still looks as we left it, or as it
            # was before (an interrupted run may not have reached it).
            def _file_state() -> tuple[list[str], list[str]]:
                to_restore: list[str] = []
                conflicts: list[str] = []
                for entry in manifest["files"]:
                    try:
                        digest = text_digest(backup.read_text(config_dir, entry["name"]))
                    except OSError, UnicodeDecodeError:
                        digest = ""
                    if digest == entry["after"]:
                        to_restore.append(entry["name"])
                    elif digest != entry["before"]:
                        conflicts.append(entry["name"])
                return to_restore, conflicts

            files, conflicts = await hass.async_add_executor_job(_file_state)

            dashboards = async_get_storage_dashboards(hass) or {}
            boards: list[tuple[int, Any]] = []
            for index, entry in enumerate(manifest["dashboards"]):
                dashboard = dashboards.get(entry["name"])
                current = await async_load_dashboard(dashboard) if dashboard is not None else None
                digest = tree_digest(current) if current is not None else ""
                if digest == entry["after"]:
                    boards.append((index, dashboard))
                elif digest != entry["before"]:
                    conflicts.append(entry["name"])
                    if force and dashboard is not None:
                        boards.append((index, dashboard))

            # Settings are put back after the IDs, see below.
            settings: list[tuple[int, dict[str, Any]]] = []
            for index, entry in enumerate(manifest.get("settings", [])):
                setting = await async_load_setting(hass, entry["name"])
                digest = tree_digest(setting.data) if setting is not None else ""
                # An interrupted run never noted what it left behind. Its settings
                # go back to the backup wherever they differ from it.
                if setting is not None and (digest == entry["after"] or interrupted or force):
                    settings.append((index, entry))
                elif digest != entry["before"]:
                    conflicts.append(entry.get("title") or entry["name"])

            if conflicts and not force:
                raise _error("undo_conflict", sources=", ".join(conflicts))
            if force:
                files = [entry["name"] for entry in manifest["files"]]

            def _restore() -> list[Any]:
                for entry in manifest["files"]:
                    backup.remove_temporary(config_dir, entry["name"])
                for name in files:
                    if backup.has_backup(folder, name):
                        backup.restore_file(folder, config_dir, name)
                return [backup.read_backup_data(folder, index) for index, _ in boards]

            originals = await hass.async_add_executor_job(_restore)
            for (_, dashboard), original in zip(boards, originals, strict=True):
                await dashboard.async_save(original)

            steps = [tuple(step) for step in manifest.get("registry_steps", [])]
            self._own_steps.clear()
            if interrupted:
                not_restored = self._rename_back(manifest.get("entities") or {})
            else:
                not_restored = async_revert_steps(hass, steps, self._note_own_step)

            # Home Assistant follows the IDs back in some helpers by itself.
            def _settings_before() -> dict[str, Any]:
                before: dict[str, Any] = {}
                for index, entry in settings:
                    # A run that stopped while it wrote its backup has changed nothing.
                    with contextlib.suppress(OSError, ValueError):
                        before[entry["name"]] = backup.read_backup_data(
                            folder, index, SETTINGS_GROUP
                        )
                return before

            await self._restore_settings(await hass.async_add_executor_job(_settings_before))

            reload_state, reload_failed = (
                await async_reload_all(hass) if files else (RELOAD_SKIPPED, [])
            )
            manifest["reload_after_undo"] = reload_state
            status = backup.STATUS_ROLLED_BACK if interrupted else backup.STATUS_UNDONE
            if interrupted:
                manifest["interrupted"] = True
                ir.async_delete_issue(hass, DOMAIN, f"{INTERRUPTED_PREFIX}{job_id}")
            await self._finish(folder, manifest, status)
            if manifest.get("already_renamed") and self.watcher is not None:
                # The entities keep their new IDs, so the references are open again.
                # Only for renames that were seen in the registry: a missing ID
                # that was given to an entity by hand was never one.
                renames = dict(manifest.get("renames", {}))
                watched = manifest.get("watched", list(renames))
                if reopen := {old: new for old, new in renames.items() if old in watched}:
                    self.watcher.async_reopen(reopen)
            return {
                "job_id": job_id,
                "status": status,
                "files_restored": files,
                "dashboards_restored": [manifest["dashboards"][i]["name"] for i, _ in boards],
                "settings_restored": [
                    {"name": e["name"], "kind": e.get("kind"), "title": e.get("title")}
                    for _, e in settings
                ],
                "entities_not_restored": [list(step) for step in not_restored],
                "reload": reload_state,
                "reload_failed": reload_failed,
                "restart_recommended": bool(files) and reload_state != RELOAD_OK,
            }

    # ----------------------------------------------------------------- history

    async def async_history(self) -> dict[str, Any]:
        """Return all runs, newest first."""
        manifests = await self.hass.async_add_executor_job(
            backup.list_manifests, self.hass.config.config_dir
        )
        return {
            "jobs": [
                {
                    "job_id": m.get("job_id"),
                    "created": m.get("created"),
                    "status": m.get("status"),
                    "renames": m.get("renames", {}),
                    "already_renamed": m.get("already_renamed", False),
                    "interrupted": m.get("status") == backup.STATUS_IN_PROGRESS
                    or bool(m.get("interrupted")),
                    "places": m.get("places", 0),
                    "files": [f["name"] for f in m.get("files", [])],
                    "dashboards": [d["name"] for d in m.get("dashboards", [])],
                    "settings": [
                        {"name": s["name"], "kind": s.get("kind"), "title": s.get("title")}
                        for s in m.get("settings", [])
                    ],
                }
                for m in manifests
            ]
        }

    async def _restore_settings(self, before: Mapping[str, Any]) -> None:
        """Make every given setting look as it did before the run.

        Called after the IDs went back in the registry. Home Assistant has then
        followed in some helpers already, and those need no write.
        """
        if not before:
            return
        await asyncio.sleep(0)
        for name, data in before.items():
            try:
                current = await async_load_setting(self.hass, name)
                if current is not None and current.data != data:
                    await async_save_setting(self.hass, name, data)
            except Exception:
                _LOGGER.exception("Could not restore %s", name)

    # --------------------------------------------------------------- recovery

    async def async_check_interrupted(self) -> None:
        """Raise a repair for every run that never finished.

        Called when the integration starts. No run can be under way then, so a run
        log that is still marked as in progress belongs to a run that was cut off.
        """
        config_dir = self.hass.config.config_dir
        manifests = await self.hass.async_add_executor_job(backup.list_manifests, config_dir)
        for manifest in manifests:
            if manifest.get("status") == backup.STATUS_IN_PROGRESS and manifest.get("job_id"):
                self._async_raise_interrupted(manifest)
        await self.hass.async_add_executor_job(backup.prune_jobs, config_dir, self.keep_runs)

    @callback
    def _async_raise_interrupted(self, manifest: Mapping[str, Any]) -> None:
        renames = list((manifest.get("renames") or {}).items())
        listed = ", ".join(f"`{old}` → `{new}`" for old, new in renames[:3])
        if len(renames) > 3:
            listed += f" … (+{len(renames) - 3})"
        started = dt_util.parse_datetime(str(manifest.get("created") or ""))
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            f"{INTERRUPTED_PREFIX}{manifest['job_id']}",
            is_fixable=True,
            is_persistent=False,
            severity=ir.IssueSeverity.ERROR,
            translation_key=ISSUE_INTERRUPTED,
            translation_placeholders={
                "renames": listed or "-",
                "started": f"{dt_util.as_local(started):%Y-%m-%d %H:%M}" if started else "-",
            },
            data={"job": manifest["job_id"]},
        )

    @callback
    def _rename_back(self, entities: Mapping[str, str]) -> list[tuple[str, str]]:
        """Give every entity of an interrupted run its old ID again.

        ``entities`` maps the old ID to the registry's own ID of the entity. Where
        the entity stands now does not matter: it may be on its new ID, on a
        temporary one of a swap, or never have moved. Returns what could not be
        renamed back, as pairs of old and current ID.
        """
        registry = er.async_get(self.hass)

        def _astray() -> dict[str, str]:
            return {
                entry.entity_id: old
                for old, entry_id in entities.items()
                if (entry := registry.async_get(entry_id)) is not None and entry.entity_id != old
            }

        try:
            async_rename_entities(self.hass, _astray(), self._note_own_step)
        except RegistryRenameError:
            _LOGGER.exception("Could not rename back after an interrupted run")
        return [(old, current) for current, old in _astray().items()]

    async def _mark(self, folder: Path, manifest: dict[str, Any], step: str) -> None:
        """Note in the run log which step begins."""
        manifest["step"] = step
        await self.hass.async_add_executor_job(backup.write_manifest, folder, manifest)

    async def _finish(self, folder: Path, manifest: dict[str, Any], status: str) -> None:
        manifest["status"] = status
        manifest["finished"] = dt_util.utcnow().isoformat()
        await self.hass.async_add_executor_job(backup.write_manifest, folder, manifest)
        await self.hass.async_add_executor_job(
            backup.prune_jobs, self.hass.config.config_dir, self.keep_runs
        )
