"""Settings Home Assistant keeps outside the files: helpers, energy, persons.

Each of them is a small tree of plain data, read and written through the component
that owns it. Nothing here touches ``.storage``. Some of the objects used are
internal to Home Assistant, so every access is guarded: if they change, the
setting is left out instead of breaking the preview.

Helpers made in the interface are config entries of Home Assistant's own helper
integrations, and their options are ours to update. Home Assistant follows a
renamed source entity for some of them by itself, and which ones differs between
versions. So nothing here keeps a list of types: a run looks at the options again
after the rename and writes only what still holds the old ID.

Every other config entry belongs to its integration. A reference found there is
reported and never changed.
"""

from __future__ import annotations

import copy
import logging
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.loader import IntegrationNotFound, async_get_integration

from ..const import DOMAIN
from ..engine.scan import scan_tree

_LOGGER = logging.getLogger(__name__)

KIND_HELPER = "helper"
KIND_ENERGY = "energy"
KIND_PERSON = "person"

HELPER_PREFIX = "helper:"
PERSON_PREFIX = "person:"
ENERGY_NAME = "energy"

_TRACKERS = "device_trackers"


@dataclass(frozen=True, slots=True)
class Setting:
    """One setting as plain data, a copy that is safe to change."""

    name: str
    kind: str
    title: str
    data: Any


@dataclass(frozen=True, slots=True)
class Notice:
    """A setting that holds one of the IDs and is not ours to change.

    Mostly a config entry of another integration. Also an area or a voice
    assistant: Home Assistant keeps the sensors of an area and the engines of an
    assistant by entity ID.
    """

    domain: str
    integration: str
    title: str
    entity_ids: tuple[str, ...]
    places: int
    kind: str = "integration"
    """``integration``, ``area`` or ``assistant``."""


def is_setting(name: str) -> bool:
    """Tell whether a source name belongs to a setting handled here."""
    return name == ENERGY_NAME or name.startswith((HELPER_PREFIX, PERSON_PREFIX))


def _plain(value: Any) -> Any:
    """Return a deep copy made of dicts, lists and scalars only."""
    if isinstance(value, Mapping):
        return {key: _plain(child) for key, child in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_plain(child) for child in value]
    return copy.deepcopy(value)


# ------------------------------------------------------------------- helpers


async def _integration_name(hass: HomeAssistant, domain: str) -> tuple[str, bool]:
    """Return the name of an integration and whether it is a helper of Home Assistant."""
    try:
        integration = await async_get_integration(hass, domain)
    except IntegrationNotFound:
        return domain, False
    return integration.name, integration.is_built_in and integration.integration_type == "helper"


def _helper_setting(entry: ConfigEntry) -> Setting:
    return Setting(
        f"{HELPER_PREFIX}{entry.entry_id}", KIND_HELPER, entry.title, _plain(entry.options)
    )


def _save_helper(hass: HomeAssistant, entry_id: str, data: Any) -> None:
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None:
        raise LookupError(f"helper {entry_id} is gone")
    reloads_itself = bool(entry.update_listeners)
    changed = hass.config_entries.async_update_entry(entry, options=data)
    # Most helpers reload when their options change. The others would keep using
    # the old ID until the next restart.
    if changed and not reloads_itself and entry.state is ConfigEntryState.LOADED:
        hass.config_entries.async_schedule_reload(entry.entry_id)


# -------------------------------------------------------------------- energy


async def _energy_manager(hass: HomeAssistant) -> Any | None:
    if "energy" not in hass.config.components:
        return None
    try:
        from homeassistant.components.energy.data import async_get_manager

        manager = await async_get_manager(hass)
    except Exception:  # internal API
        _LOGGER.debug("The energy settings cannot be reached", exc_info=True)
        return None
    return manager if hasattr(manager, "async_update") else None


async def _load_energy(hass: HomeAssistant) -> Setting | None:
    manager = await _energy_manager(hass)
    data = getattr(manager, "data", None)
    if not isinstance(data, Mapping):
        return None
    return Setting(ENERGY_NAME, KIND_ENERGY, "", _plain(data))


async def _save_energy(hass: HomeAssistant, data: Any) -> None:
    manager = await _energy_manager(hass)
    current = getattr(manager, "data", None)
    if manager is None or not isinstance(current, Mapping):
        raise LookupError("the energy settings are gone")
    update = {key: value for key, value in data.items() if _plain(current.get(key)) != value}
    if update:
        await manager.async_update(update)


# ------------------------------------------------------------------- persons


def _person_collection(hass: HomeAssistant) -> Any | None:
    """Return the collection of persons made in the interface."""
    data = hass.data.get("person")
    collection = getattr(data, "storage_collection", None)
    if collection is None and isinstance(data, tuple) and len(data) > 1:
        collection = data[1]  # before Home Assistant 2026.12
    if isinstance(getattr(collection, "data", None), Mapping) and hasattr(
        collection, "async_update_item"
    ):
        return collection
    return None


def _person_setting(person_id: str, item: Mapping[str, Any]) -> Setting:
    return Setting(
        f"{PERSON_PREFIX}{person_id}",
        KIND_PERSON,
        str(item.get("name") or person_id),
        {_TRACKERS: [str(tracker) for tracker in item.get(_TRACKERS) or []]},
    )


# ------------------------------------------------------------------ everything


