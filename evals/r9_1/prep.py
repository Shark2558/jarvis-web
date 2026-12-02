# evals/r9_1/prep.py
"""R9.1 eval, builder G (`prep`): the visual ingredient preparation checklist (row 244) against its
pass bars (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 2 and 8; docs/plans/
r9-1-integration/ROWS.md), on made-up footage only: tests/fixtures/r9_1/prep_scenes.py (4 to 8
empty bowls on his prep spots, each filling at its own second with chopped onion, green chillies,
rava, grated carrot, peas ...; a whole carrot, banana or apple put in a bowl; one bowl left empty;
one tipped into the pot after it filled; a hand passing over a bowl for 1.5 s; every session under
each of I0's VARIATIONS), played at 1 look a second on a fake clock through the REAL home runtime
(`jarvis.coach.home.runtime.HomeRuntime`, a fake RTSP source), with `objects` finding the whole
fruit and vegetables in their bowls (missed on some looks).

`measure` is the laptop's own (`jarvis.coach.home.measure.LaptopMeasure`, builder F) when it is
built, else G's stand-in with the same Lab maths; the output says which.

    python evals/r9_1/prep.py        runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "prep:<case>", "passed", "failures", "metrics"}):
  recall          row 244 visible ingredient recall >= 90 %: a bowl on his plan that filled (or a
                  whole fruit or vegetable put in it) ticks before the session ends (set-up and
                  session under the same light, on every clear picture: in colour and not washed
                  out); every variation's recall, the white bowls' and how long it took are
                  reported
  early           row 244: no bowl ticks before it fills (an empty bowl, a hand passing): 0
  corrections     row 244 checklist correction rate counted: his ticks (the bowls still waiting
                  when he is done) and unticks (any early tick) are folded into the kept tally,
                  each one a correction, and the rate is reported
  time            row 244 completion time kept: the tally's minutes run from the first look to the
                  last tick (to the end when not every bowl was seen)
  light_changed   the light changed since he marked the spots (set-up under the plain light):
                  recall reported, and still no early tick
  tallies         every session keeps one tally that fits PrepTally, his ("me"), with no geometry
                  key and no region's number
  not_medical     every word shown passes the kitchen scan and the cooking verdicts

Negative controls (each must make its case fail, or the suite proves nothing):
  tick_before_fill  a spot ticks on one filled look (a hand passing ticks its bowl)
  corrections_lost  his ticks and unticks are not counted
"""

from __future__ import annotations

import asyncio
import importlib.util
import logging
import statistics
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

from jarvis.coach.home import prep as P  # noqa: E402
from jarvis.coach.home.engines import READY  # noqa: E402
from jarvis.coach.home.kitchen_words import verdict_hits  # noqa: E402
from jarvis.coach.home.report import GEOMETRY, clean_tally  # noqa: E402
from jarvis.coach.words import medical_hits  # noqa: E402
from jarvis.meals.words import kitchen_hits  # noqa: E402

PART = "prep"
SEEDS = tuple(range(1, 9))
CHANGED_SEEDS = tuple(range(1, 5))
SECONDS = 60.0
TICK_LOOKS = 2.0  # a bowl may tick no sooner than this after it fills (3 looks a second apart)
GLARE_LIGHT = 1.3  # I0's VARIATIONS: light 1.4 (cool) washes pale food and steel out to white
Case = dict[str, Any]


def _fixtures() -> Any:
    name = "r91_prep_scenes"
    if name not in sys.modules:
        path = ROOT / "tests" / "fixtures" / "r9_1" / "prep_scenes.py"
        spec = importlib.util.spec_from_file_location(name, path)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


F = _fixtures()
S = F.S


def _engines() -> tuple[Callable[[], Any], str]:
    """The laptop's own measure once builder F's is built (merged), else G's stand-in."""
    from jarvis.coach.home import measure

    if measure.LaptopMeasure().status() == READY:
        return measure.LaptopMeasure, "laptop"
    return F.TS.LabMeasure, "stand-in"


ENGINE, ENGINE_NAME = _engines()
SIZE: dict[str, Any] = {}  # a control's smaller fixture sets
MEMO: dict[str, Any] = {}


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


class Watched(P.Prep):
    """The real rule, its last state kept for the eval (the exact second each bowl ticked)."""

    def __init__(self) -> None:
        self.last: Any = None

    def on_result(self, result: Any, state: Any) -> Any:
        self.last = super().on_result(result, state)
        return self.last


