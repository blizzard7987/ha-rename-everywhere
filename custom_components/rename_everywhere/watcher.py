"""Noticing renames made elsewhere and offering to update the references.

Home Assistant renames an entity and leaves YAML files and dashboards as they
are. This module listens to the entity registry, waits a moment so that a series
of renames ends up together, searches for the old IDs and raises one repair per
series. The repair's dialog and the page then update the references.

What is kept is small: for every old ID the ID its entity carries now.

* Renaming on (``a`` to ``b``, later ``b`` to ``c``) moves the target along.
* Renaming back removes the entry.
* An old ID that is taken again, by a new entity or by another rename, removes
  the entry too. Its references point at an entity again, and replacing a device
  under the old ID is a common reason to rename in the first place.
* Renames made by this integration never add an entry.
"""

from __future__ import annotations

import asyncio
import secrets
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .engine.models import Confidence
from .preview import async_collect

if TYPE_CHECKING:
    from .jobs import RenameManager

DEBOUNCE_SECONDS = 5
STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}.pending"
ISSUE_PREFIX = "follow_up_"
ISSUE_ONE = "follow_up_one"
ISSUE_MANY = "follow_up_many"


@dataclass(slots=True)
class Batch:
    """Renames that happened close together. They share one repair."""

    id: str
    created: str
    renames: dict[str, str] = field(default_factory=dict)
    places: dict[str, int] = field(default_factory=dict)
    """Places that can be changed, per old ID, as of the last search."""

    @property
    def counted(self) -> dict[str, str]:
        """The renames that still have places to change."""
        return {old: new for old, new in self.renames.items() if self.places.get(old)}

    @property
    def place_count(self) -> int:
        return sum(self.places.get(old, 0) for old in self.renames)


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    return Store(hass, STORAGE_VERSION, STORAGE_KEY)


async def async_forget(hass: HomeAssistant) -> None:
    """Remove what the watcher kept. Called when the integration is removed."""
    store = _store(hass)
    data = await store.async_load() or {}
    for raw in data.get("batches", []):
        ir.async_delete_issue(hass, DOMAIN, raw["id"])
    await store.async_remove()


