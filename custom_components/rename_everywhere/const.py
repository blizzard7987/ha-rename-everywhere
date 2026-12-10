"""Constants for Rename Everywhere."""

DOMAIN = "rename_everywhere"

CONF_SHOW_IN_SIDEBAR = "show_in_sidebar"
CONF_KEEP_RUNS = "keep_runs"
# How many finished runs keep their backup, so they can be undone.
DEFAULT_KEEP_RUNS = 20

# Where the page lives, whether or not it has an entry in the sidebar.
PANEL_URL_PATH = "rename-everywhere"
PANEL_URL = f"/{PANEL_URL_PATH}"
