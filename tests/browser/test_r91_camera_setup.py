# tests/browser/test_r91_camera_setup.py -- R9.1 builder F in a real Chromium (docs/plans/
# r9-1-kitchen-camera.md v9.1.2 4.3, 4.5, D3; G75): Camera -> Cameras with the home kit's kitchen
# camera, against the real app (mock brain) with the camera setup on MemoryDocs and a fake home kit
# that reports a "Kitchen camera" runtime. Add puts it on the Kitchen spot in the Kitchen room with
# its coach switch OFF; "Allow the kitchen coaches" is his tap (and "Stop the kitchen coaches" takes
# it back); a "never" room keeps it from every coach. The visual gate at 1920 x 1080 and 390 x 844,
# Night and Day. Then the home laptop's own set-up page (`localhost:8098/kitchen`, the bridge's local
# app on made-up footage): signed in, a still drawn on its canvas only, a box dragged, saved as
# numbers. Screenshots go to R91_F_SHOTS when it is set (looked at by hand). No real picture.
# ruff: noqa: E501, F811 -- the test servers' programs read best whole; R8's browser fixture is shared
from __future__ import annotations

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
from test_console import Console
from test_r8_camera_setup import _gate, browser, opened, pane, press, until  # noqa: F401

pytestmark = pytest.mark.browser
SHOTS = os.environ.get("R91_F_SHOTS", "")
ROOT = Path(__file__).resolve().parents[2]
WIDE = {"width": 1920, "height": 1080}
PHONE = {"width": 390, "height": 844}
KITCHEN = "kitchen_cam"
WAITS = "Its kitchen coaches wait for your tap."
SERVER = r"""
import sys
import uvicorn
from jarvis.api import create_app
from jarvis.api.camera_spots import build_camera_setup
from jarvis.keyring import Keyring
from jarvis.llm.mock_provider import MockProvider
from jarvis.storage.docs import MemoryDocs


async def home_cameras(uid):  # the heartbeat's runtimes (jarvis.api.r91_wiring.vision_cameras at I1)
    return {"kitchen_cam": "Kitchen camera"}


app = create_app(provider=MockProvider())
app.state.camera_setup = build_camera_setup(MemoryDocs(), Keyring(bytes(range(71, 103))), home_cameras=home_cameras)
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""
LAPTOP = r"""
import sys
import numpy as np
import uvicorn
sys.path.insert(0, sys.argv[2])
import r91_fakes as K
from jarvis.coach.home.setups import SetupStore
from jarvis.homebridge.local_page import create_local_app
from pathlib import Path

SC = K.scenes()


class Kitchen:  # the kitchen camera's part, on made-up footage
    camera = "kitchen_cam"

    def __init__(self, data):
        self.store = SetupStore(Path(data))

    def still_refused(self):
        return ""

    def still(self):
        return SC.tiffin(1, look=SC.VARIATIONS[0]).frame(0)


peer = type("Plugin", (), {"kitchen": Kitchen(sys.argv[3])})()
app = create_local_app(object(), "made-up-code-123", port=int(sys.argv[1]), kitchen=lambda: peer)
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""


def _serve(program: str, *args: str, token: str = "") -> Iterator[tuple[str, int]]:
    if os.environ.get("JARVIS_BROWSER_TESTS") != "1":
        pytest.skip("JARVIS_BROWSER_TESTS=1 not set")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])
    env = {
        **os.environ, "PYTHONPATH": str(ROOT / "src"), "JARVIS_ENV": "dev",
        "JARVIS_LLM_BACKEND": "mock", "JARVIS_SESSION_BACKEND": "memory",
        "JARVIS_AUTH_MODE": "token", "JARVIS_API_TOKEN": token, "JARVIS_LOG_LEVEL": "WARNING",
        "JARVIS_USD_INR_LIVE": "0", "JARVIS_RATE_LIMIT_PER_MINUTE": "6000",
    }  # fmt: skip
    env.pop("JARVIS_ANTHROPIC_API_KEY", None)
    proc = subprocess.Popen([sys.executable, "-c", program, str(port), *args], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)  # fmt: skip
    deadline = time.monotonic() + 60
    probe = "/health" if not args else "/kitchen"
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(
                "the test server exited early: " + proc.stderr.read().decode()[-800:]
            )  # type: ignore[union-attr]
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{probe}", timeout=1) as r:
                if r.status == 200:
                    break
        except OSError:
            time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError("the test server did not start")
    try:
        yield f"http://127.0.0.1:{port}", port
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


