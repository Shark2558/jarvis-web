# tests/browser/test_r9_i1_smoke.py -- R9 I1 join, step 2 (docs/plans/r9-integration/I1-NOTES.md): a smoke
# run of the REAL builders' modules through builder E's pane, in a real Chromium against a real server
# that HAS a made-up token key (this file's own; the suite's shared server has none, so it keeps
# nothing). No stand-in use case and no mocked kitchen route: A's dish coach (with the real `embed`
# task), B's label coach (with the real `text` task: Tesseract), C's fill coach (the real `measure`
# body), A's MealService and B's CheckedProductStore behind the routes, then Helpers -> Kitchen. The
# photos are drawn here (a plate, a nutrition table, a liquid line) and handed over by "Choose a
# photo", never the camera's frame. At 390 x 844 and 1920 x 1080, Night and Day; with
# JARVIS_SHOTS_DIR set, each state is saved there as a PNG (the join's are looked at in
# /home/claude/notes/r9/screens-i1/, outside the repo). Nothing leaves but what he taps.
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import base64
import os
import re
import subprocess
import sys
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
    bytes(range(17, 49))
).decode()  # a made-up token key, this file's server only
LOOK_S = 90.0  # the first embed or OCR loads its model

DRAW_JS = """(kind) => {
  const c = document.createElement('canvas'); c.width = kind === 'label' ? 1280 : 960; c.height = 1280;
  const g = c.getContext('2d');
  g.fillStyle = '#f2f2f0'; g.fillRect(0, 0, c.width, c.height);
  if (kind === 'plate') {
    g.fillStyle = '#d9d9d6'; g.beginPath(); g.arc(480, 640, 400, 0, 7); g.fill();
    const blob = (x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
    blob(380, 560, 170, '#fbfaf4'); blob(600, 560, 130, '#e2b028'); blob(480, 800, 140, '#3c8232');
  } else if (kind === 'label') {
    g.fillStyle = '#ffffff'; g.fillRect(40, 140, 1200, 1000); g.fillStyle = '#111111';
    g.font = 'bold 52px sans-serif'; g.fillText('Nutrition Information', 80, 230);
    g.font = '48px sans-serif';
    const rows = [['', 'Per 100 g', 'Per serve (40 g)'], ['Energy', '380 kcal', '152 kcal'], ['Protein', '12 g', '4.8 g'],
      ['Carbohydrate', '62 g', '24.8 g'], ['Total Sugars', '8 g', '3.2 g'], ['Total Fat', '9.5 g', '3.8 g'], ['Sodium', '820 mg', '328 mg']];
    rows.forEach((r, i) => { const y = 340 + i * 110; g.fillText(r[0], 80, y); g.fillText(r[1], 540, y); g.fillText(r[2], 860, y); });
  } else { // a liquid in the corners' box: 'empty', 'full' or 'half'
    const top = { empty: null, full: 0.16, half: 0.52 }[kind];
    if (top !== null) { g.fillStyle = '#c8641e'; g.fillRect(c.width * 0.32, c.height * top, c.width * 0.36, c.height * (0.9 - top)); }
  }
  return c.toDataURL('image/png');
}"""


