# tests/browser/test_r10_i1_smoke.py -- R10 I1 join, phase 2 (docs/plans/r10-integration/I1-NOTES.md
# section 9): a smoke run of the REAL builders' modules through builder D's Care pane, in a real
# Chromium against a real server that HAS a made-up token key (this file's own). No stand-in use case
# and no mocked Care route: A's thermometer (the real `digits` v2 reader) and its NHS rows, C's skin
# (the real `measure`, behind the real door; only the passkey is a stand-in: the proof is dropped at
# the network edge, which a dev server with no passkey enrolled accepts), A's people and readings,
# Settings with "me"'s bed range. The photos are made up by the R10 fixtures (a thermometer screen
# from tests/fixtures/r10/thermo.mjs, a skin photo from skin.mjs) and handed over by "Choose a
# photo", never the camera. At 390 x 844 (Night) and 1920 x 1080 (Day); with JARVIS_SHOTS_DIR set,
# each state is saved there as a PNG (looked at beside the approved mockups). No picture leaves.
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import base64
import json
import os
import shutil
import struct
import subprocess
import sys
import zlib
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import test_r81_workout_pane as wo
from conftest import ROOT, TOKEN, _free_port, _wait_healthy
from test_console import PHONE, Console
from ui_checks import install_mocks

pytestmark = pytest.mark.browser
browser = wo.browser  # Chromium with the fake camera
WIDE = {"width": 1920, "height": 1080}
until = wo.until
KEY = base64.b64encode(
    bytes(range(23, 55))
).decode()  # a made-up token key, this file's server only
LOOK_S = 90.0  # the first look loads its task
FIX = ROOT / "tests" / "fixtures" / "r10"
NODE = """
const [kind, arg] = process.argv.slice(1), base = %s;
const T = await import(new URL('thermo.mjs', base)), S = await import(new URL('skin.mjs', base));
let w = 800, h = 600, px, truth = null;
if (kind === 'thermo') { // the screen inside the pane's corners (x 0.25-0.77, y 0.3-0.72) on a grey table
  const s = T.screen(JSON.parse(arg)); px = new Uint8ClampedArray(w * h * 4).fill(186);
  const x0 = Math.round(w * 0.51 - s.w / 2), y0 = Math.round(h * 0.51 - s.h / 2);
  for (let y = 0; y < s.h; y += 1) for (let x = 0; x < s.w; x += 1) for (let c = 0; c < 4; c += 1) px[((y0 + y) * w + x0 + x) * 4 + c] = s.px[(y * s.w + x) * 4 + c];
} else { // the first made-up skin photo with a white paper, sharp, with a clear change
  let seed = Number(arg), p = S.skinPhoto(seed);
  while (!(p.truth.white && !p.truth.blur && !p.truth.none && p.truth.strong)) p = S.skinPhoto(++seed);
  w = S.W; h = S.H; px = p.img.data; truth = p.truth;
}
process.stdout.write(JSON.stringify({ w, h, px: Buffer.from(px.buffer, px.byteOffset, px.byteLength).toString('base64'), truth }));
"""
PASSKEY_JS = """(() => { const fake = Object.freeze({ supported: () => true, prove: async () => ({ stand_in: true }), message: () => '' });
  Object.defineProperty(window, 'JarvisPasskey', { get: () => fake, set: () => {}, configurable: true }); })();"""


def _png(w: int, h: int, px: bytes) -> bytes:
    raw = b"".join(b"\x00" + px[y * w * 4 : (y + 1) * w * 4] for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    head = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", head)
        + chunk(b"IDAT", zlib.compress(raw, 6))
        + chunk(b"IEND", b"")
    )


def made_up(kind: str, arg: str) -> tuple[bytes, dict[str, Any] | None]:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    script = NODE % json.dumps(FIX.as_uri() + "/")
    out = subprocess.run([node, "--input-type=module", "-e", script, kind, arg],
                         capture_output=True, text=True, check=True, timeout=60).stdout  # fmt: skip
    got = json.loads(out)
    return _png(got["w"], got["h"], base64.b64decode(got["px"])), got["truth"]


