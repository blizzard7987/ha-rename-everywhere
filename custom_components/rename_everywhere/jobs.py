"""Previewing, applying and undoing renames.

Applying follows a fixed order and can put everything back at every step:

1. Work out the new state of every file and dashboard. A source that changed
   since the preview stops the run before anything is written.
2. Write the manifest and back up every source that will change.
3. Write the files, then run Home Assistant's configuration check. New errors
   put the files back.
4. Rename the entities in the registry.
5. Save the dashboards, then the helpers, the energy settings and the persons.
   Home Assistant follows a rename in some of these by itself, so they are
   read again here and only what still holds an old ID is written.
6. Reload.

A run can also follow a rename the user made elsewhere. Then step 4 has happened
already and the rest is the same.
"""

from __future__ import annotations

import asyncio
import logging
import secrets
from collections.abc import Mapping
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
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
from .const import DOMAIN
from .engine.planner import (
    Plan,
    apply_text_change,
    apply_tree_change,
    finding_key,
    select,
    text_digest,
    tree_digest,
)
from .engine.rewrite import SourceChangedError, apply_tree_findings
from .engine.scan import scan_tree
from .preview import Preview, as_response, async_collect, notice_as_dict

if TYPE_CHECKING:
    from .watcher import RenameWatcher

_LOGGER = logging.getLogger(__name__)

SETTINGS_GROUP = "settings"
# Renaming back right after a rename can find the old ID still on its way out.
REVERT_TRIES = 10
REVERT_PAUSE = 0.2

PLAN_LIFETIME = timedelta(hours=24)
MAX_PLANS = 20
MANIFEST_VERSION = 1


def _error(key: str, **placeholders: str) -> HomeAssistantError:
    return HomeAssistantError(
        translation_domain=DOMAIN, translation_key=key, translation_placeholders=placeholders
    )


class RenameManager:
    """Holds the previews and runs one rename at a time."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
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
            result = await self._apply(
                preview.plan, include_uncertain, skip or {}, preview.already_renamed
            )
            del self._plans[plan_id]
            if self.watcher is not None:
                self.watcher.async_resolved(dict(preview.plan.renames))
            return result

    async def _apply(
        self,
        plan: Plan,
        include_uncertain: bool,
        skip: Mapping[str, list[int]],
        already_renamed: bool = False,
    ) -> dict[str, Any]:
        hass = self.hass
        config_dir = hass.config.config_dir

        def _skip_keys(name: str, findings: tuple[Any, ...]) -> set[tuple[Any, ...]]:
            indexes = set(skip.get(name, ()))
            return {finding_key(f) for i, f in enumerate(findings) if i in indexes}

        # 1. New state of every source. Nothing is written yet.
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
        settings: dict[str, tuple[Setting, set[tuple[Any, ...]]]] = {}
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
                    settings[change.name] = (
                        setting,
                        {(finding_key(f), f.old) for f in chosen},
                    )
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

        errors_before = set(await async_config_errors(hass)) if texts else set()

        # 2. Manifest and backup.
        job_id = backup.new_job_id(dt_util.now())
        folder = backup.job_dir(config_dir, job_id)
        manifest: dict[str, Any] = {
            "version": MANIFEST_VERSION,
            "job_id": job_id,
            "created": dt_util.utcnow().isoformat(),
            "status": backup.STATUS_IN_PROGRESS,
            "renames": dict(plan.renames),
            "already_renamed": already_renamed,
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
            "registry_steps": [],
        }

        def _prepare() -> None:
            backup.write_manifest(folder, manifest)
            for name in texts:
                backup.backup_file(folder, config_dir, name)
            for index, (name, (_, before, _after)) in enumerate(boards.items()):
                backup.backup_data(folder, index, name, before)
            for index, (name, (setting, _)) in enumerate(settings.items()):
                backup.backup_data(folder, index, name, setting.data, SETTINGS_GROUP)

        await hass.async_add_executor_job(_prepare)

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

        try:
            await hass.async_add_executor_job(_write_files)
        except OSError as err:
            await _roll_back([])
            raise _error("write_failed", detail=str(err)) from err

        if texts:
            new_errors = [e for e in await async_config_errors(hass) if e not in errors_before]
            if new_errors:
                await _roll_back([])
                raise _error("config_check_failed", errors="\n".join(new_errors[:5]))

        # 4. Registry. Nothing to do when the user renamed the entities already.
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
        written: list[str] = []
        try:
            if settings:
                await asyncio.sleep(0)
            for name, (_, chosen) in settings.items():
                current = await async_load_setting(hass, name)
                if current is None:
                    raise LookupError(f"{name} is gone")
                todo = [
                    finding
                    for finding in scan_tree(current.data, plan.renames)
                    if (finding_key(finding), finding.old) in chosen
                ]
                new = apply_tree_findings(current.data, todo) if todo else current.data
                if todo:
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
        reload_state, reload_failed = (
            await async_reload_all(hass) if texts else (RELOAD_SKIPPED, [])
        )
        manifest["reload"] = reload_state

        # 7. Search again: only the places that were left out on purpose may remain.
        # With a swap every new ID is also an old one, so a second search says nothing.
        places_left = plan.count() - places
        verified: bool | None = None
        notices_left: list[dict[str, Any]] | None = None
        if not set(plan.renames) & set(plan.renames.values()):
            again = await async_collect(hass, plan.renames, already_renamed=already_renamed)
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
                if digest == entry["after"] or (force and setting is not None):
                    settings.append((index, entry))
                elif digest != entry["before"]:
                    conflicts.append(entry.get("title") or entry["name"])

            if conflicts and not force:
                raise _error("undo_conflict", sources=", ".join(conflicts))
            if force:
                files = [entry["name"] for entry in manifest["files"]]

            def _restore() -> list[Any]:
                for name in files:
                    backup.restore_file(folder, config_dir, name)
                return [backup.read_backup_data(folder, index) for index, _ in boards]

            originals = await hass.async_add_executor_job(_restore)
            for (_, dashboard), original in zip(boards, originals, strict=True):
                await dashboard.async_save(original)

            steps = [tuple(step) for step in manifest.get("registry_steps", [])]
            self._own_steps.clear()
            not_restored = async_revert_steps(hass, steps, self._note_own_step)

            # Home Assistant follows the IDs back in some helpers by itself.
            def _settings_before() -> dict[str, Any]:
                return {
                    entry["name"]: backup.read_backup_data(folder, index, SETTINGS_GROUP)
                    for index, entry in settings
                }

            await self._restore_settings(await hass.async_add_executor_job(_settings_before))

            reload_state, reload_failed = (
                await async_reload_all(hass) if files else (RELOAD_SKIPPED, [])
            )
            manifest["reload_after_undo"] = reload_state
            await self._finish(folder, manifest, backup.STATUS_UNDONE)
            if manifest.get("already_renamed") and self.watcher is not None:
                # The entities keep their new IDs, so the references are open again.
                self.watcher.async_reopen(dict(manifest.get("renames", {})))
            return {
                "job_id": job_id,
                "status": backup.STATUS_UNDONE,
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

    async def _finish(self, folder: Path, manifest: dict[str, Any], status: str) -> None:
        manifest["status"] = status
        manifest["finished"] = dt_util.utcnow().isoformat()
        await self.hass.async_add_executor_job(backup.write_manifest, folder, manifest)
