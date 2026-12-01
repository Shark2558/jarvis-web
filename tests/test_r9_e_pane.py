# tests/test_r9_e_pane.py -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 4.8, 6, 7.2; seams S11, S16):
# static checks on the Camera -> Kitchen pane, its two parts, its stylesheet, Helpers -> Kitchen's new sections and
# row 400's wiring of the Workout pane through console-voice-safety.js (red first: R8.1's speak() returned on
# Voice off). The screens themselves are proved in tests/browser/test_r9_kitchen_pane.py.
from __future__ import annotations

import re

from r9_fakes import STATIC


def _read(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def _code(name: str) -> str:
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", _read(name), flags=re.S)


# ---- row 400 (G58): the Workout pane speaks through S16 --------------------------------------------------------
def test_row_400_the_workout_pane_speaks_only_through_the_safety_voice() -> None:
    js = _read("console-coach-workout.js")
    assert "import { speak as sayLine } from './console-voice-safety.js';" in js
    body = re.search(r"\nfunction speak\(text\) \{\n(.*?)\n\}\n", js, flags=re.S)
    assert body is not None
    assert body.group(1).strip() == "sayLine(String(text), { voice: S.voice });"
    code = _code("console-coach-workout.js")
    assert "SpeechSynthesisUtterance" not in code  # the one speak() is S16's
    assert len(js.splitlines()) <= 800  # gap G60: no split needed
    for load in ("const USES = Object.freeze({", "export { USES, VIEW, GEOM, SESSIONS, LINES_ID };"):
        assert load in js
