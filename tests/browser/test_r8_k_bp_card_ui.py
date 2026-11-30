# tests/browser/test_r8_k_bp_card_ui.py -- R8 builder K (docs/plans/r8-integration/K-PLAN.md; row 262, D7): the
# blood-pressure reading card on Camera -> Desk, in a real Chromium whose fake camera shows a drawn monitor screen
# (--use-file-for-fake-video-capture: the same seven-segment drawing as console-vision-r8.js paint(), twice its size):
#   - confirm: the camera's three numbers in large type with "Is this right?"; Confirm sends the reading once
#   - correct: numbers only, the server's ranges; the corrected reading is sent as corrected
#   - retake: reads again; refused: the browser's own fake picture can't be read -> D's words, then typed numbers
#   - severe (186/104): the AHA's steps first, on the proposal and on the saved card
#   - nothing is sent before Confirm (no write to /v1/coach at all), and never a picture
#   - the visual gate (ui_checks.DOM_CHECKS_JS) on the card in every state at 1920 x 1080 and 390 x 844, Night and
#     Day; with JARVIS_SHOTS_DIR set each is saved there (docs/plans/r8-integration/screens/k/)
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import json
import math
import os
import re
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from r13_fakes_d import Picture, y4m
from test_console import PHONE
from test_r8_desk_pane import FAKE_CAMERA, WIDE, Rig, rig, until
from test_ui_audit import NAMELESS_JS, WRAP_JS, _assert_clean
from ui_checks import DOM_CHECKS_JS, FINISH_ANIMATIONS_JS

from jarvis.coach import bp

sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
pytestmark = pytest.mark.browser
CARD = "#p-camera .r8-bp"
NOW = int(time.time())
DAY = 86400
SCREENS = {"calm": (128, 82, 72), "severe": (186, 104, 80)}  # "unread": Chromium's own fake picture
ON = ("abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg")
WRITES = ("POST", "PUT", "PATCH", "DELETE")


def _round(v: float) -> int:  # JavaScript's Math.round
    return math.floor(v + 0.5)


def screen(values: tuple[int, int, int], scale: int = 2) -> Picture:
    """console-vision-r8.js paint(values), `scale` times its size, in the middle of a 640 x 480 frame."""
    pic = Picture(640, 480, bg=(235, 235, 235))
    ox, oy = (640 - 180 * scale) // 2, (480 - 200 * scale) // 2

    def box(x0: float, y0: float, x1: float, y1: float) -> None:
        a, b, c, d = _round(x0), _round(y0), _round(x1), _round(y1)
        pic.rect(ox + a * scale, oy + b * scale, (c - a) * scale, (d - b) * scale, (40, 45, 40))

    for row, value in enumerate(values):
        dh = 52 if row < 2 else 34
        dw, t, top = dh * 0.55, dh * 0.13, 12 + row * 64
        for k, ch in enumerate(str(value).rjust(3)):
            if ch == " ":
                continue
            x, mid, gp = 168 - (3 - k) * (dw + 8), top + dh / 2, max(1.0, dh * 0.04)
            left, right = x + t + gp, x + dw - t - gp
            seg = {"a": (left, top, right, top + t), "d": (left, top + dh - t, right, top + dh),
                   "g": (left, mid - t / 2, right, mid + t / 2), "f": (x, top + gp, x + t, mid - gp / 2),
                   "b": (x + dw - t, top + gp, x + dw, mid - gp / 2), "e": (x, mid + gp / 2, x + t, top + dh - gp),
                   "c": (x + dw - t, mid + gp / 2, x + dw, top + dh - gp)}  # fmt: skip
            for s in ON[int(ch)]:
                box(*seg[s])
    return pic


@pytest.fixture(scope="module")
def browsers(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Callable[[str], Any]]:
    made: dict[str, Any] = {}
    with sync_playwright() as p:

        def get(clip: str) -> Any:
            if clip not in made:
                args = list(FAKE_CAMERA)
                if clip in SCREENS:
                    path = tmp_path_factory.mktemp("r8k") / f"{clip}.y4m"
                    y4m(path, [screen(SCREENS[clip])] * 2)
                    args.append(f"--use-file-for-fake-video-capture={path}")
                made[clip] = p.chromium.launch(args=args)
            return made[clip]

        yield get
        for b in made.values():
            b.close()


def _history() -> list[dict[str, Any]]:  # his earlier readings, newest first (the store's order)
    rows = [
        (3, 126, 80, 70),
        (7, 131, 84, 74),
        (12, 124, 79, 68),
        (17, 129, 83, 71),
        (22, 133, 85, 76),
        (27, 127, 81, 69),
    ]
    old = [(40, 150, 95, 80)]  # outside the 30 days
    return [{"id": f"ct_0000000000{d:02d}", "kept_at": "", "use": "bp-reading", "who": "me", "session": "cs_0123456789ab",
             "tally": {"systolic": s, "diastolic": di, "pulse": p, "taken_at": NOW - d * DAY, "source": "camera"}}
            for d, s, di, p in rows + old]  # fmt: skip


