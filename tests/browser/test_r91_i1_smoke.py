# tests/browser/test_r91_i1_smoke.py -- R9.1 I1 join, step 3 (docs/plans/r9-1-integration/I1-NOTES.md): a
# smoke run of the JOINED app in a real Chromium. The real server (mock brain, a made-up token key of this file's
# own) with a fake home heartbeat carrying a kitchen camera that passed the no-cloud check, and a test door that
# hands the REAL coach-report path (R8's CoachReports with the join's amend and push, HomeLive) made-up views of
# each coach, as builders G and H's rules draw them. No mocked kitchen route: Camera -> Cameras offers the kit's
# kitchen camera (Add, Allow the kitchen coaches), Camera -> Kitchen -> Kitchen camera starts each coach through
# H's sessions and the join's gate, the tiffin check with one missing item and "Please look" (his answer kept
# with the check), the lid clips, the prep ticks, the batter's chart, the boil-over banner said with Voice off,
# the visual and the voice-guided cooking steps ("Jarvis, next" never undone by the laptop's refresh). At
# 1920 x 1080 and 390 x 844, Night and Day; with R91_SMOKE_SHOTS set, each state is saved there as a PNG (the
# join's are looked at beside the approved mockups, outside the repo). Made-up data only.
# ruff: noqa: E501, F811 -- the test server's program reads best whole; R8's browser fixture is shared
from __future__ import annotations

import base64
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import test_r9_kitchen_pane as r9
from test_console import PHONE, Console
from test_r8_camera_setup import browser, pane, press, until  # noqa: F401
from test_r81_workout_pane import VOICE
from ui_checks import install_mocks

pytestmark = pytest.mark.browser
ROOT = Path(__file__).resolve().parents[2]
WIDE = {"width": 1920, "height": 1080}
SHOTS = os.environ.get("R91_SMOKE_SHOTS", "")
KEY = base64.b64encode(
    bytes(range(131, 163))
).decode()  # a made-up token key, this file's server only
CAM = "kitchen_cam"
BOIL_OVER = "Your pot may boil over. Check the stove."
LOST_POT = "I can't see the pot now. Please watch it yourself."
EXTRA = "This is an extra warning only. It is not a fire or gas detector."
VOICE_GUIDED = (
    "Watching the pot isn't reliable enough yet, so I go step by step when you say 'Jarvis, next'."
)
USES = ("tiffin", "latch", "prep", "batter", "boil-over", "cook-steps")
RECIPE = {
    "id": "upma0001", "title": "Vegetable upma", "diet": "veg", "minutes": 25,
    "ingredients": [{"name": n, "grams": 50} for n in ("Rava", "Onion", "Carrot", "Green chillies", "Ginger", "Curry leaves")],
    "steps": ["Heat the oil; add mustard seeds", "Add onion and chillies; fry 2 minutes", "Add the carrot; cook 3 minutes",
              "Add 2 cups of water; bring it to a boil", "Pour in the rava slowly, stirring", "Cover; rest 2 minutes off the heat"],
}  # fmt: skip
TAGS = ["none", "added", "added", "boiling", "stirring", "lid_on"]
LIST = {"box": 1, "label": "School tiffin", "items": [{"name": "Rice", "compartment": 1}, {"name": "Dal", "compartment": 2},
        {"name": "Cabbage thoran", "compartment": 3}, {"name": "Curd", "compartment": 4}, {"name": "Spoon", "beside": 1}]}  # fmt: skip

