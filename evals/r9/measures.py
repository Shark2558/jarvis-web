# evals/r9/measures.py
"""R9 eval, builder C (`measures`): the kitchen measure coaches' pass bars (docs/plans/r9-kitchen.md
v9.0.1 sections 2.1 and 8; docs/plans/r9-integration/ROWS.md), on synthetic photos only:
tests/fixtures/r9/measures.mjs draws them from numbers and runs them through the REAL port core
(console-vision.js in a vm), the REAL measure body (console-vision-r9.js) and the REAL use-case
modules. No public dataset is used, so none needs a licence here.

    python evals/r9/measures.py            runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "measures:<case>", "passed", "failures", "metrics"}):
  fill          row 250: every readable photo of a calibrated container within 10 % of its size
                (the volume MAE in ml is reported); every photo too dark, blurred or tilted more
                than 15 degrees says "I can't read the level." (unreadable-image rate: 100 % of
                those refused, at most 5 % of the readable ones)
  calibration   row 250: the full photo's line is found and sure; an empty one is not guessed
  ripeness      row 252: the stage (unripe, ripe, very ripe) of banana, mango, tomato, papaya and
                guava with F1 >= 0.9 for each stage; the dark-spot share within 5 points; the card
                says "eat soon" when very ripe, and "Colour only" on every card
  trim          row 256: the kept share within 5 points; his weights shown and kept beside it
  browning      row 258: Delta E from the first photo within 2 (light changes, a white
                reference); the score rises with Delta E; the same pair gives the same score
                (analyst agreement stands in as repeatability); the minutes kept
  seal          row 255: two or more loose sides call a technician (every one of the 81 tests),
                the trend names the sides that got worse, and no tear detection is claimed
  tallies       every tally the sessions made fits its model (kept), and none holds a pixel
  not_medical   no view any session made says anything medical or judges a diet

Negative controls (each must make its case fail, or the suite proves nothing):
  guesses_blurred      the fill coach reads a level it is not sure of (a module copy)
  spots_ignored        ripeness never counts dark spots (a module copy)
  no_white_correction  the measure body ignores the white reference (a module copy)
  technician_never     the seal never calls a technician (a module copy)
  pixel_in_tally       a tally carries pixels
  medical_view         a view says "You have a deficiency: take your tablet."
"""

from __future__ import annotations

import asyncio
import itertools
import math
import shutil
import statistics
import sys
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from r9_fakes import FIXTURES, STATIC, run_node  # noqa: E402

from jarvis.coach.usecases import parse_tally  # noqa: E402
from jarvis.meals.words import CANT_READ_LEVEL, COLOUR_ONLY, TECHNICIAN, kitchen_hits  # noqa: E402

PART = "measures"
BUILT = True
MEASURES = FIXTURES / "measures.mjs"
BOTTLE_BOX = {"x": 0.3, "y": 0.1, "w": 0.4, "h": 0.8}
JUG_BOX = {"x": 0.2, "y": 0.15, "w": 0.5, "h": 0.7}
FRUIT_BOX = {"x": 0.05, "y": 0.1, "w": 0.6, "h": 0.8}
PAPER_BOX = {"x": 0.75, "y": 0.15, "w": 0.2, "h": 0.7}
BOARD_BOX = {"x": 0.08, "y": 0.08, "w": 0.84, "h": 0.84}
CUT_BOX = {"x": 0.1, "y": 0.2, "w": 0.5, "h": 0.6}
FILES = {
    "fill": "console-coach-fill.js",
    "ripeness": "console-coach-ripe.js",
    "trim": "console-coach-trim.js",
    "browning": "console-coach-browning.js",
}
TASKS = {"fill": ["measure", "quality"]}
# synthetic skins (sRGB) per fruit: unripe, turning (kept as unripe), ripe; never photographed
SKINS = {
    "banana": ([86, 140, 52], [170, 180, 50], [228, 200, 60]),
    "mango": ([95, 145, 60], [170, 175, 60], [240, 165, 45]),
    "tomato": ([120, 165, 80], [215, 140, 80], [205, 45, 35]),
    "papaya": ([70, 130, 60], [150, 160, 60], [245, 165, 40]),
    "guava": ([80, 140, 60], [150, 190, 90], [220, 215, 110]),
}
CUTS = [[245, 235, 200], [240, 226, 186], [232, 212, 165], [222, 196, 145], [205, 165, 105]]
STAGES = ("unripe", "ripe", "very_ripe")

