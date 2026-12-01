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
