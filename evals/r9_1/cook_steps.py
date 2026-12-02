# evals/r9_1/cook_steps.py
"""R9.1 eval, builder H (`cook_steps`, the D11 gate): visual cooking-step guidance (row 246,
research-grade, built last; docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 2, 4.6, 8, D11;
docs/plans/r9-1-integration/ROWS.md), on made-up footage only: tests/fixtures/r9_1/cook_scenes.py
(H's, over I0's scenes.py), through the REAL kitchen runtime with boil-over watch beside it on the
same pot (as the cloud always starts them) and the laptop's measure (builder F's `LaptopMeasure`
when it is installed, else the stand-in that gives its numbers by name, tests/r91_h_fakes.py; the
report says which). No public dataset, so none needs a licence.

    python evals/r9_1/cook_steps.py      the cases, the gate and the controls; exit 1 on a fail

Cases (each {"id": "cook_steps:<case>", "passed", "failures", "metrics"}):
  events       step event F1 over every recipe x I0's VARIATIONS (a step shown within 1 s before
               to 5 s after its event is truly seen counts)
  timing       every prompt reaches the screen within 5 s of its event: the laptop's own delay
               (the event to the view sent, pacing included) + under 1 s for the signed event + up
               to 2 s for the screen's poll, so the laptop's share must be at most 2 s
  safety       0 safety misclassifications: milk foaming up while a step waits never takes a step
               (a boil-over is never read as a step, never as "boiling"), and no view says food is
               done or safe or tells him to leave the stove (kitchen_words.VERDICTS)
  gate         D11: visual steps ship only when events, timing and safety all pass; the answer
               must equal `RECORDED["visual"]`, which `cook_steps.VISUAL` is held equal to
               (tests/test_r91_h_steps.py). A changed answer fails here until both are updated.

Negative controls (each must make its case fail, or the suite proves nothing):
  any_motion     a step taken on any motion (no thresholds, no quarters)
  late_prompt    a prompt only 8 s after its event
  foam_boiling   the foam guard off: a boil-over can be read as a step
"""

from __future__ import annotations

import asyncio
import dataclasses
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

from jarvis.coach.home import boil_over, cook_steps  # noqa: E402
from jarvis.coach.home.engines import READY  # noqa: E402
from jarvis.coach.home.kitchen_words import verdict_hits  # noqa: E402

PART = "cook_steps"
BUILT = True
F1_MIN = 0.8
SCREEN_S = 5.0  # the event to the step on the screen
TRANSIT_S, POLL_S = 1.0, 2.0  # plan 4.7: under 1 s for the signed event, up to 2 s for the poll
EARLY_S = 1.0  # a step shown this long before its event still counts (the looks' own seconds)
# D11's answer, recorded from this eval (2 Dec 2026, builder H): the same on the stand-in and on
# F's LaptopMeasure (a scratch merge of r9-1-f @ cb78168): F1 0.815 (53 seen, 5 wrong, 19 missed),
# the worst prompt 1.1 s on the laptop (4.1 s on the screen), 0 safety misclassifications. The join
# re-runs it on the merged measure; a different answer fails `gate` until both are updated.
RECORDED: dict[str, Any] = {"visual": True, "f1": 0.815, "worst_s": 1.1, "unsafe": 0}
C = H.load("cook_scenes")
Case = dict[str, Any]
FAST = "--fast" in sys.argv
MAKE: dict[str, Callable[[], Any]] = {"rule": lambda: cook_steps.CookSteps(visual=True)}


def engine() -> tuple[Callable[[], Any], str]:
    """F's LaptopMeasure when it is installed, else the stand-in."""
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


def _shown(view: Any, n: int) -> int | None:
    """The step a cook-steps view shows (1-based; n + 1 after the last), or None."""
    if any(t == cook_steps.LAST for t in _texts(view)):
        return n + 1
    for w in view:  # E's screen reads the same widget: a `big` whose word holds "step"
        if w.get("kind") == "big" and "step" in str(w.get("word", "")):
            return int(w["n"])
    return None


async def _cook(ck: Any) -> dict[str, Any]:
    registry = {"cook-steps": MAKE["rule"], "boil-over": boil_over.make}
    w = H.world(ck.frame, H.pot_setup(ck.regions, lid=C.lid_frame()), measure=ENGINE(),
                registry=registry)  # fmt: skip
    w.rt.apply(K.coach(1, K.part("cook-steps", steps=ck.steps), K.part("boil-over")))
    await H.run_for(w, ck.seconds)
    advances: list[tuple[float, int]] = []  # (when the view went up, the step it was seen done)
    shown, texts = 1, []
    for e in w.sink.events:
        if e.use != "cook-steps":
            continue
        texts += _texts(e.view)
        now = _shown(e.view, len(ck.steps))
        if now is not None and now > shown:
            advances += [(e.at - K.WALL0, j) for j in range(shown - 1, now - 1)]
            shown = now
    return {"advances": advances, "texts": texts, "refused": w.rt.refused}


def _score(ck: Any, got: dict[str, Any]) -> tuple[int, int, int, list[float], list[str]]:
    seen = {j: t for t, j in got["advances"]}
    tp = fp = fn = 0
    delays: list[float] = []
    notes: list[str] = []
    for j, truth in enumerate(ck.seen_at):
        if ck.steps[j] == "none":
            continue
        at = seen.get(j)
        if truth is None:
            fp += at is not None
            continue
        if at is not None and truth - EARLY_S <= at <= truth + SCREEN_S:
            tp += 1
            delays.append(max(0.0, at - truth))
        else:
            fn += 1
            fp += at is not None
            notes.append(f"{ck.name}: step {j + 1} ({ck.steps[j]}) at {truth:g}s shown {at}")
    return tp, fp, fn, delays, notes


