# evals/r9_1/batter.py
"""R9.1 eval, builder H (`batter`): the dosa or idli batter fermentation check's pass bars (row 257;
docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 2, 4.6, 8; docs/plans/r9-1-integration/ROWS.md),
on made-up jars only: tests/fixtures/r9_1/jar_scenes.py (H's, over I0's scenes.py), checked as the
runtime checks (3 looks 1 s apart every 5 minutes, the stream closed between) with the laptop's
measure (builder F's `LaptopMeasure` when it is installed, else the stand-in that gives its
numbers by name, tests/r91_h_fakes.py; the report says which). A rise is a measure, never a
verdict on the food. No public dataset, so none needs a licence.

    python evals/r9_1/batter.py [--fast]   the cases and the controls; exit 1 on a failure

Cases (each {"id": "batter:<case>", "passed", "failures", "metrics"}):
  rise          every sure reading's top line within 10 % of the marked jar's height, over a
                14-hour night on every jar of `JARS` (I0's VARIATIONS and a dim grey night
                picture); the end's rise within 10 points of the truth
  bubbles       bubble-event precision >= 0.8 (a look that counts bubbles appearing or vanishing
                when they truly changed since the last look)
  repeatable    trend repeatability: the same frames give the same tallies, to the last digit
  doubled       "Your batter has doubled." once the rise reaches 100 %, never before; its words
                never give a verdict on the food
  tallies       every tally fits its model ({rise 0..300, bubbles, hours, per_hour})

Negative controls (each must make its case fail, or the suite proves nothing):
  jittered_level  the level wobbles from look to look, so the trend changes from run to run
  noise_bubbles   a bubble counter that counts noise (every spot is an event)
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import numpy as np  # noqa: E402
import r91_fakes as K  # noqa: E402
import r91_h_fakes as H  # noqa: E402

from jarvis.coach.home import batter  # noqa: E402
from jarvis.coach.home.engines import READY  # noqa: E402
from jarvis.coach.home.kitchen_words import BATTER_DOUBLED, verdict_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "batter"
BUILT = True
LEVEL_TOL = 0.10  # of the marked jar's height
RISE_TOL = 10  # points of rise at the end
PRECISION_MIN = 0.8
J = H.load("jar_scenes")
Case = dict[str, Any]
FAST = "--fast" in sys.argv
HOURS = 4.0 if FAST else J.HOURS
WRAP: dict[str, Callable[[Any], Any]] = {"engine": lambda m: m}


def engine() -> tuple[Callable[[], Any], str]:
    try:
        from jarvis.coach.home.measure import LaptopMeasure

        if LaptopMeasure().status() == READY:
            return LaptopMeasure, "F's LaptopMeasure"
    except ImportError:
        pass
    return H.HMeasure, "the stand-in (tests/r91_h_fakes.py)"


ENGINE, ENGINE_NAME = engine()


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures,
            "metrics": metrics}  # fmt: skip


def _night(jar: Any, *, seen: Callable[[float, Any], None] | None = None,
           hours: float = HOURS, target: int = 100) -> Any:  # fmt: skip
    part = K.part("batter", every_s=300, target=target)
    setup = {"session": part.model_dump(mode="json"), "slot": H.jar_setup(jar).for_part(part)}
    return H.drive(batter.make(), jar.frame, setup, H.check_times(hours * 3600.0),
                   measure=WRAP["engine"](ENGINE()), seen=seen)  # fmt: skip


def _jars() -> list[Any]:
    jars = J.jars()
    return [jars[0], jars[1], jars[-1]] if FAST else jars


def rise() -> Case:
    failures: list[str] = []
    worst, readings = 0.0, 0
    for jar in _jars():
        errs: list[float] = []

        def seen(t: float, s: Any, jar: Any = jar, errs: list[float] = errs) -> None:
            if s.fresh and s.top is not None:
                errs.append(abs(s.top - jar.level(t)) / (jar.bottom - jar.top))

        state = _night(jar, seen=seen)
        tally = batter.make().summary(state)["tally"]
        readings += len(errs)
        worst = max([worst, *errs])
        truth = round(jar.rise(HOURS * 3600.0) * 100)
        if not errs or max(errs) > LEVEL_TOL:
            failures.append(f"{jar.name}: worst {max(errs, default=1.0):.3f} of the jar's height")
        if tally is None or abs(tally["rise"] - truth) > RISE_TOL:
            failures.append(f"{jar.name}: rise {tally and tally['rise']} vs {truth}")
    return _case("rise", failures, worst_of_height=round(worst, 3), readings=readings,
                 jars=len(_jars()))  # fmt: skip


def bubbles() -> Case:
    tp = fp = 0
    for jar in _jars():
        last: dict[str, float] = {}

        def seen(t: float, s: Any, jar: Any = jar, last: dict[str, float] = last) -> None:
            nonlocal tp, fp
            if s.in_check > 1 and s.events:
                tp += jar.changed(last["t"], t)
                fp += not jar.changed(last["t"], t)
            last["t"] = t

        _night(jar, seen=seen, hours=min(HOURS, 4.0))
    precision = tp / max(1, tp + fp)
    failures = [] if tp and precision >= PRECISION_MIN else [f"precision {precision:.2f}"]
    return _case("bubbles", failures, precision=round(precision, 3), events=tp + fp)


def repeatable() -> Case:
    jar = _jars()[1]
    a = batter.make().summary(_night(jar, hours=3.0))["tally"]
    b = batter.make().summary(_night(jar, hours=3.0))["tally"]
    failures = [] if a is not None and a == b else [f"{a} != {b}"]
    return _case("repeatable", failures, per_hour=a and a["per_hour"], rise=a and a["rise"])


def doubled() -> Case:
    jar = J.batter(3, hours=4.0, peak=1.6)
    said: list[tuple[float, int, list[str]]] = []

    def seen(t: float, s: Any) -> None:
        out = batter.make().summary(s)
        texts = [str(x.get("text")) for x in out["view"] if x.get("kind") == "line"]
        said.append((t, out["tally"]["rise"] if out["tally"] else 0, texts))

    _night(jar, seen=seen, hours=4.0)
    early = [r for _, r, texts in said if BATTER_DOUBLED in texts and r < 100]
    late = [r for _, r, texts in said if BATTER_DOUBLED not in texts and r >= 100]
    verdicts = sorted({t for _, _, texts in said for t in texts if verdict_hits(t)})
    failures = [*(["said before 100 %"] if early else []), *(["not said at 100 %"] if late else []),
                *(f"a verdict: {v}" for v in verdicts)]  # fmt: skip
    if not any(BATTER_DOUBLED in texts for _, _, texts in said):
        failures.append("never said")
    return _case("doubled", failures, looks=len(said))


def tallies() -> Case:
    jar = _jars()[0]
    kept: list[Any] = []
    _night(jar, hours=3.0, seen=lambda t, s: kept.append(batter.make().summary(s)["tally"]))
    bad = [t for t in kept if t is not None and parse_tally("batter", t) is None]
    return _case("tallies", [f"doesn't fit: {t}" for t in bad[:3]], tallies=len(kept))


def _all() -> list[Case]:
    return [rise(), bubbles(), repeatable(), doubled(), tallies()]


# ---- negative controls ------------------------------------------------------------------------
class _Jitter:
    """A measure whose level wobbles from look to look (a fresh random draw each run)."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner
        self.rng = np.random.default_rng()

    def __getattr__(self, name: str) -> Any:
        return getattr(self.inner, name)

    def measure(self, frame: Any, asks: Any, key: str) -> Any:
        out = self.inner.measure(frame, asks, key)
        for got in out.values():
            if "level" in got:
                got["level"] = float(got["level"]) + float(self.rng.normal(0.0, 0.02))
        return out