@pytest.fixture
def keyed_url() -> Iterator[str]:
    """The real app as a subprocess with a made-up token key; a fresh one per test."""
    if os.environ.get("JARVIS_BROWSER_TESTS") != "1":
        pytest.skip("JARVIS_BROWSER_TESTS=1 not set")
    port = _free_port()
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "JARVIS_ENV": "dev", "JARVIS_LLM_BACKEND": "mock",
           "JARVIS_SESSION_BACKEND": "memory", "JARVIS_AUTH_MODE": "token", "JARVIS_API_TOKEN": TOKEN,
           "JARVIS_TOKEN_KEY": KEY, "JARVIS_LOG_LEVEL": "WARNING", "JARVIS_USD_INR_LIVE": "0",
           "JARVIS_RATE_LIMIT_PER_MINUTE": "6000"}  # fmt: skip
    env.pop("JARVIS_ANTHROPIC_API_KEY", None)
    proc = subprocess.Popen([sys.executable, "-m", "jarvis.cli", "serve", "--host", "127.0.0.1", "--port", str(port)],
                            cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)  # fmt: skip
    url = f"http://127.0.0.1:{port}"
    try:
        _wait_healthy(url, proc)
    except RuntimeError:
        proc.kill()
        err = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
        raise RuntimeError(f"keyed server failed to start:\n{err}") from None
    try:
        yield url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


class Smoke:
    def __init__(self, c: Console, size: str, surface: str) -> None:
        self.c, self.page, self.size, self.surface = c, c.page, size, surface
        self.writes: list[tuple[str, str, str]] = []
        self.page.on("request", self._on)

    def _on(self, req: Any) -> None:
        if req.method != "GET" and "/v1/" in req.url:
            path = "/" + req.url.split("//", 1)[-1].split("/", 1)[-1]
            self.writes.append((req.method, path, req.headers.get("content-type", "")))

    def text(self) -> str:
        return str(self.page.locator("#p-camera .r10-care").inner_text()).replace("’", "'")

    def button(self, name: str, exact: bool = True) -> Any:
        return self.page.locator("#p-camera").get_by_role("button", name=name, exact=exact)

    def wait(self, needle: str, what: str, timeout_s: float = LOOK_S) -> None:
        try:
            until(
                self.page, lambda: needle.lower() in self.text().lower(), what, timeout_s=timeout_s
            )
        except AssertionError:
            raise AssertionError(f"{what}: {self.text()[-900:]!r} {self.c.errors}") from None

    def shot(self, state: str) -> None:
        shots = os.environ.get("JARVIS_SHOTS_DIR", "")
        if shots:
            Path(shots).mkdir(parents=True, exist_ok=True)
            self.page.wait_for_timeout(250)
            self.page.screenshot(path=str(Path(shots) / f"{state}-{self.size}-{self.surface}.png"))

    def who(self, name: str) -> None:
        self.page.locator("#p-camera .r10-people label.seg-opt", has_text=name).first.click()

    def start(self, check: str) -> None:
        self.page.locator(f'#p-camera button[data-check="{check}"]').click()

    def choose(self, png: bytes, name: str) -> None:
        with self.page.expect_file_chooser() as fc:
            self.button("Choose a photo").first.click()
        fc.value.set_files({"name": name, "mimeType": "image/png", "buffer": png})

    def home(self) -> None:
        self.button("Back").first.click()
        self.page.locator("#p-camera #r10-who").wait_for()


def _drop_proof(route: Any) -> None:  # the stand-in passkey: a dev server with none enrolled
    body = json.loads(route.request.post_data or "{}")
    body.pop("proof", None)
    route.continue_(post_data=json.dumps(body))


def _people(s: Smoke) -> None:
    s.shot("1-home-me")
    s.page.locator("#p-camera").get_by_role("button", name="Add a person").click()
    s.page.locator("#r10-name").fill("Amma")
    s.page.locator("label[for='r10-yes-tick']").click()
    s.shot("2-add-adult")
    s.button("Save").click()
    s.page.locator("#p-camera #r10-who").wait_for()
    s.wait("Amma", "the person added")
    s.shot("1-home-person")


