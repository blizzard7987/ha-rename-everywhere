"""Helpers made in the interface: one case for every place a helper keeps an entity ID.

The table says for each place whether Home Assistant follows a rename there by
itself. ``tests/ha_behaviour`` checks that against the installed Home Assistant,
and the tests of the integration check that every place ends on the new ID and is
written exactly once, whoever writes it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.const import MAJOR_VERSION, MINOR_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

TEMPERATURE = "sensor.snzb_02d_temperature"
HUMIDITY = "sensor.snzb_02d_humidity"
OUTDOOR = "sensor.outdoor_temperature"
PLUG = "switch.heater_plug"

RENAMED = {
    TEMPERATURE: "sensor.nursery_temperature",
    HUMIDITY: "sensor.nursery_humidity",
    OUTDOOR: "sensor.balcony_temperature",
    PLUG: "switch.nursery_heater",
}

_STATES: dict[str, tuple[str, dict[str, Any]]] = {
    TEMPERATURE: ("20.5", {"device_class": "temperature", "unit_of_measurement": "°C"}),
    HUMIDITY: ("48", {"device_class": "humidity", "unit_of_measurement": "%"}),
    OUTDOOR: ("4.0", {"device_class": "temperature", "unit_of_measurement": "°C"}),
    PLUG: ("off", {}),
}

_VERSION = (MAJOR_VERSION, MINOR_VERSION)


@dataclass(frozen=True)
class HelperCase:
    """One place in the options of one helper type."""

    id: str
    domain: str
    options: dict[str, Any]
    path: tuple[str | int, ...]
    """Where in the options the entity ID stands."""
    core_follows: bool
    """Home Assistant updates this place itself when the entity is renamed."""

    @property
    def entity_id(self) -> str:
        """The entity that is renamed in this case."""
        value = value_at(self.options, self.path)
        return next(entity_id for entity_id in RENAMED if entity_id in value)

    @property
    def new_entity_id(self) -> str:
        return RENAMED[self.entity_id]


def value_at(options: Any, path: tuple[str | int, ...]) -> str:
    """Return the text at a place in the options."""
    node = options
    for step in path:
        node = node[step]
    return str(node)


def register_entities(hass: HomeAssistant) -> er.EntityRegistry:
    """Put the entities of the cases into the registry, each with a state."""
    registry = er.async_get(hass)
    for index, (entity_id, (state, attributes)) in enumerate(_STATES.items()):
        domain, object_id = entity_id.split(".")
        registry.async_get_or_create(
            domain, "test", f"unique-{index}", suggested_object_id=object_id
        )
        hass.states.async_set(entity_id, state, attributes)
    return registry


def move_state(hass: HomeAssistant, old: str, new: str) -> None:
    """Move the state along with the ID, as a real entity does when it is renamed."""
    state = hass.states.get(old)
    if state is not None:
        hass.states.async_remove(old)
        hass.states.async_set(new, state.state, state.attributes)


_THERMOSTAT = {
    "name": "Nursery heating",
    "heater": PLUG,
    "target_sensor": TEMPERATURE,
    "ac_mode": False,
    "cold_tolerance": 0.3,
    "hot_tolerance": 0.3,
}
_HYGROSTAT = {
    "name": "Nursery air",
    "humidifier": PLUG,
    "target_sensor": HUMIDITY,
    "device_class": "humidifier",
    "dry_tolerance": 3,
    "wet_tolerance": 3,
}
_MOLD = {
    "name": "Mold risk",
    "indoor_temp_sensor": TEMPERATURE,
    "indoor_humidity_sensor": HUMIDITY,
    "outdoor_temp_sensor": OUTDOOR,
    "calibration_factor": 2.0,
}

CASES = [
    HelperCase(
        "threshold",
        "threshold",
        {"entity_id": TEMPERATURE, "hysteresis": 0.0, "lower": None, "name": "Warm", "upper": 24.0},
        ("entity_id",),
        True,
    ),
    HelperCase(
        "derivative",
        "derivative",
        {
            "name": "Rate",
            "source": TEMPERATURE,
            "round": 2.0,
            "time_window": {"seconds": 0.0},
            "unit_time": "h",
        },
        ("source",),
        True,
    ),
    HelperCase(
        "integral",
        "integration",
        {
            "name": "Sum",
            "source": TEMPERATURE,
            "method": "trapezoidal",
            "round": 2.0,
            "unit_time": "h",
        },
        ("source",),
        True,
    ),
    HelperCase(
        "utility_meter",
        "utility_meter",
        {
            "name": "Meter",
            "source": TEMPERATURE,
            "cycle": "none",
            "offset": 0,
            "tariffs": [],
            "net_consumption": False,
            "delta_values": False,
            "periodically_resetting": True,
            "always_available": False,
        },
        ("source",),
        True,
    ),
    HelperCase(
        "statistics",
        "statistics",
        {
            "name": "Mean",
            "entity_id": TEMPERATURE,
            "state_characteristic": "mean",
            "sampling_size": 20.0,
            "keep_last_sample": False,
            "percentile": 50.0,
            "precision": 2.0,
        },
        ("entity_id",),
        True,
    ),
    HelperCase(
        "trend",
        "trend",
        {
            "name": "Rising",
            "entity_id": TEMPERATURE,
            "invert": False,
            "max_samples": 2.0,
            "min_gradient": 0.0,
            "min_samples": 2.0,
            "sample_duration": 0.0,
        },
        ("entity_id",),
        True,
    ),
    HelperCase(
        "history_stats",
        "history_stats",
        {
            "name": "On today",
            "entity_id": PLUG,
            "state": ["on"],
            "type": "time",
            "start": "{{ today_at() }}",
            "end": "{{ now() }}",
        },
        ("entity_id",),
        True,
    ),
    HelperCase(
        "history_stats_template",
        "history_stats",
        {
            "name": "On since it got warm",
            "entity_id": PLUG,
            "state": ["on"],
            "type": "time",
            "start": "{{ states." + TEMPERATURE + ".last_changed }}",
            "end": "{{ now() }}",
        },
        ("start",),
        False,
    ),
    HelperCase(
        "switch_as_x",
        "switch_as_x",
        {"entity_id": PLUG, "invert": False, "target_domain": "light"},
        ("entity_id",),
        True,
    ),
    HelperCase("thermostat_heater", "generic_thermostat", _THERMOSTAT, ("heater",), True),
    HelperCase("thermostat_sensor", "generic_thermostat", _THERMOSTAT, ("target_sensor",), True),
    HelperCase("hygrostat_humidifier", "generic_hygrostat", _HYGROSTAT, ("humidifier",), True),
    HelperCase("hygrostat_sensor", "generic_hygrostat", _HYGROSTAT, ("target_sensor",), True),
    HelperCase("mold_indoor_temperature", "mold_indicator", _MOLD, ("indoor_temp_sensor",), True),
    HelperCase("mold_indoor_humidity", "mold_indicator", _MOLD, ("indoor_humidity_sensor",), True),
    HelperCase("mold_outdoor_temperature", "mold_indicator", _MOLD, ("outdoor_temp_sensor",), True),
    HelperCase(
        "filter",
        "filter",
        {
            "name": "Smooth",
            "entity_id": TEMPERATURE,
            "filter": "lowpass",
            "precision": 2,
            "window_size": 1.0,
            "time_constant": 10.0,
        },
        ("entity_id",),
        # Read in the source: Home Assistant follows here from 2026.12 on.
        _VERSION >= (2026, 12),
    ),
    HelperCase(
        "min_max",
        "min_max",
        {
            "name": "Mean of two",
            "entity_ids": [OUTDOOR, TEMPERATURE],
            "type": "mean",
            "round_digits": 2.0,
        },
        ("entity_ids", 1),
        False,
    ),
    HelperCase(
        "group",
        "group",
        {
            "entities": [TEMPERATURE, OUTDOOR],
            "group_type": "sensor",
            "hide_members": False,
            "ignore_non_numeric": False,
            "name": "All temperatures",
            "type": "mean",
        },
        ("entities", 0),
        False,
    ),
    HelperCase(
        "template",
        "template",
        {
            "name": "Too warm",
            "state": "{{ states('" + TEMPERATURE + "') | float(0) > 24 }}",
            "template_type": "binary_sensor",
        },
        ("state",),
        False,
    ),
]
