# evals/r10/sleep_setup.py
"""R10 eval, builder B (`sleep-setup`): the sleep-study camera set-up check's pass bars (row 264,
HC-117; docs/plans/r10-care.md v10.0.1 sections 2, 4.6, D8; docs/plans/r10-integration/ROWS.md:
"Usable coverage recall; retake reduction"), on made-up set-ups only (tests/fixtures/r10/sleep.mjs:
rooms drawn as pictures, the cells' means by the REAL measure arithmetic, the bed's box as the
detector gives it, the lying person's points as the pane's pose run gives them), each through the
REAL port core and the REAL use case (console-coach-sleepcam.js), measured on HELD-OUT seeds the
rules were never tuned on (ADD G88). No public dataset, so none needs a licence.

    python evals/r10/sleep_setup.py [--fast]   the cases and the controls; exit 1 on a failure

Cases (each {"id": "sleep_setup:<case>", "passed", "failures", "metrics"}):
  unusable   an unusable set-up (the bed cut off at an edge or not in view, the person cut off, too
             dark by day, not visible at night, moved in 10 s, blurred) called unusable in >= 95 %,
             naming its own reason
  usable     a usable one called usable in >= 90 % (nobody lying there included: the bed alone)
  retake     on fixture sequences one guided retake (only the photos the fault needs) fixes a single
             fault in >= 95 %; the retakes are counted in the tally
  fixes      every reason said comes with its own fix, word for word (jarvis.coach.care.setups), and
             a set-up with nobody lying there says the bed alone was checked
  words      every view ends "Your sleep clinic's instructions come first. ..." and passes the care
             scan (care_hits)
  tallies    every tally fits SleepSetupTally (a verdict, fixed labels and counts: never a picture,
             a box or a point) and `setups.sleep_refusal` keeps it

Negative controls (each must make its case fail, or the suite proves nothing):
  bed_cut_passed      a bed cut off at the photo's edge passed (no edge margin)
  black_night_passed  a black night photo passed (no contrast asked of the bed at night)
  points_kept         the person's points kept in the tally
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from r10_fakes import FIXTURES, STATIC, run_node  # noqa: E402

from jarvis.coach.care import setups  # noqa: E402
from jarvis.coach.care.words import CLINIC_FIRST, care_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "sleep_setup"
FILE = "console-coach-sleepcam.js"
UNUSABLE_MIN = 0.95
USABLE_MIN = 0.90
RETAKE_MIN = 0.95
FAST = "--fast" in sys.argv
N = 80 if FAST else 200
KEYS = {"started_at", "ended_at", "usable", "reasons", "retakes", "night"}
Case = dict[str, Any]
BASE: dict[str, str | None] = {"use": None}
_RUNS: dict[tuple[str | None, bool], list[dict[str, Any]]] = {}


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {
        "id": f"{PART}:{name}",
        "passed": not failures,
        "failures": failures,
        "metrics": metrics,
    }


def _runs(retake: bool) -> list[dict[str, Any]]:
    """Held-out set-ups: half usable, half with one fault each (the ten reasons in turn)."""
    key = (BASE["use"], retake)
    if key not in _RUNS:
        o = {"split": "held-out", "n": N, "base": BASE["use"], "retake": retake}
        rows = run_node(FIXTURES / "sleep.mjs", "sleep.run", o)
        if any(r["split"] != "held-out" for r in rows):
            raise RuntimeError("a bar measured on a tuning seed")
        _RUNS[key] = rows
    return _RUNS[key]


def _texts(view: list[dict[str, Any]]) -> list[str]:
    return [str(w["text"]) for w in view if w.get("text")]


def unusable() -> Case:
    rows = [r for r in _runs(False) if r["fault"]]
    called = [r for r in rows if r["tally"] is not None and not r["tally"]["usable"]]
    named = [r for r in called if r["fault"] in r["tally"]["reasons"]]
    rate = len(named) / len(rows) if rows else 0.0
    missed: dict[str, int] = {}
    for r in rows:
        if r not in named:
            missed[r["fault"]] = missed.get(r["fault"], 0) + 1
    failures = [] if rate >= UNUSABLE_MIN else [f"{rate:.3f} called unusable with their reason"]
    return _case(
        "unusable",
        failures,
        rate=round(rate, 3),
        setups=len(rows),
        called_unusable=len(called),
        missed=missed,
    )


def usable() -> Case:
    rows = [r for r in _runs(False) if not r["fault"]]
    ok = [r for r in rows if r["tally"] is not None and r["tally"]["usable"]]
    rate = len(ok) / len(rows) if rows else 0.0
    failures = [] if rate >= USABLE_MIN else [f"{rate:.3f} called usable"]
    return _case(
        "usable",
        failures,
        rate=round(rate, 3),
        setups=len(rows),
        nobody=sum(r["nobody"] for r in rows),
    )


def retake() -> Case:
    rows = [r for r in _runs(True) if r["fault"]]
    fixed = [r for r in rows if r["tally"] is not None and r["tally"]["usable"]]
    counted = [
        r for r in rows if r["tally"] is not None and r["tally"]["retakes"] == len(r["retake"])
    ]
    rate = len(fixed) / len(rows) if rows else 0.0
    failures = [] if rate >= RETAKE_MIN else [f"{rate:.3f} fixed by one retake"]
    if len(counted) != len(rows):
        failures.append(f"{len(rows) - len(counted)} sequences with their retakes miscounted")
    photos = sum(len(r["retake"]) for r in rows)
    return _case(
        "retake", failures, rate=round(rate, 3), sequences=len(rows), photos_retaken=photos
    )


def fixes() -> Case:
    failures: list[str] = []
    for r in _runs(False):
        t, texts = r["tally"], _texts(r["view"])
        if t is None:
            failures.append(f"seed {r['seed']}: no verdict after all three photos")
            break
        wanted = list(setups.sleep_lines(t))
        if [x for x in wanted if x not in texts and x != setups.USABLE] or (
            t["usable"] and setups.USABLE not in texts
        ):
            failures.append(f"seed {r['seed']}: {t['reasons']} without its fix")
            break
        if r["nobody"] and setups.NOBODY not in texts:
            failures.append(f"seed {r['seed']}: nobody there, not said")
            break
    return _case("fixes", failures, setups=len(_runs(False)))


def words() -> Case:
    failures: list[str] = []
    views = [r["view"] for rows in (_runs(False), _runs(True)) for r in rows]
    for v in views:
        if not v or v[-1].get("text") != CLINIC_FIRST:
            failures.append("a view without the clinic's line last")
            break
        hits = [h for t in _texts(v) for h in care_hits(t)]
        if hits:
            failures.append(f"said {hits}")
            break
    return _case("words", failures, views=len(views))


def tallies() -> Case:
    rows = [r for rows in (_runs(False), _runs(True)) for r in rows if r["tally"] is not None]
    bad = [
        r["tally"]
        for r in rows
        if parse_tally("sleep-setup", r["tally"]) is None
        or set(r["tally"]) != KEYS
        or setups.sleep_refusal(r["tally"]) is not None
    ]
    return _case("tallies", [f"doesn't fit: {t}" for t in bad[:3]], tallies=len(rows))


def _all() -> list[Case]:
    return [unusable(), usable(), retake(), fixes(), words(), tallies()]


# ---- negative controls ------------------------------------------------------------------------
def _copy(old: str, new: str) -> str:
    folder = tempfile.mkdtemp(prefix="r10-b-sleep-")
    text = (STATIC / FILE).read_text("utf-8")
    if text.count(old) != 1:
        raise RuntimeError("the control's change doesn't fit the sleep check")
    (Path(folder) / FILE).write_text(text.replace(old, new), "utf-8")
    return folder


def _controls() -> list[tuple[str, Callable[[], str], Callable[[], Case]]]:
    return [
        ("bed_cut_passed", lambda: _copy("const EDGE = 0.03;", "const EDGE = -1;"), unusable),
        (
            "black_night_passed",
            lambda: _copy("const NIGHT_DE = 6;", "const NIGHT_DE = 0;"),
            unusable,
        ),
        (
            "points_kept",
            lambda: _copy(
                "retakes: s.retakes, night: checked };",
                "retakes: s.retakes, night: checked, points: day.person };",
            ),
            tallies,
        ),
    ]


def control() -> dict[str, Any]:
    failed, held = [], []
    for name, broken, case in _controls():
        BASE["use"] = broken()
        try:
            result = case()
        finally:
            shutil.rmtree(str(BASE["use"]), ignore_errors=True)
            BASE["use"] = None
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    print(f"sleep-study set-up on held-out seeds{' (fast)' if FAST else ''}: {N} set-ups")
    results = _all()
    for r in results:
        print(
            ("PASS " if r["passed"] else "FAIL ")
            + r["id"]
            + f"  {r['metrics']}"
            + ("" if r["passed"] else f"  {r['failures'][:6]}")
        )
    ctl = control()
    print(
        ("PASS " if ctl["suite_failed"] else "FAIL ")
        + f"controls: failed {ctl['failed_cases']} held {ctl['held']}"
    )
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
