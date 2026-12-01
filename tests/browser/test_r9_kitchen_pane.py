# tests/browser/test_r9_kitchen_pane.py -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 1, 4.8, 6, 7.2;
# D2 the approved mockups on r9-mockups @ c2684ef; seams S11 and S16) in a real Chromium with its fake camera:
#   - row 400 (G58): with Voice off the Workout pane still says "Come down now." and says no count and no tip
#     (written red first against R8.1's pane, then the pane's speak() went through console-voice-safety.js)
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

from typing import Any

import pytest
import test_r81_workout_pane as wo

pytestmark = pytest.mark.browser
browser = wo.browser  # the module's Chromium with the fake camera (one per file)

# ---- row 400 (G58): safety lines spoken even with Voice off ----------------------------------------------------
COME_DOWN = "Come down now."
TIP = "Hips drifting. Push tall through your shoulders."
HANDSTAND_COUNTS = """  V.use({ id: 'handstand', tasks: ['quality'], onResult: (r, s) => n(s, r), summary: (s) => ({ view: [{ kind: 'big', n: (s && s.n) || 0, word: 'seconds' }].concat(
    s && s.n >= 14 ? [{ kind: 'paused', why: 'Come down now.' }] : [{ kind: 'tip', text: 'Hips drifting. Push tall through your shoulders.' }]),
    tally: null }) });"""


def test_row_400_voice_off_still_says_come_down_now_and_never_a_count_or_a_tip(
    browser: Any, server_url: str, token: str
) -> None:
    assert wo.HANDSTAND_FAKE in wo.FAKES
    r = wo.rig(browser, server_url, token)
    try:
        r.workout(wo.FAKES.replace(wo.HANDSTAND_FAKE, HANDSTAND_COUNTS))
        r.page.locator("#p-camera label.seg-opt", has_text="Dynamic").click()
        r.start("Handstand")
        r.page.locator("#p-camera").get_by_role("button", name="A wall behind me").click()
        voice = r.page.locator("#p-camera").get_by_role("button", name="Voice on")
        voice.click()  # Voice off, before the cue comes
        r.page.evaluate("window.__said.length = 0")
        assert r.page.locator("#p-camera").get_by_role("button", name="Voice off").get_attribute("aria-pressed") == "false"
        wo.until(r.page, lambda: COME_DOWN in r.text(), "the cue on screen")
        wo.until(r.page, lambda: COME_DOWN in r.page.evaluate("window.__said"), "the cue said aloud", 10)
        tile = r.page.locator("#p-camera .r8-num.reps b")
        wo.until(r.page, lambda: int(tile.inner_text() or 0) >= 16, "the count going on")
        said = r.page.evaluate("window.__said")
        assert said == [COME_DOWN]  # the safety line once; no count, no tip
        wo._stop(r)
        assert r.c.errors == [] and r.c.csp_violations() == []
    finally:
        r.c.close()


def test_row_400_voice_on_still_says_counts_tips_and_the_cue(
    browser: Any, server_url: str, token: str
) -> None:
    r = wo.rig(browser, server_url, token)
    try:
        r.workout(wo.FAKES.replace(wo.HANDSTAND_FAKE, HANDSTAND_COUNTS))
        r.page.locator("#p-camera label.seg-opt", has_text="Dynamic").click()
        r.start("Handstand")
        r.page.locator("#p-camera").get_by_role("button", name="A wall behind me").click()
        wo.until(r.page, lambda: COME_DOWN in r.page.evaluate("window.__said"), "the cue said aloud")
        said = r.page.evaluate("window.__said")
        assert TIP in said and any(s.isdigit() for s in said) and said.count(COME_DOWN) == 1
        wo._stop(r)
    finally:
        r.c.close()
