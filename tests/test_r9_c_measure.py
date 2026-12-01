# tests/test_r9_c_measure.py -- R9 builder C: the engine's `measure` task (docs/plans/r9-kitchen.md
# v9.0.1 sections 4.2 and 4.6; seam S3; ADR-65), its body console-vision-r9.js, on synthetic photos
# only (tests/fixtures/r9/measures.mjs draws them from numbers; never a real picture). Each mode
# returns exactly one shape of the server's MeasureData (numbers only: never a point, box or
# pixel): `bands` (CIE Lab colour bands' shares), `mean` (a region's Lab), `level` (a liquid line
# in a calibrated box, and how sure) and `area` (the leaves' share of a board). A white reference
# corrects the light; the level is unsure on a tilted, blurred or blank photo. Through the REAL
# port core, still() tells the named use case one Result per task.
from __future__ import annotations

import math
import re
from typing import Any

import pytest
from r9_fakes import FIXTURES, STATIC, run_node

from jarvis.vision.results import MEASURE_BANDS, MeasureData, parse_result

MEASURES = FIXTURES / "measures.mjs"
STILL = FIXTURES / "still.mjs"
BODY = "console-vision-r9.js"
FRUIT_BOX = {"x": 0.05, "y": 0.1, "w": 0.6, "h": 0.8}
PAPER_BOX = {"x": 0.75, "y": 0.15, "w": 0.2, "h": 0.7}
BOARD_BOX = {"x": 0.08, "y": 0.08, "w": 0.84, "h": 0.84}
CUT_BOX = {"x": 0.1, "y": 0.2, "w": 0.5, "h": 0.6}
BOTTLE_BOX = {"x": 0.3, "y": 0.1, "w": 0.4, "h": 0.8}
NEVER_IN_THE_BODY = (  # no network, storage, camera, page, dynamic code or clock: numbers out only
    *("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "sessionStorage"),
    *("indexedDB", "caches", "import(", "JarvisCamera", "getUserMedia", "document.", "window."),
    *("postMessage", "console.", "innerHTML", "getImageData", "toDataURL", "toBlob", "eval("),
    *("Function(", "Date.now", "performance."),
)


def _data(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = run_node(MEASURES, "mod.measureData", steps)
    return out


def _shares(data: dict[str, Any]) -> dict[str, float]:
    return {s["band"]: s["share"] for s in data["shares"]}


def _de(p: dict[str, float], q: dict[str, float]) -> float:
    return math.dist((p["l"], p["a"], p["b"]), (q["l"], q["a"], q["b"]))


def _fits(data: dict[str, Any]) -> None:
    base = {"task": "measure", "v": 1, "at": 1764570600, "ms": 5, "device": "phone", "ok": True}
    assert parse_result({**base, "data": data, "quality": {"light": 0.5, "sharp": 0.3}}), data
    MeasureData.model_validate(data)


# ---- the contract -----------------------------------------------------------------------------
def test_the_body_answers_through_its_kit_with_numbers_and_the_photos_quality() -> None:
    got = run_node(MEASURES, "mod.runOnce", {"kind": "plain", "rgb": [40, 140, 50]},
                   {"mode": "bands"})  # fmt: skip
    assert got["quality"] == {"light": 0.5, "sharp": 0.3}
    assert _shares(got["data"]) == {"green": pytest.approx(1.0, abs=0.001)}
    _fits(got["data"])
    js = run_node(STILL, "mod.measureChecks", [got["data"]])
    assert js == [True]  # the engine's own CHECKS.measure holds it


def test_a_measure_with_no_mode_is_said_never_guessed() -> None:
    got = run_node(MEASURES, "mod.runOnce", {"kind": "plain", "rgb": [40, 140, 50]}, {})
    assert got == {"error": "No measure was named."}


def test_the_body_exports_its_contract_and_reads_no_camera_and_sends_nothing() -> None:
    js = (STATIC / BODY).read_text(encoding="utf-8")
    assert js.isascii() and len(js.splitlines()) <= 800
    exports = re.findall(r"^export (?:async )?(?:function|const) (\w+)", js, re.M)
    assert sorted(exports) == ["MODES", "loadMeasure", "measureOf", "runMeasure", "unload"]
    code = re.sub(r"//[^\n]*", "", js)
    for bad in NEVER_IN_THE_BODY:
        assert bad not in code, bad
    assert "export const MODES = Object.freeze(['bands', 'mean', 'level', 'area']);" in js


def test_the_same_photo_always_gives_the_same_numbers() -> None:
    step = {"photo": {"kind": "fruit", "rgb": [228, 200, 60], "spots": 0.12, "warm": 0.1},
            "setup": {"mode": "bands", "box": FRUIT_BOX, "white_box": PAPER_BOX}}  # fmt: skip
    once, twice = _data([step, step])
    assert once["data"] == twice["data"]


# ---- bands --------------------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("rgb", "band"),
    [
        ([86, 140, 52], "green"),  # an unripe banana
        ([150, 190, 90], "light_green"),  # a turning guava
        ([170, 180, 50], "yellow_green"),  # a turning banana
        ([228, 200, 60], "yellow"),  # a ripe banana
        ([215, 140, 80], "orange"),  # a turning tomato
        ([205, 45, 35], "red"),  # a ripe tomato
        ([230, 120, 110], "pink"),
        ([120, 50, 150], "purple"),
        ([110, 70, 40], "brown"),
        ([60, 40, 20], "dark"),
        ([245, 245, 240], "white"),
        ([245, 235, 200], "cream"),  # a cut apple
        ([90, 90, 95], "other"),
    ],
)  # fmt: skip
def test_each_plain_colour_falls_in_its_band(rgb: list[int], band: str) -> None:
    (got,) = _data([{"photo": {"kind": "plain", "rgb": rgb}, "setup": {"mode": "bands"}}])
    assert max(_shares(got["data"]).items(), key=lambda kv: kv[1]) == (
        band,
        pytest.approx(1, abs=0.02),
    )
    _fits(got["data"])


def test_the_bands_follow_the_stripes_each_once_summing_to_one_at_most() -> None:
    parts = [[[86, 140, 52], 0.5], [[228, 200, 60], 0.3], [[205, 45, 35], 0.2]]
    (got,) = _data([{"photo": {"kind": "stripes", "parts": parts}, "setup": {"mode": "bands"}}])
    shares = _shares(got["data"])
    assert shares == {"green": pytest.approx(0.5, abs=0.02), "yellow": pytest.approx(0.3, abs=0.02),
                      "red": pytest.approx(0.2, abs=0.02)}  # fmt: skip
    assert sum(shares.values()) <= 1.001 and set(shares) <= set(MEASURE_BANDS)
    _fits(got["data"])


def test_only_the_box_is_measured() -> None:
    (got,) = _data([{"photo": {"kind": "fruit", "rgb": [86, 140, 52], "spots": 0},
                     "setup": {"mode": "bands", "box": PAPER_BOX}}])  # fmt: skip
    assert _shares(got["data"]) == {"white": pytest.approx(1, abs=0.02)}


def test_a_white_reference_puts_a_cool_lights_colour_back_in_its_band() -> None:
    fruit = {"kind": "fruit", "rgb": [228, 200, 60], "spots": 0, "warm": -0.3}
    plain, fixed = _data([
        {"photo": fruit, "setup": {"mode": "bands", "box": FRUIT_BOX}},
        {"photo": fruit, "setup": {"mode": "bands", "box": FRUIT_BOX, "white_box": PAPER_BOX}},
    ])  # fmt: skip
    assert _shares(plain["data"]).get("yellow", 0) < 0.5  # the blue light moved it
    assert _shares(fixed["data"]).get("yellow", 0) > 0.95


# ---- mean ----------------------------------------------------------------------------------------
@pytest.mark.parametrize("rgb", [[245, 235, 200], [200, 160, 100], [205, 45, 35], [86, 140, 52]])
def test_the_mean_is_the_regions_lab(rgb: list[int]) -> None:
    (got,) = _data(
        [{"photo": {"kind": "cut", "rgb": rgb}, "setup": {"mode": "mean", "box": CUT_BOX}}]
    )
    assert _de(got["data"]["lab"], got["truth"]["lab"]) <= 1.0
    _fits(got["data"])


@pytest.mark.parametrize("warm", [0.15, -0.15])
def test_a_white_reference_brings_the_mean_back_within_two(warm: float) -> None:
    cut = {"kind": "cut", "rgb": [235, 220, 170], "warm": warm}
    plain, fixed, given = _data([
        {"photo": cut, "setup": {"mode": "mean", "box": CUT_BOX}},
        {"photo": cut, "setup": {"mode": "mean", "box": CUT_BOX, "white_box": PAPER_BOX}},
        {"photo": cut, "setup": {"mode": "mean", "box": PAPER_BOX}},
    ])  # fmt: skip
    truth = plain["truth"]["lab"]
    assert _de(plain["data"]["lab"], truth) > 4  # the light moved it
    assert _de(fixed["data"]["lab"], truth) <= 2.0
    white = given["data"]["lab"]  # the white measured by the pane, handed back as numbers
    (again,) = _data([{"photo": cut, "setup": {"mode": "mean", "box": CUT_BOX, "white": white}}])
    assert _de(again["data"]["lab"], fixed["data"]["lab"]) <= 0.5


# ---- level ---------------------------------------------------------------------------------------
def _bottle(level: float, **over: Any) -> dict[str, Any]:
    return {"kind": "bottle", "level": level, **over}


def test_the_level_is_the_liquid_line_in_the_box() -> None:
    levels = [0.1, 0.2, 0.33, 0.5, 0.67, 0.8, 0.9]
    got = _data(
        [{"photo": _bottle(lv), "setup": {"mode": "level", "box": BOTTLE_BOX}} for lv in levels]
    )
    for lv, g in zip(levels, got, strict=True):
        assert abs(g["data"]["level"] - lv) <= 0.03 and g["data"]["sure"] >= 0.7, (lv, g["data"])
        _fits(g["data"])


@pytest.mark.parametrize(
    ("over", "sure"),
    [
        ({"tilt": 8}, True),
        ({"tilt": -8}, True),
        ({"tilt": 22}, False),
        ({"tilt": -22}, False),
        ({"blur": 5}, False),
        ({"level": 0}, False),  # an empty glass: no line to find
        ({"level": 1}, False),  # brim-full: no line either
    ],
)  # fmt: skip
def test_the_level_is_unsure_when_tilted_past_15_degrees_blurred_or_blank(
    over: dict[str, Any], sure: bool
) -> None:
    spec = {"kind": "bottle", "level": 0.5, **over}
    (got,) = _data([{"photo": spec, "setup": {"mode": "level", "box": BOTTLE_BOX}}])
    assert (got["data"]["sure"] >= 0.5) is sure, (over, got["data"])
    if sure:
        assert abs(got["data"]["level"] - 0.5) <= 0.05


def test_the_level_is_looked_for_only_between_the_containers_lines() -> None:
    box = {"x": 0.3, "y": 0.02, "w": 0.4, "h": 0.88}  # 8 % of background above the bottle's top
    container = {"slot": 1, "ml": 750, "empty": 0.0, "full": 0.8}
    truth = (0.9 - 0.5) / 0.88  # the line at 0.5 of the photo's height, in the box's units
    low = {**container, "full": 0.5}
    got = _data([
        {"photo": _bottle(0.5), "setup": {"mode": "level", "box": box, "container": container}},
        {"photo": _bottle(0.97), "setup": {"mode": "level", "box": BOTTLE_BOX, "container": low}},
    ])  # fmt: skip
    assert abs(got[0]["data"]["level"] - truth) <= 0.03 and got[0]["data"]["sure"] >= 0.7
    assert got[1]["data"]["sure"] < 0.5  # its line is above the range: not guessed


# ---- area ----------------------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("leaves", "target"),
    [
        ([[40, 140, 50]], None),
        ([[40, 140, 50], [60, 110, 40]], None),
        ([[140, 40, 90], [40, 140, 50]], None),  # red amaranth: red and green leaves
        ([[40, 140, 50]], "green"),
    ],
)  # fmt: skip
def test_the_area_is_the_leaves_share_of_the_board(
    leaves: list[list[int]], target: str | None
) -> None:
    setup = {"mode": "area", "box": BOARD_BOX, **({"target": target} if target else {})}
    bunches = [{"kind": "bunch", "area": a, "leaves": leaves, "seed": s}
               for a, s in ((0.2, 1), (0.35, 2), (0.5, 3))]  # fmt: skip
    got = _data([{"photo": b, "setup": setup} for b in bunches])
    for g in got:
        assert abs(g["data"]["area"] - g["truth"]["area"]) <= 0.02, (g["data"], g["truth"])
        _fits(g["data"])


