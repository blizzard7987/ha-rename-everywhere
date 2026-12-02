"""The configuration check can be run from code and names the faulty file."""

from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.helpers.check_config import async_check_ha_config_file


async def test_check_passes_on_valid_config(hass: HomeAssistant, tmp_path: Path) -> None:
    (tmp_path / "configuration.yaml").write_text("homeassistant:\n  name: Test\n", encoding="utf-8")
    hass.config.config_dir = str(tmp_path)

    result = await async_check_ha_config_file(hass)

    assert result.errors == []


async def test_check_reports_broken_yaml_with_file_and_line(
    hass: HomeAssistant, tmp_path: Path
) -> None:
    broken = "homeassistant:\n  name: Test\nautomation:\n  - alias: x\n   trigger: []\n"
    (tmp_path / "configuration.yaml").write_text(broken, encoding="utf-8")
    hass.config.config_dir = str(tmp_path)

    result = await async_check_ha_config_file(hass)

    assert result.errors
    message = result.error_str
    assert "configuration.yaml" in message
    assert "line" in message
