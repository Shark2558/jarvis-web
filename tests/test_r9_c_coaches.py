# tests/test_r9_c_coaches.py -- R9 builder C: the measure coaches (docs/plans/r9-kitchen.md v9.0.1
# section 2.1 rows 250, 252, 256, 258, 255; 4.6; ROWS.md). Each row's acceptance test on synthetic
# photos only (tests/fixtures/r9/measures.mjs draws them from numbers), through the REAL port core
# (console-vision.js in a vm), the REAL measure body and the REAL use-case module: fill level,
# ripeness, trim yield and browning. The seal's guided paper test is a PURE module
# (console-coach-gasket.js). Every tally fits its jarvis.coach.usecases model (one that doesn't is
# dropped), every view holds only the fixed widget kinds, every word passes the kitchen's
# not-medical scan, and each module passes the use-case guard (the seal: the pure guard).
from __future__ import annotations

import math
from collections.abc import Iterable
from typing import Any

import pytest
from r7_fakes_b import pure_problems, use_case_problems
from r7_jsguard import tokens
from r9_fakes import FIXTURES, STATIC, run_node

from jarvis.coach.usecases import BY_ID, VIEW_KINDS, parse_tally
from jarvis.meals import words

MEASURES = FIXTURES / "measures.mjs"
STILL = FIXTURES / "still.mjs"
COACHES = {
    "fill": "console-coach-fill.js",
    "ripeness": "console-coach-ripe.js",
    "trim": "console-coach-trim.js",
    "browning": "console-coach-browning.js",
}
GASKET = "console-coach-gasket.js"
FRUIT_BOX = {"x": 0.05, "y": 0.1, "w": 0.6, "h": 0.8}
PAPER_BOX = {"x": 0.75, "y": 0.15, "w": 0.2, "h": 0.7}
BOARD_BOX = {"x": 0.08, "y": 0.08, "w": 0.84, "h": 0.84}
CUT_BOX = {"x": 0.1, "y": 0.2, "w": 0.5, "h": 0.6}
BOTTLE_BOX = {"x": 0.3, "y": 0.1, "w": 0.4, "h": 0.8}
BOTTLE = {"slot": 3, "ml": 750, "empty": 0.0, "full": 0.9}
# synthetic skin colours per fruit and stage (sRGB), drawn here, never photographed
SKIN = {
    "banana": {"unripe": [86, 140, 52], "ripe": [228, 200, 60]},
    "mango": {"unripe": [95, 145, 60], "ripe": [240, 165, 45]},
    "tomato": {"unripe": [120, 165, 80], "ripe": [205, 45, 35]},
    "papaya": {"unripe": [70, 130, 60], "ripe": [245, 165, 40]},
    "guava": {"unripe": [80, 140, 60], "ripe": [220, 215, 110]},
}
VIEWS: list[list[dict[str, Any]]] = []


