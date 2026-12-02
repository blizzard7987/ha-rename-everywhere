"""Smoke test against a real, freshly started Home Assistant (Linux or WSL).

Starts Home Assistant in an empty configuration folder with this integration linked
in, creates a user, sets the integration up, and runs preview, apply and undo
through the public API - the same way the panel will. The folder is thrown away
afterwards.

Run it with the Python of the environment Home Assistant is installed in:

    ~/ha-dev/venv/bin/python scripts/smoke_test.py

With ``--demo`` it stops after the setup and leaves the instance running, to look at
the page in a browser. The demo runs on the excerpts of a real configuration in
``tests/fixtures/config``; ``--config <folder>`` takes another configuration folder.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import aiohttp

REPO = Path(__file__).resolve().parent.parent
PORT = int(os.environ.get("SMOKE_PORT", "8129"))
BASE = f"http://127.0.0.1:{PORT}"
CLIENT_ID = f"{BASE}/"

DEMO = "--demo" in sys.argv
DEMO_CONFIG = (
    Path(sys.argv[sys.argv.index("--config") + 1])
    if "--config" in sys.argv
    else REPO / "tests" / "fixtures" / "config"
)

OLD = "sensor.old_name"
NEW = "sensor.living_room_temperature"

CONFIGURATION = f"""\
homeassistant:
  packages: !include_dir_named packages
http:
  server_port: {PORT}
frontend:
"""
PACKAGE = """\
# The sensor below is sensor.old_name
template:
  - sensor:
      - name: Old name
        unique_id: smoke-1
        state: "{{ 21 }}"
      - name: Double
        unique_id: smoke-2
        state: "{{ states('sensor.old_name') | float(0) * 2 }}"

automation:
  - id: smoke-automation
    alias: Smoke
    triggers:
      - trigger: state
        entity_id: sensor.old_name
    actions:
      - action: persistent_notification.create
        data:
          message: "{{ states('sensor.old_name') }}"
"""
MACROS = "{% macro value() %}{{ states('sensor.old_name') }}{% endmacro %}\n"
DASHBOARD = {
    "views": [
        {
            "title": "Home",
            "cards": [
                {"type": "entity", "entity": OLD},
                {"type": "markdown", "content": "Now: {{ states('sensor.old_name') }}"},
            ],
        }
    ]
}

_checks = 0


def check(condition: bool, what: str) -> None:
    """Count a passed check or stop with the one that failed."""
    global _checks
    if not condition:
        raise AssertionError(what)
    _checks += 1
    print(f"  ok  {what}")


class Client:
    """The few API calls the test needs."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session = session
        self.headers: dict[str, str] = {}
        self._ws_id = 0

    async def wait_until_up(self, process: subprocess.Popen[bytes]) -> None:
        for _ in range(240):
            if process.poll() is not None:
                raise RuntimeError("Home Assistant stopped while starting")
            try:
                async with self.session.get(f"{BASE}/api/onboarding") as response:
                    if response.status == 200:
                        return
            except aiohttp.ClientError:
                pass
            await asyncio.sleep(1)
        raise RuntimeError("Home Assistant did not come up")

    async def onboard(self) -> None:
        user = {
            "client_id": CLIENT_ID,
            "name": "Smoke",
            "username": "smoke",
            "password": "smoke-test-only",
            "language": "en",
        }
        async with self.session.post(f"{BASE}/api/onboarding/users", json=user) as response:
            response.raise_for_status()
            code = (await response.json())["auth_code"]
        form = {"client_id": CLIENT_ID, "grant_type": "authorization_code", "code": code}
        async with self.session.post(f"{BASE}/auth/token", data=form) as response:
            response.raise_for_status()
            token = (await response.json())["access_token"]
        self.headers = {"Authorization": f"Bearer {token}"}
        self.token = token
        # The remaining steps, so a browser lands on the page and not in the wizard.
        steps = {
            "core_config": {},
            "analytics": {},
            "integration": {"client_id": CLIENT_ID, "redirect_uri": f"{BASE}/?auth_callback=1"},
        }
        for step, body in steps.items():
            await self.post(f"/api/onboarding/{step}", body)

    async def wait_until_running(self) -> None:
        for _ in range(240):
            config = await self.get("/api/config")
            if config.get("state") == "RUNNING":
                return
            await asyncio.sleep(1)
        raise RuntimeError("Home Assistant did not finish starting")

    async def get(self, path: str) -> Any:
        async with self.session.get(f"{BASE}{path}", headers=self.headers) as response:
            if response.status == 404:
                return None
            response.raise_for_status()
            return await response.json()

    async def post(self, path: str, data: Any) -> tuple[int, Any]:
        async with self.session.post(f"{BASE}{path}", headers=self.headers, json=data) as response:
            try:
                body = await response.json(content_type=None)
            except ValueError:
                body = await response.text()
            return response.status, body

    async def action(self, name: str, **data: Any) -> Any:
        status, body = await self.post(
            f"/api/services/rename_everywhere/{name}?return_response", data
        )
        if status != 200:
            raise RuntimeError(f"{name} failed with {status}: {body}")
        return body["service_response"]

    async def ws(self, **message: Any) -> Any:
        async with self.session.ws_connect(f"{BASE}/api/websocket") as socket:
            await socket.receive_json()
            await socket.send_json({"type": "auth", "access_token": self.token})
            await socket.receive_json()
            await socket.send_json({"id": 1, **message})
            answer = await socket.receive_json()
            if not answer.get("success"):
                raise RuntimeError(f"{message['type']} failed: {answer}")
            return answer.get("result")


