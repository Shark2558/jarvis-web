# tests/test_r8_review_aspect.py
"""R8 review, must-fix 6: every R8 module that computes angles or lengths uses each Result's
`aspect` (the frame's width / height; the I1 join's contract line for S1, S2, S20). The points are
0..1 of EACH side, so on a 16:9 webcam an x step is 16/9 times longer than the same y step; a coach
that mixes x and y without the aspect measures a different hand or body than the one in view.

The webcam coaches (breath, the reaction game, hand rehab, reach-and-grasp) did not pass it; the
home rules (posture, seated, bp-posture) already did. Each test runs the SAME synthetic scene
through a square frame and a 16:9 frame (D's fixture, `withAspect`: x squeezed, `aspect` set) and
asks for the same result. Water compares boxes one axis at a time, so it needs no aspect (checked).
"""

from __future__ import annotations

from typing import Any

import pytest
from r8_fakes import FIXTURES, STATIC, run_node

SEQ = FIXTURES / "desk_sequences.mjs"
WIDE = 16 / 9


def node(call: str, *args: Any) -> Any:
    return run_node(SEQ, f"mod.{call}", *args)


def test_review_the_breath_coach_measures_the_same_torso_in_a_wide_frame() -> None:
    square, wide = node("breathTorso", 1), node("breathTorso", WIDE)
    assert square > 0.05
    assert wide == pytest.approx(square, rel=1e-9)


def test_review_the_reaction_game_touches_within_the_true_radius() -> None:
    # every point of the hand 0.07 of the frame's width right of the lit circle (radius 0.08):
    # in a square frame that is inside; through a 16:9 frame it is 0.124 of its height: outside
    assert node("reactionNear", 1, 0.07)["hits"] == 1
    assert node("reactionNear", WIDE, 0.07)["hits"] == 0
    assert node("reactionNear", WIDE, 0.04)["hits"] == 1  # 0.071 of its height: inside


@pytest.mark.parametrize("exercise", ["open_close", "finger_tap", "thumb_to_finger"])
def test_review_hand_rehab_counts_and_ranges_the_same_in_a_wide_frame(exercise: str) -> None:
    o = {"exercise": exercise, "reps": 10, "noise": 0.0}
    square = node("rehabSession", o)["tally"]
    wide = node("withAspect", WIDE, "rehabSession", o)["tally"]
    assert square["reps"] == wide["reps"] == 10, (exercise, square, wide)
    # before the fix: 116.8 against 131.5 degrees (open-close), past row 268's 10 degrees
    assert wide["range_deg"] == pytest.approx(square["range_deg"], abs=1), (square, wide)


def test_review_reach_and_grasp_times_the_same_in_a_wide_frame() -> None:
    o = {"seed": 31, "noise": 0.0, "delays": [0.4] * 8, "moves": [0.9] * 8}
    square = node("reachSession", o)
    wide = node("withAspect", WIDE, "reachSession", o)
    assert square["trials"] and len(wide["trials"]) == len(square["trials"])
    for a, b in zip(square["trials"], wide["trials"], strict=True):
        assert (a is None) == (b is None)
        if a is not None:
            assert abs(a - b) <= 3, (square["trials"], wide["trials"])  # before: up to 24 ms
    assert wide["tally"]["score"] == square["tally"]["score"]


@pytest.mark.parametrize(
    "name",
    [
        "console-coach-breath.js",
        "console-coach-reaction.js",
        "console-coach-handrehab.js",
        "console-coach-reach.js",
    ],
)
def test_review_each_webcam_coach_reads_the_results_aspect(name: str) -> None:
    js = (STATIC / name).read_text(encoding="utf-8")
    assert "aspect" in js, name
