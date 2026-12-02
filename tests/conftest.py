"""Shared fixtures."""

import pytest

# Import our package before Home Assistant's test config directory is put on
# sys.path. That directory ships its own "custom_components" package, which would
# otherwise shadow ours and make the integration impossible to find.
import custom_components  # noqa: F401


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let Home Assistant load the integration from custom_components."""
    return
