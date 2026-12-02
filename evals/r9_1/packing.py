# evals/r9_1/packing.py
"""R9.1 eval, builder G (`packing`): the tiffin packing check (row 243) and the tiffin lid-latch
check (row 259) against their pass bars (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 2 and
8; docs/plans/r9-1-integration/ROWS.md), on made-up footage only: tests/fixtures/r9_1/
tiffin_scenes.py (boxes and lids drawn by I0's scenes.py generators: steel compartments empty or
filled with grainy rice, yellow dal, sabzi, smooth curd, chapati; a spoon, a bottle, a banana or a
napkin beside; one item left out; the box nudged off its spot; clips shut, open and half-shut;
every scene under each of I0's VARIATIONS: noise, blur, light 0.6 to 1.4 with warm and cool
tints, a tube light's flicker, camera shake, the grey night picture), played on a fake clock
through the REAL home runtime (`jarvis.coach.home.runtime.HomeRuntime`, a fake RTSP source).

`measure` is the laptop's own (`jarvis.coach.home.measure.LaptopMeasure`, builder F) when it is
built, else G's stand-in with the same Lab maths (tiffin_scenes.LabMeasure); the output says
which. The set-ups are marked on stills of the same scenes (the box empty and open; the clips all
shut, then all open), as the laptop's page keeps them: reference numbers, never pixels.

    python evals/r9_1/packing.py        runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "packing:<case>", "passed", "failures", "metrics"}):
  recall          row 243 missing-item recall >= 90 %: a left-out compartment or beside thing is
                  called empty (set-up and check under the same light, on every clear picture:
                  in colour and not washed out; on a washed-out one white food and empty steel
                  read the same white and the check asks him); over every variation, left-out
                  items called empty or asked >= 90 %, and never called seen
  false_rejection row 243 false rejection <= 5 %: a complete box with any place called empty
  unsure          row 243 "unsure" <= 10 % of places on clean fixtures, and every unsure place
                  asks him ("Please look at compartment 2.", always)
  off_spot        row 243: a box off its spot gives no verdict (100 %)
  asks            row 243: a place between filled and empty is unsure, asked and counted
  light_changed   rows 243 and 259 when the light changed since he marked them (set-up under the
                  plain light, checks under each variation): recall, false rejection and clips
  clips           row 259 unlatched-clip recall >= 95 % (an open clip called open); a half-shut
                  clip is never called shut; the human verification rate is reported
  tallies         every check keeps one tally that fits its model, his ("me"), holding no
                  geometry key and no region's number
  not_medical     every word shown passes the kitchen scan and the cooking verdicts

Negative controls (each must make its case fail, or the suite proves nothing):
  all_filled      every place is called filled (`tiffin.fill_verdict` says seen)
  never_unsure    the check never says unsure (empty up to the filled bar)
  box_in_tally    a tiffin tally carries a box
  clip_guessed    a clip near neither look is called shut (the latch's "near" bar removed)
"""

from __future__ import annotations

import asyncio
import importlib.util
import logging
import sys
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import r91_fakes as K  # noqa: E402

from jarvis.coach.home import latch as L  # noqa: E402
from jarvis.coach.home import tiffin as T  # noqa: E402
from jarvis.coach.home.engines import READY  # noqa: E402
from jarvis.coach.home.kitchen_words import (  # noqa: E402
    LOOK_AT_CLIP,
    LOOK_AT_COMPARTMENT,
    LOOK_AT_SPOT,
    PUT_THE_BOX,
    verdict_hits,
)
from jarvis.coach.home.report import GEOMETRY, clean_tally  # noqa: E402
from jarvis.coach.words import medical_hits  # noqa: E402
from jarvis.meals.words import kitchen_hits  # noqa: E402

PART = "packing"
SEEDS = tuple(range(1, 21))  # boxes per variation
CLIP_SEEDS = tuple(range(1, 11))
CHANGED_SEEDS = tuple(range(1, 9))
GLARE_LIGHT = 1.3  # I0's VARIATIONS: light 1.4 (cool) washes the steel box out to white
# (exported for prep.py's eval: the same clear pictures)
Case = dict[str, Any]
WORDS = {"tiffin": {"ok": "seen", "warn": "empty", "wait": "unsure"},
         "latch": {"ok": "shut", "warn": "open", "wait": "unsure"}}  # fmt: skip