@pytest.fixture(scope="module")
def f_url(token: str) -> Iterator[str]:
    for url, _ in _serve(SERVER, token=token):
        yield url


def _spots(c: Console) -> Any:
    return c.page.evaluate("async () => await window.JarvisConsole.api('/v1/camera/spots')")


def _shot(c: Console, name: str) -> None:
    if SHOTS:
        Path(SHOTS).mkdir(parents=True, exist_ok=True)
        c.page.screenshot(path=str(Path(SHOTS) / f"{name}.png"))


def _add_kitchen(c: Console) -> Any:
    p = pane(c)
    p.get_by_role("button", name="Add", exact=True).wait_for()
    assert "it joins the Kitchen spot" in p.inner_text()
    press(p, "Add")
    p.get_by_role("button", name="Allow the kitchen coaches", exact=True).wait_for()
    return p


def test_the_kitchen_camera_joins_the_kitchen_spot_and_waits_for_his_tap(
    browser: Any,
    f_url: str,
    token: str,
) -> None:
    c = opened(browser, f_url, token)
    try:
        p = _add_kitchen(c)
        text = p.inner_text()
        assert "Through the home kit · Kitchen, in the kitchen" in text and WAITS in text
        v = _spots(c)
        cam = next(x for x in v["cameras"] if x["id"] == KITCHEN)
        assert (cam["spot"], cam["kind"], cam["coach"]) == ("kitchen", "home", False)
        assert v["coach"][KITCHEN] is False  # no kitchen coach can start before his tap
        press(p, "Allow the kitchen coaches")
        p.get_by_role("button", name="Stop the kitchen coaches", exact=True).wait_for()
        assert _spots(c)["coach"][KITCHEN] is True
        press(p, "Stop the kitchen coaches")
        p.get_by_role("button", name="Allow the kitchen coaches", exact=True).wait_for()
        press(p, "Allow the kitchen coaches")
        p.get_by_role("button", name="Stop the kitchen coaches", exact=True).wait_for()
        p.get_by_label("Never use cameras here").first.check()
        until(c.page, lambda: _spots(c)["coach"][KITCHEN] is False, "a never room: no coach")
        assert c.errors == [] and c.csp_violations() == []
    finally:
        c.close()


@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("vp", ["desktop", "phone"])
def test_the_kitchen_cameras_row_passes_the_visual_gate(
    browser: Any,
    f_url: str,
    token: str,
    vp: str,
    surface: str,
) -> None:
    c = opened(browser, f_url, token, WIDE if vp == "desktop" else PHONE)
    try:
        if surface == "day":
            c.choose_day()
        p = _add_kitchen(c)
        p.locator(".r8-cam").first.evaluate("(n) => n.scrollIntoView({ block: 'start' })")
        _gate(c, vp, f"the kitchen camera waiting, {vp} {surface}")
        _shot(c, f"r91-cameras-kitchen-{vp}-{surface}")
        press(p, "Allow the kitchen coaches")
        p.get_by_role("button", name="Stop the kitchen coaches", exact=True).wait_for()
        _gate(c, vp, f"the kitchen camera allowed, {vp} {surface}")
        assert c.errors == [] and c.csp_violations() == []
    finally:
        c.close()