class _Noisy:
    """A bubble counter that counts noise: every spot it sees is an event."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner

    def __getattr__(self, name: str) -> Any:
        return getattr(self.inner, name)

    def measure(self, frame: Any, asks: Any, key: str) -> Any:
        out = self.inner.measure(frame, asks, key)
        for got in out.values():
            if "appeared" in got:
                got["appeared"] = int(got.get("count", 0)) + 2
        return out


@contextmanager
def _wrapped(wrap: Callable[[Any], Any]) -> Iterator[None]:
    WRAP["engine"] = wrap
    try:
        yield
    finally:
        WRAP["engine"] = lambda m: m


def _controls() -> list[tuple[str, Callable[[Any], Any], Callable[[], Case]]]:
    return [("jittered_level", _Jitter, repeatable), ("noise_bubbles", _Noisy, bubbles)]


def control() -> dict[str, Any]:
    failed, held = [], []
    for name, wrap, case in _controls():
        with _wrapped(wrap):
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    print(f"measure: {ENGINE_NAME}{' (fast)' if FAST else ''}")
    results = _all()
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"] + f"  {r['metrics']}"
              + ("" if r["passed"] else f"  {r['failures'][:6]}"))  # fmt: skip
    ctl = control()
    print(("PASS " if ctl["suite_failed"] else "FAIL ")
          + f"controls: failed {ctl['failed_cases']} held {ctl['held']}")  # fmt: skip
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