@pytest.fixture
def keyed_url() -> Iterator[str]:
    """The real app as a subprocess, as conftest's `server_url`, plus a made-up token key; a fresh
    one for each test (its memory store starts empty: every run is his first day)."""
    if os.environ.get("JARVIS_BROWSER_TESTS") != "1":
        pytest.skip("JARVIS_BROWSER_TESTS=1 not set")
    port = _free_port()
    env = {
        **os.environ,
        "PYTHONPATH": str(ROOT / "src"),
        "JARVIS_ENV": "dev",
        "JARVIS_LLM_BACKEND": "mock",
        "JARVIS_SESSION_BACKEND": "memory",
        "JARVIS_AUTH_MODE": "token",
        "JARVIS_API_TOKEN": TOKEN,
        "JARVIS_TOKEN_KEY": KEY,
        "JARVIS_LOG_LEVEL": "WARNING",
        "JARVIS_USD_INR_LIVE": "0",
        "JARVIS_RATE_LIMIT_PER_MINUTE": "6000",
    }
    env.pop("JARVIS_ANTHROPIC_API_KEY", None)
    proc = subprocess.Popen(
        [sys.executable, "-m", "jarvis.cli", "serve", "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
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
        self.writes: list[tuple[str, str, str]] = []  # (method, path, content type)
        self.refused = False  # the label rules refused a misread number once (by design: a 422)
        self.page.on("request", self._on)

    def _on(self, req: Any) -> None:
        if req.method != "GET" and "/v1/" in req.url:
            path = "/" + req.url.split("//", 1)[-1].split("/", 1)[-1]
            self.writes.append((req.method, path, req.headers.get("content-type", "")))

    def text(self) -> str:
        return str(
            self.page.locator("#p-camera .r9-kit").inner_text()
        ).upper()  # headings are drawn in capitals

    def button(self, name: str, exact: bool = False) -> Any:
        return self.page.locator("#p-camera").get_by_role("button", name=name, exact=exact)

    def choose(self, kind: str) -> None:
        """Hands a drawn photo to the open coach through "Choose a photo" (never the camera)."""
        url = str(self.page.evaluate(DRAW_JS, kind))
        png = base64.b64decode(url.split(",", 1)[1])
        with self.page.expect_file_chooser() as fc:
            self.button("Choose a photo").first.click()
        fc.value.set_files({"name": f"{kind}.png", "mimeType": "image/png", "buffer": png})

    def settled(self, what: str) -> str:
        """Waits for the look to end: a check card, a reading, a kept card or "Can't read"."""
        done = (
            "IS THIS RIGHT?",
            "CAN\u2019T READ",
            "I CAN\u2019T",
            "OF 750 ML",
            "KEPT:",
            "DONE.",
            "PLATE BALANCE",
        )
        try:
            until(
                self.page,
                lambda: any(d in self.text() for d in done) and "LOOKING" not in self.text(),
                what,
                timeout_s=LOOK_S,
            )
        except AssertionError:
            raise AssertionError(f"{what}: {self.text()[:600]!r} {self.c.errors}") from None
        return self.text()

    def wait(self, needle: str, what: str) -> None:
        try:
            until(self.page, lambda: needle in self.text(), what, timeout_s=LOOK_S)
        except AssertionError:
            raise AssertionError(f"{what}: {self.text()[-700:]!r} {self.c.errors}") from None

    def shot(self, state: str) -> None:
        shots = os.environ.get("JARVIS_SHOTS_DIR", "")
        if shots:
            Path(shots).mkdir(parents=True, exist_ok=True)
            self.page.screenshot(
                path=str(Path(shots) / f"smoke-{state}-{self.size}-{self.surface}.png")
            )

    def start(self, name: str) -> None:
        self.page.locator("#p-camera").get_by_role("button", name="Start " + name).click()

    def back(self) -> None:
        self.page.locator("#p-camera .r9-head .r9-back").click()
        self.page.locator("#p-camera .r9-pick").wait_for()


def _photo_coaches(page: Any) -> None:
    """R9.1 I1: with a token key the Kitchen pane opens on the kitchen camera (builder E's two-way
    choice, its routes now wired); R9's photo coaches are the other choice, one tap away."""
    page.locator("#p-camera label.seg-opt", has_text="Photo coaches").click()


def _meal(s: Smoke) -> None:
    s.start("Log a meal")
    s.choose("plate")
    got = s.settled("the dish's look")
    s.shot("meal-check")
    assert "IS THIS RIGHT?" in got and "NAME THIS DISH" in got, (
        got
    )  # his library is empty: no guess
    assert s.writes == []  # nothing before Confirm
    s.page.get_by_label("The dish, in your words").fill("Rice")
    s.button("Confirm").click()
    s.wait("KEPT: RICE", "the meal kept")
    assert "ABOUT" in s.text() and "KCAL" in s.text()  # A's server values from the starter list
    s.shot("meal-kept")
    paths = [w[1] for w in s.writes]
    assert all(p in paths for p in ("/v1/kitchen/meals", "/v1/kitchen/dishes", "/v1/coach/results"))
    # the same plate again: A learned its real fingerprint, so "Rice" is now his first suggestion
    s.button("Another").click()
    s.choose("plate")
    got = s.settled("the second look")
    s.shot("meal-learned")
    first = s.page.locator("#p-camera .r9-check .vopt").first
    assert "NAME THIS DISH" not in got and first.locator("input").is_checked()
    assert first.inner_text().strip().startswith("Rice"), first.inner_text()
    s.button("Confirm").click()
    s.wait("KEPT: RICE", "the second meal kept")
    s.back()


def _plate(s: Smoke) -> None:
    """A's plate coach on C's real `measure` (bands), from today's meal; Save keeps its split."""
    cam = s.page.locator("#p-camera")
    cam.get_by_role("tab", name="Results").click()
    cam.get_by_role("tab", name="Kitchen").click()  # the tab shown again: today's meals are read
    _photo_coaches(s.page)
    s.wait("TODAY: 2 MEALS", "today's meals")
    s.start("Plate check")
    s.choose("plate")
    got = s.settled("the plate's look")
    s.shot("plate-check")
    assert "PLATE BALANCE" in got and "MY PLATE FOR THE DAY" in got, got
    s.button("Save", exact=True).click()
    s.wait("KEPT: YOUR PLATE", "the plate kept")
    s.back()


def _label(s: Smoke) -> None:
    s.start("Scan a label")
    s.choose("label")
    got = s.settled("the label's look")
    s.shot("label-check")
    if "IS THIS RIGHT?" in got:  # B's coach read the table (Tesseract on this machine)
        assert "ENERGY" in got
        s.page.get_by_label("Its name").fill("Test oats")
        s.button("Confirm").click()
        until(
            s.page,
            lambda: (
                "KEPT: TEST OATS." in s.text() or "ISN\u2019T" in s.text().replace("'", "\u2019")
            ),
            "an answer",
            timeout_s=LOOK_S,
        )
        if "KEPT: TEST OATS." not in s.text():  # the reader misread a number: the rule says which
            _fix_refused_numbers(s)
        assert ("PUT", "/v1/kitchen/products") in [w[:2] for w in s.writes]
        s.shot("label-kept")
    else:  # an honest refusal in the coach's own words, nothing kept
        assert "RETAKE" in got and not any("/v1/kitchen/products" in w[1] for w in s.writes)
    s.back()


# The drawn label's own numbers (per 100 g, per serve of 40 g), by the field's name in lower case.
LABEL_TRUTH = {
    "energy": ("380", "152"),
    "protein": ("12", "4.8"),
    "carbohydrate": ("62", "24.8"),
    "total sugars": ("8", "3.2"),
    "total fat": ("9.5", "3.8"),
    "sodium": ("820", "328"),
}
REFUSED_FIELD = re.compile(
    r"([A-Z][A-Z ]*?) PER SERVE ISN'T THE PER 100 G NUMBER TIMES THE SERVE SIZE"
)


def _fix_refused_numbers(s: Smoke) -> None:
    """His fix, as often as the rule asks: Edit the field the refusal names, type the pack's numbers.

    Which number the text reader misreads depends on the machine's fonts (GitHub's runner read
    Carbohydrate's 24.8 as 9, this sandbox drops Protein's decimal point), so the smoke run
    corrects whichever field the refusal names, with the drawn table's true numbers.
    """
    for _ in range(len(LABEL_TRUTH)):
        text = s.text().replace("\u2019", "'")
        if "KEPT: TEST OATS." in text:
            return
        assert "THAT REQUEST ISN'T ONE JARVIS TAKES" not in text  # never the generic words (I1 fix)
        found = REFUSED_FIELD.search(text)
        assert found, f"a refusal that names its number: {text[-600:]!r}"
        name = found.group(1).strip().lower()
        per_100, per_serve = LABEL_TRUTH[name]
        if not s.refused:
            s.shot("label-refused")
        s.refused = True
        edit = s.button(f"Edit {name}")
        if edit.count():  # the refusal may already have opened the named field
            edit.first.click()  # one tap, then typing
        s.page.locator("#p-camera").get_by_label(f"{name}, per 100").fill(per_100)
        s.page.locator("#p-camera").get_by_label(f"{name}, per serve").fill(per_serve)
        with s.page.expect_response(
            lambda r: "/v1/kitchen/products" in r.url, timeout=LOOK_S * 1000
        ) as answer:
            s.button("Confirm").click()
        if answer.value.ok:  # kept: wait for the card to say so
            break
        until(  # refused again: wait for the card to name the next number
            s.page,
            lambda: REFUSED_FIELD.search(s.text().replace("\u2019", "'")) is not None,
            "the next refusal",
            timeout_s=LOOK_S,
        )
    s.wait("KEPT: TEST OATS.", "the product kept")


def _fill(s: Smoke) -> None:
    s.start("Fill level")
    s.wait("SET UP A BOTTLE", "the set-up")
    for which, said in (
        ("empty", "DONE. IT READS AS EMPTY."),
        ("full", "DONE. THE LINE WAS FOUND"),
    ):
        s.button("Take the " + which + " photo").click()
        s.choose(which)
        s.wait(said, f"the {which} photo")
    s.page.get_by_label("Holds (ml)").fill("750")
    s.page.get_by_label("Its name").fill("Smoke bottle")
    s.shot("fill-setup")
    s.button("Save this bottle").click()
    s.wait("KEPT: SMOKE BOTTLE", "the bottle kept")
    s.button("Another").click()
    s.button("Read Smoke bottle").click()
    s.choose("half")
    got = s.settled("the reading")
    s.shot("fill-reading")
    assert "OF 750 ML" in got, got  # C's measure found the line between the two set-up lines
    s.button("Save", exact=True).click()
    s.wait("KEPT: ABOUT", "the reading kept")
    s.back()


def _helpers(s: Smoke) -> None:
    s.c.open_panel("helpers")
    s.page.locator("#hpt-kitchen").click()
    meals = s.page.locator("#r9-meals")
    meals.wait_for(timeout=LOOK_S * 1000)
    assert "Rice" in meals.inner_text() and "About" in meals.inner_text()
    pane = s.page.locator("#hpp-kitchen").inner_text()
    assert "My Plate for the Day" in pane and "not on this server yet" not in pane  # the guide (I1)
    s.page.wait_for_timeout(300)
    s.shot("helpers-kitchen")
    s.page.locator("#hpp-kitchen .r9-plate").scroll_into_view_if_needed()
    s.page.wait_for_timeout(300)
    s.shot("helpers-plate")


@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("vp", [PHONE, WIDE], ids=["phone", "wide"])
def test_the_real_modules_run_through_the_pane(
    browser: Any, keyed_url: str, vp: dict[str, int], surface: str
) -> None:
    c = Console(browser, keyed_url, TOKEN, vp)
    install_mocks(c.page)
    s = Smoke(c, "phone" if vp is PHONE else "wide", surface)
    try:
        c.open()
        if surface == "day":
            c.choose_day()
        c.open_panel("camera")
        c.page.locator("#p-camera").get_by_role("tab", name="Kitchen").click()
        _photo_coaches(c.page)
        c.page.locator("#p-camera .r9-pick .hp-row").first.wait_for()
        s.shot("picker")
        _meal(s)
        _plate(s)
        _label(s)
        _fill(s)
        _helpers(s)
        sent = [w for w in s.writes if w[2].startswith("image/")]
        assert sent == []  # no picture left this page: the paid check was never pressed
        refusal = keyed_url + "/v1/kitchen/products"  # Chromium names a 422 "Content" or "Entity"
        errors = [
            e for e in c.errors if not (s.refused and "status of 422" in e and e.endswith(refusal))
        ]
        assert errors == [] and c.csp_violations() == []
    finally:
        c.close()