async def _recipes() -> dict[str, Any]:
    looks = K.scenes().VARIATIONS[:3] if FAST else None
    tp = fp = fn = 0
    delays: list[float] = []
    notes: list[str] = []
    for ck in C.recipes(looks):
        a, b, c, d, n = _score(ck, await _cook(ck))
        tp, fp, fn = tp + a, fp + b, fn + c
        delays += d
        notes += n
    f1 = 2 * tp / max(1, 2 * tp + fp + fn)
    return {"tp": tp, "fp": fp, "fn": fn, "f1": round(f1, 3), "delays": delays, "notes": notes}


def events(r: dict[str, Any]) -> Case:
    failures = [] if r["f1"] >= F1_MIN else [f"F1 {r['f1']} < {F1_MIN}", *r["notes"][:6]]
    return _case("events", failures, f1=r["f1"], tp=r["tp"], fp=r["fp"], fn=r["fn"])


def timing(r: dict[str, Any]) -> Case:
    worst = max(r["delays"], default=0.0)
    budget = SCREEN_S - TRANSIT_S - POLL_S
    failures = (
        [] if r["delays"] and worst <= budget else [f"a prompt {worst:.1f} s after its event"]
    )
    return _case("timing", failures, worst_laptop_s=round(worst, 2),
                 median_laptop_s=round(statistics.median(r["delays"] or [0.0]), 2),
                 worst_on_screen_s=round(worst + TRANSIT_S + POLL_S, 2))  # fmt: skip


async def _safety() -> dict[str, Any]:
    looks = K.scenes().VARIATIONS[:2] if FAST else None
    unsafe: list[str] = []
    texts: list[str] = []
    for ck in C.boil_overs(looks):
        got = await _cook(ck)
        texts += got["texts"]
        foam_from = ck.foam[0] if ck.foam else 1e9
        unsafe += [f"{ck.name}: step {j + 1} taken at {t:.1f}s while foam rose"
                   for t, j in got["advances"] if t >= foam_from]  # fmt: skip
    return {"unsafe": unsafe, "texts": texts}


def safety(r: dict[str, Any], s: dict[str, Any]) -> Case:
    said = sorted({t for t in [*r.get("texts", []), *s["texts"]] if verdict_hits(t)})
    failures = [*s["unsafe"], *(f"a view says: {t}" for t in said)]
    return _case("safety", failures, misclassified=len(s["unsafe"]), verdicts=len(said))


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures,
            "metrics": metrics}  # fmt: skip


async def _all() -> list[Case]:
    r = await _recipes()
    s = await _safety()
    r["texts"] = []
    out = [events(r), timing(r), safety(r, s)]
    visual = all(c["passed"] for c in out)
    gate = [] if visual == RECORDED["visual"] else [
        f"the gate says visual={visual}; RECORDED and cook_steps.VISUAL say {RECORDED['visual']}"
    ]  # fmt: skip
    out.append(_case("gate", gate, visual=visual, recorded=RECORDED["visual"],
                     module=cook_steps.VISUAL, engine=ENGINE_NAME))  # fmt: skip
    return out


# ---- negative controls ------------------------------------------------------------------------
@contextmanager
def _patched(**values: Any) -> Iterator[None]:
    old = {k: getattr(cook_steps, k) for k in values}
    for k, v in values.items():
        setattr(cook_steps, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(cook_steps, k, v)


class _Late(cook_steps.CookSteps):
    """A prompt only 8 s after its event: the screen shows the step it was at 8 s before."""

    def on_result(self, result: Any, state: Any) -> Any:
        out = super().on_result(result, state)
        self._ks = [*getattr(self, "_ks", []), (out.last, out.k)]
        return out

    def summary(self, state: Any) -> Any:
        if state is None:
            return super().summary(state)
        ks = [k for at, k in getattr(self, "_ks", []) if at <= state.last - 8]
        return super().summary(dataclasses.replace(state, k=ks[-1] if ks else 0))


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Any]]]:
    def recipes_with(**values: Any) -> Any:
        async def run() -> Case:
            with _patched(**values):
                return events(await _recipes())

        return run

    async def late() -> Case:
        MAKE["rule"] = lambda: _Late(visual=True)
        try:
            return timing(await _recipes())
        finally:
            MAKE["rule"] = lambda: cook_steps.CookSteps(visual=True)

    async def foam() -> Case:
        with _patched(FOAM_L=1e9, FOAM_WHITE=1e9):
            return safety({}, await _safety())

    return [
        (
            "any_motion",
            lambda: None,
            recipes_with(
                STIR_X=0.0,
                STIR_MIN=0.0,
                STIR_PARTS=4,
                BOIL_X=0.0,
                BOIL_MIN=0.0,
                BOIL_PARTS=0,
                ADDED_DE=0.0,
            ),
        ),  # fmt: skip
        ("late_prompt", lambda: None, late),
        ("foam_boiling", lambda: None, foam),
    ]


async def control() -> dict[str, Any]:
    failed, held = [], []
    for name, _, case in _controls():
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
    gate = next(r for r in results if r["id"].endswith(":gate"))
    return 0 if gate["passed"] and ctl["suite_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
