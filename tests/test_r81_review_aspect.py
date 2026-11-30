# tests/test_r81_review_aspect.py
"""R8.1 review, must-fix 1 (docs/plans/r8-integration/REVIEW-R81.md): every R8.1 coach uses each
Result's `aspect` (the frame's width / height; S20). The engine's points are 0..1 of EACH side, so
on the tripod phone standing upright (about 9 / 16) an x step is only 0.56 of the same y step; a
coach that mixes x and y without the aspect measures another body than the one in view (a 45 degree
limb reads about 29 degrees): squat depth, form rules, holds, swings, ranges and gates misjudge.

Each test runs the SAME synthetic scene through a square frame and an upright phone's frame
(`withAspect`, tests/fixtures/r8/aspect.mjs: every x spread about the centre by 1 / k, z and the
objects' boxes and the agility marks too, and `aspect` k on each Result) and asks for the same
tally. The shared geometry's new `scaled(points, aspect)` is held to its contract here too.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from r8_fakes import FIXTURES, STATIC, run_node

UPRIGHT = 9 / 16
STRENGTH = FIXTURES / "strength_sequences.mjs"
FLOW = FIXTURES / "flow_sequences.mjs"
DYNAMIC = FIXTURES / "dynamic_sequences.mjs"
CARE = FIXTURES / "tests_sequences.mjs"
TIMES = ("started_at", "ended_at")
R81_MODULES = (
    "reps", "warmup", "band", "form", "plank", "space", "yoga", "balance", "pilates", "taichi",
    "dance", "boxing", "agility", "jump", "handstand", "kettlebell", "partner", "walk", "sitstand",
    "meal",
)  # fmt: skip


def both(seq: Path, name: str, o: dict[str, Any]) -> tuple[Any, Any]:
    """The scenario through a square frame, then through an upright phone's frame."""
    square = run_node(seq, f"mod.{name}", o)
    upright = run_node(seq, "mod.withAspect", UPRIGHT, name, o)
    return square, upright


def same_tally(a: dict[str, Any] | None, b: dict[str, Any] | None, *, tol: float = 0.0) -> None:
    assert (a is None) == (b is None), (a, b)
    if a is None or b is None:
        return
    assert set(a) == set(b), (a, b)
    for k, v in a.items():
        if k in TIMES:
            continue
        w = b[k]
        if isinstance(v, float) or isinstance(w, float):
            assert w == pytest.approx(v, abs=tol), (k, a, b)
        else:
            assert w == v, (k, a, b)


# ---- the shared geometry ---------------------------------------------------------------------
def test_review_scaled_puts_points_in_the_frames_height_units() -> None:
    pts = [{"x": 0.2, "y": 0.4, "z": -0.1, "visibility": 0.9}, None, {"x": 0.5, "y": 0.5}]
    got = run_node("console-coach-geom.js", "mod.scaled", pts, UPRIGHT)
    want = {"x": 0.2 * UPRIGHT, "y": 0.4, "z": -0.1 * UPRIGHT, "visibility": 0.9}
    assert got[0] == pytest.approx(want)
    assert got[1] is None and got[2] == pytest.approx({"x": 0.5 * UPRIGHT, "y": 0.5})
    # out of range or missing: unchanged (1), like aspectOf; a new array either way
    assert run_node("console-coach-geom.js", "mod.scaled", pts, 99) == pts
    assert run_node("console-coach-geom.js", "mod.scaled", None, UPRIGHT) == []


@pytest.mark.parametrize("name", R81_MODULES)
def test_review_each_r81_coach_reads_the_results_aspect(name: str) -> None:
    js = (STATIC / f"console-coach-{name}.js").read_text(encoding="utf-8")
    assert "aspectOf(" in js, name


# ---- builder E: strength and form ------------------------------------------------------------
@pytest.mark.parametrize("exercise", ["squat", "lunge", "push_up", "curl", "shoulder_press"])
def test_review_reps_and_tempo_are_the_same_upright(exercise: str) -> None:
    sq, up = both(STRENGTH, "repsSession", {"exercise": exercise, "reps": 10, "seed": 3})
    assert sq["tally"]["reps"] == sq["truth"]["reps"]
    same_tally(sq["tally"], up["tally"], tol=0.05)


