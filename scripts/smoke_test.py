"""Smoke test against a real, freshly started Home Assistant (Linux or WSL).

Starts Home Assistant in an empty configuration folder with this integration linked
in, creates a user, sets the integration up, and runs preview, apply and undo
through the public API - the same way the panel will. Then it renames the entity
the way Home Assistant's own dialog does and lets the repair update the places,
makes helpers through their set-up dialogs, looks for orphans, and stops and starts
Home Assistant with a run that never finished. The folder is thrown away afterwards.

Run it with the Python of the environment Home Assistant is installed in:

    ~/ha-dev/venv/bin/python scripts/smoke_test.py

With ``--demo`` it stops after the setup and leaves the instance running, to look at
the page in a browser. The demo runs on the excerpts of a real configuration in
``tests/fixtures/config``; ``--config <folder>`` takes another configuration folder.
If the folder has an entity list (``entitaeten.md``), every entity in it that the
configuration does not create itself is added as a stand-in with its name and area,
so the demo is a twin of the real installation as far as renaming goes.

With ``--sweep`` it previews a rename of every entity of that twin, prints the totals
and stops.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import aiohttp

REPO = Path(__file__).resolve().parent.parent
PORT = int(os.environ.get("SMOKE_PORT", "8129"))
BASE = f"http://127.0.0.1:{PORT}"
CLIENT_ID = f"{BASE}/"

SWEEP = "--sweep" in sys.argv
DEMO = "--demo" in sys.argv or SWEEP
DEMO_CONFIG = (
    Path(sys.argv[sys.argv.index("--config") + 1])
    if "--config" in sys.argv
    else REPO / "tests" / "fixtures" / "config"
)

OLD = "sensor.old_name"
NEW = "sensor.living_room_temperature"

CONFIGURATION = """\
homeassistant:
  packages: !include_dir_named packages