def _fixtures() -> Any:
    name = "r91_tiffin_scenes"
    if name not in sys.modules:
        path = ROOT / "tests" / "fixtures" / "r9_1" / "tiffin_scenes.py"
        spec = importlib.util.spec_from_file_location(name, path)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


G = _fixtures()
S = G.S


def _engines() -> tuple[Callable[[], Any], str]:
    """The laptop's own measure once builder F's is built (merged), else G's stand-in."""
    from jarvis.coach.home import measure

    if measure.LaptopMeasure().status() == READY:
        return measure.LaptopMeasure, "laptop"
    return G.LabMeasure, "stand-in"


ENGINE, ENGINE_NAME = _engines()
SIZE: dict[str, Sequence[int]] = {}  # a control's smaller fixture sets


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures[:8],
            "metrics": {"measure": ENGINE_NAME, **metrics}}  # fmt: skip


@contextmanager
def _patch(obj: Any, name: str, value: Any) -> Iterator[None]:
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


# ---- running checks through the real runtime ---------------------------------------------------
class Kept:
    """What a check's case says, without its pictures (a scene holds its frames' makers)."""

    def __init__(self, case: Any) -> None:
        self.id, self.truth, self.part, self.look = case.id, case.truth, case.part, case.look
        self.on_spot = getattr(case, "on_spot", True)
        self.complete = getattr(case, "complete", True)
        self.regions = dict(case.scene.regions)


class Ran:
    def __init__(self, case: Any, w: Any) -> None:
        self.case = Kept(case)
        self.events = list(w.sink.events)
        kept = w.sink.tallies()
        self.tallies = [dict(e.tally) for e in kept]
        self.who = [e.who for e in kept]
        self.view = [dict(v) for v in kept[-1].view] if kept else []

    @property
    def marks(self) -> dict[str, str]:
        """Each place's verdict from the console's widgets ({item, state}: ok, warn, wait)."""
        words = WORDS["latch" if self.case.part.use == "latch" else "tiffin"]
        return {str(w.get("item")): words.get(str(w.get("state")), "unsure")
                for w in self.view if w.get("kind") == "checklist"}  # fmt: skip

    @property
    def lines(self) -> list[str]:
        return [str(w.get("text") or w.get("why") or "") for w in self.view]


async def _run(case: Any, rule: Any, objects: Any = None) -> Ran:
    w = K.kitchen(case.scene.frame, rule, objects=objects, measure=ENGINE(),
                  setups=case.setups.for_part)  # fmt: skip
    w.rt.apply(K.coach(1, case.part))
    await K.steps(w, 8)
    return Ran(case, w)


async def _boxes(looks: Sequence[Any], *, changed: bool = False, seeds: Sequence[int] = SEEDS,
                 ) -> list[Ran]:  # fmt: skip
    cases = G.packing_cases(ENGINE(), seeds=SIZE.get("seeds", seeds), looks=looks,
                            changed_light=changed)  # fmt: skip
    out = []
    for c in cases:
        things = G.SceneObjects(c.scene.regions, c.beside, seed=int(c.id.split("-")[1]))
        out.append(await _run(c, T.make(), things))
    return out


async def _clips(looks: Sequence[Any], *, changed: bool = False,
                 seeds: Sequence[int] = CLIP_SEEDS) -> list[Ran]:  # fmt: skip
    cases = G.clip_cases(ENGINE(), seeds=SIZE.get("clip_seeds", seeds), looks=looks,
                         changed_light=changed)  # fmt: skip
    return [await _run(c, L.make()) for c in cases]


