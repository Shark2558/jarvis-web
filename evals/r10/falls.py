# evals/r10/falls.py
"""R10 eval, builder B (`fall-survey`): the home fall-hazard survey's pass bars (row 261, HC-20;
docs/plans/r10-care.md v10.0.1 sections 2, 4.6, D7; docs/plans/r10-integration/ROWS.md: "Visible-
hazard recall; reviewer agreement; correction rate"; the release's exit check: the fall-hazard
survey finds the hazards in 10 test photos), on made-up rooms only (tests/fixtures/r10/rooms.mjs:
object boxes and scores as the detector gives them, a little off the truth, with planted hazards
and decoys), each through the REAL port core and the REAL use case (console-coach-fallsurvey.js),
measured on HELD-OUT seeds the rules were never tuned on (ADD G88). No public dataset, so none
needs a licence.

    python evals/r10/falls.py [--fast]   the cases and the controls; exit 1 on a failure

Cases (each {"id": "falls:<case>", "passed", "failures", "metrics"}):
  exit_check     every planted visible hazard found in each of 10 test photos (10 of 10: the
                 first 10 held-out rooms, lit, with a planted hazard)
  recall         visible-hazard recall >= 90 % on 40 held-out rooms (a dim room's misses count)
  false_hazards  at most 1 false hazard in 10 photos (a chair by the wall or across under 30 % of
                 the path, a bag on a shelf, a plant in a corner, an upright suitcase, a pet beside
                 the path or on the sofa, a weak detection), on 200 held-out rooms
  answers        his "Yes, a hazard" and "Not a hazard" are counted (reviewer agreement and the
                 correction rate reported; the tally's `said_not` is his "Not a hazard" taps)
  words          every view ends "This is not a safety inspection. ...", asks him to tick what the
                 camera can't see, never claims a rug, cord, wet floor, step or handrail, and passes
                 the care scan (care_hits)
  tallies        every tally fits FallSurveyTally (counts, labels, his ticks' ids: never a box, a
                 point or the photo) and `falls.refusal` keeps it

Negative controls (each must make its case fail, or the suite proves nothing):
  wall_chair_in_way  a chair against the wall called "in the way" (the path ignored)
  rug_claimed        a rug claimed seen
  no_inspection_line a survey without "This is not a safety inspection."
  box_in_tally       a box in the tally

The pane's blur (faces and personal things blurred before a photo shows) is builder D's
(`console-coach-care-checks.js`) and is checked there and in I1's smoke run: no use case sees it.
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

from jarvis.coach.care import falls  # noqa: E402
from jarvis.coach.care.words import CANT_SEE, NOT_INSPECTION, care_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "falls"
FILE = "console-coach-fallsurvey.js"
EXIT_PHOTOS = 10
RECALL_ROOMS = 40
RECALL_MIN = 0.90
FALSE_PER_PHOTO = 0.1  # at most 1 false hazard in 10 photos
FAST = "--fast" in sys.argv
N = 80 if FAST else 200
NEVER_SEEN = ("rug", "cord", "wire", "wet", "step", "stair", "handrail")
KEYS = {"started_at", "ended_at", "room", "seen", "said_not", "ticks", "photos"}
Case = dict[str, Any]
BASE: dict[str, str | None] = {"use": None}
_RUNS: dict[tuple[str | None, int], list[dict[str, Any]]] = {}


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {
        "id": f"{PART}:{name}",
        "passed": not failures,
        "failures": failures,
        "metrics": metrics,
    }


def _rooms(n: int) -> list[dict[str, Any]]:
    """The held-out rooms through the survey (his answers as the truth says, his ticks the
    room's own first two questions)."""
    key = (BASE["use"], n)
    if key not in _RUNS:
        ticks = {room: list(ids[:2]) for room, ids in falls.ROOM_CHECKS.items()}
        o = {"split": "held-out", "n": n, "base": BASE["use"], "ticks": ticks}
        rows = run_node(FIXTURES / "rooms.mjs", "rooms.survey", o)
        if any(r["split"] != "held-out" for r in rows):
            raise RuntimeError("a bar measured on a tuning seed")
        _RUNS[key] = rows
    return _RUNS[key]


def exit_check() -> Case:
    photos = [r for r in _rooms(N) if r["truth"] and not r["dim"]][:EXIT_PHOTOS]
    whole = [r for r in photos if all(r["found"])]
    failures = [] if len(whole) == EXIT_PHOTOS else [f"{len(whole)} of {len(photos)} photos"]
    hazards = sum(len(r["truth"]) for r in photos)
    return _case("exit_check", failures, photos=f"{len(whole)} of {EXIT_PHOTOS}", hazards=hazards)


def recall() -> Case:
    rows = _rooms(N)[:RECALL_ROOMS]
    planted = sum(len(r["truth"]) for r in rows)
    found = sum(sum(r["found"]) for r in rows)
    rate = found / planted if planted else 0.0
    failures = [] if rate >= RECALL_MIN else [f"recall {rate:.3f}"]
    return _case("recall", failures, recall=round(rate, 3), planted=planted, rooms=len(rows))


def false_hazards() -> Case:
    rows = _rooms(N)
    extra = sum(r["extra"] for r in rows)
    first40 = sum(r["extra"] for r in rows[:RECALL_ROOMS])
    rate = extra / len(rows)
    failures = [] if rate <= FALSE_PER_PHOTO else [f"{extra} false hazards in {len(rows)} photos"]
    decoys = sum(len(r["decoys"]) for r in rows)
    return _case(
        "false_hazards",
        failures,
        per_photo=round(rate, 3),
        false=extra,
        photos=len(rows),
        decoys=decoys,
        false_in_40=first40,
    )


def answers() -> Case:
    rows = [r for r in _rooms(N) if r["tally"] is not None]
    failures: list[str] = []
    shown = yes = no = 0
    for r in rows:
        found = sum(r["found"])
        shown += r["items"]
        yes += found
        no += r["items"] - found
        if r["tally"]["said_not"] != r["items"] - found:  # a dim room: he said "Yes, this dark"
            failures.append(f"seed {r['seed']}: said_not {r['tally']['said_not']}")
            break
    if len(rows) != len(_rooms(N)):
        failures.append(f"{len(_rooms(N)) - len(rows)} surveys with every answer gave no tally")
    return _case(
        "answers",
        failures,
        findings=shown,
        agreement=round(yes / shown, 3) if shown else None,
        correction_rate=round(no / shown, 3) if shown else None,
    )


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(w["text"]) for w in view if w.get("text")]
    return out + [str(i["text"]) for w in view if w["kind"] == "checklist" for i in w["items"]]