class Bp:
    """The card's two routes: a reading answered by the server's own view, and his kept results."""

    def __init__(self, r: Rig) -> None:
        self.r, self.page = r, r.page
        self.sent: list[dict[str, Any]] = []
        self.history = _history()
        self.page.route("**/v1/coach/bp/readings", self._reading)
        self.page.route(re.compile(r".*/v1/coach/results\?.*"), self._results)

    def _reading(self, route: Any) -> None:
        body = json.loads(route.request.post_data or "{}")
        self.sent.append(body)
        confirm = bp.BpConfirm.model_validate(
            {k: v for k, v in body.items() if k not in ("who", "session")}
        )
        earlier = [bp.BpReading.model_validate(i["tally"]) for i in self.history]
        view = bp.reading_view(confirm.reading, earlier)
        self.history.insert(0, {"id": "ct_00000000000b", "use": "bp-reading", "who": "me",
                                "tally": confirm.reading.model_dump()})  # fmt: skip
        route.fulfill(
            status=201,
            json={"kept": {"id": "ct_00000000000b", "corrected": confirm.corrected}, "view": view},
        )

    def _results(self, route: Any) -> None:
        route.fulfill(status=200, json={"sealed": True, "keep_days": 90, "results": self.history})

    # ---- the card ----------------------------------------------------------------------------------------------------
    @property
    def card(self) -> Any:
        return self.page.locator(CARD)

    def text(self) -> str:
        return str(self.card.inner_text())

    def tap(self, name: str) -> None:
        self.card.get_by_role("button", name=name, exact=True).click()

    def wait_for(self, words: str, what: str, timeout_s: float = 30.0) -> None:
        until(self.page, lambda: words in self.text(), what, timeout_s)

    def writes(self) -> list[str]:
        return [f"{m} {u}" for m, u, _ in self.r.reqs if m in WRITES and "/v1/coach/" in u]

    def camera_on(self) -> bool:
        return bool(self.page.evaluate("window.JarvisCamera.live()"))

    def field(self, label: str) -> Any:
        return self.card.get_by_label(label, exact=True)

    def order(self, first: str, then: str) -> bool:
        js = (
            "([a, b]) => { const c = document.querySelector('"
            + CARD
            + "'), x = c.querySelector(a), y = c.querySelector(b);"
        )
        js += " return !!x && !!y && !!(x.compareDocumentPosition(y) & Node.DOCUMENT_POSITION_FOLLOWING); }"
        return bool(self.page.evaluate(js, [first, then]))


def open_card(
    browsers: Callable[[str], Any], clip: str, url: str, token: str, viewport: dict[str, int] = WIDE
) -> Bp:
    r = rig(browsers(clip), url, token, viewport)
    b = Bp(r)
    r.desk()
    b.card.scroll_into_view_if_needed()
    return b


def test_a_read_reading_is_confirmed_and_only_then_kept(
    browsers: Any, server_url: str, token: str
) -> None:
    b = open_card(browsers, "calm", server_url, token)
    try:
        assert (
            "Hold your monitor up to this laptop\u2019s camera." in b.text() and not b.camera_on()
        )
        b.tap("Read my monitor")
        b.wait_for("Is this right?", "the proposal")
        nums = b.card.locator(".r8-bpnum b").all_inner_texts()
        assert nums == ["128", "82", "72"]
        assert b.card.locator(".r8-bp-steps").count() == 0  # 128/82: no steps
        until(b.page, lambda: not b.camera_on(), "the camera to stop after the reading")
        assert b.writes() == [] and b.sent == []
        b.tap("Confirm")
        b.wait_for("Your reading is kept.", "the saved card")
        (sent,) = b.sent
        assert sent["confirmed"] is True and sent["corrected"] is False and sent["who"] == "me"
        assert sent["session"].startswith("cs_") and sent["reading"]["source"] == "camera"
        assert [sent["reading"][k] for k in ("systolic", "diastolic", "pulse")] == [128, 82, 72]
        assert abs(sent["reading"]["taken_at"] - time.time()) < 120
        text = b.text()
        assert (
            "Stage 1 Hypertension (High Blood Pressure) (by American Heart Association, Blood Pressure Categories, 2025)."
            in text
        )
        assert (
            "Your last 5 readings: on average" in text
            and "Practice only, not medical advice." in text
        )
        b.card.locator(".r8-bp-chart").wait_for()
        assert (
            b.card.locator(".r8-bp-chart .r8-bp-dot.top").count() == 7
        )  # six earlier in the window and this one
        assert b.card.locator(".r8-bp-chart").get_attribute("role") == "img"
        b.card.locator("summary").click()
        assert b.card.locator(".r8-bp-table tbody tr").count() == 7
        assert b.r.pictures() == [] and b.r.c.errors == [] and b.r.c.csp_violations() == []
    finally:
        b.r.c.close()


