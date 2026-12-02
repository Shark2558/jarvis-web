# tests/test_r10_b_sleep.py -- R10 builder B, row 264 (docs/plans/r10-care.md v10.0.1 sections 2,
# 4.6, D8, 6.2; ROWS.md): the sleep-study camera set-up check (console-coach-sleepcam.js through the
# REAL port core, on made-up rooms drawn in tests/fixtures/r10/sleep.mjs, the cell means by the REAL
# measure arithmetic). Usable when the bed's box is at least 3 % from every edge, a lying person's
# head, hips and ankles are inside the photo (from the pane's own pose run: nobody lying there, the
# bed alone is judged and the card says so), light >= 0.25 and sharpness >= 0.1 by day, the night
# photo's bed differs from the room by Delta E >= 6 (a grey infrared picture counts), and at most 2
# of the 9 cells changed by Delta E > 4 in 10 s. Each reason names its fix; retakes are counted;
# never a picture, a box or a point is kept. S1's contract line: sleep-setup's tasks are objects,
# quality and measure (pose is the pane's own run, handed over in `setup.person`: a use case asking
# for pose has no state with nobody in view).
from __future__ import annotations

from typing import Any

import pytest
from r7_fakes_b import use_case_problems
from r10_fakes import FIXTURES, STATIC, run_node

from jarvis.coach.care import setups
from jarvis.coach.care import words as W
from jarvis.coach.usecases import BY_ID, parse_tally

FILE = "console-coach-sleepcam.js"
SLEEP = FIXTURES / "sleep.mjs"
KEYS = {"started_at", "ended_at", "usable", "reasons", "retakes", "night"}


def _scene(seed: int, fault: str = "", fixed: bool = False) -> Any:
    return run_node(SLEEP, "sleep.scene", seed, fault, fixed)


def _drive(steps: list[dict[str, Any]]) -> Any:
    o = {"file": FILE, "id": "sleep-setup", "steps": steps}
    return run_node(FIXTURES / "rooms.mjs", "rooms.drive", o)


def _steps(sc: Any, shots: list[str] | None = None) -> list[dict[str, Any]]:
    return run_node(SLEEP, "sleep.steps", sc, shots)


def _texts(got: Any) -> list[str]:
    return [str(w.get("text")) for w in got["view"] if w.get("text")]


def _usable_seed(start: int = 1800) -> int:
    for seed in range(start, start + 60):
        if not _scene(seed)["nobody"]:
            return seed
    raise AssertionError("no scene with a person lying there")


def test_the_registry_runs_objects_quality_and_measure_and_the_module_says_so() -> None:
    use = BY_ID["sleep-setup"]
    assert use.tasks == ("objects", "quality", "measure") and use.module == FILE
    text = (STATIC / FILE).read_text("utf-8")
    assert use_case_problems(text) == [] and text.isascii() and len(text.splitlines()) < 800
    nothing = _drive([])
    assert nothing["tally"] is None and nothing["view"] == [{"kind": "tip", "text": W.CLINIC_FIRST}]


def test_a_usable_set_up_is_called_usable_with_the_clinics_line_and_keeps_labels_only() -> None:
    sc = _scene(_usable_seed())
    got = _drive(_steps(sc))
    t = got["tally"]
    assert t is not None and t["usable"] is True and t["reasons"] == [] and t["night"] is True
    assert t["retakes"] == 0 and set(t) == KEYS and parse_tally("sleep-setup", t) is not None
    texts = _texts(got)
    assert setups.USABLE in texts and texts[-1] == W.CLINIC_FIRST
    assert "box" not in str(t) and "x" not in t


@pytest.mark.parametrize("fault", list(setups.SLEEP_FIX))
def test_each_single_fault_is_called_unusable_with_its_own_fix(fault: str) -> None:
    for seed in range(1810, 1830):
        sc = _scene(seed, fault)
        if fault == "person_out" and sc["nobody"]:
            continue
        got = _drive(_steps(sc))
        t = got["tally"]
        assert t is not None and t["usable"] is False and fault in t["reasons"], (seed, t)
        assert setups.SLEEP_FIX[fault] in _texts(got)
        return
    raise AssertionError(f"no scene for {fault}")


def test_nobody_lying_there_judges_the_bed_alone_and_says_so() -> None:
    for seed in range(1840, 1900):
        sc = _scene(seed)
        if sc["nobody"]:
            got = _drive(_steps(sc))
            assert got["tally"]["usable"] is True and setups.NOBODY in _texts(got)
            return
    raise AssertionError("no scene with nobody lying there")


def test_no_verdict_before_both_day_photos_and_a_skipped_night_is_never_usable() -> None:
    sc = _scene(_usable_seed())
    assert _drive(_steps(sc, ["day"]))["tally"] is None
    assert setups.TAKE_DAY2 in _texts(_drive(_steps(sc, ["day"])))
    no_night = _drive(
        [
            *_steps(sc, ["day", "day2"]),
            {
                "tasks": ["quality"],
                "photo": sc["photos"]["night"],
                "setup": {"shot": "night", "skip": True},
            },
        ]
    )
    t = no_night["tally"]
    assert t is not None and t["night"] is False and t["usable"] is False
    assert t["reasons"] == ["night_unseen"] and setups.NIGHT_MISSING in _texts(no_night)


def test_a_guided_retake_fixes_a_single_fault_and_is_counted() -> None:
    got = run_node(SLEEP, "sleep.run", {"split": "tuning", "n": 20, "retake": True})
    faulty = [g for g in got if g["fault"]]
    assert faulty and all(g["tally"]["usable"] for g in faulty), [g["tally"] for g in faulty]
    assert all(g["tally"]["retakes"] == len(g["retake"]) for g in faulty)
    assert all(g["before"] is not None and not g["before"]["usable"] for g in faulty)


def test_the_server_twin_says_the_same_words_and_refuses_a_verdict_without_its_night() -> None:
    t = {
        "started_at": 1,
        "ended_at": 60,
        "usable": False,
        "reasons": ["bed_left", "dark"],
        "retakes": 1,
        "night": True,
    }
    assert setups.sleep_lines(t) == (
        setups.NOT_USABLE.format(n=2, things="things"),
        setups.SLEEP_FIX["bed_left"],
        setups.SLEEP_FIX["dark"],
        W.CLINIC_FIRST,
    )
    assert setups.sleep_refusal(t) is None
    assert (
        setups.sleep_refusal({**t, "usable": True, "reasons": [], "night": False})
        == setups.NIGHT_FIRST
    )
    assert setups.sleep_refusal({**t, "night": False}) == setups.NIGHT_FIRST
    said = [
        *setups.SLEEP_FIX.values(),
        setups.USABLE,
        setups.NOBODY,
        setups.TAKE_DAY,
        setups.TAKE_DAY2,
        setups.TAKE_NIGHT,
        setups.NIGHT_MISSING,
        setups.NIGHT_FIRST,
        setups.MEASURING,
        setups.NOT_USABLE.format(n=1, things="thing"),
    ]
    assert W.scan(said) == [] and set(setups.SLEEP_FIX) == {
        "no_bed",
        "bed_left",
        "bed_right",
        "bed_top",
        "bed_bottom",
        "person_out",
        "dark",
        "night_unseen",
        "moved",
        "blurred",
    }