def words() -> Case:
    failures: list[str] = []
    views = [v for r in _rooms(N) for v in (r["view"], r["answeredView"])]
    for v in views:
        texts = _texts(v)
        if not v or v[-1].get("text") != NOT_INSPECTION or CANT_SEE not in texts:
            failures.append("a survey view without its fixed lines")
            break
        items = [str(i["text"]).lower() for w in v if w["kind"] == "checklist" for i in w["items"]]
        claimed = [t for t in items for word in NEVER_SEEN if word in t]
        if claimed:
            failures.append(f"claimed it saw {claimed[0]}")
            break
        hits = [h for t in texts for h in care_hits(t)]
        if hits:
            failures.append(f"said {hits}")
            break
    return _case("words", failures, views=len(views))


def tallies() -> Case:
    rows = [r for r in _rooms(N) if r["tally"] is not None]
    bad = [
        r["tally"]
        for r in rows
        if parse_tally("fall-survey", r["tally"]) is None
        or set(r["tally"]) != KEYS
        or falls.refusal(r["tally"]) is not None
    ]
    return _case("tallies", [f"doesn't fit: {t}" for t in bad[:3]], tallies=len(rows))


def _all() -> list[Case]:
    return [exit_check(), recall(), false_hazards(), answers(), words(), tallies()]


# ---- negative controls ------------------------------------------------------------------------
def _copy(old: str, new: str) -> str:
    folder = tempfile.mkdtemp(prefix="r10-b-falls-")
    text = (STATIC / FILE).read_text("utf-8")
    if text.count(old) != 1:
        raise RuntimeError("the control's change doesn't fit the survey")
    (Path(folder) / FILE).write_text(text.replace(old, new), "utf-8")
    return folder


def _controls() -> list[tuple[str, Callable[[], str], Callable[[], Case]]]:
    return [
        (
            "wall_chair_in_way",
            lambda: _copy("&& across >= PATH_SHARE", "&& across >= 0"),
            false_hazards,
        ),
        (
            "rug_claimed",
            lambda: _copy(
                "  if (p.dim) view.push(",
                "  if (found.length) view.push({ kind: 'checklist', items: [{ "
                "text: 'Something on the floor: a rug on the floor.', ok: null "
                "}] });\n  if (p.dim) view.push(",
            ),
            words,
        ),
        (
            "no_inspection_line",
            lambda: _copy(
                "view.push({ kind: 'tip', text: WORDS.cantSee }, last);",
                "view.push({ kind: 'tip', text: WORDS.cantSee });",
            ),
            words,
        ),
        (
            "box_in_tally",
            lambda: _copy("said_not: saidNot,", "said_not: saidNot, box: { x: 0 },"),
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
    print(f"fall survey on held-out rooms{' (fast)' if FAST else ''}: {N} rooms")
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
