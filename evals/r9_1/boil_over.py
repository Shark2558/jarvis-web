# evals/r9_1/boil_over.py
"""R9.1 eval, builder H (`boil_over`): the boil-over early warning's pass bars (row 249; an EXTRA
warning only, never a fire or gas detector; docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 2,
4.6, 4.7, 8; docs/plans/r9-1-integration/ROWS.md), on made-up pots only: tests/fixtures/r9_1/
pot_scenes.py (H's, over I0's scenes.py) through the REAL kitchen runtime and the laptop's measure
(builder F's `LaptopMeasure` when it is installed, else the stand-in that gives its numbers by
name, tests/r91_h_fakes.py; the report says which). No public dataset, so none needs a licence.

    python evals/r9_1/boil_over.py [--fast]   the cases and the controls; exit 1 on a failure

Cases (each {"id": "boil_over:<case>", "passed", "failures", "metrics"}):
  recall        pre-overflow warning recall >= 90 %: warned at least 2 s before the foam reaches
                the rim, over the foam speeds x I0's VARIATIONS and two steamy pots
  false_alerts  at most 1 false alert per 30-minute synthetic meal (steam rising, a rolling boil,
                stirring, the lid on and off, a hand, a tube light's flicker, a light switched
                down and up), and none on I0's steam, rolling, stir, lid and hand pots
  spoken        the warning is the safety line word for word (`SAFETY_LINES`, the list the console
                speaks even with Voice off), it goes up as an urgent view (outside the pacing, at
                most one in 10 s) and the cloud pushes it as one urgent `kitchen_boil_over` alert
  extra_words   "This is an extra warning only. It is not a fire or gas detector." in every view of
                every session, the first included
  no_device     no kitchen module reaches a home device (JARVIS never controls the stove)
  tallies       every tally fits its model ({warnings, minutes, dismissed}) and holds no region

Negative controls (each must make its case fail, or the suite proves nothing):
  no_baseline     no baseline and no rise over 3 looks (bright bands are foam): steam alerts
  not_safety      the warning in other words, not in the safety list: Voice off would mute it
  no_extra_words  a session's views without the extra-warning words
  switches_stove  a kitchen module that switches a home device
"""

from __future__ import annotations

import asyncio
import statistics
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import r91_fakes as K  # noqa: E402
import r91_h_fakes as H  # noqa: E402

from jarvis.alerts import AlertResult  # noqa: E402
from jarvis.coach.home import boil_over  # noqa: E402
from jarvis.coach.home.engines import READY  # noqa: E402
from jarvis.coach.home.kitchen_words import BOIL_OVER, EXTRA_WARNING, SAFETY_LINES  # noqa: E402
from jarvis.coach.kitchen.boil_alert import BoilAlerts  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "boil_over"
BUILT = True
RECALL_MIN = 0.9
LEAD_S = 2.0
FALSE_PER_MEAL = 1
P = H.load("pot_scenes")
Case = dict[str, Any]
FAST = "--fast" in sys.argv
PLANTED: dict[str, str] = {}  # a control's extra module source (switches_stove)


def engine() -> tuple[Callable[[], Any], str]:
    try:
        from jarvis.coach.home.measure import LaptopMeasure

        if LaptopMeasure().status() == READY:
            return LaptopMeasure, "F's LaptopMeasure"
    except ImportError:
        pass
    return H.HMeasure, "the stand-in (tests/r91_h_fakes.py)"


ENGINE, ENGINE_NAME = engine()


def _texts(view: Any) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures,
            "metrics": metrics}  # fmt: skip


async def _watch(pot: Any, seconds: float | None = None) -> Any:
    w = H.world(pot.frame, H.pot_setup(pot.regions, lid=P.lid_frame(9)), measure=ENGINE())
    w.rt.apply(K.coach(1, K.part("boil-over", until=K.WALL0 + 7200.0)))
    await H.run_for(w, seconds if seconds is not None else pot.seconds)
    w.rt.apply(K.coach(2))  # he stops the watch: its tally goes up
    await H.run_for(w, (seconds if seconds is not None else pot.seconds) + 1.0)
    return w