async def state(client: Client, entity_id: str) -> str | None:
    found = await client.get(f"/api/states/{entity_id}")
    return found["state"] if found else None


def write_demo_config(config_dir: Path) -> dict[str, Any]:
    """Copy a real configuration into the folder and return its dashboard."""
    import yaml  # comes with Home Assistant

    lines = ["homeassistant:"]
    if (DEMO_CONFIG / "packages").is_dir():
        shutil.copytree(DEMO_CONFIG / "packages", config_dir / "packages")
        lines.append("  packages: !include_dir_named packages")
    lines += ["http:", f"  server_port: {PORT}", "frontend:"]
    if (DEMO_CONFIG / "custom_templates").is_dir():
        shutil.copytree(DEMO_CONFIG / "custom_templates", config_dir / "custom_templates")
    for domain, name in (("script", "scripts.yaml"), ("automation", "automations.yaml")):
        if (DEMO_CONFIG / name).is_file():
            shutil.copy(DEMO_CONFIG / name, config_dir / name)
            lines.append(f"{domain}: !include {name}")
    (config_dir / "configuration.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    for name in ("dashboard.yaml", "dashboard-neu.yaml"):
        if (DEMO_CONFIG / name).is_file():
            return yaml.safe_load((DEMO_CONFIG / name).read_text(encoding="utf-8"))
    return DASHBOARD


async def run(
    config_dir: Path, process: subprocess.Popen[bytes], dashboard: dict[str, Any]
) -> None:
    package = config_dir / "packages" / "smoke.yaml"
    macros = config_dir / "custom_templates" / "smoke.jinja"

    async with aiohttp.ClientSession() as session:
        client = Client(session)
        await client.wait_until_up(process)
        await client.onboard()
        await client.wait_until_running()
        version = (await client.get("/api/config"))["version"]
        print(f"Home Assistant {version} is running")

        status, flow = await client.post(
            "/api/config/config_entries/flow", {"handler": "rename_everywhere"}
        )
        if status == 200 and flow.get("type") == "form":
            status, flow = await client.post(
                f"/api/config/config_entries/flow/{flow['flow_id']}", {}
            )
        check(status == 200 and flow.get("type") == "create_entry", "integration set up")

        await client.ws(type="lovelace/config/save", config=dashboard)

        if DEMO:
            entities = await client.ws(type="config/entity_registry/list")
            print(f"{len(entities)} entities can be renamed")
            print()
            print(f"Demo instance is running: {BASE}/rename-everywhere")
            print("Sign in with user  smoke  and password  smoke-test-only")
            print("Stop with Ctrl+C. The folder is thrown away afterwards.")
            await asyncio.Event().wait()

        check(await state(client, OLD) == "21", "sensor exists under its old ID")
        check(await state(client, "sensor.double") == "42.0", "dependent sensor works")

        print("Preview")
        preview = await client.action("preview", entity_id=OLD, new_entity_id=NEW)
        check(preview["ok"] is True, "preview reports no problems")
        names = {source["name"] for source in preview["sources"]}
        check(
            names == {"packages/smoke.yaml", "custom_templates/smoke.jinja", "dashboard:lovelace"},
            f"preview found all three sources ({sorted(names)})",
        )
        check(preview["summary"]["places"] == 7, f"7 places found ({preview['summary']})")
        check(package.read_text(encoding="utf-8") == PACKAGE, "preview changed no file")

        print("Apply")
        applied = await client.action("apply", plan_id=preview["plan_id"])
        check(applied["status"] == "done", "apply finished")
        check(applied["reload"] == "ok", f"reload ok (failed: {applied['reload_failed']})")
        check(applied["places_changed"] == 6, "6 places changed, the comment is left alone")
        text = package.read_text(encoding="utf-8")
        check(text == PACKAGE.replace(OLD, NEW).replace(f"is {NEW}", f"is {OLD}"), "package file")
        check(macros.read_text(encoding="utf-8") == MACROS.replace(OLD, NEW), "macro file")
        await asyncio.sleep(2)
        check(await state(client, OLD) is None, "old ID is gone")
        check(await state(client, NEW) == "21", "sensor answers under its new ID")
        check(await state(client, "sensor.double") == "42.0", "dependent sensor follows")
        related = await client.ws(type="search/related", item_type="entity", item_id=NEW)
        check(
            "automation.smoke" in related.get("automation", []),
            "running automation uses the new ID",
        )
        dashboard = await client.ws(type="lovelace/config", url_path=None)
        cards = dashboard["views"][0]["cards"]
        check(cards[0]["entity"] == NEW and NEW in cards[1]["content"], "dashboard updated")

        print("History")
        history = await client.action("history")
        check(history["jobs"][0]["job_id"] == applied["job_id"], "run is listed")

        print("Undo")
        undone = await client.action("undo", job_id=applied["job_id"])
        check(undone["status"] == "undone", "undo finished")
        check(undone["reload"] == "ok", f"reload ok (failed: {undone['reload_failed']})")
        check(package.read_text(encoding="utf-8") == PACKAGE, "package file is back")
        check(macros.read_text(encoding="utf-8") == MACROS, "macro file is back")
        await asyncio.sleep(2)
        check(await state(client, NEW) is None, "new ID is gone")
        check(await state(client, OLD) == "21", "sensor answers under its old ID again")
        check(await state(client, "sensor.double") == "42.0", "dependent sensor follows")
        dashboard = await client.ws(type="lovelace/config", url_path=None)
        check(dashboard == DASHBOARD, "dashboard is back")
        related = await client.ws(type="search/related", item_type="entity", item_id=OLD)
        check(
            "automation.smoke" in related.get("automation", []),
            "running automation uses the old ID again",
        )

    log = (config_dir / "home-assistant.log").read_text(encoding="utf-8", errors="replace")
    ours = [
        line
        for line in log.splitlines()
        if "rename_everywhere" in line
        and ("ERROR" in line or "WARNING" in line)
        and "custom integration" not in line
    ]
    check(not ours, f"no warnings or errors from the integration in the log ({ours[:3]})")


def main() -> int:
    config_dir = Path(tempfile.mkdtemp(prefix="rename-everywhere-smoke-"))
    if DEMO:
        dashboard = write_demo_config(config_dir)
    else:
        dashboard = DASHBOARD
        (config_dir / "configuration.yaml").write_text(CONFIGURATION, encoding="utf-8")
        (config_dir / "packages").mkdir()
        (config_dir / "packages" / "smoke.yaml").write_text(PACKAGE, encoding="utf-8")
        (config_dir / "custom_templates").mkdir()
        (config_dir / "custom_templates" / "smoke.jinja").write_text(MACROS, encoding="utf-8")
    (config_dir / "custom_components").mkdir()
    (config_dir / "custom_components" / "rename_everywhere").symlink_to(
        REPO / "custom_components" / "rename_everywhere", target_is_directory=True
    )

    hass = Path(sys.executable).with_name("hass")
    output = (config_dir / "console.log").open("wb")
    process = subprocess.Popen(
        [str(hass), "-c", str(config_dir)], stdout=output, stderr=subprocess.STDOUT
    )
    failed = False
    try:
        try:
            asyncio.run(run(config_dir, process, dashboard))
        except KeyboardInterrupt:
            if not DEMO:
                raise
        print(f"\nAll {_checks} checks passed.")
    except Exception as err:
        failed = True
        print(f"\nFAILED after {_checks} checks: {err}")
    finally:
        process.send_signal(signal.SIGINT)
        try:
            process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            process.kill()
        output.close()
        if failed:
            print(f"Configuration folder kept for inspection: {config_dir}")
        else:
            shutil.rmtree(config_dir, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