def _box_stats(runs: Sequence[Ran]) -> dict[str, Any]:
    st = {"missing": 0, "found": 0, "missed": 0, "complete": 0, "rejected": 0, "places": 0,
          "unsure": 0, "not_asked": 0, "off": 0, "off_ok": 0}  # fmt: skip
    for r in runs:
        c = r.case
        if not c.on_spot:
            st["off"] += 1
            st["off_ok"] += PUT_THE_BOX in r.lines and set(r.marks.values()) <= {"unsure"}
            continue
        marks = r.marks
        for place, there in c.truth.items():
            st["places"] += 1
            mark = marks.get(place, "unsure")
            if mark == "unsure":
                st["unsure"] += 1
                ask = LOOK_AT_COMPARTMENT if place[0] == "c" else LOOK_AT_SPOT
                st["not_asked"] += ask.format(n=int(place[1:])) not in r.lines
            if not there:
                st["missing"] += 1
                st["found"] += mark == "empty"
                st["missed"] += mark == "seen"
        if c.complete:
            st["complete"] += 1
            st["rejected"] += "empty" in marks.values()
    return st


def _rate(a: int, b: int) -> float:
    return round(a / b, 3) if b else 0.0


ALL_LOOKS = S.VARIATIONS
MEMO: dict[str, Any] = {}


async def _same_light() -> list[Ran]:
    if "boxes" not in MEMO:
        MEMO["boxes"] = await _boxes(ALL_LOOKS)
    return list(MEMO["boxes"])


# ---- row 243 -------------------------------------------------------------------------------------
def _clear(look: Any) -> bool:
    """A clear picture: in colour (the kitchen light on) and not washed out (at light 1.4 steel
    and white food both read pure white)."""
    return bool(not look.grey and look.light < GLARE_LIGHT)


RECALL_GATE = (
    "missing-item recall >= 0.90 on clear pictures (in colour, not washed out); on every picture "
    "a left-out item is called empty or asked (>= 0.90) and never called seen"
)  # R9.1 review: the gate's own words, printed with the case


def recall_case(*, clear: float, every: float, caught: float, missing: int, missed: int) -> Case:
    """Row 243's case from its numbers: `clear` (strict recall on the clear pictures) is the gate;
    `every` (strict recall on every picture) is reported, never gated."""
    failures = [] if clear >= 0.90 else [f"missing-item recall on clear pictures {clear} < 0.90"]
    if caught < 0.90:
        failures.append(f"left-out items called empty or asked {caught} < 0.90")
    if missed:
        failures.append(f"{missed} left-out items called seen")
    return _case("recall", failures, gate=RECALL_GATE, recall_clear_pictures_gated=clear,
                 recall_every_picture_not_gated=every, caught=caught, missing=missing,
                 missed=missed)  # fmt: skip


async def recall() -> Case:
    """Strict recall (a left-out item called empty) on the clear pictures; on a washed-out one a
    smooth white food and an empty steel compartment read the same white and the check asks him
    instead. On every picture a left-out item is never called seen."""
    runs = await _same_light()
    st = _box_stats(runs)
    clear = _box_stats([r for r in runs if _clear(r.case.look)])
    rate, clear_rate = _rate(st["found"], st["missing"]), _rate(clear["found"], clear["missing"])
    caught = _rate(st["missing"] - st["missed"], st["missing"])  # called empty, or he is asked
    return recall_case(clear=clear_rate, every=rate, caught=caught, missing=st["missing"],
                       missed=st["missed"])  # fmt: skip


async def false_rejection() -> Case:
    st = _box_stats(await _same_light())
    rate = _rate(st["rejected"], st["complete"])
    failures = [] if rate <= 0.05 else [f"false rejection {rate} > 0.05"]
    return _case("false_rejection", failures, false_rejection=rate, complete=st["complete"])


async def unsure() -> Case:
    clean = _box_stats([r for r in await _same_light() if r.case.look == S.Look()])
    every = _box_stats(await _same_light())
    rate = _rate(clean["unsure"], clean["places"])
    failures = [] if rate <= 0.10 else [f"unsure {rate} > 0.10 on clean fixtures"]
    if every["not_asked"]:
        failures.append(f"{every['not_asked']} unsure places never asked him")
    return _case("unsure", failures, clean_unsure=rate,
                 all_unsure=_rate(every["unsure"], every["places"]))  # fmt: skip


async def off_spot() -> Case:
    st = _box_stats(await _same_light())
    failures = [] if st["off"] and st["off_ok"] == st["off"] else [f"{st['off_ok']}/{st['off']}"]
    return _case("off_spot", failures, off_spot=st["off"], no_verdict=st["off_ok"])


