"""Files on disk: reading, writing in one step, and the backup of every run.

Each run gets a folder ``<config>/.rename_everywhere/jobs/<job id>/`` with a manifest,
the original files and the original dashboards. All functions here block; call them
from an executor.
"""

from __future__ import annotations

import contextlib
import json
import os
import secrets
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

JOBS_FOLDER = ".rename_everywhere/jobs"
MANIFEST = "manifest.json"

STATUS_IN_PROGRESS = "in_progress"
STATUS_DONE = "done"
STATUS_ROLLED_BACK = "rolled_back"
STATUS_UNDONE = "undone"

_TEMPORARY = ".rename-everywhere-tmp"


def new_job_id(now: datetime) -> str:
    """Return a job ID that sorts by time and is safe as a folder name."""
    return f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"


def safe_path(config_dir: str | Path, name: str) -> Path:
    """Resolve a source name to a path and refuse anything outside the config folder."""
    root = Path(config_dir).resolve()
    path = (root / name).resolve()
    if root != path and root not in path.parents:
        raise ValueError(f"{name!r} is outside the configuration folder")
    return path


def read_text(config_dir: str | Path, name: str) -> str:
    """Read a file exactly as it is on disk."""
    return safe_path(config_dir, name).read_bytes().decode("utf-8")


def write_text(config_dir: str | Path, name: str, text: str) -> None:
    """Replace a file in one step, so a crash never leaves it half written."""
    path = safe_path(config_dir, name)
    temporary = path.with_name(path.name + _TEMPORARY)
    temporary.write_bytes(text.encode("utf-8"))
    with contextlib.suppress(OSError):
        shutil.copymode(path, temporary)
    os.replace(temporary, path)


def job_dir(config_dir: str | Path, job_id: str) -> Path:
    """Return the folder of a run."""
    if not job_id or any(c in job_id for c in "/\\.") or job_id != job_id.strip():
        raise ValueError(f"invalid job id {job_id!r}")
    return Path(config_dir) / JOBS_FOLDER / job_id


def write_manifest(folder: Path, manifest: dict[str, Any]) -> None:
    """Write the manifest of a run in one step."""
    folder.mkdir(parents=True, exist_ok=True)
    temporary = folder / (MANIFEST + ".tmp")
    temporary.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temporary, folder / MANIFEST)


def read_manifest(folder: Path) -> dict[str, Any] | None:
    """Read the manifest of a run, or None if there is none."""
    try:
        return json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
    except OSError, ValueError:
        return None


def backup_file(folder: Path, config_dir: str | Path, name: str) -> None:
    """Copy the current state of a file into the run's folder."""
    target = folder / "files" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(safe_path(config_dir, name), target)


def has_backup(folder: Path, name: str) -> bool:
    """Tell whether the run kept the original of a file."""
    return (folder / "files" / name).is_file()


def remove_temporary(config_dir: str | Path, name: str) -> None:
    """Remove what a write that never finished left next to a file."""
    path = safe_path(config_dir, name)
    with contextlib.suppress(OSError):
        path.with_name(path.name + _TEMPORARY).unlink()


def remove_job(folder: Path) -> None:
    """Remove the folder of a run, and the folders above it once they are empty."""
    shutil.rmtree(folder, ignore_errors=True)
    for parent in (folder.parent, folder.parent.parent):
        try:
            parent.rmdir()
        except OSError:
            break


def prune_jobs(config_dir: str | Path, keep: int) -> list[str]:
    """Remove the oldest finished runs beyond ``keep``. Returns their IDs.

    A run that never finished is kept whatever its age: its backup is the way back.
    """
    root = Path(config_dir) / JOBS_FOLDER
    if not root.is_dir():
        return []
    finished: list[tuple[tuple[str, str], Path]] = []
    for folder in root.iterdir():
        manifest = read_manifest(folder) if folder.is_dir() else None
        if manifest and manifest.get("status") != STATUS_IN_PROGRESS:
            finished.append((_age({**manifest, "job_id": folder.name}), folder))
    finished.sort(key=lambda entry: entry[0], reverse=True)
    removed = [folder for _, folder in finished[max(keep, 0) :]]
    for folder in removed:
        remove_job(folder)
    return [folder.name for folder in removed]


def restore_file(folder: Path, config_dir: str | Path, name: str) -> None:
    """Put the backed-up state of a file back."""
    original = (folder / "files" / name).read_bytes().decode("utf-8")
    write_text(config_dir, name, original)


def backup_data(folder: Path, index: int, name: str, data: Any, group: str = "dashboards") -> None:
    """Keep the current state of a dashboard or a setting in the run's folder."""
    target = folder / group / f"{index}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"name": name, "config": data}, ensure_ascii=False), "utf-8")


def read_backup_data(folder: Path, index: int, group: str = "dashboards") -> Any:
    """Return the backed-up state of a dashboard or a setting."""
    stored = json.loads((folder / group / f"{index}.json").read_text(encoding="utf-8"))
    return stored["config"]


def _age(manifest: dict[str, Any]) -> tuple[str, str]:
    """Sort key of a run: when it began, then its ID.

    The ID alone sorts by the second only, and two runs can begin within one.
    """
    return (str(manifest.get("created") or ""), str(manifest.get("job_id") or ""))


def list_manifests(config_dir: str | Path) -> list[dict[str, Any]]:
    """Return the manifests of all runs, newest first."""
    root = Path(config_dir) / JOBS_FOLDER
    if not root.is_dir():
        return []
    manifests = [read_manifest(folder) for folder in root.iterdir() if folder.is_dir()]
    return sorted((m for m in manifests if m), key=_age, reverse=True)