def _thermo(s: Smoke) -> None:
    s.who("Me")
    s.start("thermo")
    plain, _ = made_up("thermo", json.dumps({"text": "37.8", "unit": "C", "seed": 5101}))
    s.choose(plain, "thermo.png")
    s.wait("Is this right?", "the proposal")
    assert "37.8" in s.text(), s.text()
    assert s.writes == [] or all(
        "/v1/care/readings" not in w[1] for w in s.writes
    )  # nothing before Confirm
    s.shot("3-thermo-confirm")
    s.button("Confirm").click()
    s.wait("is kept", "kept")
    s.shot("3-thermo-kept")
    s.home()
    s.who("Amma")
    s.start("thermo")
    high, _ = made_up("thermo", json.dumps({"text": "38.4", "unit": "C", "seed": 5202}))
    s.choose(high, "thermo-high.png")
    s.wait("Is this right?", "the 38.4 proposal")
    assert "38.4" in s.text() and "38 °C or above" in s.text() and "(by NHS," in s.text(), s.text()
    s.shot("3-thermo-band")
    s.button("Confirm").click()
    s.wait("is kept", "kept 38.4")
    s.home()


def _skin(s: Smoke) -> None:
    s.page.route("**/v1/care/skin/open", _drop_proof)
    s.who("Me")
    s.start("skin")
    s.wait("open it with your passkey", "the door")
    s.shot("7-skin-door")
    s.button("Open with your passkey").click()
    s.page.locator("label[for='r10-ag']").click()
    s.button("Take the photo").click()
    photo, truth = made_up("skin", "5300")
    assert truth is not None
    s.choose(photo, "skin.png")
    tap = s.page.locator("#p-camera .r10-tapc")
    tap.wait_for()
    box = tap.bounding_box()
    c, r = truth["centre"], truth["radius"]
    for fx, fy in ((0.08, 0.08), (c["x"], c["y"]), (c["x"] + r * 300 / 400, c["y"])):
        s.page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
    s.shot("7-skin-photo")
    s.button("Measure").click()
    s.wait("Numbers only: the photo is gone.", "the result")
    s.shot("7-skin-result")
    s.page.locator("#p-camera #r10-review label.seg-opt", has_text="Stoma nurse").click()
    s.page.locator("#p-camera #r10-review label.seg-opt", has_text="Matches what I see").click()
    s.button("Save").click()
    s.wait("1 result", "the history")
    assert "on today" not in s.text(), (
        s.text()
    )  # the smoke run found "Colour change 16.8 on today, 16.8 today."
    s.shot("7-skin-history")
    s.page.locator("#p-camera").get_by_role(
        "button", name="Delete the result of", exact=False
    ).first.click()
    s.wait("Deleted one result.", "one result deleted")
    s.shot("7-skin-deleted")
    s.page.unroute("**/v1/care/skin/open")
    s.home()


def _settings(s: Smoke) -> None:
    s.button("Open settings").click()
    s.page.locator("#p-camera .r10-angle").first.wait_for()
    assert (
        "You" in s.page.locator("#p-camera .r10-angle").first.inner_text()
    )  # "me"'s bed range (I1)
    s.shot("8-settings")
    s.home()
    s.button("Open readings").click()
    s.wait("37.8", "the readings")
    s.shot("8-readings")
    s.home()


@pytest.mark.parametrize(
    ("vp", "surface"), [(PHONE, "night"), (WIDE, "day")], ids=["phone-night", "wide-day"]
)
def test_the_real_modules_run_through_the_care_pane(
    browser: Any, keyed_url: str, vp: dict[str, int], surface: str
) -> None:
    c = Console(browser, keyed_url, TOKEN, vp)
    c.page.add_init_script(PASSKEY_JS)
    install_mocks(c.page)
    s = Smoke(c, "phone" if vp is PHONE else "wide", surface)
    try:
        c.open()
        if surface == "day":
            c.choose_day()
        c.open_panel("camera")
        c.page.locator("#p-camera").get_by_role("tab", name="Care").click()
        c.page.locator("#p-camera #r10-who").wait_for()
        _people(s)
        _thermo(s)
        _skin(s)
        _settings(s)
        assert [w for w in s.writes if w[2].startswith("image/")] == []  # no picture left this page
        assert c.csp_violations() == []
    finally:
        c.close()