def test_correct_keeps_only_numbers_inside_the_ranges_and_sends_them_as_corrected(
    browsers: Any, server_url: str, token: str
) -> None:
    b = open_card(browsers, "calm", server_url, token)
    try:
        b.tap("Read my monitor")
        b.wait_for("Is this right?", "the proposal")
        b.tap("Correct")
        top, bottom, pulse = b.field("Top"), b.field("Bottom"), b.field("Pulse")
        assert [top.input_value(), bottom.input_value(), pulse.input_value()] == ["128", "82", "72"]
        top.fill("13x2")
        assert top.input_value() == "132"  # numbers only
        top.fill("300")
        b.tap("Confirm")
        b.wait_for("Top: a number from 60 to 260.", "the range")
        assert top.get_attribute("aria-invalid") == "true" and b.sent == []
        top.fill("70")
        b.tap("Confirm")
        b.wait_for("The top number is the larger one.", "the order")
        assert b.sent == [] and b.writes() == []
        top.fill("132")
        bottom.fill("84")
        pulse.fill("70")
        b.tap("Confirm")
        b.wait_for("Your corrected reading is kept.", "the saved card")
        (sent,) = b.sent
        assert sent["corrected"] is True and sent["reading"]["source"] == "camera"
        assert [sent["reading"][k] for k in ("systolic", "diastolic", "pulse")] == [132, 84, 70]
        assert "Stage 1 Hypertension" in b.text()
    finally:
        b.r.c.close()


def test_retake_reads_again_and_keeps_nothing(browsers: Any, server_url: str, token: str) -> None:
    b = open_card(browsers, "calm", server_url, token)
    try:
        b.tap("Read my monitor")
        b.wait_for("Is this right?", "the proposal")
        b.tap("Retake")
        until(b.page, lambda: "Is this right?" not in b.text(), "the retake to start")
        b.wait_for("Is this right?", "the second reading")
        assert b.card.locator(".r8-bpnum b").all_inner_texts() == ["128", "82", "72"]
        until(b.page, lambda: not b.camera_on(), "the camera to stop")
        assert b.sent == [] and b.writes() == [] and b.r.pictures() == []
    finally:
        b.r.c.close()


def test_a_screen_it_cant_read_is_refused_then_typed(
    browsers: Any, server_url: str, token: str
) -> None:
    b = open_card(browsers, "unread", server_url, token)
    try:
        b.tap("Read my monitor")
        b.wait_for("Reading the screen", "the reading")
        # the card says so before the browser answers: wait for the camera
        until(b.page, b.camera_on, "the camera to start")
        b.wait_for(bp.CANT_READ, "the refusal", 30.0)
        assert b.card.locator(".r8-bpnum").count() == 0 and "Is this right?" not in b.text()
        until(b.page, lambda: not b.camera_on(), "the camera to stop")
        b.tap("Type the numbers")
        b.field("Top").fill("122")
        b.field("Bottom").fill("79")
        b.field("Pulse").fill("66")
        assert b.sent == []
        b.tap("Confirm")
        b.wait_for("Your reading is kept.", "the saved card")
        (sent,) = b.sent
        assert sent["reading"]["source"] == "typed" and sent["corrected"] is False
        assert "Elevated" in b.text()
        assert b.r.c.errors == [] and b.r.c.csp_violations() == []
    finally:
        b.r.c.close()


def test_above_180_over_120_the_ahas_steps_come_first(
    browsers: Any, server_url: str, token: str
) -> None:
    b = open_card(browsers, "severe", server_url, token)
    try:
        b.tap("Read my monitor")
        b.wait_for("Is this right?", "the proposal")
        steps = b.card.locator(".r8-bp-steps")
        assert steps.get_attribute("role") == "alert" and bp.SEVERE_STEPS in steps.inner_text()
        assert b.order(".r8-bp-steps", ".r8-bpnums")  # before the numbers
        b.tap("Confirm")
        b.wait_for("Your reading is kept.", "the saved card")
        assert bp.SEVERE_STEPS in b.card.locator(".r8-bp-steps").inner_text()
        assert b.order(".r8-bp-steps", ".r8-bpnums") and b.order(".r8-bp-steps", ".r8-bp-cat")
        assert b.card.locator(".r8-bp-cat").inner_text().startswith("Severe Hypertension")
        for never in ("dose", "tablet", "medicine", "diagnos"):
            assert never not in b.text().lower(), never
    finally:
        b.r.c.close()


