"""Shared fixtures."""

import pytest

# Import our package before Home Assistant's test config directory is put on
# sys.path. That directory ships its own "custom_components" package, which would
# otherwise shadow ours and make the integration impossible to find.
import custom_components  # noqa: F401


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(request: pytest.FixtureRequest) -> None:
    """Let Home Assistant load the integration from custom_components.

    A test that asks for the recorder must get it before ``hass`` is made, and
    this fixture would otherwise make ``hass`` first.
    """
    if "recorder_mock" in request.fixturenames:
        request.getfixturevalue("recorder_mock")
    request.getfixturevalue("enable_custom_integrations")
