"""Print the frontend package the installed Home Assistant needs, for pip.

The tests of the page set up Home Assistant's frontend. The test framework installs
Home Assistant itself but not this package, and it must match the installed version
exactly, so it is read from Home Assistant's own manifest instead of being pinned here.

    pip install "$(python scripts/frontend_requirement.py)"
"""

import json
from importlib.util import find_spec
from pathlib import Path


def main() -> None:
    spec = find_spec("homeassistant")
    if spec is None or spec.origin is None:
        raise SystemExit("Home Assistant is not installed in this environment")
    manifest = Path(spec.origin).parent / "components" / "frontend" / "manifest.json"
    requirements = json.loads(manifest.read_text(encoding="utf-8"))["requirements"]
    print(next(r for r in requirements if r.startswith("home-assistant-frontend")))


if __name__ == "__main__":
    main()