def _run(
    use: str, steps: list[dict[str, Any]], tasks: list[str] | None = None
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = run_node(MEASURES, "mod.stillRun", {
        "use": use, "file": COACHES[use], "tasks": tasks or list(BY_ID[use].tasks), "steps": steps,
    })  # fmt: skip
    for step in out:
        assert step["errors"] == [], step["errors"]
        _plain_view(step["view"])
        VIEWS.append(step["view"])
    return out


def _texts(view: Iterable[dict[str, Any]]) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


def _plain_view(view: list[dict[str, Any]]) -> None:
    assert view and len(view) <= 8
    assert {w["kind"] for w in view} <= set(VIEW_KINDS)
    assert words.scan(_texts(view)) == []


def _fits(use: str, tally: dict[str, Any] | None) -> dict[str, Any]:
    assert tally is not None, use
    assert parse_tally(use, tally) is not None, (use, tally)  # never dropped: it fits its model
    return tally


def _says(view: list[dict[str, Any]], text: str) -> bool:
    return any(text in t for t in _texts(view))


def _gasket(name: str, *args: Any) -> Any:
    return run_node(MEASURES, "mod.gasket", name, *args)


# ---- every coach ---------------------------------------------------------------------------------
def test_each_coach_registers_its_registry_id_and_tasks_and_waits_for_a_photo() -> None:
    got = run_node(STILL, "mod.registered", list(COACHES.values()))
    assert [g["id"] for g in got] == list(COACHES)
    for g in got:
        use = BY_ID[g["id"]]
        assert tuple(g["tasks"]) == use.tasks and use.module == g["file"], g["id"]
        assert g["tally"] is None  # a Result of a task it never asked for counts nothing
        _plain_view(g["view"])
        assert not _says(g["view"], "not built")


def test_the_guard_holds_each_coach_and_the_seal_is_pure() -> None:
    for name in COACHES.values():
        assert use_case_problems((STATIC / name).read_text(encoding="utf-8")) == [], name
    assert pure_problems((STATIC / GASKET).read_text(encoding="utf-8")) == []
    for name in (*COACHES.values(), GASKET):
        js = (STATIC / name).read_text(encoding="utf-8")
        assert js.isascii() and len(js.splitlines()) <= 800, name
        strings = [t.text for t in tokens(js) if t.kind in ("str", "tmpl")]
        assert words.scan(strings) == [], name


# ---- row 250: fill level -------------------------------------------------------------------------
def _fill(level: float, **photo: Any) -> dict[str, Any]:
    setup = {"mode": "level", "box": BOTTLE_BOX, "container": BOTTLE, **photo.pop("setup", {})}
    return {"photo": {"kind": "bottle", "level": level, **photo}, "setup": setup}


def test_a_reading_is_the_ml_between_the_two_lines_within_10_percent_of_the_size() -> None:
    levels = [0.09, 0.27, 0.45, 0.63, 0.81, 0.9]
    got = _run(
        "fill", [_fill(lv, tilt=t) for lv, t in zip(levels, (0, 5, -5, 0, 8, 0), strict=True)]
    )
    for lv, step in zip(levels, got, strict=True):
        tally = _fits("fill", step["tally"])
        truth = min(1.0, lv / 0.9) * 750
        assert abs(tally["ml"] - truth) <= 75, (lv, tally)  # 10 % of the container's size
        assert tally["container"] == 3 and tally["refused"] is False
        assert (
            tally["logged"] is False and tally["corrected"] is False
        )  # his Confirm and typing are the pane's
        assert tally["level"] == round(100 * tally["ml"] / 750)
        assert _says(step["view"], f"About {round(tally['ml'])} ml of 750 ml")


@pytest.mark.parametrize(
    ("photo", "why"),
    [
        ({"dim": 0.3}, "too dark"),
        ({"blur": 5}, "blurred"),
        ({"tilt": 22}, "line"),
        ({"tilt": -22}, "line"),
    ],
)  # fmt: skip
def test_a_dark_blurred_or_tilted_photo_says_it_cant_read_the_level(
    photo: dict[str, Any], why: str
) -> None:
    (step,) = _run("fill", [_fill(0.5, **photo)])
    view = step["view"]
    assert view[0] == {"kind": "line", "text": words.CANT_READ_LEVEL}  # never a guess
    assert _says(view, why) and _says(view, "what you type wins")
    tally = _fits("fill", step["tally"])
    assert tally["refused"] is True and tally["ml"] == 0 and tally["level"] == 0


def test_a_container_not_set_up_asks_for_it_and_counts_nothing() -> None:
    (step,) = _run("fill", [{"photo": {"kind": "bottle", "level": 0.5},
                             "setup": {"mode": "level", "box": BOTTLE_BOX}}])  # fmt: skip
    assert step["tally"] is None and _says(step["view"], "Set this container up first")


def test_the_drink_since_the_last_reading_is_offered_for_the_water_count() -> None:
    first, second = _run("fill", [_fill(0.9), _fill(0.54, setup={"last": {"ml": 750}})])
    assert first["tally"]["ml"] >= 700 and not _says(first["view"], "gone")
    (line,) = [t for t in _texts(second["view"]) if "gone since the last reading" in t]
    gone = int(line.split(" ml gone")[0])
    assert gone == 750 - second["tally"]["ml"] and abs(gone - 300) <= 75  # 10 % of the size
    assert line.endswith("about 1 glass for your water count.")
    (fuller,) = _run("fill", [_fill(0.9, setup={"last": {"ml": 300}})])
    assert _says(fuller["view"], "nothing is added to your water count")


# ---- row 252: ripeness ---------------------------------------------------------------------------
def _ripe(fruit: str, rgb: list[int], spots: float, **over: Any) -> dict[str, Any]:
    setup = {
        "mode": "bands",
        "box": FRUIT_BOX,
        "fruit": fruit,
        "white_box": PAPER_BOX,
        **over.pop("setup", {}),
    }
    return {"photo": {"kind": "fruit", "rgb": rgb, "spots": spots, **over}, "setup": setup}


@pytest.mark.parametrize("fruit", list(SKIN))
def test_each_fruits_stage_comes_from_its_colour_and_its_spots(fruit: str) -> None:
    skin = SKIN[fruit]
    cases = [("unripe", skin["unripe"], 0.0), ("ripe", skin["ripe"], 0.02),
             ("very_ripe", skin["ripe"], 0.2)]  # fmt: skip
    got = _run("ripeness", [_ripe(fruit, rgb, s, warm=0.1) for _, rgb, s in cases])
    for (stage, _, _), step in zip(cases, got, strict=True):
        tally = _fits("ripeness", step["tally"])
        assert (tally["fruit"], tally["stage"]) == (fruit, stage), (fruit, tally)
        assert tally["white_ref"] is True
        assert _says(step["view"], words.COLOUR_ONLY)
    assert _says(got[2]["view"], "eat soon") and _says(got[2]["view"], words.IN_DOUBT)
    assert not _says(got[0]["view"], "eat soon")


def test_the_dark_spot_share_is_within_five_points() -> None:
    got = _run("ripeness", [_ripe("banana", SKIN["banana"]["ripe"], s, seed=i)
                            for i, s in enumerate((0.03, 0.12, 0.25, 0.4))])  # fmt: skip
    for step in got:
        tally = _fits("ripeness", step["tally"])
        assert abs(tally["spots"] - 100 * step["truth"]["spots"]) <= 5, (tally, step["truth"])


def test_a_fruit_mostly_dark_is_past_ripe_and_says_if_in_doubt_throw_it_out() -> None:
    (step,) = _run("ripeness", [_ripe("banana", SKIN["banana"]["ripe"], 0.6)])
    assert _fits("ripeness", step["tally"])["stage"] == "very_ripe"
    assert _says(step["view"], words.IN_DOUBT) and _says(step["view"], "5 of 5")


def test_without_a_white_reference_the_colours_are_about() -> None:
    (step,) = _run(
        "ripeness", [_ripe("mango", SKIN["mango"]["ripe"], 0.0, setup={"white_box": None})]
    )
    tally = _fits("ripeness", step["tally"])
    assert tally["white_ref"] is False and tally["stage"] == "ripe"
    assert _says(step["view"], "about")


@pytest.mark.parametrize(
    ("over", "said"),
    [
        ({"setup": {"fruit": "apple"}}, "Pick the fruit"),
        ({"setup": {"box": PAPER_BOX, "white_box": None}}, "I can't see the fruit"),
        ({"dim": 0.3}, "too dark"),
    ],
)  # fmt: skip
def test_no_fruit_an_unknown_fruit_or_a_dark_photo_keeps_nothing(
    over: dict[str, Any], said: str
) -> None:
    (step,) = _run("ripeness", [_ripe("papaya", SKIN["papaya"]["ripe"], 0.0, **over)])
    assert step["tally"] is None and _says(step["view"], said)


# ---- row 256: trim yield -------------------------------------------------------------------------
def _trim(step: str, kept: float, seed: int = 3, **setup: Any) -> dict[str, Any]:
    leaves = [[40, 140, 50], [140, 40, 90]]  # green and red leaves (amaranth)
    return {"photo": {"kind": "bunch", "area": 0.45, "kept": kept, "leaves": leaves, "seed": seed},
            "setup": {"mode": "area", "box": BOARD_BOX, "step": step, **setup}}  # fmt: skip


@pytest.mark.parametrize(("kept", "seed"), [(0.9, 1), (0.7, 2), (0.55, 3)])
def test_the_kept_share_of_the_bunch_is_within_five_points(kept: float, seed: int) -> None:
    before, after = _run("trim", [_trim("before", 1.0, seed), _trim("after", kept, seed)])
    assert before["tally"] is None and _says(before["view"], "Now trim it")
    tally = _fits("trim", after["tally"])
    truth = 100 * after["truth"]["area"] / before["truth"]["area"]
    assert abs(tally["kept"] - truth) <= 5, (tally, truth)
    assert _says(after["view"], f"Kept {tally['kept']} % of the bunch")
    assert tally["before_g"] is None and tally["after_g"] is None


def test_his_two_weights_are_shown_beside_the_cameras_figure_and_kept() -> None:
    _, after = _run("trim", [_trim("before", 1.0), _trim("after", 0.7, before_g=250, after_g=180)])
    tally = _fits("trim", after["tally"])
    assert (tally["before_g"], tally["after_g"]) == (250, 180)
    assert _says(after["view"], "By the scale: kept 72 % (180 g of 250 g)")


def test_more_leaves_after_than_before_is_not_a_trim() -> None:
    _, after = _run("trim", [_trim("before", 0.5), _trim("after", 1.0)])
    assert after["tally"] is None and _says(after["view"], "same spot")


# ---- row 258: browning ---------------------------------------------------------------------------
CUT = [[245, 235, 200], [238, 222, 180], [225, 200, 150], [205, 165, 105]]


def _brown(rgb: list[int], t: int, **over: Any) -> dict[str, Any]:
    setup = {"mode": "mean", "box": CUT_BOX, "white_box": PAPER_BOX, **over.pop("setup", {})}
    return {"photo": {"kind": "cut", "rgb": rgb, **over}, "setup": setup, "t": t}


def _lab_de(p: dict[str, float], q: dict[str, float]) -> float:
    return math.dist((p["l"], p["a"], p["b"]), (q["l"], q["a"], q["b"]))


def test_delta_e_from_the_first_photo_is_within_two_and_the_score_rises() -> None:
    times = [0, 600, 1500, 3600]
    got = _run("browning", [_brown(rgb, t, warm=0.08 if i % 2 else 0) for i, (rgb, t) in
                            enumerate(zip(CUT, times, strict=True))])  # fmt: skip
    scores = []
    for i, step in enumerate(got):
        tally = _fits("browning", step["tally"])
        truth = _lab_de(step["truth"]["lab"], got[0]["truth"]["lab"])
        assert abs(tally["delta_e"] - truth) <= 2, (i, tally, truth)
        assert tally["photos"] == i + 1 and tally["minutes"] == pytest.approx(
            times[i] / 60, abs=0.1
        )
        scores.append(tally["score"])
    assert scores == sorted(scores) and scores[0] == 0 and scores[-1] > scores[1]
    assert _says(got[-1]["view"], "of 10") and _says(got[-1]["view"], "first photo")


def test_the_same_pair_of_photos_always_gives_the_same_score() -> None:
    pair = [_brown(CUT[0], 0), _brown(CUT[2], 900)]
    once, twice = _run("browning", pair), _run("browning", pair)
    assert once[1]["tally"] == twice[1]["tally"]


def test_the_first_colour_can_be_handed_back_after_the_page_reloads() -> None:
    (first,) = run_node(MEASURES, "mod.measureData", [_brown(CUT[0], 0)])
    lab = first["data"]["lab"]
    (step,) = _run("browning", [_brown(CUT[2], 1200, setup={"first": lab, "at": 1764570600})])
    tally = _fits("browning", step["tally"])
    truth = _lab_de(first["truth"]["lab"], step["truth"]["lab"])
    assert abs(tally["delta_e"] - truth) <= 2 and tally["minutes"] == pytest.approx(20, abs=0.1)
    assert tally["photos"] == 2


def test_a_dark_photo_is_not_compared() -> None:
    got = _run("browning", [_brown(CUT[0], 0), _brown(CUT[2], 600, dim=0.3)])
    assert _says(got[1]["view"], "too dark") and got[1]["tally"]["photos"] == 1


# ---- row 255: the door seal's guided paper test (PURE) -------------------------------------------
def _with_times(result: dict[str, Any]) -> dict[str, Any]:
    return {**result, "started_at": 1764570600, "ended_at": 1764570700, "asked": False}


def test_four_taps_are_the_tally_and_two_loose_sides_call_a_technician() -> None:
    assert _gasket("SIDES") == ["top", "bottom", "hinge", "handle"]
    assert _gasket("RESULTS") == ["firm", "loose", "falls", "skipped"]
    fine = _gasket(
        "result", {"top": "firm", "bottom": "firm", "hinge": "loose", "handle": "skipped"}
    )
    assert fine == {
        "top": "firm",
        "bottom": "firm",
        "hinge": "loose",
        "handle": "skipped",
        "technician": False,
    }
    worn = _gasket("result", {"top": "loose", "bottom": "falls", "hinge": "firm", "handle": "firm"})
    assert worn["technician"] is True
    for got in (fine, worn):
        _fits("gasket", _with_times(got))
    said = _gasket("WORDS")
    assert words.TECHNICIAN in said.values() and words.scan(list(said.values())) == []
    assert any(
        "does not look for tears" in s for s in said.values()
    )  # no tear detection is claimed


@pytest.mark.parametrize(
    "sides",
    [
        {"top": "firm", "bottom": "firm", "hinge": "firm"},  # a side not tested
        {"top": "firm", "bottom": "firm", "hinge": "firm", "handle": "torn"},
        {"top": "skipped", "bottom": "skipped", "hinge": "skipped", "handle": "skipped"},
        None,
        ["firm", "firm", "firm", "firm"],
    ],
)  # fmt: skip
def test_an_incomplete_or_empty_test_keeps_nothing(sides: Any) -> None:
    assert _gasket("result", sides) is None


def test_the_trend_says_which_sides_got_worse_oldest_first() -> None:
    old = {"top": "firm", "bottom": "firm", "hinge": "loose", "handle": "firm"}
    mid = {"top": "firm", "bottom": "skipped", "hinge": "loose", "handle": "loose"}
    new = {"top": "loose", "bottom": "firm", "hinge": "firm", "handle": "falls"}
    got = _gasket("trend", [old, mid, new])
    assert got["sides"]["top"] == ["firm", "firm", "loose"]
    assert got["sides"]["bottom"] == ["firm", "skipped", "firm"]
    assert got["worse"] == ["top", "handle"]  # each side's last two tested results
    assert _gasket("trend", []) == {
        "sides": {"top": [], "bottom": [], "hinge": [], "handle": []},
        "worse": [],
    }
    assert _gasket("verdicts", new) == {
        "top": "fail",
        "bottom": "pass",
        "hinge": "pass",
        "handle": "fail",
    }


def test_the_seals_lists_and_answers_are_frozen() -> None:
    frozen = run_node(MEASURES, "mod.gasketFrozen")
    assert frozen == {"sides": True, "results": True, "result": True, "trend": True}


# ---- every view the coaches made -----------------------------------------------------------------
def test_no_view_the_coaches_make_says_anything_medical() -> None:
    _run("fill", [_fill(0.5), _fill(0.5, blur=5), _fill(0.3, setup={"last": {"ml": 600}})])
    _run(
        "ripeness",
        [_ripe("guava", SKIN["guava"]["ripe"], 0.3), _ripe("tomato", [215, 140, 80], 0.0)],
    )
    _run("trim", [_trim("before", 1.0), _trim("after", 0.6, before_g=300, after_g=200)])
    _run("browning", [_brown(CUT[0], 0), _brown(CUT[3], 5400)])
    lines = [t for view in VIEWS for t in _texts(view)]  # every view made in this session so far
    assert len(lines) >= 20 and words.scan(lines) == []
