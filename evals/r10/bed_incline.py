# evals/r10/bed_incline.py
"""R10 eval, builder B (`bed-incline`): the head-of-bed incline's pass bars (row 273, HC-110;
docs/plans/r10-care.md v10.0.1 sections 2, 4.6, 4.8, D9; docs/plans/r10-integration/ROWS.md:
"Backrest angle MAE; setup-check completion rate"), on made-up gravity streams and side photos only
(tests/fixtures/r10/tilt.mjs), measured on HELD-OUT seeds the rules were never tuned on (ADD G88;
tests/fixtures/r10/seeds.mjs keeps the two splits apart). The sensor way runs the pure rule
(console-coach-tilt.js); the photo way runs the use case through the REAL port core
(console-coach-incline.js, tests/fixtures/r10/rooms.mjs drive). No public dataset, so none needs a
licence.

    python evals/r10/bed_incline.py [--fast]   the cases and the controls; exit 1 on a failure

Cases (each {"id": "bed_incline:<case>", "passed", "failures", "metrics"}):
  sensor      MAE <= 1.5 degrees by the tilt sensor (0..80 degrees, sensor noise, a bump, a floor or
              mattress that isn't level, the phone on its side or face down, a few turned between
              Zero and Measure); every knock refused ("Hold still"), no still stream refused
  photo       MAE <= 3 degrees by the photo's four taps (portrait and landscape, a little off
              upright or side on); every photo taken more than 5 degrees from upright refused
  clinician   with his clinician's range: inside, below or above as the true angle says (farther
              from the range's ends than the way's own bar); with none: "Your clinician's angle
              isn't set. JARVIS never suggests one." on every card, never a range
  completion  the setup-check completion rate: checks started and finished (the sensor way within
              one retry; the photo way, a photo taken upright), reported; every sensor check
              finishes
  words       every card holds "This measures the angle only. Your clinician decides the angle." and
              passes the care scan (care_hits)
  tallies     every tally fits BedInclineTally (numbers and fixed labels only: never a tap, a point
              or a sample)

Negative controls (each must make its case fail, or the suite proves nothing):
  no_zero          the zero is never taken, so the floor's own tilt stays in the angle
  suggested_angle  with no clinician's range the card suggests one ("Aim for 30-45")
  tilted_photo     the photo way takes a phone tilted past 5 degrees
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

from jarvis.coach.care.words import ANGLE_ONLY, NO_ANGLE, care_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "bed_incline"
SENSOR_MAE = 15  # tenths of a degree (plan section 2: 1.5 degrees)
PHOTO_MAE = 30  # tenths (3 degrees)
RANGE = {"bed_from": 30, "bed_to": 45}
FAST = "--fast" in sys.argv
N = 60 if FAST else 200
TILT = FIXTURES / "tilt.mjs"
Case = dict[str, Any]
BASE: dict[str, str | None] = {"tilt": None, "incline": None, "zero": None}


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {
        "id": f"{PART}:{name}",
        "passed": not failures,
        "failures": failures,
        "metrics": metrics,
    }


def _held(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if any(r["split"] != "held-out" for r in rows):
        raise RuntimeError("a bar measured on a tuning seed")
    return rows


def _sensor(clinician: dict[str, int] | None = None) -> list[dict[str, Any]]:
    o = {
        "split": "held-out",
        "n": N,
        "base": BASE["tilt"],
        "clinician": clinician,
        "noZero": BASE["zero"] == "off",
    }
    return _held(run_node(TILT, "tilt.sensorRun", o))


def _photo(clinician: dict[str, int] | None = None) -> list[dict[str, Any]]:
    return _held(
        run_node(
            TILT,
            "tilt.photoRun",
            {"split": "held-out", "n": N, "base": BASE["incline"], "clinician": clinician},
        )
    )


def _mae(rows: list[dict[str, Any]]) -> float:
    got = [abs(r["got"] - r["truth"]) for r in rows if r["got"] is not None]
    return sum(got) / len(got) if got else float("inf")


def sensor() -> Case:
    rows = _sensor()
    mae, failures = _mae(rows), []
    if mae > SENSOR_MAE:
        failures.append(f"MAE {mae / 10:.2f} degrees")
    knocks = [r for r in rows if r["bumped"]]
    if any(not r["refused"] for r in knocks):
        failures.append("a knock gave a reading")
    if any(r["refused"] for r in rows if not r["bumped"]):
        failures.append("a still stream was refused")
    return _case(
        "sensor",
        failures,
        mae_degrees=round(mae / 10, 3),
        streams=len(rows),
        knocks=len(knocks),
        side=sum(r["side"] for r in rows),
        face_down=sum(r["faceDown"] for r in rows),
        turned=sum(r["turned"] for r in rows),
    )


def photo() -> Case:
    rows = _photo()
    upright = [r for r in rows if not r["tilted"]]
    tilted = [r for r in rows if r["tilted"]]
    mae, failures = _mae(upright), []
    if mae > PHOTO_MAE:
        failures.append(f"MAE {mae / 10:.2f} degrees")
    if any(r["got"] is not None for r in tilted):
        failures.append(f"{sum(r['got'] is not None for r in tilted)} tilted photos measured")
    if any(r["got"] is None for r in upright):
        failures.append(f"{sum(r['got'] is None for r in upright)} upright photos refused")
    return _case(
        "photo", failures, mae_degrees=round(mae / 10, 3), upright=len(upright), tilted=len(tilted)
    )


def _truth_side(truth: int, edge: int) -> str | None:
    """The true verdict; None within the way's own bar of the range's ends (either may be said)."""
    lo, hi = RANGE["bed_from"] * 10, RANGE["bed_to"] * 10
    if abs(truth - lo) <= edge or abs(truth - hi) <= edge:
        return None
    return "below" if truth < lo else "above" if truth > hi else "yes"


def _texts(view: list[dict[str, Any]] | None) -> list[str]:
    return [str(w.get("text")) for w in view or [] if w.get("text")]


def clinician() -> Case:
    failures: list[str] = []
    judged = agree = 0
    ways = (
        (_sensor(RANGE), SENSOR_MAE),
        ([r for r in _photo(RANGE) if r["got"] is not None], PHOTO_MAE),
    )
    for rows, edge in ways:
        for r in rows:
            side = _truth_side(r["truth"], edge)
            if side is None or r["tally"] is None:
                continue
            judged += 1
            agree += r["tally"]["inside"] == side
    if agree != judged:
        failures.append(f"{judged - agree} of {judged} verdicts against the true angle")
    unset = [*_sensor(None), *[r for r in _photo(None) if r["got"] is not None]]
    for r in unset:
        texts = _texts(r["view"])
        if r["tally"]["inside"] != "none" or NO_ANGLE not in texts:
            failures.append(f"seed {r['seed']}: no range set, yet {r['tally']['inside']}")
            break
        if any("–" in t or "aim" in t.lower() for t in texts):
            failures.append(f"seed {r['seed']}: a range of its own: {texts}")
            break
    return _case("clinician", failures, judged=judged, agreed=agree, unset=len(unset))


def completion() -> Case:
    s, p = _sensor(), _photo()
    s_done = sum(r["got"] is not None for r in s)
    p_done = sum(r["got"] is not None for r in p if not r["tilted"])
    p_upright = sum(not r["tilted"] for r in p)
    failures = [] if s_done == len(s) else [f"{len(s) - s_done} sensor checks never finished"]
    return _case(
        "completion",
        failures,
        sensor_rate=round(s_done / len(s), 3),
        retried=sum(r["retried"] for r in s),
        photo_rate=round(p_done / max(1, p_upright), 3),
        photo_retakes_asked=sum(r["tilted"] for r in p),
    )


def words() -> Case:
    failures: list[str] = []
    views = [r["view"] for r in [*_sensor(RANGE), *_photo(RANGE)] if r["view"]]
    for v in views:
        texts = _texts(v)
        hits = [h for t in texts for h in care_hits(t)]
        if hits:
            failures.append(f"said {hits}")
            break
        if any(w.get("kind") == "big" for w in v) and ANGLE_ONLY not in texts:
            failures.append("a card without the angle-only line")
            break
    return _case("words", failures, cards=len(views))


def tallies() -> Case:
    rows = [*_sensor(RANGE), *_photo(RANGE)]
    keys = {"started_at", "ended_at", "angle_d10", "way", "zeroed", "inside"}
    bad = [
        r["tally"]
        for r in rows
        if r["tally"] is not None
        and (parse_tally("bed-incline", r["tally"]) is None or set(r["tally"]) != keys)
    ]
    return _case("tallies", [f"doesn't fit: {t}" for t in bad[:3]], tallies=len(rows))


def _all() -> list[Case]:
    return [sensor(), photo(), clinician(), completion(), words(), tallies()]


# ---- negative controls ---------------------------------------------------------------------------
def _copy(name: str, old: str, new: str) -> str:
    folder = tempfile.mkdtemp(prefix="r10-b-incline-")
    text = (STATIC / name).read_text("utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"the control's change doesn't fit {name}")
    (Path(folder) / name).write_text(text.replace(old, new), "utf-8")
    return folder


def _controls() -> list[tuple[str, Callable[[], None], Callable[[], Case]]]:
    def no_zero() -> None:
        BASE["zero"] = "off"

    def suggested() -> None:
        BASE["tilt"] = _copy(
            "console-coach-tilt.js", ": WORDS.noAngle;", ": 'Aim for 30\\u201345\\u00b0.';"
        )

    def tilted() -> None:
        BASE["incline"] = _copy(
            "console-coach-incline.js", "const LEVEL_MAX = 5;", "const LEVEL_MAX = 90;"
        )

    return [
        ("no_zero", no_zero, sensor),
        ("suggested_angle", suggested, clinician),
        ("tilted_photo", tilted, photo),
    ]


def control() -> dict[str, Any]:
    failed, held = [], []
    for name, broken, case in _controls():
        broken()
        try:
            result = case()
        finally:
            for k, v in list(BASE.items()):
                if v and k != "zero":
                    shutil.rmtree(v, ignore_errors=True)
                BASE[k] = None
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    print(f"bed incline on held-out seeds{' (fast)' if FAST else ''}: {N} streams, {N} side photos")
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
