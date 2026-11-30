# tests/test_r81_review_safety.py
"""R8.1 review, must-fixes 3 and 4 (docs/plans/r8-integration/REVIEW-R81.md): the workout coaches'
safety words, checked on every R8.1 coach at once.

- "Stop if anything hurts." on every exercise coach, before a session and during one (the space
  check is not an exercise: the Workout pane shows the line on every screen, checked here too);
- a recording says it stops at 5 minutes while it records, as the pane's card says before it
  starts (the browser test checks the card for tai chi and dance);
- "Practice, not a clinical test" on the walk and sit-to-stand tests.

The handstand's wall-or-spotter gate, its "Come down now" timing, the partner never tracked or
kept and the meal's pause for another person are held by the builders' tests
(tests/test_r81_g_coaches.py, tests/test_r81_h_coaches.py), upright too
(tests/test_r81_review_aspect.py); the pane saying a pause aloud and showing the body that has
something to keep are tests/browser/test_r81_workout_pane.py::test_review_*.
"""

from __future__ import annotations

from typing import Any

import pytest
from r8_fakes import FIXTURES, STATIC, run_node

CARE = FIXTURES / "tests_sequences.mjs"
STRENGTH = FIXTURES / "strength_sequences.mjs"
FLOW = FIXTURES / "flow_sequences.mjs"
DYNAMIC = FIXTURES / "dynamic_sequences.mjs"
HURTS = "Stop if anything hurts."
EXERCISES = (
    "reps", "warmup", "band", "form", "plank", "yoga", "balance", "pilates", "taichi", "dance",
    "boxing", "agility", "jump", "handstand", "kettlebell", "partner", "walk", "sitstand", "meal",
)  # fmt: skip
SESSIONS: list[tuple[str, Any, str, dict[str, Any]]] = [
    ("reps", STRENGTH, "repsSession", {"reps": 3}),
    ("warmup", STRENGTH, "warmupSession", {"moves": [["squat", 2]]}),
    ("band", STRENGTH, "bandSession", {"reps": 3}),
    ("form", STRENGTH, "formSession", {"faults": ["", "depth"]}),
    ("plank", STRENGTH, "plankSession", {"hold": 8}),
    ("yoga", FLOW, "yogaSession", {"poses": ["tree"], "hold": 4}),
    ("balance", FLOW, "balanceSession", {"holds": [[1, 6]], "seconds": 8}),
    ("pilates", FLOW, "pilatesSession", {"steps": ["hundred", "roll_up"]}),
    ("taichi", FLOW, "taichiSession", {"mode": "record"}),
    ("dance", FLOW, "danceSession", {"mode": "record", "seconds": 6}),
    ("boxing", DYNAMIC, "boxingSession", {"punches": 4}),
    ("agility", DYNAMIC, "agilityRun", {"runs": 1}),
    ("jump", DYNAMIC, "jumpSession", {"heights": [0.2]}),
    ("handstand", DYNAMIC, "handstandSession", {"holds": [5], "setup": {"support": "wall"}}),
    ("kettlebell", DYNAMIC, "kettlebellSession", {"swings": 3}),
    ("partner", CARE, "partnerSession", {"stretches": [{"joint": "hip", "peak": 60, "hold": 5}]}),
    ("walk", CARE, "walkSession", {"seed": 2}),
    ("sitstand", CARE, "sitStandSession", {"seed": 2, "seconds": 40}),
    ("meal", CARE, "mealSession", {"minutes": 2}),
]


def _texts(view: list[dict[str, Any]]) -> list[str]:
    return [str(w.get("text", w.get("why", ""))) for w in view]


@pytest.mark.parametrize("name", EXERCISES)
def test_review_every_r81_coach_says_stop_if_it_hurts_before_a_session(name: str) -> None:
    out = run_node(CARE, "mod.emptySummary", f"console-coach-{name}.js")
    assert out["tally"] is None
    assert HURTS in _texts(out["view"]), (name, out["view"])


@pytest.mark.parametrize(("name", "seq", "call", "o"), SESSIONS, ids=[s[0] for s in SESSIONS])
def test_review_every_r81_coach_says_stop_if_it_hurts_during_a_session(
    name: str, seq: Any, call: str, o: dict[str, Any]
) -> None:
    out = run_node(seq, f"mod.{call}", o)
    assert HURTS in _texts(out["view"]), (name, out["view"])


def test_review_the_pane_shows_stop_if_it_hurts_on_every_screen() -> None:
    js = (STATIC / "console-coach-workout.js").read_text(encoding="utf-8")
    assert "hurts: 'Stop if anything hurts.'" in js
    assert (
        js.count("safeEl(WORDS.handstand)") == 2
    )  # the picker and a session (the space check's too)


@pytest.mark.parametrize("fn", ["tai-chi", "dance"])
def test_review_a_recording_says_it_stops_at_5_minutes_while_it_records(fn: str) -> None:
    call, o = ("taichiSession", {}) if fn == "tai-chi" else ("danceSession", {"seconds": 6})
    out = run_node(FLOW, f"mod.{call}", {**o, "mode": "record"})
    assert any("It stops at 5 minutes." in t for t in _texts(out["view"])), out["view"]
    js = (STATIC / "console-coach-workout.js").read_text(encoding="utf-8")
    assert "routineLimit: 'A recording stops at 5 minutes." in js  # the card, before recording


@pytest.mark.parametrize(
    ("name", "call"), [("walk", "walkSession"), ("sitstand", "sitStandSession")]
)
def test_review_the_two_tests_say_practice_not_a_clinical_test(name: str, call: str) -> None:
    out = run_node(CARE, "mod.emptySummary", f"console-coach-{name}.js")
    assert "Practice, not a clinical test." in _texts(out["view"])
