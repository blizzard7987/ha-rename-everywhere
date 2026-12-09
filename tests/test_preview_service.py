"""The preview action searches files and dashboards and changes nothing."""

from pathlib import Path

import pytest
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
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
SECRETS = "token: light.awox_tlsr82xx\n"
MACROS = "{% macro on() %}{{ is_state('light.awox_tlsr82xx', 'on') }}{% endmacro %}\n"


@pytest.fixture
async def config_dir(hass: HomeAssistant, tmp_path: Path) -> Path:
    """A configuration folder with a package, a macro file and files we must skip."""
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "light.yaml").write_text(PACKAGE, encoding="utf-8")
    (tmp_path / "custom_templates").mkdir()
    (tmp_path / "custom_templates" / "home.jinja").write_text(MACROS, encoding="utf-8")
    (tmp_path / "secrets.yaml").write_text(SECRETS, encoding="utf-8")
    (tmp_path / ".storage").mkdir()
    (tmp_path / ".storage" / "leftover.yaml").write_text(SECRETS, encoding="utf-8")
    (tmp_path / "custom_components").mkdir()
    (tmp_path / "custom_components" / "other.yaml").write_text(SECRETS, encoding="utf-8")
    hass.config.config_dir = str(tmp_path)
    return tmp_path


@pytest.fixture
async def setup(hass: HomeAssistant, config_dir: Path) -> None:
    """Register the entity, a dashboard and the integration."""
    er.async_get(hass).async_get_or_create(
        "light", "test", "unique-1", suggested_object_id="awox_tlsr82xx"
    )
    assert await async_setup_component(hass, "lovelace", {})
    await (
        hass.data[LOVELACE_DATA]
        .dashboards[None]
        .async_save({"views": [{"cards": [{"type": "light", "entity": OLD}]}]})
    )
    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _preview(hass: HomeAssistant, **data):
    return await hass.services.async_call(
        DOMAIN, "preview", data, blocking=True, return_response=True
    )


async def test_preview_lists_every_place(hass: HomeAssistant, setup: None) -> None:
    result = await _preview(hass, entity_id=OLD, new_entity_id=NEW)

    assert result["ok"] is True
    assert result["summary"] == {
        "places": 5,
        "certain": 2,
        "likely": 2,
        "uncertain": 1,
        "warnings": 0,
        "action_calls": 0,
        "sources": 3,
        "notices": 0,
    }
    names = {source["name"]: source["kind"] for source in result["sources"]}
    assert names == {
        "packages/light.yaml": "file",
        "custom_templates/home.jinja": "file",
        "dashboard:lovelace": "dashboard",
    }
    assert result["dashboards_readable"] is True


async def test_preview_never_reads_secrets_storage_or_other_integrations(
    hass: HomeAssistant, setup: None
) -> None:
    result = await _preview(hass, entity_id=OLD, new_entity_id=NEW)

    searched = {source["name"] for source in result["sources"]}
    assert not any("secrets" in name or ".storage" in name for name in searched)
    assert not any(name.startswith("custom_components") for name in searched)


async def test_preview_changes_nothing(hass: HomeAssistant, setup: None, config_dir: Path) -> None:
    await _preview(hass, entity_id=OLD, new_entity_id=NEW)

    assert (config_dir / "packages" / "light.yaml").read_text(encoding="utf-8") == PACKAGE
    assert er.async_get(hass).async_get(OLD) is not None
    dashboard = await hass.data[LOVELACE_DATA].dashboards[None].async_load(False)
    assert dashboard["views"][0]["cards"][0]["entity"] == OLD


async def test_preview_reports_a_taken_id(hass: HomeAssistant, setup: None) -> None:
    er.async_get(hass).async_get_or_create("light", "test", "unique-2", suggested_object_id="hall")

    result = await _preview(hass, entity_id=OLD, new_entity_id="light.hall")

    assert result["ok"] is False
    assert [p["code"] for p in result["problems"]] == ["target_exists"]


async def test_preview_reports_an_entity_that_is_not_in_the_registry(
    hass: HomeAssistant, setup: None
) -> None:
    hass.states.async_set("sensor.yaml_only", "1")

    result = await _preview(hass, entity_id="sensor.yaml_only", new_entity_id="sensor.better")

    assert [p["code"] for p in result["problems"]] == ["not_in_registry"]


async def test_preview_needs_both_ids(hass: HomeAssistant, setup: None) -> None:
    with pytest.raises(ServiceValidationError):
        await _preview(hass, entity_id=OLD)
    with pytest.raises(ServiceValidationError):
        await _preview(hass)