def test_nothing_is_sent_before_confirm(browsers: Any, server_url: str, token: str) -> None:
    b = open_card(browsers, "calm", server_url, token)
    try:
        b.tap("Read my monitor")
        b.wait_for("Is this right?", "the proposal")
        b.tap("Correct")
        b.field("Top").fill("140")
        b.card.get_by_role("button", name="Cancel", exact=True).click()
        b.wait_for("Is this right?", "back to the proposal")
        assert b.card.locator(".r8-bpnum b").all_inner_texts() == [
            "128",
            "82",
            "72",
        ]  # the edit was dropped
        b.tap("Retake")
        b.wait_for("Reading the screen", "the retake")
        b.card.get_by_role(
            "button", name="Cancel", exact=True
        ).click()  # a reading stopped half way
        until(b.page, lambda: not b.camera_on(), "the camera to stop")
        b.wait_for("Hold your monitor up", "the card at rest")
        b.tap("Type the numbers")
        b.field("Top").fill("120")
        b.card.get_by_role("button", name="Cancel", exact=True).click()
        b.page.wait_for_timeout(500)
        assert b.writes() == [] and b.sent == [], b.writes()
        b.tap("Read my monitor")
        b.wait_for("Is this right?", "the proposal")
        b.tap("Confirm")
        b.wait_for("Your reading is kept.", "the saved card")
        assert (
            len(b.sent) == 1 and b.writes() == [b.writes()[0]] and b.writes()[0].startswith("POST ")
        )
        assert b.writes()[0].endswith("/v1/coach/bp/readings") and b.r.pictures() == []
    finally:
        b.r.c.close()


# ---- the visual gate and the screenshots, every state ---------------------------------------------------------------
def _gate(b: Bp, size: str, surface: str, state: str) -> None:
    b.card.evaluate("(el) => el.scrollIntoView({ block: 'start' })")
    b.page.evaluate(FINISH_ANIMATIONS_JS)
    res = b.page.evaluate(DOM_CHECKS_JS, CARD)
    assert not res.get("missing"), state
    _assert_clean(
        res,
        b.page.evaluate(NAMELESS_JS, CARD),
        b.page.evaluate(WRAP_JS, CARD),
        size,
        f"bp card {state} {size} {surface}",
    )
    shots = os.environ.get("JARVIS_SHOTS_DIR", "")
    if not shots:
        return
    Path(shots).mkdir(parents=True, exist_ok=True)
    b.page.screenshot(path=str(Path(shots) / f"bp-{state}-{size}-{surface}.png"))
    vh = b.page.viewport_size["height"]
    if b.card.bounding_box()["height"] > vh - 120:  # a tall card: its end too
        b.card.evaluate("(el) => el.scrollIntoView({ block: 'end' })")
        b.page.screenshot(path=str(Path(shots) / f"bp-{state}-{size}-{surface}-end.png"))


@pytest.mark.parametrize("clip", ["calm", "severe", "unread"])
@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("size", ["wide", "phone"])
def test_every_state_of_the_card_passes_the_visual_gate(
    browsers: Any, server_url: str, token: str, size: str, surface: str, clip: str
) -> None:
    b = open_card(browsers, clip, server_url, token, WIDE if size == "wide" else PHONE)
    try:
        if surface == "day":
            b.r.c.choose_day()
        if clip == "calm":
            _gate(b, size, surface, "idle")
            b.tap("Read my monitor")
            b.wait_for("Is this right?", "the proposal")
            _gate(b, size, surface, "confirm")
            b.tap("Correct")
            b.field("Top").fill("300")
            b.tap("Confirm")
            b.wait_for("Top: a number from 60 to 260.", "the range")
            _gate(b, size, surface, "correct")
            b.field("Top").fill("128")
            b.tap("Confirm")
            b.card.locator(".r8-bp-chart").wait_for()
            _gate(b, size, surface, "saved")
        elif clip == "severe":
            b.tap("Read my monitor")
            b.wait_for("Is this right?", "the proposal")
            _gate(b, size, surface, "severe-confirm")
            b.tap("Confirm")
            b.card.locator(".r8-bp-chart").wait_for()
            _gate(b, size, surface, "severe-saved")
        else:
            b.tap("Read my monitor")
            b.wait_for("Reading the screen", "the reading")
            _gate(b, size, surface, "reading")
            b.wait_for(bp.CANT_READ, "the refusal", 30.0)
            _gate(b, size, surface, "refused")
            b.tap("Type the numbers")
            _gate(b, size, surface, "typed")
        assert b.r.c.errors == [] and b.r.c.csp_violations() == []
    finally:
        b.r.c.close()