def _warnings(w: Any) -> list[float]:
    """Each new warning's time (the warning number rises), from the urgent views."""
    out, last = [], 0
    for e in w.sink.events:
        if BOIL_OVER not in _texts(e.view):
            continue
        n = next((x["n"] for x in e.view if x.get("word") == "warnings"), last + 1)
        if n > last:
            out.append(e.at - K.WALL0)
            last = n
    return out


SEEN: dict[str, Any] = {"events": []}


async def recall() -> Case:
    pots = P.recall_pots()[:: 3 if FAST else 1]
    leads, missed = [], []
    for pot in pots:
        w = await _watch(pot)
        SEEN["events"] += w.sink.events
        warned = _warnings(w)
        lead = pot.over_rim_at - warned[0] if warned else None
        if lead is None or lead < LEAD_S:
            missed.append(f"{pot.name}: lead {lead}")
        else:
            leads.append(lead)
    rate = len(leads) / max(1, len(pots))
    failures = [] if rate >= RECALL_MIN else [f"recall {rate:.2f} < {RECALL_MIN}", *missed]
    return _case("recall", failures, recall=round(rate, 3), pots=len(pots),
                 min_lead_s=round(min(leads, default=0.0), 1),
                 median_lead_s=round(statistics.median(leads or [0.0]), 1))  # fmt: skip


async def false_alerts() -> Case:
    scenes = K.scenes()
    pots = [P.Pot(k, scenes.pot(4, kind=k).frame, dict(scenes.pot(4, kind=k).regions), None, 90.0)
            for k in ("steam", "rolling", "stir", "lid", "hand")]  # fmt: skip
    minutes = 6.0 if FAST else P.MEAL_S / 60.0
    meals = [P.meal(seconds=minutes * 60.0),
             P.meal(look=scenes.Look(light=0.6, tint="warm", noise=6.0, shake=2),
                    seconds=minutes * 60.0)]  # fmt: skip
    failures, counts = [], {}
    for pot in [*pots, *meals]:
        w = await _watch(pot)
        SEEN["events"] += w.sink.events
        n = len(_warnings(w))
        counts[pot.name] = n
        allowed = FALSE_PER_MEAL if pot.name.startswith("meal") else 0
        if n > allowed:
            failures.append(f"{pot.name}: {n} false alerts")
    per_meal = max(v for k, v in counts.items() if k.startswith("meal"))
    short = sum(v for k, v in counts.items() if not k.startswith("meal"))
    return _case("false_alerts", failures, per_meal=per_meal, minutes_a_meal=minutes,
                 short_pots=short)  # fmt: skip


class _Alerts:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    async def send(self, uid: str, text: str, *, kind: str, silent: bool = False,
                   photo: bytes | None = None) -> AlertResult:  # fmt: skip
        self.sent.append((text, kind))
        return AlertResult(sent=True)


async def spoken() -> Case:
    w = await _watch(P.foaming(rise_s=20.0))
    urgent = [e for e in w.sink.events if e.tally is None and any(is_line(x) for x in e.view)]
    failures = []
    said = {x.get("text") for e in w.sink.events for x in e.view if x.get("kind") == "line"}
    warning = [t for t in said if t and "boil over" in str(t).lower()]
    if not warning or any(t not in SAFETY_LINES for t in warning):
        failures.append(f"the warning is not a safety line: {warning}")
    if not urgent:
        failures.append("no urgent view went up")
    gaps = [b.at - a.at for a, b in zip(urgent, urgent[1:], strict=False)]
    if any(g < 9.9 for g in gaps):
        failures.append("urgent views closer than 10 s")
    alerts = _Alerts()
    push = BoilAlerts(alerts, clock=lambda: K.WALL0)
    for e in urgent:
        await push.warn("u_eval", e)
    if alerts.sent != [(BOIL_OVER, "kitchen_boil_over")] * len({_n(e) for e in urgent}):
        failures.append(f"the pushes: {alerts.sent}")
    return _case("spoken", failures, urgent_views=len(urgent), pushes=len(alerts.sent))