SERVER = r"""
import sys, time
from contextlib import asynccontextmanager
import uvicorn
from fastapi import Request
from jarvis.api import create_app
from jarvis.api.identity import primary_user_id
from jarvis.helpers.kitchen.models import Recipe
from jarvis.home.models import HomeStatus
from jarvis.home.ports import CoachReport
from jarvis.llm.mock_provider import MockProvider

CAM = "kitchen_cam"
SETUPS = [{"kind": "box", "slot": 1, "parts": 4, "beside": 1, "clips": 4}, {"kind": "prep", "slot": 1, "parts": 6},
          {"kind": "pot", "slot": 1, "lid": True}, {"kind": "jar", "slot": 1}]


class FakeHome:  # the home kit's heartbeat: a kitchen camera that passed its no-cloud check
    def __init__(self):
        self.part = {"running": False, "camera": CAM, "setups": SETUPS, "uses": []}

    async def status(self, uid):
        return HomeStatus(home_id="h_smoke", state="online", linked_at=time.time() - 86400, last_seen_at=time.time() - 20,
                          parts={"homevision": {"running": False}, "homevisions": [self.part]})


app = create_app(provider=MockProvider())
home = FakeHome()
first = app.router.lifespan_context


@asynccontextmanager
async def life(a):
    async with first(a):
        a.state.home_store = home
        yield

app.router.lifespan_context = life
n = [0]


@app.post("/test/r91/report")  # this test server's own door: the laptop's coach report (made up)
async def report(request: Request):
    body = await request.json()
    n[0] += 1
    uid = primary_user_id(app.state.settings)
    rep = CoachReport(id=f"cr-smoke-{n[0]}", type="coach", at=time.time(), camera=CAM, use=body["use"],
                      session=body.get("session", "cs_00000000000" + str(USES.index(body["use"]))), track=0, who="me",
                      view=tuple(body["view"]), tally=body.get("tally"))
    await app.state.coach_reports.handle(uid, rep)
    return {"ok": True}


@app.post("/test/r91/running")  # the kitchen runtime looks now (its frames a second), or not
async def running(request: Request):
    body = await request.json()
    home.part = {**home.part, "running": bool(body["running"]), "fps": 2.0 if body["running"] else None,
                 "uses": list(body.get("uses", []))}
    return {"ok": True}


@app.post("/test/r91/recipe")  # his saved recipe in R11's kitchen (Helpers -> Kitchen's own document)
async def recipe(request: Request):
    body = await request.json()
    uid = primary_user_id(app.state.settings)
    store = app.state.r11_parts["kitchen"].services["kitchen"].store
    await store.change(uid, lambda old: old.model_copy(update={"recipes": (Recipe.model_validate(body),)}))
    return {"ok": True}


USES = ("tiffin", "latch", "prep", "batter", "boil-over", "cook-steps")
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""


@pytest.fixture(scope="module")
def smoke(token: str) -> Iterator[str]:
    if os.environ.get("JARVIS_BROWSER_TESTS") != "1":
        pytest.skip("JARVIS_BROWSER_TESTS=1 not set")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])
    env = {
        **os.environ, "PYTHONPATH": str(ROOT / "src"), "JARVIS_ENV": "dev", "JARVIS_LLM_BACKEND": "mock",
        "JARVIS_SESSION_BACKEND": "memory", "JARVIS_AUTH_MODE": "token", "JARVIS_API_TOKEN": token,
        "JARVIS_TOKEN_KEY": KEY, "JARVIS_LOG_LEVEL": "WARNING", "JARVIS_USD_INR_LIVE": "0",
        "JARVIS_RATE_LIMIT_PER_MINUTE": "6000",
    }  # fmt: skip
    env.pop("JARVIS_ANTHROPIC_API_KEY", None)
    proc = subprocess.Popen([sys.executable, "-c", SERVER, str(port)], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)  # fmt: skip
    url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(
                "the smoke server exited early: " + proc.stderr.read().decode()[-1500:]
            )  # type: ignore[union-attr]
        try:
            with urllib.request.urlopen(url + "/health", timeout=1) as r:
                if r.status == 200:
                    break
        except OSError:
            time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError("the smoke server did not start")
    door(url, "recipe", RECIPE)
    try:
        yield url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


def door(url: str, what: str, body: Any) -> None:
    req = urllib.request.Request(f"{url}/test/r91/{what}", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-Requested-With": "test"})  # fmt: skip
    with urllib.request.urlopen(req, timeout=10) as r:
        assert r.status == 200


def api(c: Console, path: str, method: str = "GET", body: Any = None) -> Any:
    return c.page.evaluate(
        "async ([p, m, b]) => { try { return await window.JarvisConsole.api(p, m === 'GET' ? undefined : { method: m, body: b }); }"
        " catch (e) { return { status: e.status || 0 }; } }",
        [path, method, body],
    )


def shot(c: Console, name: str) -> None:
    if SHOTS:
        Path(SHOTS).mkdir(parents=True, exist_ok=True)
        c.page.evaluate("() => document.fonts.ready.then(() => true)")
        c.page.screenshot(path=str(Path(SHOTS) / f"{name}.png"))


def console(browser: Any, url: str, token: str, vp: dict[str, int], surface: str) -> Console:
    c = Console(browser, url, token, vp)
    c.page.add_init_script(VOICE)
    install_mocks(c.page)
    c.open()
    if surface == "day":
        c.choose_day()
    return c


def allowed(c: Console) -> None:
    """The kitchen camera in his setup with its coaches allowed (Camera -> Cameras did it in the first run)."""
    v = api(c, "/v1/camera/spots")
    cams = [x for x in v["cameras"] if x["id"] != CAM]
    kitchen = {
        "id": CAM,
        "kind": "home",
        "source": "home",
        "label": "Kitchen camera",
        "spot": "kitchen",
        "room": "kitchen",
        "on": True,
        "coach": True,
    }
    rooms = [r for r in v["rooms"] if r["id"] != "kitchen"] + [
        {"id": "kitchen", "label": "Kitchen", "on": True, "never": False}
    ]
    saved = api(
        c,
        "/v1/camera/spots",
        "PUT",
        {"rev": v["rev"], "cameras": [*cams, kitchen], "rooms": rooms, "all_off": False},
    )
    if not api(c, "/v1/camera/spots")["coach"][
        CAM
    ]:  # new in the kitchen: his tap (G75), here the API's
        api(
            c,
            "/v1/camera/spots",
            "PUT",
            {"rev": saved["rev"], "cameras": [*cams, kitchen], "rooms": rooms, "all_off": False},
        )
    assert api(c, "/v1/camera/spots")["coach"][CAM] is True


def stop_all(c: Console) -> None:
    for x in api(c, "/v1/kitchen/camera").get("sessions", []):
        if x["until"] > time.time():
            api(c, f"/v1/kitchen/camera/sessions/{x['use']}", "DELETE")


def fresh(c: Console, url: str) -> None:
    stop_all(c)
    api(c, "/v1/kitchen/camera/lists/1", "PUT", LIST)
    api(c, f"/v1/kitchen/camera/steps/{RECIPE['id']}", "PUT", {"events": TAGS})
    door(url, "running", {"running": False})


def kitchen(c: Console) -> Any:
    c.open_panel("camera")
    c.page.locator("#p-camera").get_by_role("tab", name="Kitchen").click()
    c.page.locator("#p-camera #r91-coaches").wait_for()
    return c.page.locator("#p-camera")


def tap(p: Any, name: str) -> None:
    btn = p.get_by_role("button", name=name, exact=True)
    btn.scroll_into_view_if_needed()
    btn.click()


def card(c: Console, sel: str) -> Any:
    """A card of the section, scrolled to (the screen redraws a card when its view changes)."""
    loc = c.page.locator(f"#p-camera {sel}")
    for _ in range(20):
        loc.wait_for()
        try:
            loc.evaluate("(n) => n.scrollIntoView({ block: 'center' })", timeout=2000)
            return loc
        except Exception:  # noqa: BLE001 - drawn again under us: once more
            c.page.wait_for_timeout(100)
    raise AssertionError(f"{sel} never settled")


def started(c: Console, p: Any, use: str) -> None:
    """His tap started the coach in the cloud (H's sessions, the join's gate); else what the screen said."""
    end = time.monotonic() + 30
    while time.monotonic() < end:
        if any(
            x["use"] == use and x["until"] > time.time()
            for x in api(c, "/v1/kitchen/camera")["sessions"]
        ):
            return
        c.page.wait_for_timeout(100)
    said = p.locator(".r91-kit .snote").all_inner_texts()
    raise AssertionError(f"{use} did not start: {said}")


def _scrolled(loc: Any) -> bool:
    try:
        loc.evaluate("(n) => n.scrollIntoView({ block: 'center' })", timeout=2000)
        return True
    except Exception:  # noqa: BLE001 - drawn again under us
        return False


def report(
    url: str, use: str, view: list[dict[str, Any]], tally: dict[str, Any] | None = None
) -> None:
    door(url, "report", {"use": use, "view": view, **({"tally": tally} if tally else {})})


def span(minutes: float) -> dict[str, int]:
    now = int(time.time())
    return {"started_at": now - int(minutes * 60), "ended_at": now}


# ---- Camera -> Cameras: the kit's kitchen camera, the Kitchen spot and "Allow the kitchen coaches" -----------------
@pytest.mark.parametrize("vp", [WIDE, PHONE], ids=["wide", "phone"])
def test_camera_setup_offers_the_kits_kitchen_camera_and_his_tap_allows_its_coaches(
    browser: Any, smoke: str, token: str, vp: dict[str, int]
) -> None:
    size = "wide" if vp is WIDE else "phone"
    c = console(browser, smoke, token, vp, "night")
    try:
        v = api(c, "/v1/camera/spots")
        api(
            c,
            "/v1/camera/spots",
            "PUT",
            {"rev": v["rev"], "cameras": [], "rooms": [], "all_off": False},
        )
        c.open_panel("camera")
        p = pane(c)
        p.get_by_role("button", name="Add", exact=True).wait_for()
        assert "Kitchen camera" in p.inner_text() and "it joins the Kitchen spot" in p.inner_text()
        press(p, "Add")
        p.get_by_role("button", name="Allow the kitchen coaches", exact=True).wait_for()
        assert api(c, "/v1/camera/spots")["coach"][CAM] is False  # waits for his tap (G75)
        row = p.locator(".r8-cam", has_text="Kitchen camera").first
        row.evaluate("(n) => n.scrollIntoView({ block: 'center' })")
        shot(c, f"cameras-allow-{size}-night")
        press(p, "Allow the kitchen coaches")
        p.get_by_role("button", name="Stop the kitchen coaches", exact=True).wait_for()
        assert api(c, "/v1/camera/spots")["coach"][CAM] is True
        row.evaluate("(n) => n.scrollIntoView({ block: 'center' })")
        shot(c, f"cameras-allowed-{size}-night")
        assert c.errors == [] and c.csp_violations() == []
    finally:
        c.close()


# ---- Camera -> Kitchen -> Kitchen camera: the six coaches end to end ------------------------------------------------
@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("vp", [WIDE, PHONE], ids=["wide", "phone"])
def test_the_six_kitchen_coaches_through_the_joined_app(
    browser: Any, smoke: str, token: str, vp: dict[str, int], surface: str
) -> None:
    size, url = ("wide" if vp is WIDE else "phone"), smoke
    name = f"{size}-{surface}"
    c = console(browser, url, token, vp, surface)
    try:
        allowed(c)
        fresh(c, url)
        p = kitchen(c)
        until(c.page, lambda: "Through the home kit" in p.inner_text(), "the ready rows")
        doc = api(c, "/v1/kitchen/camera")
        assert (
            doc["camera"]["passed"] is True
            and doc["camera"]["visual"] is True
            and len(doc["camera"]["setups"]) == 4
        )
        card(c, "#r91-cam")
        shot(c, f"1-ready-{name}")

        # the tiffin check: one missing item and one he must look at; his answer is kept WITH the check
        tap(p, "Check Tiffin check")
        started(c, p, "tiffin")
        view = [{"kind": "checklist", "item": "c1", "state": "ok"}, {"kind": "checklist", "item": "c2", "state": "warn"},
                {"kind": "checklist", "item": "c3", "state": "wait"}, {"kind": "checklist", "item": "c4", "state": "ok"},
                {"kind": "checklist", "item": "b1", "state": "ok"}, {"kind": "big", "n": 3, "word": "of 5 seen"},
                {"kind": "line", "text": "Please look at compartment 3."}, {"kind": "line", "text": "Compartment 2 looks empty."}]  # fmt: skip
        report(
            url,
            "tiffin",
            view,
            {**span(0.1), "items": 5, "missing": 1, "unsure": 1, "confirmed": False},
        )
        t = card(c, "#r91-tiffin")
        until(
            c.page,
            lambda: "Please look at cabbage thoran" in t.inner_text(),
            "Please look (named from his list)",
        )
        door(url, "running", {"running": True, "uses": ["tiffin"]})
        shot(c, f"3-tiffin-please-look-{name}")
        tap(t, "It’s there")
        until(c.page, lambda: "Kept your answer." in t.inner_text(), "his answer kept")
        kept = [x for x in api(c, "/v1/coach/results?days=1")["results"] if x["use"] == "tiffin"]
        assert (
            kept
            and kept[0]["tally"]["confirmed"] is True
            and kept[0]["tally"]["unsure"] == 0
            and kept[0]["tally"]["missing"] == 1
        )

        # the lid clips
        tap(p, "Check Lid clips")
        started(c, p, "latch")
        clips = [
            {"kind": "checklist", "item": f"k{k}", "state": "warn" if k == 2 else "ok"}
            for k in (1, 2, 3, 4)
        ]
        report(
            url,
            "latch",
            [*clips, {"kind": "line", "text": "Please look at clip 2."}],
            {**span(0.1), "clips": 4, "open": 1, "unsure": 0, "asked": False},
        )
        latch = card(c, "#r91-latch")
        until(
            c.page,
            lambda: "Clip 2" in latch.inner_text() and "is open" in latch.inner_text(),
            "clip 2 open",
        )
        for use in ("tiffin", "latch"):  # both checks are done: four coaches may run at once
            api(c, f"/v1/kitchen/camera/sessions/{use}", "DELETE")

        # the prep ticks (his one saved recipe: its first ingredients get bowls 1-6)
        tap(p, "Start Prep checklist")
        started(c, p, "prep")
        report(
            url,
            "prep",
            [
                {"kind": "checklist", "item": f"s{k}", "state": "ok" if k <= 3 else "wait"}
                for k in range(1, 7)
            ],
        )
        prep = card(c, "#r91-prep")
        until(c.page, lambda: "3 OF 6" in prep.inner_text().upper(), "three bowls seen")

        # the batter: its rise, the trend chart from the kept hourly tallies and the live view
        tap(p, "Start Batter rise")
        started(c, p, "batter")
        for rise in (6, 14, 25):  # the laptop's checks, one per poll of the open screen
            report(url, "batter", [{"kind": "big", "n": rise, "word": "rise"}])
            c.page.wait_for_timeout(2300)
        report(
            url,
            "batter",
            [
                {"kind": "big", "n": 38, "word": "rise"},
                {"kind": "big", "n": 46, "word": "bubbles"},
                {"kind": "big", "n": 9, "word": "% an hour"},
            ],
        )
        batter = card(c, "#r91-batter")
        until(c.page, lambda: "+38 %" in batter.inner_text(), "the batter's rise")
        door(url, "running", {"running": True, "uses": ["prep", "batter"]})
        card(c, "#r91-found")
        shot(c, f"3-live-results-{name}")
        card(c, "#r91-batter")
        shot(c, f"3-batter-{name}")

        # boil-over watch: the banner said aloud with Voice off, "Not boiling over" counted
        tap(p, "Start Boil-over watch")
        started(c, p, "boil-over")
        calm = [{"kind": "tip", "text": EXTRA}]
        report(url, "boil-over", calm)
        boil = card(c, "#r91-boil")
        assert EXTRA in p.inner_text()
        voice = p.get_by_role("button", name="Voice on", exact=True)
        if voice.count():
            voice.click()
        p.get_by_role("button", name="Voice off", exact=True).wait_for()
        c.page.evaluate("window.__said.length = 0")
        report(
            url,
            "boil-over",
            [
                {"kind": "line", "text": BOIL_OVER},
                {"kind": "big", "n": 1, "word": "warnings"},
                *calm,
            ],
        )
        alarm = c.page.locator(".r91-alarm[role='alert']")
        alarm.wait_for()
        until(
            c.page,
            lambda: BOIL_OVER in c.page.evaluate("window.__said"),
            "the warning said with Voice off",
        )
        assert (
            EXTRA.lower() in alarm.inner_text().lower()
            and "JARVIS never controls the stove." in alarm.inner_text()
        )
        door(url, "running", {"running": True, "uses": ["boil-over", "prep", "batter"]})
        shot(c, f"4-boil-over-warning-{name}")
        alarm.get_by_role("button", name="Not boiling over").click()
        until(c.page, lambda: alarm.is_hidden(), "the banner goes")
        report(url, "boil-over", calm)
        assert boil.is_visible()

        # cooking steps (with boil-over on the same pot): visual, then "Jarvis, next" never undone by the laptop
        tap(p, "Start Cooking steps")
        started(c, p, "cook-steps")
        report(url, "cook-steps", [{"kind": "big", "n": 1, "word": "step of 6"}])
        steps = card(c, "#r91-steps")
        until(
            c.page,
            lambda: (
                "WATCHING" in steps.inner_text().upper()
                and "STEP 1 OF 6" in steps.inner_text().upper()
            ),
            "visual step 1",
        )
        report(
            url, "cook-steps", [{"kind": "big", "n": 2, "word": "step of 6"}]
        )  # the camera saw step 1 done
        until(c.page, lambda: "STEP 2 OF 6" in steps.inner_text().upper(), "the laptop's step 2")
        got = c.page.evaluate(
            "() => window.JarvisVoiceCommands.handle('Jarvis, next', {source: 'voice', state: 'listening'})"
        )
        assert got["handled"] is True and got["id"] == "kitchen.next"
        until(c.page, lambda: "STEP 3 OF 6" in steps.inner_text().upper(), "his Jarvis, next")
        report(url, "boil-over", calm)
        report(
            url, "cook-steps", [{"kind": "big", "n": 2, "word": "step of 6"}]
        )  # the laptop's refresh, still step 2
        c.page.wait_for_timeout(4500)  # two polls
        assert "STEP 3 OF 6" in steps.inner_text().upper()  # never undone
        shot(c, f"4-steps-visual-{name}")
        api(c, f"/v1/kitchen/camera/steps/{RECIPE['id']}", "PUT", {"events": ["none"] * 6})
        tap(p, "Stop Cooking steps")
        report(url, "boil-over", calm)
        tap(p, "Start Cooking steps")
        report(url, "cook-steps", [{"kind": "tip", "text": VOICE_GUIDED}])
        steps = card(c, "#r91-steps")
        until(
            c.page,
            lambda: (
                VOICE_GUIDED in steps.inner_text() and "VOICE-GUIDED" in steps.inner_text().upper()
            ),
            "voice-guided",
        )
        shot(c, f"4-steps-voice-{name}")
        assert c.errors == [] and c.csp_violations() == []
    finally:
        try:
            stop_all(c)
        finally:
            c.close()


# ---- R9's amber chips (D15), on R9's own rig ------------------------------------------------------------------------
@pytest.mark.parametrize("surface", ["night", "day"])
def test_r9s_amber_chips_show_amber(
    browser: Any, server_url: str, token: str, surface: str
) -> None:
    k = r9.kit(browser, server_url, token)
    try:
        if surface == "day":
            k.c.open()
            k.c.choose_day()
        r9.helpers_kitchen(k)
        chip = k.page.locator("#p-helpers .r9-sum .vt-chip").first
        chip.wait_for()
        assert chip.get_attribute("data-status") == "amber"
        until(k.page, lambda: _scrolled(chip), "the pantry's chips")
        shot(k.c, f"r9-amber-chips-phone-{surface}")
    finally:
        k.c.close()
