# tests/test_r91_console_seams.py -- R9.1 I0 seams (docs/plans/r9-1-kitchen-camera.md v9.1.1 7.1),
# the console's half: S12 the two kitchen safety lines (spoken even with Voice off) with the
# Python list held equal to the console's, S13 the console hooks (the Kitchen camera part's load
# line, the assets, the local phrases). The not-medical scan of the new words is S14
# (tests/test_r8_not_medical.py).
from __future__ import annotations

from pathlib import Path

import pytest
from r9_fakes import run_node

from jarvis.coach.home import kitchen_words as K

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
VOICE = ROOT / "tests" / "fixtures" / "r9" / "voice.mjs"


def _node() -> None:
    import shutil

    if shutil.which("node") is None:
        pytest.skip("node is not installed")


# ---- S12 · the safety list, in Python and in the console ----------------------------------------
def test_the_python_safety_list_is_the_consoles_word_for_word() -> None:
    _node()
    assert run_node(VOICE, "mod.lines") == list(K.SAFETY_LINES)
    assert K.SAFETY_LINES[-2:] == (
        "Your pot may boil over. Check the stove.",
        "I can't see the pot now. Please watch it yourself.",
    )
    assert K.BOIL_OVER in K.SAFETY_LINES and K.LOST_POT in K.SAFETY_LINES
    assert len(set(K.SAFETY_LINES)) == len(K.SAFETY_LINES)


def test_the_boil_over_lines_are_said_with_voice_off_and_a_tip_is_not() -> None:
    _node()
    lines = [K.BOIL_OVER, K.LID_ON, K.LOST_POT, K.EXTRA_WARNING]
    said = run_node(VOICE, "mod.spoken", lines, False)
    assert said == {"said": [K.BOIL_OVER, K.LOST_POT], "answers": [True, False, True, False]}


def test_is_safety_is_word_for_word() -> None:
    assert K.is_safety(K.BOIL_OVER) and K.is_safety("Come down now.")
    assert not K.is_safety(K.BOIL_OVER.lower()) and not K.is_safety(K.BOIL_OVER + " ")
    assert not K.is_safety(None) and not K.is_safety(K.EXTRA_WARNING)


def test_the_kitchen_words_say_extra_warning_only_and_never_control_the_stove() -> None:
    assert K.EXTRA_WARNING == "This is an extra warning only. It is not a fire or gas detector."
    words = " ".join(K.KITCHEN_WORDS).lower()
    for never in ("safe to eat", "is done", "spoiled", "turn off the stove", "switch off the gas"):
        assert never not in words
    js = (STATIC / "console-voice-safety.js").read_text("utf-8")
    assert js.isascii() and "fetch(" not in js and "localStorage" not in js


# ---- S13 · the console hooks: the section's load line, the assets, the local phrases ------------
def test_the_kitchen_pane_loads_the_kitchen_camera_section_which_takes_no_pixels() -> None:
    from r7_fakes_b import COACH_PANES, use_case_modules

    from jarvis.api.console import APP_ASSETS

    pane = (STATIC / "console-coach-kitchen.js").read_text("utf-8")
    assert "const CAMERA = () => import('./console-coach-kitchen-camera.js');" in pane
    assert "CAMERA," in pane.splitlines()[-1]  # exported for the pane's tests
    part = (STATIC / "console-coach-kitchen-camera.js").read_text("utf-8")
    assert part.isascii() and "'/static/console-kitchen-camera.css'" in part
    assert "'The kitchen camera section is not built yet.'" in part  # I0's honest stub (E's)
    for never in ("JarvisVision", "JarvisCamera", "getImageData", "drawImage", "innerHTML"):
        assert never not in part, never  # the kitchen camera is read on the laptop, never here
    assert "console-coach-kitchen-camera.js" in COACH_PANES
    assert "console-coach-kitchen-camera.js" not in {p.name for p in use_case_modules()}
    assert APP_ASSETS["console-coach-kitchen-camera.js"] == "application/javascript"
    assert APP_ASSETS["console-kitchen-camera.css"] == "text/css"


def test_the_kitchen_phrases_are_local_hints_in_the_routers_table_and_next_is_never_a_hint() -> (
    None
):
    import json
    import re

    from jarvis.voice.commands import COMMAND_HINTS, R91_PHRASES

    js = (STATIC / "console-voice-commands.js").read_text("utf-8")
    table = json.loads(re.search(r"/\*PHRASES-BEGIN\*/(.*?)/\*PHRASES-END\*/", js, re.S).group(1))  # type: ignore[union-attr]
    for key, phrases in R91_PHRASES.items():
        assert table[key] == list(phrases), key
        assert all(p in COMMAND_HINTS for p in phrases if " " in p)
    plan = ("check the tiffin", "check the clips", "watch the pot", "stop watching the pot")
    plan += ("next step", "go back a step", "repeat the step")
    assert set(plan) <= set(COMMAND_HINTS)
    assert "next" in R91_PHRASES["kitchen.next"] and "next" not in COMMAND_HINTS
    assert not any("stove" in p or "gas" in p for p in COMMAND_HINTS)  # never the stove
