"""Stand-in entities for the demo instance. Not part of Rename Everywhere.

A demo instance only has the entities its YAML files define. The devices of the real
installation are missing, and with them most of the entities one would rename. This
helper reads an entity list (``entity_id | name | area`` per line) and adds every
entity that does not exist to the registry, with its name and area. The stand-ins
have no state and do nothing; they are there to be picked and renamed.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.typing import ConfigType

DOMAIN = "twin"
_LOGGER = logging.getLogger(__name__)
_LINE = re.compile(r"([a-z_]+)\.([a-z0-9_]+) \|(.*)")


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Add the stand-ins once everything else has created its own entities."""
    path = Path(config[DOMAIN]["entities"])

    async def _create(_event: Event) -> None:
        text = await hass.async_add_executor_job(path.read_text, "utf-8")
        registry = er.async_get(hass)
        areas = ar.async_get(hass)
        created = 0
        for line in text.splitlines():
            match = _LINE.match(line)
            if match is None:
                continue
            domain, object_id, rest = match.groups()
            entity_id = f"{domain}.{object_id}"
            if registry.async_get(entity_id) or hass.states.get(entity_id):
                continue
            fields = [field.strip() for field in rest.split("|")]
            name = fields[0] or None
            area = fields[1] if len(fields) > 1 and fields[1] not in ("", "-") else None
            entry = registry.async_get_or_create(
                domain, DOMAIN, entity_id, suggested_object_id=object_id, original_name=name
            )
            if area:
                registry.async_update_entity(
                    entry.entity_id, area_id=areas.async_get_or_create(area).id
                )
            created += 1
        hass.data[DOMAIN] = created
        _LOGGER.info("Added %s stand-in entities", created)

    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _create)
    return True