# ---- the home laptop's own set-up page --------------------------------------------------------------
@pytest.fixture
def laptop(tmp_path: Path) -> Iterator[tuple[str, int, Path]]:
    data = tmp_path / "bridge-data"  # each run starts with nothing marked
    data.mkdir()
    for url, port in _serve(LAPTOP, str(ROOT / "tests"), str(data)):
        yield url, port, data


@pytest.mark.parametrize(("vp", "scheme"), [("desktop", "dark"), ("desktop", "light")])
def test_the_laptops_page_draws_the_still_here_only_and_keeps_the_marks_as_numbers(
    browser: Any,
    laptop: tuple[str, int, Path],
    vp: str,
    scheme: str,
) -> None:
    _, port, data = laptop
    ctx = browser.new_context(viewport=WIDE if vp == "desktop" else PHONE, color_scheme=scheme)
    page = ctx.new_page()
    sent: list[tuple[str, str, int]] = []
    errors: list[str] = []
    page.on("request", lambda r: sent.append((r.method, r.url, len(r.post_data_buffer or b""))))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.goto(f"http://127.0.0.1:{port}/kitchen")
        page.get_by_label("The code from the setup").fill("made-up-code-123")
        page.get_by_role("button", name="Sign in").click()
        page.get_by_role("tab", name="Tiffin box").wait_for()
        assert page.evaluate("() => document.documentElement.dataset.surface") == (
            "night" if scheme == "dark" else "day"
        )
        page.get_by_role("button", name="Take a still").first.click()
        page.locator("#caption", has_text="held in memory only").wait_for()
        fig = page.locator("#still").bounding_box()
        assert fig is not None

        def drag(x0: float, y0: float, x1: float, y1: float) -> None:
            page.mouse.move(fig["x"] + fig["width"] * x0, fig["y"] + fig["height"] * y0)
            page.mouse.down()
            page.mouse.move(fig["x"] + fig["width"] * x1, fig["y"] + fig["height"] * y1, steps=4)
            page.mouse.up()

        drag(0.30, 0.35, 0.66, 0.65)  # the box's outline
        for x in (0.316, 0.429, 0.542):  # its three compartments
            drag(x, 0.39, x + 0.10, 0.61)
        page.get_by_role("button", name="Spot beside").click()
        drag(0.18, 0.72, 0.30, 0.88)
        assert page.locator(".k-mark").count() == 5
        page.locator(".k-mark").nth(1).focus()
        page.keyboard.press("ArrowRight")  # the keyboard way
        _shot_page(page, f"r91-kitchen-page-tiffin-{scheme}")
        with page.expect_response(lambda r: r.request.method == "PUT"):
            page.get_by_role("button", name="Save box 1").click()
        page.locator("#note", has_text="Saved on this laptop").wait_for()
        assert page.locator("#caption").text_content() == "Your saved marks"
        saved = (data / "kitchen_setups.json").read_text()
        assert '"compartments"' in saved and "jpeg" not in saved.lower()
        assert sorted(p.name for p in data.iterdir()) == ["kitchen_setups.json"]
        for method, url, size in sent:
            assert url.startswith(f"http://127.0.0.1:{port}/"), url  # nothing leaves this laptop
            assert method == "GET" or size < 4096, (method, url, size)
        page.get_by_role("tab", name="Pot").click()
        page.get_by_role("button", name="Take a still").first.click()
        page.locator("#caption", has_text="held in memory only").wait_for()
        _shot_page(page, f"r91-kitchen-page-pot-{scheme}")
        page.get_by_role("button", name="Cancel").click()
        page.locator("#caption", has_text="No still").wait_for()
        probe = [
            e for e in errors if "status of 401" in e
        ]  # the first "signed in?" read, by design
        assert len(probe) <= 1 and [e for e in errors if e not in probe] == [], errors
    finally:
        ctx.close()


def _shot_page(page: Any, name: str) -> None:
    if SHOTS:
        Path(SHOTS).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(SHOTS) / f"{name}.png"))