frontend:
energy:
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
                    # Once a user exists this address is gone, and the answer
                    # that says so shows just as well that the server is there.
                    if response.status in (200, 404):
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
    """Copy a real configuration into the folder and return its dashboards.

    The first dashboard becomes the default one, the others get an address of their
    own. If the folder has an entity list, every entity in it that the configuration
    does not create itself is added as a stand-in, so it can be picked and renamed.
    """
    import yaml  # comes with Home Assistant

    lines = ["homeassistant:"]
    entity_list = DEMO_CONFIG / "entitaeten.md"
    if entity_list.is_file():
        twin = config_dir / "custom_components" / "twin"
        twin.parent.mkdir(exist_ok=True)
        twin.symlink_to(REPO / "scripts" / "demo_twin" / "twin", target_is_directory=True)
        shutil.copy(entity_list, config_dir / "entities.txt")
        lines = ["twin:", f"  entities: {config_dir / 'entities.txt'}", *lines]
    if (DEMO_CONFIG / "packages").is_dir():
        shutil.copytree(DEMO_CONFIG / "packages", config_dir / "packages")
        lines.append("  packages: !include_dir_named packages")
    lines += ["frontend:"]
    if (DEMO_CONFIG / "custom_templates").is_dir():
        shutil.copytree(DEMO_CONFIG / "custom_templates", config_dir / "custom_templates")
    for domain, name in (("script", "scripts.yaml"), ("automation", "automations.yaml")):
        if (DEMO_CONFIG / name).is_file():
            shutil.copy(DEMO_CONFIG / name, config_dir / name)
            lines.append(f"{domain}: !include {name}")
    (config_dir / "configuration.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    dashboards: dict[str, Any] = {}
    for path in sorted(DEMO_CONFIG.glob("*.yaml"), key=lambda p: not p.name.startswith("dash")):
        if path.name in ("scripts.yaml", "automations.yaml", "configuration.yaml"):
            continue
        try:
            content = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError:
            continue
        if isinstance(content, dict) and "views" in content:
            dashboards[path.stem] = content
    return dashboards or {"demo": DASHBOARD}


async def sweep(client: Client, entities: list[dict[str, Any]]) -> None:
    """Preview a rename of every entity and say what came out."""
    failed: list[str] = []
    places = warnings = action_calls = with_places = with_warnings = 0
    biggest = (0, "")
    for number, entry in enumerate(entities, start=1):
        entity_id = entry["entity_id"]
        try:
            preview = await client.action(
                "preview", entity_id=entity_id, new_entity_id=f"{entity_id}_x9"
            )
        except Exception as err:
            failed.append(f"{entity_id}: {err}")
            continue
        summary = preview["summary"]
        places += summary["places"]
        warnings += summary["warnings"]
        action_calls += summary["action_calls"]
        with_places += bool(summary["places"])
        with_warnings += bool(summary["warnings"])
        biggest = max(biggest, (summary["places"], entity_id))
        if number % 100 == 0:
            print(f"  {number} of {len(entities)}")
    print(f"Previews: {len(entities) - len(failed)} ok, {len(failed)} failed")
    for line in failed[:10]:
        print(f"  FAILED {line}")
    print(f"Entities used somewhere: {with_places}, with a place to check by hand: {with_warnings}")
    print(
        f"Places: {places}, run-time warnings: {warnings}, action calls left alone: {action_calls}"
    )
    print(f"Most places: {biggest[1]} ({biggest[0]})")


async def our_repairs(client: Client) -> list[dict[str, Any]]:
    issues = (await client.ws(type="repairs/list_issues"))["issues"]
    return [issue for issue in issues if issue["domain"] == "rename_everywhere"]


async def follow_up(client: Client, package: Path, macros: Path) -> None:
    """Rename the way the entity settings dialog does and let the repair do the rest."""
    print("Rename in Home Assistant itself")
    started = time.monotonic()
    await client.ws(type="config/entity_registry/update", entity_id=OLD, new_entity_id=NEW)
    check(package.read_text(encoding="utf-8") == PACKAGE, "Home Assistant leaves the files alone")
    check(await our_repairs(client) == [], "no repair straight away")

    repairs: list[dict[str, Any]] = []
    for _ in range(30):
        repairs = await our_repairs(client)
        if repairs:
            break
        await asyncio.sleep(1)
    waited = time.monotonic() - started
    check(len(repairs) == 1, f"one repair raised after {waited:.0f} seconds")
    repair = repairs[0]
    check(
        repair["translation_placeholders"] == {"old": OLD, "new": NEW, "places": "6"},
        f"repair names the six places ({repair['translation_placeholders']})",
    )
    check(repair["is_fixable"] is True, "repair offers to fix it")

    print("Repair dialog")
    status, form = await client.post(
        "/api/repairs/issues/fix", {"handler": "rename_everywhere", "issue_id": repair["issue_id"]}
    )
    check(
        status == 200 and form.get("step_id") == "confirm_partial",
        f"dialog shows the summary ({form})",
    )
    check(form["description_placeholders"]["places"] == "6", "dialog names the six places")
    status, done = await client.post(f"/api/repairs/issues/fix/{form['flow_id']}", {})
    check(status == 200 and done.get("type") == "create_entry", f"dialog finished ({done})")
    text = package.read_text(encoding="utf-8")
    check(text == PACKAGE.replace(OLD, NEW).replace(f"is {NEW}", f"is {OLD}"), "package file")
    check(macros.read_text(encoding="utf-8") == MACROS.replace(OLD, NEW), "macro file")
    await asyncio.sleep(2)
    check(await state(client, NEW) == "21", "sensor answers under its new ID")
    check(await state(client, "sensor.double") == "42.0", "dependent sensor follows")
    related = await client.ws(type="search/related", item_type="entity", item_id=NEW)
    check("automation.smoke" in related.get("automation", []), "running automation uses the new ID")
    dashboard = await client.ws(type="lovelace/config", url_path=None)
    cards = dashboard["views"][0]["cards"]
    check(cards[0]["entity"] == NEW and NEW in cards[1]["content"], "dashboard updated")
    check(await our_repairs(client) == [], "repair is closed")
    await asyncio.sleep(8)
    check(await our_repairs(client) == [], "and stays closed, the comment is no reason for one")

    print("Undo of the follow-up")
    job = (await client.action("history"))["jobs"][0]
    check(job["already_renamed"] is True, "run is listed as a follow-up")
    undone = await client.action("undo", job_id=job["job_id"])
    check(undone["status"] == "undone", "undo finished")
    check(package.read_text(encoding="utf-8") == PACKAGE, "package file is back")
    check(await state(client, NEW) == "21", "the entity keeps the ID it was given")
    for _ in range(15):
        repairs = await our_repairs(client)
        if repairs:
            break
        await asyncio.sleep(1)
    check(len(repairs) == 1, "the repair is open again")

    print("Rename back")
    await client.ws(type="config/entity_registry/update", entity_id=NEW, new_entity_id=OLD)
    for _ in range(15):
        repairs = await our_repairs(client)
        if not repairs:
            break
        await asyncio.sleep(1)
    check(repairs == [], "renaming back closes the repair")
    check(await state(client, OLD) == "21", "sensor answers under its old ID again")


async def make_helper(client: Client, handler: str, kind: str | None, data: dict[str, Any]) -> None:
    """Make a helper the way the interface does: through its set-up dialog."""
    path = "/api/config/config_entries/flow"
    status, flow = await client.post(path, {"handler": handler})
    if status == 200 and flow.get("type") == "menu" and kind is not None:
        status, flow = await client.post(f"{path}/{flow['flow_id']}", {"next_step_id": kind})
    if status == 200 and flow.get("type") == "form":
        status, flow = await client.post(f"{path}/{flow['flow_id']}", data)
    check(
        status == 200 and flow.get("type") == "create_entry",
        f"helper made: {data['name']} ({handler})",
    )


async def until(read: Any, wanted: Any, seconds: int = 20) -> Any:
    """Wait until a value read from Home Assistant is the wanted one."""
    found = await read()
    for _ in range(seconds):
        if found == wanted:
            break
        await asyncio.sleep(1)
        found = await read()
    return found


async def settings(client: Client) -> None:
    """Helpers made in the interface and the energy settings."""
    print("Helpers and energy settings")
    await make_helper(
        client,
        "group",
        "sensor",
        {"name": "Smoke group", "entities": [OLD, "sensor.double"], "type": "mean"},
    )
    await make_helper(
        client,
        "template",
        "sensor",
        {"name": "Smoke copy", "state": "{{ states('" + OLD + "') }}"},
    )
    await make_helper(
        client, "threshold", None, {"name": "Smoke warm", "entity_id": OLD, "upper": 20}
    )
    await client.ws(type="energy/save_prefs", device_consumption=[{"stat_consumption": OLD}])

    async def members() -> list[str]:
        found = await client.get("/api/states/sensor.smoke_group")
        return sorted(found["attributes"].get("entity_id", [])) if found else []

    async def consumption() -> list[str]:
        prefs = await client.ws(type="energy/get_prefs")
        return [device["stat_consumption"] for device in prefs["device_consumption"]]

    async def group_state() -> str | None:
        return await state(client, "sensor.smoke_group")

    async def copy_state() -> str | None:
        return await state(client, "sensor.smoke_copy")

    async def warm_state() -> str | None:
        return await state(client, "binary_sensor.smoke_warm")

    check(await until(group_state, "31.5") == "31.5", "group helper works")
    check(await until(copy_state, "21") == "21", "template helper works")
    check(await until(warm_state, "on") == "on", "threshold helper works")

    preview = await client.action("preview", entity_id=OLD, new_entity_id=NEW)
    found = sorted(
        (source["kind"], source["title"])
        for source in preview["sources"]
        if source["kind"] not in ("file", "dashboard")
    )
    wanted = [
        ("energy", ""),
        ("helper", "Smoke copy"),
        ("helper", "Smoke group"),
        ("helper", "Smoke warm"),
    ]
    check(found == wanted, f"preview lists the three helpers and the energy settings ({found})")
    check(preview["summary"]["places"] == 11, f"11 places ({preview['summary']['places']})")

    applied = await client.action("apply", plan_id=preview["plan_id"])
    check(applied["status"] == "done", "apply finished")
    check(applied["places_changed"] == 10, f"10 places changed ({applied['places_changed']})")
    titles = {
        entry["name"]: entry["title"] or entry["kind"] for entry in applied["settings_changed"]
    }
    written = sorted(titles[name] for name in applied["settings_written"])
    check(
        written == ["Smoke copy", "Smoke group", "energy"],
        f"written by the integration: group, template, energy; not the threshold ({written})",
    )
    check(applied["verified"] is True, "second search finds nothing but the comment")
    check(
        await until(members, sorted([NEW, "sensor.double"])) == sorted([NEW, "sensor.double"]),
        "group helper has the new member",
    )
    check(await until(group_state, "31.5") == "31.5", "group helper still works")
    check(await until(copy_state, "21") == "21", "template helper still works")
    check(await until(warm_state, "on") == "on", "threshold helper still works")
    check(await consumption() == [NEW], "energy settings use the new ID")

    undone = await client.action("undo", job_id=applied["job_id"])
    check(undone["status"] == "undone", "undo finished")
    check(len(undone["settings_restored"]) == 4, "undo names the four settings")
    check(
        await until(members, sorted([OLD, "sensor.double"])) == sorted([OLD, "sensor.double"]),
        "group helper has the old member again",
    )
    check(await until(group_state, "31.5") == "31.5", "group helper still works")
    check(await until(copy_state, "21") == "21", "template helper still works")
    check(await until(warm_state, "on") == "on", "threshold helper still works")
    check(await consumption() == [OLD], "energy settings are back")
    check(await state(client, OLD) == "21", "sensor answers under its old ID again")

    print("Rename in Home Assistant itself, with helpers")
    await client.ws(type="config/entity_registry/update", entity_id=OLD, new_entity_id=NEW)

    async def places() -> str | None:
        repairs = await our_repairs(client)
        return repairs[0]["translation_placeholders"]["places"] if repairs else None

    # Six in the files and the dashboard, the group, the template and the energy
    # settings. Home Assistant has followed in the threshold helper itself.
    check(await until(places, "9") == "9", "repair counts nine places, the threshold is not one")
    check(await until(warm_state, "on") == "on", "threshold helper works without us")
    await client.ws(type="config/entity_registry/update", entity_id=NEW, new_entity_id=OLD)
    check(await until(places, None) is None, "renaming back closes the repair")


async def tools(client: Client) -> None:
    """Looking for references to missing entities, and renames from a rule."""
    print("References to missing entities")
    report = await client.action("orphans")
    found = [orphan["entity_id"] for orphan in report["orphans"]]
    check(found == [], f"a configuration in order has none ({found})")

    cards = DASHBOARD["views"][0]["cards"]
    broken = {"views": [{"title": "Home", "cards": [*cards, {"entity": "sensor.sold_long_ago"}]}]}
    await client.ws(type="lovelace/config/save", config=broken)
    report = await client.action("orphans")
    found = [(orphan["entity_id"], orphan["sources"][0]["kind"]) for orphan in report["orphans"]]
    check(
        found == [("sensor.sold_long_ago", "dashboard")], f"a card with a missing entity ({found})"
    )

    preview = await client.action(
        "preview", renames={"sensor.sold_long_ago": OLD}, already_renamed=True
    )
    check(preview["ok"] and preview["summary"]["places"] == 1, "it can be given to an entity")
    await client.action("apply", plan_id=preview["plan_id"])
    dashboard = await client.ws(type="lovelace/config", url_path=None)
    check(dashboard["views"][0]["cards"][-1]["entity"] == OLD, "the card points at that entity")
    check((await client.action("orphans"))["orphans"] == [], "nothing is missing any more")
    await client.ws(type="lovelace/config/save", config=DASHBOARD)

    print("Renames from a rule")
    suggested = await client.action("suggest", find="old_", replace="former_")
    check(
        suggested["renames"] == {OLD: "sensor.former_name"},
        f"the rule finds the one entity it fits ({suggested['renames']})",
    )
    status, _ = await client.post(
        "/api/services/rename_everywhere/suggest?return_response", {"find": "(", "regex": True}
    )
    check(status == 400, f"a rule that cannot be used is refused ({status})")


async def interrupted(client: Client, instance: Instance, package: Path, macros: Path) -> None:
    """A run that never finished, found after a real restart of Home Assistant."""
    print("Home Assistant stops in the middle of a rename")
    preview = await client.action("preview", entity_id=OLD, new_entity_id=NEW)
    applied = await client.action("apply", plan_id=preview["plan_id"])
    check(applied["status"] == "done", "everything is renamed")
    # As if the process had died before the run log got its last entry.
    log = instance.config_dir / ".rename_everywhere" / "jobs" / applied["job_id"] / "manifest.json"
    manifest = json.loads(log.read_text(encoding="utf-8"))
    manifest["status"] = "in_progress"
    del manifest["finished"]
    log.write_text(json.dumps(manifest), encoding="utf-8")

    await asyncio.to_thread(instance.restart)
    await client.wait_until_up(instance.process)
    await client.wait_until_running()
    check(True, "Home Assistant is back")

    async def cut_off() -> list[str]:
        return [
            repair["issue_id"]
            for repair in await our_repairs(client)
            if repair["translation_key"] == "interrupted_run"
        ]

    wanted = [f"interrupted_{applied['job_id']}"]
    check(await until(cut_off, wanted) == wanted, "a repair names the run that never finished")
    check(await until(lambda: state(client, NEW), "21") == "21", "the rename is still in place")

    status, form = await client.post(
        "/api/repairs/issues/fix", {"handler": "rename_everywhere", "issue_id": wanted[0]}
    )
    check(status == 200 and form.get("step_id") == "confirm", f"its dialog opens ({form})")
    check(OLD in form["description_placeholders"]["renames"], "and names the rename")
    status, done = await client.post(f"/api/repairs/issues/fix/{form['flow_id']}", {})
    check(status == 200 and done.get("type") == "create_entry", f"dialog finished ({done})")

    check(package.read_text(encoding="utf-8") == PACKAGE, "package file is back")
    check(macros.read_text(encoding="utf-8") == MACROS, "macro file is back")
    check(await until(lambda: state(client, OLD), "21") == "21", "sensor has its old ID again")
    check(await state(client, NEW) is None, "new ID is gone")
    check(
        await until(lambda: state(client, "sensor.double"), "42.0") == "42.0",
        "dependent sensor follows",
    )
    dashboard = await client.ws(type="lovelace/config", url_path=None)
    check(dashboard == DASHBOARD, "dashboard is back")

    async def members() -> list[str]:
        found = await client.get("/api/states/sensor.smoke_group")
        return sorted(found["attributes"].get("entity_id", [])) if found else []

    back = sorted([OLD, "sensor.double"])
    check(await until(members, back) == back, "group helper has the old member again")
    prefs = await client.ws(type="energy/get_prefs")
    check(
        [device["stat_consumption"] for device in prefs["device_consumption"]] == [OLD],
        "energy settings are back",
    )
    check(await until(cut_off, []) == [], "the repair is closed")
    job = (await client.action("history"))["jobs"][0]
    check(
        (job["job_id"], job["status"], job.get("interrupted"))
        == (applied["job_id"], "rolled_back", True),
        "the run is listed as put back after an interruption",
    )


async def run(config_dir: Path, instance: Instance, dashboards: dict[str, Any]) -> None:
    package = config_dir / "packages" / "smoke.yaml"
    macros = config_dir / "custom_templates" / "smoke.jinja"

    async with aiohttp.ClientSession() as session:
        client = Client(session)
        await client.wait_until_up(instance.process)
        await client.onboard()
        await client.wait_until_running()
        version = (await client.get("/api/config"))["version"]
        print(f"Home Assistant {version} is running", flush=True)

        # A port that counts as a trial is confirmed here. Unless it is, Home Assistant
        # goes back to its default port after five minutes and restarts. With the port
        # taken from the environment there is no trial, and this does nothing.
        with contextlib.suppress(RuntimeError):
            await client.ws(type="http/config/promote")

        status, flow = await client.post(
            "/api/config/config_entries/flow", {"handler": "rename_everywhere"}
        )
        if status == 200 and flow.get("type") == "form":
            status, flow = await client.post(
                f"/api/config/config_entries/flow/{flow['flow_id']}", {}
            )
        check(status == 200 and flow.get("type") == "create_entry", "integration set up")

        for number, (name, dashboard) in enumerate(dashboards.items()):
            if number == 0:
                await client.ws(type="lovelace/config/save", config=dashboard)
                continue
            await client.ws(
                type="lovelace/dashboards/create",
                url_path=name,
                title=name,
                mode="storage",
                show_in_sidebar=True,
                require_admin=False,
            )
            await client.ws(type="lovelace/config/save", url_path=name, config=dashboard)

        if DEMO:
            # Stand-ins are added after the start; wait until their number settles.
            count = -1
            for _ in range(60):
                entities = await client.ws(type="config/entity_registry/list")
                if len(entities) == count:
                    break
                count = len(entities)
                await asyncio.sleep(2)
            print(f"{len(dashboards)} dashboards, {len(entities)} entities can be renamed")
            if SWEEP:
                await sweep(client, entities)
                return
            print()
            print(f"Demo instance is running: {BASE}/rename-everywhere")
            print("Sign in with user  smoke  and password  smoke-test-only")
            print("Stop with Ctrl+C. The folder is thrown away afterwards.", flush=True)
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

        await follow_up(client, package, macros)
        if not DEMO:
            await settings(client)
            await tools(client)
            await interrupted(client, instance, package, macros)

    log = (config_dir / "home-assistant.log").read_text(encoding="utf-8", errors="replace")
    ours = [
        line
        for line in log.splitlines()
        if "rename_everywhere" in line
        and ("ERROR" in line or "WARNING" in line)
        and "custom integration" not in line
    ]
    check(not ours, f"no warnings or errors from the integration in the log ({ours[:3]})")


class Instance:
    """The Home Assistant of this run. It can be stopped and started again."""

    def __init__(self, config_dir: Path) -> None:
        self.config_dir = config_dir
        self._output = (config_dir / "console.log").open("ab")
        self.process = self._start()

    def _start(self) -> subprocess.Popen[bytes]:
        hass = Path(sys.executable).with_name("hass")
        # The port comes from the environment. Setting it in configuration.yaml is
        # deprecated since Home Assistant 2026.12.
        return subprocess.Popen(
            [str(hass), "-c", str(self.config_dir)],
            stdout=self._output,
            stderr=subprocess.STDOUT,
            env={**os.environ, "SETUP_PORT": str(PORT)},
        )

    def stop(self) -> None:
        self.process.send_signal(signal.SIGINT)
        try:
            self.process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            self.process.kill()

    def restart(self) -> None:
        self.stop()
        self.process = self._start()

    def close(self) -> None:
        self.stop()
        self._output.close()


def main() -> int:
    config_dir = Path(tempfile.mkdtemp(prefix="rename-everywhere-smoke-"))
    if DEMO:
        dashboards = write_demo_config(config_dir)
    else:
        dashboards = {"demo": DASHBOARD}
        (config_dir / "configuration.yaml").write_text(CONFIGURATION, encoding="utf-8")
        (config_dir / "packages").mkdir()
        (config_dir / "packages" / "smoke.yaml").write_text(PACKAGE, encoding="utf-8")
        (config_dir / "custom_templates").mkdir()
        (config_dir / "custom_templates" / "smoke.jinja").write_text(MACROS, encoding="utf-8")
    (config_dir / "custom_components").mkdir(exist_ok=True)
    (config_dir / "custom_components" / "rename_everywhere").symlink_to(
        REPO / "custom_components" / "rename_everywhere", target_is_directory=True
    )

    instance = Instance(config_dir)
    failed = False
    try:
        try:
            asyncio.run(run(config_dir, instance, dashboards))
        except KeyboardInterrupt:
            if not DEMO:
                raise
        print(f"\nAll {_checks} checks passed.")
    except Exception as err:
        failed = True
        print(f"\nFAILED after {_checks} checks: {err}")
    finally:
        instance.close()
        if failed:
            # What Home Assistant itself said, for a run nobody can look into afterwards.
            console = (config_dir / "console.log").read_text(encoding="utf-8", errors="replace")
            print("Last lines Home Assistant printed:")
            for line in console.splitlines()[-15:]:
                print(f"  {line}")
            print(f"Configuration folder kept for inspection: {config_dir}")
        else:
            shutil.rmtree(config_dir, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