async def asks() -> Case:
    """A place between filled and empty (ΔE 9 from its empty look) on all 3 looks."""
    ref = {"lab": [80.0, 0.0, -2.0], "spread": 4.0}
    box = {"x": 0.32, "y": 0.32, "w": 0.16, "h": 0.36}
    slot = {"kind": "box", "slot": 1, "frame": [640, 360],
            "outline": {"box": {"x": 0.3, "y": 0.3, "w": 0.4, "h": 0.4}, "empty": None},
            "compartments": [{"box": box, "empty": ref}], "beside": [], "clips": []}  # fmt: skip
    session = K.part("tiffin", compartments=(1,), once=True).model_dump(mode="json")
    rule, st = T.make(), None
    for i in range(3):
        mid = {"c1": {"l": 89.0, "a": 0.0, "b": -2.0, "spread": 4.0}}
        st = rule.on_result({"task": "measure", "at": 10 + i, "data": {"regions": mid},
                             "setup": {"session": session, "slot": slot}}, st)  # fmt: skip
    out = rule.summary(st)
    texts = [w.get("text") for w in out["view"]]
    failures = []
    if LOOK_AT_COMPARTMENT.format(n=1) not in texts:
        failures.append("he was not asked about compartment 1")
    if not out["tally"] or out["tally"]["unsure"] != 1:
        failures.append(f"unsure not counted: {out['tally']}")
    return _case("asks", failures)


# ---- row 259 -------------------------------------------------------------------------------------
def _clip_stats(runs: Sequence[Ran]) -> dict[str, Any]:
    st = {"open": 0, "open_found": 0, "half": 0, "half_shut": 0, "shut": 0, "shut_open": 0,
          "shut_unsure": 0, "clips": 0, "unsure": 0, "checks": len(runs), "asked": 0,
          "not_asked": 0}  # fmt: skip
    for r in runs:
        marks = r.marks
        st["asked"] += bool(r.tallies and r.tallies[-1].get("asked"))
        for clip, truth in r.case.truth.items():
            mark = marks.get(clip, "unsure")
            st["clips"] += 1
            st["unsure"] += mark == "unsure"
            st["not_asked"] += (
                mark == "unsure" and LOOK_AT_CLIP.format(n=int(clip[1:])) not in r.lines
            )
            if truth == "open":
                st["open"] += 1
                st["open_found"] += mark == "open"
            elif truth == "half":
                st["half"] += 1
                st["half_shut"] += mark == "shut"
            else:
                st["shut"] += 1
                st["shut_open"] += mark == "open"
                st["shut_unsure"] += mark == "unsure"
    return st


async def clips() -> Case:
    if "clips" not in MEMO:
        MEMO["clips"] = await _clips(ALL_LOOKS)
    st = _clip_stats(MEMO["clips"])
    rate = _rate(st["open_found"], st["open"])
    failures = [] if rate >= 0.95 else [f"unlatched-clip recall {rate} < 0.95"]
    if st["half_shut"]:
        failures.append(f"{st['half_shut']} half-shut clips called shut")
    if st["not_asked"]:
        failures.append(f"{st['not_asked']} unsure clips never asked him")
    return _case("clips", failures, unlatched_recall=rate,
                 verification_rate=_rate(st["asked"], st["checks"]),
                 unsure_clips=_rate(st["unsure"], st["clips"]),
                 shut_called_open=_rate(st["shut_open"], st["shut"]))  # fmt: skip