class Ran:
    def __init__(self, case: Any, w: Any, rule: Watched) -> None:
        self.id, self.bowls, self.look = case.id, dict(case.bowls), case.look
        self.regions = dict(case.scene.regions)
        self.events = list(w.sink.events)
        kept = w.sink.tallies()
        self.tallies = [dict(e.tally) for e in kept]
        self.who = [e.who for e in kept]
        st = rule.last
        self.ticked = {n: at - K.WALL0 for n, at in (st.ticked if st else ())}
        self.started = (st.started - K.WALL0) if st else 0.0


async def _session(case: Any) -> Ran:
    rule = Watched()
    seed = int(case.id.split("-")[1])
    w = K.kitchen(case.scene.frame, rule, objects=F.PrepObjects(case.bowls, seed=seed),
                  measure=ENGINE(), setups=case.setups.for_part)  # fmt: skip
    w.rt.apply(K.coach(1, case.part))
    while w.clock.t < case.seconds:
        await w.rt.step()
    w.rt.apply(K.coach(2))  # he taps Done: the session ends and its tally is kept
    await w.rt.step()
    return Ran(case, w, rule)


async def _sessions(looks: Sequence[Any], *, changed: bool = False,
                    seeds: Sequence[int] = SEEDS) -> list[Ran]:  # fmt: skip
    cases = F.prep_cases(ENGINE(), seeds=SIZE.get("seeds", seeds), looks=looks,
                         changed_light=changed, seconds=SECONDS)  # fmt: skip
    return [await _session(c) for c in cases]


async def _same() -> list[Ran]:
    if "same" not in MEMO:
        MEMO["same"] = await _sessions(SIZE.get("looks", S.VARIATIONS))
    return list(MEMO["same"])


def _filled(b: Any) -> bool:
    return bool(b.food or b.whole)


def _soonest(b: Any) -> float:
    """How soon after it fills a bowl may tick: 3 filled looks (2 s), or a whole fruit or
    vegetable found on 2 looks (1 s); the looks fall at whole seconds of the fake clock."""
    return (TICK_LOOKS if not b.whole else TICK_LOOKS - 1.0) - 0.05


def _stats(runs: Sequence[Ran]) -> dict[str, Any]:
    st: dict[str, Any] = {"filled": 0, "ticked": 0, "early": [], "lag": [], "whole": 0,
                          "whole_ticked": 0, "white": 0, "white_ticked": 0}  # fmt: skip
    for r in runs:
        for n, b in r.bowls.items():
            at = r.ticked.get(n)
            if at is not None and (not _filled(b) or at < b.at + _soonest(b)):
                st["early"].append(f"{r.id} s{n} ({b.food or b.whole or 'empty'}) at {at:.1f}")
            if _filled(b):
                st["filled"] += 1
                st["whole"] += bool(b.whole)
                st["white"] += b.dish == "white"
                if at is not None:
                    st["ticked"] += 1
                    st["whole_ticked"] += bool(b.whole)
                    st["white_ticked"] += b.dish == "white"
                    st["lag"].append(at - b.at)
    return st


def _rate(a: int, b: int) -> float:
    return round(a / b, 3) if b else 0.0


# ---- the cases -----------------------------------------------------------------------------------
def _clear(look: Any) -> bool:
    """A clear picture: in colour (the kitchen light on while he cooks) and not washed out."""
    return bool(not look.grey and look.light < GLARE_LIGHT)


RECALL_GATE = (
    "visible ingredient recall >= 0.90 on clear pictures (in colour, not washed out); every "
    "picture's recall is reported, not gated (he ticks what the camera can't tell from its bowl)"
)  # R9.1 review: the gate's own words, printed with the case


def recall_case(*, clear: float, every: float, bowls: int, lag: float | None, whole: str,
                white: str) -> Case:  # fmt: skip
    """Row 244's case: `clear` is the gate, `every` is reported only."""
    failures = (
        [] if clear >= 0.90 else [f"visible ingredient recall on clear pictures {clear} < 0.90"]
    )
    return _case("recall", failures, gate=RECALL_GATE, recall_clear_pictures_gated=clear,
                 recall_every_picture_not_gated=every, bowls=bowls, median_seconds=lag,
                 whole=whole, white_bowls=white)  # fmt: skip


async def recall() -> Case:
    """Recall on the clear pictures (rava, grated coconut or onion on a washed-out or grey night
    picture, or white coconut in a white bowl, can't be told from the bowl: he ticks those);
    every variation's recall and the white bowls' are reported."""
    runs = await _same()
    st = _stats([r for r in runs if _clear(r.look)])
    every = _stats(runs)
    lag = round(statistics.median(st["lag"]), 1) if st["lag"] else None
    return recall_case(clear=_rate(st["ticked"], st["filled"]),
                       every=_rate(every["ticked"], every["filled"]), bowls=st["filled"], lag=lag,
                       whole=f"{st['whole_ticked']}/{st['whole']}",
                       white=f"{st['white_ticked']}/{st['white']}")  # fmt: skip


