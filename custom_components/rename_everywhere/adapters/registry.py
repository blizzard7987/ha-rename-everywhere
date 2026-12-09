"""Renaming entities in the registry, including swaps."""

from __future__ import annotations

from collections.abc import Callable, Mapping

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er


class RegistryRenameError(Exception):
    """A rename failed. ``done`` holds the steps that were carried out before."""

    def __init__(self, message: str, done: list[tuple[str, str]]) -> None:
        super().__init__(message)
        self.done = done


StepHook = Callable[[str, str], None]


@callback
def async_rename_entities(
    hass: HomeAssistant, renames: Mapping[str, str], on_step: StepHook | None = None
) -> list[tuple[str, str]]:
    """Rename entities and return the steps taken, in order.

    An entity that already carries its new ID is skipped: the user renamed it
    themselves and only the references are left to do. Swaps and chains are
    resolved by renaming into free IDs first and using a temporary ID for cycles.
    ``on_step`` is told about every step just before it happens.
    """
    registry = er.async_get(hass)
    pending = {old: new for old, new in renames.items() if registry.async_get(old) is not None}
    done: list[tuple[str, str]] = []

    def _step(old: str, new: str) -> None:
        if on_step is not None:
            on_step(old, new)
        try:
            registry.async_update_entity(old, new_entity_id=new)
        except Exception as err:
            raise RegistryRenameError(f"{old} -> {new}: {err}", done) from err
        done.append((old, new))

    while pending:
        free = next((old for old, new in pending.items() if registry.async_get(new) is None), None)
        if free is not None:
            _step(free, pending.pop(free))
            continue
        # Only cycles are left. Park one entity on a temporary ID to open the cycle.
        old = next(iter(pending))
        temporary = _free_temporary_id(registry, old)
        _step(old, temporary)
        pending[temporary] = pending.pop(old)
    return done


@callback
def async_revert_steps(
    hass: HomeAssistant, steps: list[tuple[str, str]], on_step: StepHook | None = None
) -> list[tuple[str, str]]:
    """Undo rename steps in reverse order. Returns the steps that could not be undone."""
    registry = er.async_get(hass)
    failed: list[tuple[str, str]] = []
    for old, new in reversed(steps):
        if registry.async_get(new) is None or registry.async_get(old) is not None:
            failed.append((old, new))
            continue
        if on_step is not None:
            on_step(new, old)
        try:
            registry.async_update_entity(new, new_entity_id=old)
        except Exception:
            failed.append((old, new))
    return failed


def _free_temporary_id(registry: er.EntityRegistry, entity_id: str) -> str:
    number = 0
    while True:
        candidate = f"{entity_id}_rename_tmp{number or ''}"
        if registry.async_get(candidate) is None:
            return candidate
        number += 1