class RenameWatcher:
    """Keeps track of renames whose references are still to be updated."""

    def __init__(self, hass: HomeAssistant, manager: RenameManager) -> None:
        self.hass = hass
        self._manager = manager
        self._batches: dict[str, Batch] = {}
        self._open: str | None = None
        self._timer: CALLBACK_TYPE | None = None
        self._unsub: list[CALLBACK_TYPE] = []
        self._store = _store(hass)
        self._scan_lock = asyncio.Lock()

    # ---------------------------------------------------------------- lifecycle

    async def async_start(self) -> None:
        """Load what was open before the restart and start listening."""
        data = await self._store.async_load() or {}
        for raw in data.get("batches", []):
            batch = Batch(raw["id"], raw.get("created", ""), dict(raw.get("renames", {})))
            if batch.renames:
                self._batches[batch.id] = batch
        self._unsub.append(
            self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._on_registry_event)
        )
        if self._batches:
            # The repairs are not kept over a restart, so they are raised again.
            self._unsub.append(async_at_started(self.hass, self._on_started))

    @callback
    def async_stop(self) -> None:
        """Stop listening. Open repairs stay; they come back with the next start."""
        if self._timer is not None:
            self._timer()
            self._timer = None
        while self._unsub:
            self._unsub.pop()()

    async def _on_started(self, hass: HomeAssistant) -> None:
        await self.async_scan()

    # ------------------------------------------------------------------- events

    @callback
    def _on_registry_event(self, event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        data: Any = event.data
        entity_id: str = data["entity_id"]
        action: str = data["action"]
        if action == "update":
            old = data.get("old_entity_id")
            if old is None or old == entity_id:
                return
            own = self._manager.async_take_own_step(old, entity_id)
            changed = self._track(old, entity_id, own=own)
        elif action == "create":
            changed = self._drop_old(entity_id)
        elif action == "remove":
            changed = self._drop_target(entity_id)
        else:
            return
        if changed:
            self._schedule()

    def _track(self, old: str, new: str, *, own: bool) -> bool:
        changed = False
        for batch in self._batches.values():
            for first, target in list(batch.renames.items()):
                if target != old:
                    continue
                changed = True
                if first == new:
                    del batch.renames[first]
                else:
                    batch.renames[first] = new
        changed |= self._drop_old(new)
        if not own:
            self._drop_old(old)
            self._open_batch().renames[old] = new
            changed = True
        return changed

    def _drop_old(self, entity_id: str) -> bool:
        """Forget the rename away from an ID that is in use again."""
        changed = False
        for batch in self._batches.values():
            if batch.renames.pop(entity_id, None) is not None:
                changed = True
        return changed

    def _drop_target(self, entity_id: str) -> bool:
        """Forget renames whose entity no longer exists."""
        changed = False
        for batch in self._batches.values():
            for old, new in list(batch.renames.items()):
                if new == entity_id:
                    del batch.renames[old]
                    changed = True
        return changed

    def _open_batch(self) -> Batch:
        batch = self._batches.get(self._open) if self._open else None
        if batch is None:
            batch = Batch(f"{ISSUE_PREFIX}{secrets.token_hex(4)}", dt_util.utcnow().isoformat())
            self._batches[batch.id] = batch
            self._open = batch.id
        return batch

    def _schedule(self, delay: float = DEBOUNCE_SECONDS) -> None:
        if self._timer is not None:
            self._timer()
        self._timer = async_call_later(self.hass, delay, self._on_timer)

    @callback
    def _on_timer(self, _now: datetime) -> None:
        self._timer = None
        self._open = None
        self.hass.async_create_task(self.async_scan(), f"{DOMAIN} follow-up search")

    # ------------------------------------------------------------------- search

    async def async_scan(self) -> None:
        """Search for the old IDs and bring the repairs in line with the result."""
        async with self._scan_lock:
            renames = self._all_renames()
            counts: Counter[str] = Counter()
            unusable: set[str] = set()
            if renames:
                preview = await async_collect(self.hass, renames, already_renamed=True)
                unusable = {problem.entity_id for problem in preview.problems}
                plan = preview.plan
                for change in (*plan.text_changes, *plan.tree_changes):
                    for finding in change.findings:
                        if finding.confidence is not Confidence.UNCERTAIN:
                            counts[finding.old] += 1
            # The registry may have moved on while we searched. Only what was
            # searched is judged here; the rest has its own search coming.
            for batch in self._batches.values():
                for old, new in list(batch.renames.items()):
                    if renames.get(old) != new:
                        continue
                    if old in unusable or not counts[old]:
                        del batch.renames[old]
                        batch.places.pop(old, None)
                    else:
                        batch.places[old] = counts[old]
            self._sync()

    def _all_renames(self) -> dict[str, str]:
        return {old: new for batch in self._batches.values() for old, new in batch.renames.items()}

    @callback
    def _sync(self) -> None:
        """Drop empty batches, raise or update the repairs and save."""
        for batch_id in [b.id for b in self._batches.values() if not b.renames]:
            del self._batches[batch_id]
            ir.async_delete_issue(self.hass, DOMAIN, batch_id)
            if self._open == batch_id:
                self._open = None
        for batch in self._batches.values():
            counted = batch.counted
            if not counted:
                ir.async_delete_issue(self.hass, DOMAIN, batch.id)
                continue
            places = str(sum(batch.places[old] for old in counted))
            if len(counted) == 1:
                ((old, new),) = counted.items()
                key = ISSUE_ONE
                placeholders = {"old": old, "new": new, "places": places}
            else:
                key = ISSUE_MANY
                placeholders = {"count": str(len(counted)), "places": places}
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                batch.id,
                is_fixable=True,
                is_persistent=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=key,
                translation_placeholders=placeholders,
                data={"batch": batch.id},
            )
        self._store.async_delay_save(self._as_data, 1)

    def _as_data(self) -> dict[str, Any]:
        return {
            "batches": [
                {"id": batch.id, "created": batch.created, "renames": dict(batch.renames)}
                for batch in self._batches.values()
            ]
        }

    # ------------------------------------------------------ used by the manager

    @callback
    def async_batch_renames(self, batch_id: str) -> dict[str, str]:
        """The renames of one repair that are still open."""
        batch = self._batches.get(batch_id)
        return dict(batch.renames) if batch is not None else {}

    @callback
    def async_is_watching(self, old: str, new: str) -> bool:
        """Tell whether this rename was seen in the registry and is still open."""
        return any(batch.renames.get(old) == new for batch in self._batches.values())

    @callback
    def async_resolved(self, renames: dict[str, str]) -> None:
        """A run took care of these renames, including places left out on purpose."""
        changed = False
        for batch in self._batches.values():
            for old, new in renames.items():
                if batch.renames.get(old) == new:
                    del batch.renames[old]
                    batch.places.pop(old, None)
                    changed = True
        if changed:
            self._sync()

    @callback
    def async_reopen(self, renames: dict[str, str]) -> None:
        """A follow-up run was undone: its references use the old IDs again."""
        self._open = None
        batch = self._open_batch()
        for old, new in renames.items():
            self._drop_old(old)
            batch.renames[old] = new
        self._schedule(0)

    async def async_pending(self) -> dict[str, Any]:
        """What is waiting, for the page. Repairs the user ignored are left out."""
        await self.async_scan()
        issues = ir.async_get(self.hass)
        batches: list[dict[str, Any]] = []
        for batch in self._batches.values():
            counted = batch.counted
            issue = issues.async_get_issue(DOMAIN, batch.id)
            if not counted or (issue is not None and issue.dismissed_version is not None):
                continue
            batches.append(
                {
                    "id": batch.id,
                    "created": batch.created,
                    "renames": counted,
                    "places": {old: batch.places[old] for old in counted},
                }
            )
        return {"batches": batches}