async def async_load_settings(hass: HomeAssistant) -> dict[str, Setting]:
    """Return every setting that may hold an entity ID, by source name."""
    settings: dict[str, Setting] = {}

    for entry in hass.config_entries.async_entries():
        if entry.domain == DOMAIN or entry.source == SOURCE_IGNORE or not entry.options:
            continue
        if (await _integration_name(hass, entry.domain))[1]:
            setting = _helper_setting(entry)
            settings[setting.name] = setting

    try:
        if (energy := await _load_energy(hass)) is not None:
            settings[energy.name] = energy
    except Exception:  # internal API: never let it break the preview
        _LOGGER.warning("Could not read the energy settings", exc_info=True)

    try:
        collection = _person_collection(hass)
        for person_id, item in (collection.data if collection is not None else {}).items():
            setting = _person_setting(str(person_id), item)
            settings[setting.name] = setting
    except Exception:  # internal API
        _LOGGER.warning("Could not read the persons", exc_info=True)

    return settings


async def async_load_setting(hass: HomeAssistant, name: str) -> Setting | None:
    """Return the current state of one setting, or None if it is gone."""
    if name.startswith(HELPER_PREFIX):
        entry = hass.config_entries.async_get_entry(name[len(HELPER_PREFIX) :])
        return _helper_setting(entry) if entry is not None else None
    if name == ENERGY_NAME:
        return await _load_energy(hass)
    if name.startswith(PERSON_PREFIX):
        person_id = name[len(PERSON_PREFIX) :]
        collection = _person_collection(hass)
        item = collection.data.get(person_id) if collection is not None else None
        return _person_setting(person_id, item) if item is not None else None
    return None


async def async_save_setting(hass: HomeAssistant, name: str, data: Any) -> None:
    """Write one setting through the component that owns it."""
    if name.startswith(HELPER_PREFIX):
        _save_helper(hass, name[len(HELPER_PREFIX) :], data)
    elif name == ENERGY_NAME:
        await _save_energy(hass, data)
    elif name.startswith(PERSON_PREFIX):
        collection = _person_collection(hass)
        if collection is None:
            raise LookupError("the persons are gone")
        await collection.async_update_item(
            name[len(PERSON_PREFIX) :], {_TRACKERS: list(data[_TRACKERS])}
        )
    else:
        raise LookupError(f"{name!r} is not a setting")


async def async_find_notices(hass: HomeAssistant, renames: Mapping[str, str]) -> list[Notice]:
    """Return the config entries of other integrations that hold one of the old IDs.

    For Home Assistant's own helpers the options are ours and are left out here;
    anything a helper keeps elsewhere is reported like the rest.
    """
    notices: list[Notice] = []
    for entry in hass.config_entries.async_entries():
        if entry.domain == DOMAIN or entry.source == SOURCE_IGNORE:
            continue
        name, ours = await _integration_name(hass, entry.domain)
        try:
            tree: dict[str, Any] = {
                "data": _plain(entry.data),
                "subentries": [
                    _plain(subentry.data) for subentry in getattr(entry, "subentries", {}).values()
                ],
            }
            if not ours:
                tree["options"] = _plain(entry.options)
            found = scan_tree(tree, renames)
        except Exception:  # an entry we cannot read must not break the preview
            _LOGGER.debug("Could not search the entry %s", entry.entry_id, exc_info=True)
            continue
        if found:
            notices.append(
                Notice(
                    entry.domain,
                    name,
                    entry.title,
                    tuple(sorted({finding.old for finding in found})),
                    len(found),
                )
            )
    notices.sort(key=lambda notice: (notice.integration.lower(), notice.title.lower()))
    return [*notices, *_area_notices(hass, renames), *_assistant_notices(hass, renames)]


def _area_notices(hass: HomeAssistant, renames: Mapping[str, str]) -> list[Notice]:
    """Areas whose temperature or humidity sensor is one of the old IDs.

    Home Assistant follows a rename there from 2026.12 on. Before that the area
    keeps the old ID until the sensor is picked again.
    """
    notices: list[Notice] = []
    try:
        for area in ar.async_get(hass).areas.values():
            used = sorted(
                {
                    entity_id
                    for entity_id in (
                        getattr(area, "temperature_entity_id", None),
                        getattr(area, "humidity_entity_id", None),
                    )
                    if entity_id in renames
                }
            )
            if used:
                notices.append(Notice("area", "", area.name, tuple(used), len(used), "area"))
    except Exception:  # never let it break the preview
        _LOGGER.debug("Could not search the areas", exc_info=True)
    return sorted(notices, key=lambda notice: notice.title.lower())


def _assistant_notices(hass: HomeAssistant, renames: Mapping[str, str]) -> list[Notice]:
    """Voice assistants that use one of the old IDs as an engine."""
    if "assist_pipeline" not in hass.config.components:
        return []
    notices: list[Notice] = []
    try:
        from homeassistant.components.assist_pipeline import async_get_pipelines

        for pipeline in async_get_pipelines(hass):
            used = sorted(
                {
                    value
                    for field in (
                        "conversation_engine",
                        "stt_engine",
                        "tts_engine",
                        "wake_word_entity",
                    )
                    if (value := getattr(pipeline, field, None)) in renames
                }
            )
            if used:
                notices.append(
                    Notice(
                        "assist_pipeline", "", pipeline.name, tuple(used), len(used), "assistant"
                    )
                )
    except Exception:  # internal API
        _LOGGER.debug("Could not search the voice assistants", exc_info=True)
    return sorted(notices, key=lambda notice: notice.title.lower())