async def early() -> Case:
    st = _stats(await _same())
    return _case("early", st["early"], early_ticks=len(st["early"]))


async def corrections() -> Case:
    failures, rates = [], []
    for r in await _same():
        if len(r.tallies) != 1:
            failures.append(f"{r.id}: {len(r.tallies)} tallies")
            continue
        kept = r.tallies[0]
        early = {n for n, b in r.bowls.items() if n in r.ticked
                 and (not _filled(b) or r.ticked[n] < b.at + _soonest(b))}  # fmt: skip
        waiting = [n for n in r.bowls if n not in r.ticked]  # he ticks these when he is done
        folded = P.fold_answers(kept, ticks=len(waiting), unticks=len(early))
        want = len(waiting) + len(early)
        if folded.get("corrected") != want or folded.get("seen") != kept["seen"] - len(early):
            failures.append(f"{r.id}: corrected {folded.get('corrected')} != {want}")
        if clean_tally("prep", folded) is None:
            failures.append(f"{r.id}: the folded tally doesn't fit")
        rates.append(want / max(1, kept["needed"]))
    rate = round(statistics.mean(rates), 3) if rates else 0.0
    return _case("corrections", failures, correction_rate=rate, sessions=len(rates))


async def time() -> Case:
    failures = []
    for r in await _same():
        if len(r.tallies) != 1:
            continue
        kept = r.tallies[0]
        done = len(r.ticked) == len(r.bowls)
        end = max(r.ticked.values()) if done else None
        minutes = kept["minutes"]
        if done and abs(minutes - (end - r.started) / 60) > 0.02:  # type: ignore[operator]
            failures.append(f"{r.id}: {minutes} min, the last tick at {end}")
        if not done and not (SECONDS - 3) / 60 <= minutes <= (SECONDS + 3) / 60:
            failures.append(f"{r.id}: {minutes} min for a session of {SECONDS} s")
    return _case("time", failures)


async def light_changed() -> Case:
    runs = await _sessions(S.VARIATIONS, changed=True, seeds=CHANGED_SEEDS)
    st = _stats(runs)
    rate = _rate(st["ticked"], st["filled"])
    return _case("light_changed", st["early"], recall=rate, early_ticks=len(st["early"]),
                 bowls=st["filled"])  # fmt: skip


def _geometric(obj: Any) -> bool:
    if isinstance(obj, dict):
        return any(str(k).lower() in GEOMETRY or _geometric(v) for k, v in obj.items())
    if isinstance(obj, list | tuple):
        return any(_geometric(v) for v in obj)
    return False


async def tallies() -> Case:
    failures = []
    runs = await _same()
    for r in runs:
        if len(r.tallies) != 1 or clean_tally("prep", r.tallies[0]) is None:
            failures.append(f"{r.id}: {len(r.tallies)} tallies kept")
            continue
        if _geometric(r.tallies[0]) or r.who != ["me"]:
            failures.append(f"{r.id}: geometry or not his")
        if r.tallies[0]["needed"] != len(r.bowls):
            failures.append(f"{r.id}: needed {r.tallies[0]['needed']} != {len(r.bowls)}")
        wire = "\n".join(e.model_dump_json() for e in r.events)
        for box in r.regions.values():
            if any(repr(v) in wire for v in box if round(v, 3) != v):
                failures.append(f"{r.id}: a region's number left the laptop")
    return _case("tallies", failures, sessions=len(runs))


async def not_medical() -> Case:
    said = set()
    for r in await _same():
        for e in r.events:
            for widget in e.view:
                said |= {v for k, v in widget.items() if k != "kind" and isinstance(v, str)}
    bad = [s for s in sorted(said) if medical_hits(s) or kitchen_hits(s) or verdict_hits(s)]
    return _case("not_medical", [f"says: {s}" for s in bad], words=len(said))


async def cases() -> list[Case]:
    return [await recall(), await early(), await corrections(), await time(),
            await light_changed(), await tallies(), await not_medical()]  # fmt: skip


# ---- negative controls ---------------------------------------------------------------------------
def _lost(tally: Any, ticks: int, unticks: int) -> dict[str, Any]:
    return dict(tally)


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Any]]]:
    return [
        ("tick_before_fill", lambda: _patch(P, "RUN", 1), early),
        ("corrections_lost", lambda: _patch(P, "fold_answers", _lost), corrections),
    ]


async def control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    SIZE.update({"seeds": (1, 2, 3), "looks": (S.Look(),)})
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
    logging.getLogger("jarvis").setLevel(logging.ERROR)
    print(f"the gate (row 244): {RECALL_GATE}")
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
