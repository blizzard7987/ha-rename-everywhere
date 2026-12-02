"""Engine tests run without a Home Assistant instance."""

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations():
    """Replace the project-wide fixture so no Home Assistant is started here."""
    return
