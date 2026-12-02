"""History follows an entity when its ID changes, so we never have to move it."""

from datetime import timedelta

import pytest
from homeassistant.components.recorder import get_instance, history
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

OLD = "sensor.snzb_02d_temperature"
NEW = "sensor.nursery_temperature"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(recorder_mock, enable_custom_integrations):
    """Start the recorder before Home Assistant, as the test framework requires."""
    return


async def test_recorded_states_move_to_the_new_id(hass: HomeAssistant) -> None:
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor", "test", "unique-1", suggested_object_id="snzb_02d_temperature"
    )
    start = dt_util.utcnow() - timedelta(minutes=1)

    hass.states.async_set(OLD, "20.5")
    hass.states.async_set(OLD, "21.0")
    await async_wait_recording_done(hass)

    registry.async_update_entity(OLD, new_entity_id=NEW)
    await hass.async_block_till_done()
    await async_wait_recording_done(hass)

    def _read(entity_id: str) -> list[str]:
        states = history.get_significant_states(
            hass, start, None, [entity_id], significant_changes_only=False
        )
        return [state.state for state in states.get(entity_id, [])]

    instance = get_instance(hass)
    assert await instance.async_add_executor_job(_read, NEW) == ["20.5", "21.0"]
    assert await instance.async_add_executor_job(_read, OLD) == []
