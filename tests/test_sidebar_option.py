"""The option to hide the page from the sidebar."""

from homeassistant.components.frontend import DATA_PANELS
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.rename_everywhere.const import (
    CONF_KEEP_RUNS,
    CONF_SHOW_IN_SIDEBAR,
    DEFAULT_KEEP_RUNS,
    DOMAIN,
    PANEL_URL,
    PANEL_URL_PATH,
)


async def _entry(hass: HomeAssistant, **options: bool) -> MockConfigEntry:
    assert await async_setup_component(hass, "frontend", {})
    entry = MockConfigEntry(domain=DOMAIN, title="Rename Everywhere", options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_the_page_is_in_the_sidebar_unless_told_otherwise(hass: HomeAssistant) -> None:
    await _entry(hass)

    panel = hass.data[DATA_PANELS][PANEL_URL_PATH]
    assert panel.sidebar_title == "Rename Everywhere"
    assert panel.sidebar_icon == "mdi:rename"


async def test_configure_shows_the_current_setting_and_where_the_page_is(
    hass: HomeAssistant,
) -> None:
    entry = await _entry(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"
    assert result["description_placeholders"] == {"page": PANEL_URL}
    shown, kept = result["data_schema"].schema
    assert (shown, shown.default()) == (CONF_SHOW_IN_SIDEBAR, True)
    assert (kept, kept.default()) == (CONF_KEEP_RUNS, DEFAULT_KEEP_RUNS)


async def test_hiding_takes_the_entry_out_of_the_sidebar_but_keeps_the_page(
    hass: HomeAssistant,
) -> None:
    entry = await _entry(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={CONF_SHOW_IN_SIDEBAR: False}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_SHOW_IN_SIDEBAR: False, CONF_KEEP_RUNS: DEFAULT_KEEP_RUNS}
    panel = hass.data[DATA_PANELS][PANEL_URL_PATH]
    assert panel.sidebar_title is None
    assert panel.sidebar_icon is None
    assert panel.require_admin is True
    # The actions are back after the reload that applies the setting.
    assert hass.services.has_service(DOMAIN, "preview")


async def test_showing_it_again_brings_the_entry_back(hass: HomeAssistant) -> None:
    entry = await _entry(hass, **{CONF_SHOW_IN_SIDEBAR: False})
    assert hass.data[DATA_PANELS][PANEL_URL_PATH].sidebar_title is None

    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={CONF_SHOW_IN_SIDEBAR: True}
    )
    await hass.async_block_till_done()

    assert hass.data[DATA_PANELS][PANEL_URL_PATH].sidebar_title == "Rename Everywhere"