@pytest.mark.parametrize(
    "o",
    [
        {"exercise": "squat", "faults": ["", "depth", "back", "", "depth", ""]},
        {"exercise": "squat", "front": True, "faults": ["", "knees_in", "", "knees_in"]},
        {"exercise": "push_up", "faults": ["", "hips", "depth", "", "hips"]},
        {"exercise": "push_up", "front": True, "faults": ["", "elbows", "", "elbows"]},
    ],
)
def test_review_the_form_rules_fire_the_same_upright(o: dict[str, Any]) -> None:
    sq, up = both(STRENGTH, "formSession", o)
    assert sq["log"] == sq["truth"]
    assert up["log"] == sq["log"]
    same_tally(sq["tally"], up["tally"])


def test_review_the_warm_up_ticks_the_same_upright() -> None:
    moves = [["reach", 5], ["knees", 10], ["squat", 5], ["bend", 6], ["hinge", 5], ["jack", 10]]
    sq, up = both(STRENGTH, "warmupSession", {"moves": moves})
    assert all(sq["done"][m] == n for m, n in moves), sq["done"]
    assert up["done"] == sq["done"]


def test_review_band_reps_are_the_same_upright() -> None:
    sq, up = both(STRENGTH, "bandSession", {"reps": 10})
    assert sq["tally"]["reps"] == 10
    same_tally(sq["tally"], up["tally"])


def test_review_the_plank_flags_the_same_upright() -> None:
    o = {"hold": 30, "faults": [[5, 9, "sag"], [15, 19, "pike"], [22, 26, "sag"]]}
    sq, up = both(STRENGTH, "plankSession", o)
    assert (sq["tally"]["sags"], sq["tally"]["pikes"]) == (2, 1)
    same_tally(sq["tally"], up["tally"], tol=0.1)


def test_review_the_space_check_sees_the_same_space_upright() -> None:
    # a chair at the edge of his space (his width plus half his height each side): in it in a square
    # frame, so in it through the upright frame too. Before: the space shrank to 0.56 of its width
    # upright and the phone said "Clear" with the chair there
    chair = {"label": "chair", "score": 0.9, "box": {"x": 0.07, "y": 0.6, "w": 0.06, "h": 0.3}}
    sq, up = both(STRENGTH, "spaceCheck", {"things": [chair]})
    assert sq["view"][0] == {"kind": "tip", "text": "Not clear: move the chair."}
    assert up["view"] == sq["view"]


# ---- builder F: flow and balance -------------------------------------------------------------
def test_review_yoga_finds_and_times_the_same_poses_upright() -> None:
    poses = ["tree", "warrior_ii", "triangle", "chair", "downward_dog", "bridge"]
    sq, up = both(FLOW, "yogaSession", {"poses": poses, "hold": 6})
    assert sq["tally"] is not None
    assert [m["got"] for m in sq["matched"]] == poses
    assert [m["got"] for m in up["matched"]] == poses
    same_tally(sq["tally"], up["tally"], tol=0.2)


@pytest.mark.parametrize("front", [False, True])
def test_review_balance_holds_and_sway_are_the_same_upright(front: bool) -> None:
    sq, up = both(FLOW, "balanceSession", {"front": front, "sway": 3})
    assert sq["tally"] is not None
    same_tally(sq["tally"], up["tally"], tol=0.11)
    assert abs(up["tally"]["sway"] - sq["tally"]["sway"]) <= 1


def test_review_pilates_steps_are_the_same_upright() -> None:
    sq, up = both(FLOW, "pilatesSession", {})
    assert sq["tally"]["done"] == 8
    same_tally(sq["tally"], up["tally"])


@pytest.mark.parametrize("fn", ["tai-chi", "dance"])
def test_review_a_recording_made_square_is_followed_upright(fn: str) -> None:
    # the recording keeps true angles, so the phone may stand either way when he records and follows
    rec, fol = {"seed": 2}, {"seed": 3}
    _, square = run_node(FLOW, "mod.recordThenFollowAt", fn, rec, fol, 1, 1)
    _, mixed = run_node(FLOW, "mod.recordThenFollowAt", fn, rec, fol, 1, UPRIGHT)
    _, upright = run_node(FLOW, "mod.recordThenFollowAt", fn, rec, fol, UPRIGHT, UPRIGHT)
    assert square["tally"] is not None
    for other in (mixed, upright):
        same_tally(square["tally"], other["tally"])