def is_line(widget: Any) -> bool:
    return widget.get("kind") == "line" and widget.get("text") in SAFETY_LINES


def _n(e: Any) -> int:
    return int(next((x["n"] for x in e.view if x.get("word") == "warnings"), 0))


async def extra_words() -> Case:
    w = await _watch(P.foaming(rise_s=30.0), seconds=60.0)
    views = [e for e in [*w.sink.events, *SEEN["events"]] if e.tally is None]
    bare = [e for e in views if EXTRA_WARNING not in _texts(e.view)]
    first = [e for e in w.sink.events if e.tally is None][:1]
    failures = [f"{len(bare)} views without the extra-warning words"] if bare else []
    if not first or EXTRA_WARNING not in _texts(first[0].view):
        failures.append("the session's first view lacks the extra-warning words")
    return _case("extra_words", failures, views=len(views))


def no_device() -> Case:
    sources = {p.name: p.read_text("utf-8") for p in H.kitchen_modules(ROOT / "src" / "jarvis")}
    sources |= PLANTED
    hits = {name: found for name, src in sources.items() if (found := H.device_calls(src))}
    return _case("no_device", [f"{k}: {v}" for k, v in hits.items()], modules=len(sources))


def tallies() -> Case:
    kept = [e.tally for e in SEEN["events"] if e.tally is not None]
    bad = [t for t in kept if parse_tally("boil-over", t) is None]
    wire = "\n".join(e.model_dump_json() for e in SEEN["events"])
    leaks = [k for k in ('"box"', '"regions"', '"shares"', '"rim"', '"f1"') if k in wire]
    failures = [*(f"a tally that doesn't fit: {t}" for t in bad[:3]), *(f"on the wire: {k}"
                for k in leaks)]  # fmt: skip
    return _case("tallies", failures, tallies=len(kept))


async def _all() -> list[Case]:
    SEEN["events"] = []
    out = [await recall(), await false_alerts(), await spoken(), await extra_words()]
    return [*out, no_device(), tallies()]


# ---- negative controls ---------------------------------------------------------------------------
@contextmanager
def _patched(**values: Any) -> Iterator[None]:
    old = {k: getattr(boil_over, k) for k in values}
    for k, v in values.items():
        setattr(boil_over, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(boil_over, k, v)


def _no_baseline(levels: Any, base: Any) -> tuple[int, int]:
    """A foam line with no baseline: bright bands from the bottom, whatever they were before."""
    line = 0
    for lv in levels:
        if lv < 60.0:
            break
        line += 1
    return line, line


def _controls() -> list[tuple[str, Callable[[], Any]]]:
    async def no_baseline() -> Case:
        with _patched(_line=_no_baseline, _rose=lambda values: True, JUMP=99):
            return await false_alerts()

    async def not_safety() -> Case:
        with _patched(BOIL_OVER="Your pot may boil over soon."):
            return await spoken()

    async def no_extra() -> Case:
        with _patched(EXTRA_WARNING="Watching the pot."):
            return await extra_words()

    async def switches() -> Case:
        PLANTED["stove.py"] = "from jarvis.home.devices import DeviceService\n"
        try:
            return no_device()
        finally:
            PLANTED.clear()

    return [("no_baseline", no_baseline), ("not_safety", not_safety),
            ("no_extra_words", no_extra), ("switches_stove", switches)]  # fmt: skip


async def control() -> dict[str, Any]:
    failed, held = [], []
    for name, case in _controls():
        SEEN["events"] = []
        result = await case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    print(f"measure: {ENGINE_NAME}{' (fast)' if FAST else ''}")
    with H.steady_looks():
        results = asyncio.run(_all())
        for r in results:
            print(("PASS " if r["passed"] else "FAIL ") + r["id"] + f"  {r['metrics']}"
                  + ("" if r["passed"] else f"  {r['failures'][:6]}"))  # fmt: skip
        ctl = asyncio.run(control())
    print(("PASS " if ctl["suite_failed"] else "FAIL ")
          + f"controls: failed {ctl['failed_cases']} held {ctl['held']}")  # fmt: skip
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