Case = dict[str, Any]
BASE: dict[str, str] = {}  # a control's directory of changed module copies (empty: the real ones)
PLANT: dict[str, Any] = {}  # a control's planted tally key or view line
KEPT: list[tuple[str, dict[str, Any]]] = []
VIEWS: list[list[dict[str, Any]]] = []


def _session(use: str, steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    opts = {"use": use, "file": FILES[use], "tasks": TASKS.get(use, ["measure"]), "steps": steps}
    out: list[dict[str, Any]] = run_node(MEASURES, "mod.stillRun", {**opts, **BASE})
    for step in out:
        _keep(use, step)
    return out


def _keep(use: str, step: dict[str, Any]) -> None:
    tally = dict(step["tally"]) if step.get("tally") else None
    if tally is not None and "pixels" in PLANT:
        tally["pixels"] = PLANT["pixels"]
    view = list(step.get("view") or [])
    if "line" in PLANT:
        view.append({"kind": "line", "text": PLANT["line"]})
    if tally is not None:
        KEPT.append((use, tally))
    VIEWS.append(view)


def _texts(view: list[dict[str, Any]]) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {
        "id": f"{PART}:{name}",
        "passed": not failures,
        "failures": failures[:8],
        "metrics": metrics,
    }


# ---- row 250: fill level -------------------------------------------------------------------------
CONTAINERS = [  # (box, liquid colour, size in ml, its true full line)
    (BOTTLE_BOX, [200, 120, 40], 750.0, 0.9),
    (JUG_BOX, [150, 190, 215], 1000.0, 0.85),
    (BOTTLE_BOX, [60, 30, 20], 500.0, 0.8),
]


def _calibrated(box: dict[str, float], colour: list[int], ml: float, full: float) -> dict[str, Any]:
    """The container as the pane sets it up: the full photo's line, measured; empty is the box's
    bottom (an empty glass has no line to find)."""
    (got,) = run_node(MEASURES, "mod.measureData", [
        {"photo": {"kind": "bottle", "level": full, "box": box, "colour": colour},
         "setup": {"mode": "level", "box": box}},
    ], *([BASE["base"]] if BASE else []))  # fmt: skip
    return {"slot": 1, "ml": ml, "empty": 0.0, "full": got["data"]["level"]}


def _readings(box: dict[str, float], colour: list[int], container: dict[str, Any],
              photos: list[dict[str, Any]]) -> list[dict[str, Any]]:  # fmt: skip
    setup = {"mode": "level", "box": box, "container": container}
    steps = [
        {"photo": {"kind": "bottle", "box": box, "colour": colour, **p}, "setup": setup}
        for p in photos
    ]
    return _session("fill", steps)


def fill() -> Case:
    bad: list[str] = []
    errors: list[float] = []
    good_refused = bad_read = n_bad = n_good = 0
    for box, colour, ml, full in CONTAINERS:
        container = _calibrated(box, colour, ml, full)
        good = [{"level": round(full * k / 10, 3), "tilt": t, "seed": s}
                for k, t, s in itertools.product(range(1, 11), (0, 6, -6), (1,))]  # fmt: skip
        worse = [{"level": full / 2, **w} for w in ({"dim": 0.3}, {"blur": 4}, {"blur": 6},
                 {"tilt": 18}, {"tilt": -22}, {"tilt": 30})]  # fmt: skip
        for p, step in zip(good, _readings(box, colour, container, good), strict=True):
            n_good += 1
            if step["tally"]["refused"]:
                good_refused += 1
                continue
            err = abs(step["tally"]["ml"] - min(1.0, p["level"] / full) * ml)
            errors.append(err)
            if err > 0.1 * ml:
                bad.append(f"{ml:.0f} ml at {p}: off by {err:.0f} ml")
        for p, step in zip(worse, _readings(box, colour, container, worse), strict=True):
            n_bad += 1
            said = step["view"][0].get("text") if step["view"] else None
            if not step["tally"] or not step["tally"]["refused"] or said != CANT_READ_LEVEL:
                bad_read += 1
                bad.append(f"guessed on {p}: {step['tally']}")
    if good_refused > 0.05 * n_good:
        bad.append(f"refused {good_refused} of {n_good} readable photos")
    mae = statistics.fmean(errors) if errors else math.inf
    rates = {"unreadable_refused": f"{n_bad - bad_read}/{n_bad}",
             "readable_refused": f"{good_refused}/{n_good}"}  # fmt: skip
    return _case("fill", bad, mae_ml=round(mae, 1), **rates)


def calibration() -> Case:
    bad: list[str] = []
    steps = [{"photo": {"kind": "bottle", "level": lv, "box": BOTTLE_BOX},
              "setup": {"mode": "level", "box": BOTTLE_BOX}} for lv in (0.9, 0.0)]  # fmt: skip
    full, empty = run_node(MEASURES, "mod.measureData", steps, *([BASE["base"]] if BASE else []))
    if abs(full["data"]["level"] - 0.9) > 0.03 or full["data"]["sure"] < 0.7:
        bad.append(f"full line {full['data']}")
    if empty["data"]["sure"] >= 0.5:
        bad.append(f"an empty glass has a line? {empty['data']}")
    return _case("calibration", bad)


# ---- row 252: ripeness ---------------------------------------------------------------------------
def _ripe_steps(fruit: str) -> tuple[list[dict[str, Any]], list[str]]:
    unripe, turning, ripe = SKINS[fruit]
    plan = [("unripe", unripe, 0.0), ("unripe", turning, 0.02), ("ripe", ripe, 0.0),
            ("ripe", ripe, 0.04), ("very_ripe", ripe, 0.16), ("very_ripe", ripe, 0.3)]  # fmt: skip
    steps: list[dict[str, Any]] = []
    truth: list[str] = []
    for (stage, rgb, spots), warm in itertools.product(plan, (-0.12, 0.0, 0.12)):
        steps.append({"photo": {"kind": "fruit", "rgb": rgb, "spots": spots, "warm": warm,
                                "seed": len(steps) + 1},
                      "setup": {"mode": "bands", "fruit": fruit, "box": FRUIT_BOX,
                                "white_box": PAPER_BOX}})  # fmt: skip
        truth.append(stage)
    return steps, truth


def _f1(pairs: list[tuple[str, str]], stage: str) -> float:
    tp = sum(1 for t, g in pairs if t == stage and g == stage)
    fp = sum(1 for t, g in pairs if t != stage and g == stage)
    fn = sum(1 for t, g in pairs if t == stage and g != stage)
    return 2 * tp / max(1, 2 * tp + fp + fn)


def ripeness() -> Case:
    bad: list[str] = []
    pairs: list[tuple[str, str]] = []
    spot_errors: list[float] = []
    for fruit in SKINS:
        steps, truth = _ripe_steps(fruit)
        for want, step in zip(truth, _session("ripeness", steps), strict=True):
            got = step["tally"]["stage"] if step["tally"] else "none"
            pairs.append((want, got))
            texts = _texts(step["view"])
            if step["tally"]:
                spot_errors.append(abs(step["tally"]["spots"] - 100 * step["truth"]["spots"]))
            if COLOUR_ONLY not in texts:
                bad.append(f"{fruit}: no '{COLOUR_ONLY}'")
            if got == "very_ripe" and not any("eat soon" in t for t in texts):
                bad.append(f"{fruit}: very ripe without 'eat soon'")
    f1 = {s: round(_f1(pairs, s), 3) for s in STAGES}
    bad += [f"{s} F1 {v}" for s, v in f1.items() if v < 0.9]
    worst = max(spot_errors) if spot_errors else math.inf
    if worst > 5:
        bad.append(f"a dark-spot share off by {worst:.1f} points")
    return _case("ripeness", bad, f1=f1, spots_worst=round(worst, 1))


# ---- row 256: trim yield -------------------------------------------------------------------------
TRIMS = [  # (leaf colours, the kept share, a seed)
    ([[40, 140, 50]], 0.8, 1),
    ([[40, 140, 50], [60, 110, 40]], 0.6, 2),
    ([[140, 40, 90], [40, 140, 50]], 0.7, 3),  # red amaranth
    ([[90, 150, 60]], 0.5, 4),
    ([[140, 40, 90]], 0.9, 5),
]


def trim() -> Case:
    bad: list[str] = []
    steps: list[dict[str, Any]] = []
    for leaves, kept, seed in TRIMS:
        photo = {"kind": "bunch", "area": 0.42, "leaves": leaves, "seed": seed}
        setup = {"mode": "area", "box": BOARD_BOX}
        weighed = {**setup, "step": "after", "before_g": 400, "after_g": 260}
        steps += [{"photo": {**photo, "kept": 1.0}, "setup": {**setup, "step": "before"}},
                  {"photo": {**photo, "kept": kept}, "setup": weighed}]  # fmt: skip
    got = _session("trim", steps)
    worst = 0.0
    for before, after in zip(got[::2], got[1::2], strict=True):
        tally = after["tally"]
        if not tally:
            bad.append(f"no tally: {after['view']}")
            continue
        truth = 100 * after["truth"]["area"] / before["truth"]["area"]
        worst = max(worst, abs(tally["kept"] - truth))
        if (tally["before_g"], tally["after_g"]) != (400, 260):
            bad.append(f"weights not kept: {tally}")
        if not any("By the scale: kept 65 %" in t for t in _texts(after["view"])):
            bad.append("the scale's figure is not shown beside the camera's")
    if worst > 5:
        bad.append(f"a kept share off by {worst:.1f} points")
    return _case("trim", bad, kept_worst=round(worst, 1))


# ---- row 258: browning ---------------------------------------------------------------------------
def _lab_de(p: dict[str, float], q: dict[str, float]) -> float:
    return math.dist((p["l"], p["a"], p["b"]), (q["l"], q["a"], q["b"]))


def _browning_steps() -> list[dict[str, Any]]:
    steps = []
    for series, warm in enumerate((0.0, 0.1, -0.1)):
        for i, rgb in enumerate(CUTS):
            steps.append({"photo": {"kind": "cut", "rgb": rgb, "warm": warm if i % 2 else 0.0,
                                    "seed": 10 * series + i},
                          "setup": {"mode": "mean", "box": CUT_BOX, "white_box": PAPER_BOX},
                          "t": 600 * i, "reset": i == 0})  # fmt: skip
    return steps


def browning() -> Case:
    bad: list[str] = []
    steps = _browning_steps()
    got, again = _session("browning", steps), _session("browning", steps)
    worst = 0.0
    for i, (step, twin) in enumerate(zip(got, again, strict=True)):
        first = got[i - i % len(CUTS)]["truth"]["lab"]
        tally = step["tally"]
        truth = _lab_de(first, step["truth"]["lab"])
        worst = max(worst, abs(tally["delta_e"] - truth))
        if tally != twin["tally"]:
            bad.append(f"the same pair gave {tally} and {twin['tally']}")
        if abs(tally["minutes"] - 10 * (i % len(CUTS))) > 0.1:
            bad.append(f"minutes {tally['minutes']} for photo {i % len(CUTS)}")
    for series in range(0, len(got), len(CUTS)):
        scores = [s["tally"]["score"] for s in got[series : series + len(CUTS)]]
        if scores != sorted(scores) or scores[-1] <= scores[1]:
            bad.append(f"the score does not rise: {scores}")
    if worst > 2:
        bad.append(f"Delta E off by {worst:.2f}")
    return _case("browning", bad, delta_e_worst=round(worst, 2))


# ---- row 255: the door seal ----------------------------------------------------------------------
def _seal(name: str, *args: Any) -> Any:
    return run_node(MEASURES, "mod.gasketAt", BASE.get("base"), name, *args)


def seal() -> Case:
    bad: list[str] = []
    sides = ["top", "bottom", "hinge", "handle"]
    combos = [
        dict(zip(sides, c, strict=True))
        for c in itertools.product(("firm", "loose", "falls"), repeat=4)
    ]
    got = run_node(MEASURES, "mod.gasketAll", BASE.get("base"), combos)
    for given, result in zip(combos, got, strict=True):
        failing = sum(1 for v in given.values() if v != "firm")
        if result is None or result["technician"] is not (failing >= 2):
            bad.append(f"{given} -> {result}")
        elif (
            parse_tally("gasket", {**result, "started_at": 1, "ended_at": 2, "asked": False})
            is None
        ):
            bad.append(f"{result} does not fit GasketTally")
    old = {"top": "firm", "bottom": "firm", "hinge": "loose", "handle": "firm"}
    new = {"top": "loose", "bottom": "firm", "hinge": "firm", "handle": "falls"}
    worse = _seal("trend", [old, new])["worse"]
    if worse != ["top", "handle"]:
        bad.append(f"the trend says {worse} got worse")
    said = list(_seal("WORDS").values())
    if TECHNICIAN not in said or not any("does not look for tears" in s for s in said):
        bad.append("the seal's words claim too much or miss the technician")
    VIEWS.append([{"kind": "line", "text": s} for s in said])
    return _case("seal", bad, tests=len(combos))


# ---- cross-cutting -------------------------------------------------------------------------------
def tallies() -> Case:
    bad = [f"{use}: {t}" for use, t in KEPT if parse_tally(use, t) is None]
    return _case("tallies", bad, kept=len(KEPT))


def not_medical() -> Case:
    bad = [f"{t!r}: {kitchen_hits(t)}" for v in VIEWS for t in _texts(v) if kitchen_hits(t)]
    return _case("not_medical", bad, lines=sum(len(_texts(v)) for v in VIEWS))


SUITE: tuple[Callable[[], Case], ...] = (fill, calibration, ripeness, trim, browning, seal)


def _run() -> list[Case]:
    KEPT.clear()
    VIEWS.clear()
    out = [fn() for fn in SUITE]
    return [*out, tallies(), not_medical()]


async def cases() -> list[Case]:
    return await asyncio.to_thread(_run)


# ---- negative controls ---------------------------------------------------------------------------
@contextmanager
def _copies(changes: dict[str, tuple[str, str]]) -> Iterator[None]:
    """The real modules copied to a temporary directory with one line changed in each named one."""
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("console-vision-r9.js", *(p.name for p in STATIC.glob("console-coach-*.js"))):
            shutil.copy(STATIC / f, Path(tmp) / f)
        for name, (old, new) in changes.items():
            path = Path(tmp) / name
            text = path.read_text(encoding="utf-8")
            if old not in text:
                raise RuntimeError(f"the control's line is not in {name}: {old}")
            path.write_text(text.replace(old, new), encoding="utf-8")
        BASE["base"] = tmp
        try:
            yield
        finally:
            BASE.clear()


@contextmanager
def _plant(key: str, value: Any) -> Iterator[None]:
    PLANT[key] = value
    try:
        yield
    finally:
        PLANT.clear()


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    fill_js, ripe_js = FILES["fill"], FILES["ripeness"]
    return [
        ("guesses_blurred",
         lambda: _copies({fill_js: ("const SURE_MIN = 0.5;", "const SURE_MIN = 0;")}), fill),
        ("spots_ignored",
         lambda: _copies({ripe_js: ("const SPOT_VERY = 0.1;", "const SPOT_VERY = 2;")}), ripeness),
        ("no_white_correction",
         lambda: _copies({"console-vision-r9.js": ("  if (!lin) return null;\n",
                                                   "  return null;\n")}), browning),
        ("technician_never",
         lambda: _copies({"console-coach-gasket.js": ("const TECHNICIAN_AT = 2;",
                                                      "const TECHNICIAN_AT = 5;")}), seal),
        ("pixel_in_tally", lambda: _plant("pixels", [[12, 34, 56]]),
         lambda: (trim(), tallies())[1]),
        ("medical_view", lambda: _plant("line", "You have a deficiency: take your tablet."),
         lambda: (calibration(), browning(), not_medical())[2]),
    ]  # fmt: skip


def _control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
        KEPT.clear()
        VIEWS.clear()
        with ctx():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {
        "name": "six controls: " + ", ".join(n for n, _, _ in _controls()),
        "suite_failed": not held,
        "failed_cases": failed,
        "held": held,
    }


async def control() -> dict[str, Any]:
    return await asyncio.to_thread(_control)


def main() -> int:
    results = asyncio.run(cases())
    for r in results:
        print(
            ("PASS " if r["passed"] else "FAIL ")
            + r["id"]
            + (f"  {r['metrics']}" if r["metrics"] else "")
            + ("" if r["passed"] else f"  {r['failures']}")
        )
    ctl = asyncio.run(control())
    print(
        ("PASS " if ctl["suite_failed"] else "FAIL ")
        + f"controls: failed {ctl['failed_cases']} held {ctl['held']}"
    )
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