# ---- builder G: dynamic ----------------------------------------------------------------------
def test_review_jumps_and_landings_are_the_same_upright() -> None:
    o = {"heights": [0.2, 0.3, 0.25, 0.35], "landings": ["soft", "stiff", "in", "soft"]}
    sq, up = both(DYNAMIC, "jumpSession", o)
    assert sq["tally"]["jumps"] == 4
    same_tally(sq["tally"], up["tally"], tol=0.1)


def test_review_punch_types_are_the_same_upright() -> None:
    sq, up = both(DYNAMIC, "boxingSession", {"punches": 30, "seed": 2})
    assert sq["tally"]["punches"] >= 29
    same_tally(sq["tally"], up["tally"])


def test_review_agility_gates_are_round_upright() -> None:
    # marks the upright picture holds: the same gates (a circle of his radius in the frame's height)
    marks = [{"x": 0.36, "y": 0.88}, {"x": 0.5, "y": 0.72}, {"x": 0.64, "y": 0.88}]
    sq, up = both(DYNAMIC, "agilityRun", {"marks": marks, "runs": 2})
    assert sq["tally"]["splits"] == 4
    assert len(up["measured"]) == len(sq["measured"])
    for a, b in zip(sq["measured"], up["measured"], strict=True):
        assert b == pytest.approx(a, abs=0.02)


@pytest.mark.parametrize("amount, drifts", [(0.25, 1), (0.12, 0)])
def test_review_handstand_drift_is_the_same_upright(amount: float, drifts: int) -> None:
    # past the limit "Come down now" at the same moment; a smaller drift only warns, upright too
    drift = {"hold": 0, "at": 4, "amount": amount}
    o = {"holds": [12], "setup": {"support": "wall"}, "drift": drift}
    sq, up = both(DYNAMIC, "handstandSession", o)
    assert sq["drifts"] == drifts
    assert up["drifts"] == sq["drifts"]
    if drifts:
        assert up["overAt"] == pytest.approx(sq["overAt"], abs=0.11)
    same_tally(sq["tally"], up["tally"], tol=0.11)


def test_review_kettlebell_hinges_are_the_same_upright() -> None:
    sq, up = both(DYNAMIC, "kettlebellSession", {"swings": 20, "squats": [3, 8, 14]})
    assert sq["styles"] == sq["truth"]
    assert up["styles"] == sq["styles"]
    same_tally(sq["tally"], up["tally"])


# ---- builder H: partner, tests and meals -----------------------------------------------------
def test_review_partner_stretch_ranges_are_the_same_upright() -> None:
    stretches = [
        {"joint": "hip", "peak": 72, "hold": 15},
        {"joint": "knee", "peak": 118, "hold": 10},
        {"joint": "shoulder", "peak": 150, "hold": 12},
    ]
    sq, up = both(CARE, "partnerSession", {"seed": 2, "partner": "still", "stretches": stretches})
    assert sq["tally"] is not None and sq["tally"]["stretches"] == 3
    same_tally(sq["tally"], up["tally"], tol=0.11)
    assert up["partnerHoldsNumbers"] is False


@pytest.mark.parametrize("view", ["side", "end"])
def test_review_walk_laps_are_the_same_upright(view: str) -> None:
    sq, up = both(CARE, "walkSession", {"seed": 4, "view": view, "xa": 0.35, "xb": 0.65})
    assert sq["tally"]["laps"] == sq["truth"]["laps"]
    same_tally(sq["tally"], up["tally"])


def test_review_sit_to_stand_is_timed_the_same_upright() -> None:
    sq, up = both(CARE, "sitStandSession", {"seed": 3})
    assert sq["tally"]["in_30s"] > 0
    same_tally(sq["tally"], up["tally"], tol=0.05)


def test_review_meal_bites_are_the_same_upright() -> None:
    sq, up = both(CARE, "mealSession", {"seed": 2, "minutes": 6})
    assert sq["tally"]["bites"] == sq["truth"]["bites"]
    same_tally(sq["tally"], up["tally"], tol=0.1)
