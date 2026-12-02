"""A full run against real components: template sensor, automation, config check, reload.

Nothing is mocked here. The configuration is loaded from files the way Home Assistant
does at start, so the configuration check and ``homeassistant.reload_all`` are the
real ones.
"""

from pathlib import Path

import pytest
from homeassistant.components import automation
from homeassistant.config import async_hass_config_yaml
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.rename_everywhere.const import DOMAIN

OLD = "sensor.old_name"
NEW = "sensor.living_room_temperature"

CONFIGURATION = "homeassistant:\n  packages: !include_dir_named packages\n"
PACKAGE = """\
template:
  - sensor:
      - name: Old name
        unique_id: demo-1
        state: "{{ 21 }}"
      - name: Double
        unique_id: demo-2
        state: "{{ states('sensor.old_name') | float(0) * 2 }}"

automation:
  - id: demo-automation
    alias: Demo
    triggers:
      - trigger: state
        entity_id: sensor.old_name
    actions:
      - action: persistent_notification.create
        data:
          message: "{{ states('sensor.old_name') }}"
"""


@pytest.fixture
async def running(hass: HomeAssistant, tmp_path: Path) -> Path:
    """Home Assistant started from a configuration folder on disk."""
    (tmp_path / "configuration.yaml").write_bytes(CONFIGURATION.encode())
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "demo.yaml").write_bytes(PACKAGE.encode())
    hass.config.config_dir = str(tmp_path)

    config = await async_hass_config_yaml(hass)
    for component in ("homeassistant", "persistent_notification", "template", "automation"):
        assert await async_setup_component(hass, component, config)
    await hass.async_block_till_done()

    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return tmp_path


async def _call(hass: HomeAssistant, action: str, **data):
    return await hass.services.async_call(DOMAIN, action, data, blocking=True, return_response=True)


async def test_rename_reaches_the_running_system(hass: HomeAssistant, running: Path) -> None:
    assert hass.states.get(OLD).state == "21"
    assert hass.states.get("sensor.double").state == "42.0"
    assert automation.entities_in_automation(hass, "automation.demo") == [OLD]

    preview = await _call(hass, "preview", entity_id=OLD, new_entity_id=NEW)
    assert preview["ok"] is True
    assert preview["summary"]["places"] == 3

    result = await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    assert result["status"] == "done"
    assert result["reload"] == "ok"
    assert result["restart_recommended"] is False
    assert (running / "packages" / "demo.yaml").read_bytes().decode() == PACKAGE.replace(
        "sensor.old_name", NEW
    )

    # The running system follows without a restart.
    assert hass.states.get(OLD) is None
    assert hass.states.get(NEW).state == "21"
    assert hass.states.get("sensor.double").state == "42.0"
    assert automation.entities_in_automation(hass, "automation.demo") == [NEW]
    assert er.async_get(hass).async_get(NEW).unique_id == "demo-1"


async def test_undo_reaches_the_running_system(hass: HomeAssistant, running: Path) -> None:
    preview = await _call(hass, "preview", entity_id=OLD, new_entity_id=NEW)
    applied = await _call(hass, "apply", plan_id=preview["plan_id"])
    await hass.async_block_till_done()

    result = await _call(hass, "undo", job_id=applied["job_id"])
    await hass.async_block_till_done()

    assert result["reload"] == "ok"
    assert (running / "packages" / "demo.yaml").read_bytes().decode() == PACKAGE
    assert hass.states.get(NEW) is None
    assert hass.states.get(OLD).state == "21"
    assert hass.states.get("sensor.double").state == "42.0"
    assert automation.entities_in_automation(hass, "automation.demo") == [OLD]


async def test_a_rename_that_breaks_the_configuration_is_put_back(
    hass: HomeAssistant, running: Path
) -> None:
    """The real configuration check stops a run that leaves invalid configuration.

    An automation trigger needs an entity ID. Here the place is turned into something
    the check rejects by editing the file between the write and the check - the same
    thing as any other reason for the configuration to be broken after our write.
    """
    from homeassistant.exceptions import HomeAssistantError

    from custom_components.rename_everywhere.adapters import backup

    preview = await _call(hass, "preview", entity_id=OLD, new_entity_id=NEW)
    original_write = backup.write_text

    def _write_and_break(config_dir, name, text):
        original_write(config_dir, name, text.replace(f"entity_id: {NEW}", "entity_id: [oops"))

    backup.write_text = _write_and_break
    try:
        with pytest.raises(HomeAssistantError) as err:
            await _call(hass, "apply", plan_id=preview["plan_id"])
    finally:
        backup.write_text = original_write

    assert err.value.translation_key == "config_check_failed"
    assert (running / "packages" / "demo.yaml").read_bytes().decode() == PACKAGE
    assert er.async_get(hass).async_get(OLD) is not None
    assert hass.states.get(OLD).state == "21"