def test_green_counts_only_green_leaves() -> None:
    bunch = {"kind": "bunch", "area": 0.4, "leaves": [[140, 40, 90], [40, 140, 50]], "seed": 4}
    any_leaf, green = _data([{"photo": bunch, "setup": {"mode": "area", "box": BOARD_BOX}},
                             {"photo": bunch, "setup": {"mode": "area", "box": BOARD_BOX,
                                                        "target": "green"}}])  # fmt: skip
    assert green["data"]["area"] < any_leaf["data"]["area"] * 0.7


# ---- through the REAL port core ------------------------------------------------------------------
def test_still_tells_the_fill_coach_one_result_per_task_through_the_real_engine() -> None:
    container = {"slot": 2, "ml": 750, "empty": 0.0, "full": 0.9}
    (got,) = run_node(MEASURES, "mod.stillRun", {
        "use": "fill", "file": "console-coach-fill.js", "tasks": ["measure", "quality"],
        "steps": [{"photo": _bottle(0.45), "setup": {"mode": "level", "box": BOTTLE_BOX,
                                                     "container": container}}],
    })  # fmt: skip
    assert got["errors"] == []
    tally = got["tally"]
    assert tally["container"] == 2 and not tally["refused"]
    assert abs(tally["ml"] - 0.5 * 750) <= 75  # 0.45 of the box is 0.5 of the way to the full line