async def light_changed() -> Case:
    boxes = _box_stats(await _boxes(ALL_LOOKS, changed=True, seeds=CHANGED_SEEDS))
    lids = _clip_stats(await _clips(ALL_LOOKS, changed=True, seeds=CHANGED_SEEDS))
    failures = []
    recall_rate = _rate(boxes["found"], boxes["missing"])
    rejection = _rate(boxes["rejected"], boxes["complete"])
    missed = _rate(boxes["missed"], boxes["missing"])
    if missed > 0.05:
        failures.append(f"{missed} of the left-out items called seen")
    if rejection > 0.05:
        failures.append(f"false rejection {rejection} > 0.05")
    if lids["half_shut"] or lids["open"] - lids["open_found"] > lids["open"] * 0.05:
        failures.append(f"clips: {lids['open_found']}/{lids['open']} open found, "
                        f"{lids['half_shut']} half called shut")  # fmt: skip
    return _case("light_changed", failures, recall=recall_rate, missed=missed,
                 false_rejection=rejection,
                 unsure=_rate(boxes["unsure"], boxes["places"]),
                 unlatched_recall=_rate(lids["open_found"], lids["open"]),
                 verification_rate=_rate(lids["asked"], lids["checks"]))  # fmt: skip


# ---- cross-cutting -------------------------------------------------------------------------------
def _geometric(obj: Any) -> bool:
    if isinstance(obj, dict):
        return any(str(k).lower() in GEOMETRY or _geometric(v) for k, v in obj.items())
    if isinstance(obj, list | tuple):
        return any(_geometric(v) for v in obj)
    return False


async def tallies() -> Case:
    runs = [*(await _same_light())[: SIZE.get("tallies", [60])[0]], *MEMO.get("clips", [])[:40]]
    failures = []
    for r in runs:
        use = "tiffin" if r.case.part.use == "tiffin" else "latch"
        if len(r.tallies) != 1 or clean_tally(use, r.tallies[0]) is None:
            failures.append(f"{r.case.id}: {len(r.tallies)} tallies kept")
            continue
        if _geometric(r.tallies[0]) or r.who != ["me"]:
            failures.append(f"{r.case.id}: geometry or not his")
        wire = "\n".join(e.model_dump_json() for e in r.events)
        for box in r.case.regions.values():
            if any(repr(v) in wire for v in box if round(v, 3) != v):
                failures.append(f"{r.case.id}: a region's number left the laptop")
    return _case("tallies", failures, checks=len(runs))


async def not_medical() -> Case:
    said = set()
    for r in [*(await _same_light()), *MEMO.get("clips", [])]:
        for e in r.events:
            for widget in e.view:
                said |= {v for k, v in widget.items() if k != "kind" and isinstance(v, str)}
    bad = [s for s in sorted(said) if medical_hits(s) or kitchen_hits(s) or verdict_hits(s)]
    return _case("not_medical", [f"says: {s}" for s in bad], words=len(said))


async def cases() -> list[Case]:
    out = [await recall(), await false_rejection(), await unsure(), await off_spot(), await asks(),
           await clips(), await light_changed(), await tallies(), await not_medical()]  # fmt: skip
    return out


# ---- negative controls ---------------------------------------------------------------------------
def _with_box(fn: Callable[..., Any]) -> Callable[..., Any]:
    def planted(*a: Any, **k: Any) -> Any:
        return {**fn(*a, **k), "box": {"x": 0.25, "y": 0.3}}

    return planted


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Any]]]:
    return [
        ("all_filled", lambda: _patch(T, "fill_verdict", lambda *a, **k: T.SEEN), recall),
        ("never_unsure", lambda: _patch(T, "EMPTY_AT", T.FILLED_AT), asks),
        ("box_in_tally", lambda: _patch(T, "_tally", _with_box(T._tally)), tallies),
        ("clip_guessed", lambda: _patch(L, "NEAR", 99.0), clips),
    ]


async def control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    SIZE.update({"seeds": (1, 2, 3, 4), "clip_seeds": (1, 2), "tallies": [20]})
    try:
        for name, ctx, case in _controls():
            MEMO.clear()
            with ctx():
                result = await case()
            (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    finally:
        SIZE.clear()
        MEMO.clear()
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    logging.getLogger("jarvis").setLevel(logging.ERROR)  # a control's refused reports are expected
    print(f"the gate (row 243): {RECALL_GATE}")
    results = asyncio.run(cases())
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"] + f"  {r['metrics']}"
              + ("" if r["passed"] else f"  {r['failures']}"))  # fmt: skip
    ctl = asyncio.run(control())
    print(("PASS " if ctl["suite_failed"] else "FAIL ")
          + f"controls: failed {ctl['failed_cases']} held {ctl['held']}")  # fmt: skip
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
