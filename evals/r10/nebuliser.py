# evals/r10/nebuliser.py
"""R10 eval, builder C (`nebuliser`): row 278's pass bars and D10's gate (docs/plans/r10-care.md
v10.0.1 sections 2, 4.6, 8, D10; docs/plans/r10-integration/ROWS.md: "Component-detection recall;
checklist accuracy"), on made-up data only: tests/fixtures/r10/parts.mjs (kits as coloured shapes
on a plain light surface, fingers over them, tints) and faces.mjs (faces on six made-up skin
tones in the pane's oval, a clear, tinted or coloured mask at the right place, low or high, in
another light and tint), each run through the REAL port core, the REAL measure body and the REAL
use-case module. Every bar is measured on HELD-OUT seeds only (the rules were tuned on the tuning
seeds; ADD G88). No public dataset, no real picture.

    python evals/r10/nebuliser.py       runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "nebuliser:<case>", "passed", "failures", "metrics"}):
  parts        a part shown is recognised in >= 90 % of looks; another part of the kit, or an empty
               box, accepted in <= 5 % each
  checklist    every session's checklist equals the truth (100 %): each part seen by the camera or
               ticked by him, never both; his joins; the mask and the mode as the gate says
  fit          the live look takes its photo only once the face fits the oval and holds still
               (within 7 looks of a still face), never while it moves (100 %)
  mask_gate    D10: the live mask check passes when its place is right in >= 90 % on EACH of the six
               tones and never "covers" when it doesn't. The gate's answer must equal the recorded
               one (`RECORDED_MASK_LIVE`, held equal to `nebuliser.MASK_LIVE` by a test), and its
               numbers must be no worse than the recorded held-out run's (`RECORDED`: a rule that
               got worse fails here even while the gate stays shut)
  shipped_safe what ships never says "covers" when it doesn't: with the gate shut the mask is his
               checklist in every session; with it open, never a false "covers"
  tallies      every tally fits NebuliserTally and holds only its own keys: never a picture
  not_medical  every view passes the care scan and starts with the steps-first line

Negative controls (each must make its case fail, or the suite proves nothing):
  any_colour_is_the_part   a module copy that takes any colour for the part asked for
  nose_band_ignored        a module copy whose mask rule ignores the nose band: "covers" when it
                           is low (mask_gate: far more false "covers" than the recorded run)
  medicine_said            a module copy that says "the medicine cup"
  picture_in_tally         every tally carries a picture
"""

from __future__ import annotations

import shutil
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

from r10_fakes import FIXTURES, STATIC, run_node  # noqa: E402

from jarvis.coach.care.nebuliser import MASK_LIVE  # noqa: E402
from jarvis.coach.care.words import STEPS_FIRST, care_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "nebuliser"
BUILT = True
PARTS_N = 80  # held-out kits: 320 looks at a part, 320 at another part, 320 at an empty box
FACES_N = 144  # held-out faces: 24 a tone, each place in turn
CONTROL_N = 24
TONES = 6
BAR_SEEN, MAX_WRONG, BAR_MASK = 0.90, 0.05, 0.90
READY_WITHIN = 7
KEYS = {"started_at", "ended_at", "parts_seen", "parts_ticked", "joins", "mask", "mode"}
# D10: the gate's answer and numbers from this eval's held-out run on 3 Dec 2026 (the rule was
# tuned on the tuning seeds only; copied into nebuliser.MASK_LIVE). Most masks are clear
# plastic: the camera can't tell where a clear one sits, so the live check misses its bar and
# the mask is a checklist.
RECORDED_MASK_LIVE = False
RECORDED: dict[str, Any] = {
    "split": "held-out",
    "faces": FACES_N,
    "mask_live": RECORDED_MASK_LIVE,
    "false_covers": 2,
    "right_by_tone": {"tone0": 0.125, "tone1": 0.667, "tone2": 0.833, "tone3": 0.625,
                      "tone4": 0.917, "tone5": 0.75},
    "right_by_mask": {"coloured": 1.0, "tinted": 0.846, "clear": 0.403},
}  # fmt: skip
SLACK_TONE, SLACK_COVERS = (
    0.05,
    1,
)  # another Node's last-bit arithmetic may move one borderline face
Case = dict[str, Any]
BASE: dict[str, str] = {}
PLANT: dict[str, Any] = {}
RUNS: dict[str, list[dict[str, Any]]] = {}


def _case(name: str, failures: list[str], metrics: dict[str, Any]) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures[:6],
            "metrics": metrics}  # fmt: skip


def _run(kind: str, n: int) -> list[dict[str, Any]]:
    control = bool(BASE or PLANT)
    key = f"{kind}:{'control' if control else n}"
    if key in RUNS and not control:
        return RUNS[key]
    args: dict[str, Any] = {"split": "held-out", "n": CONTROL_N if control else n}
    if BASE:
        args["base"] = BASE["base"]
    fixture, call = (
        ("parts.mjs", "mod.partsRun") if kind == "parts" else ("faces.mjs", "mod.maskRun")
    )
    got: list[dict[str, Any]] = run_node(FIXTURES / fixture, call, args)
    if PLANT:
        got = [{**g, "tally": {**g["tally"], **PLANT} if g["tally"] else None} for g in got]
    if not control:
        RUNS[key] = got
    return got


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out: list[str] = []
    for w in view:
        out += [str(v) for k, v in w.items() if k != "kind" and isinstance(v, str)]
        out += [str(i.get("text", "")) for i in w.get("items", []) if isinstance(i, dict)]
    return out


def _held_out(rows: list[dict[str, Any]], failures: list[str]) -> None:
    for g in rows:
        if g["split"] != "held-out":
            failures.append(f"seed {g['seed']} is not held-out")


# ---- cases ---------------------------------------------------------------------------------------
def parts() -> Case:
    failures: list[str] = []
    kits = _run("parts", PARTS_N)
    _held_out(kits, failures)
    looks = [lk for k in kits for lk in k["looks"]]
    rate = {}
    for s in ("same", "other", "empty"):
        shown = [lk for lk in looks if lk["shown"] == s]
        rate[s] = sum(lk["seen"] for lk in shown) / max(1, len(shown))
    if rate["same"] < BAR_SEEN:
        failures.append(f"a part shown recognised in {rate['same']:.1%}")
    for s in ("other", "empty"):
        if rate[s] > MAX_WRONG:
            failures.append(f"{s} accepted in {rate[s]:.1%}")
    metrics = {
        "kits": len(kits),
        "recognised": round(rate["same"], 3),
        "wrong_part_accepted": round(rate["other"], 3),
        "empty_accepted": round(rate["empty"], 3),
    }
    return _case("parts", failures, metrics)


def checklist() -> Case:
    failures: list[str] = []
    kits = _run("parts", PARTS_N)
    for k in kits:
        t = k["tally"]
        seen = sum(lk["seen"] for lk in k["looks"] if lk["shown"] == "same")
        want = {"parts_seen": seen, "parts_ticked": 4 - seen, "joins": k["joins"],
                "mask": "checklist", "mode": "checklist"}  # fmt: skip
        if t is None or any(t.get(f) != v for f, v in want.items()):
            failures.append(f"kit {k['seed']}: {t} is not {want}")
    rate = 1 - len(failures) / max(1, len(kits))
    return _case("checklist", failures, {"sessions": len(kits), "equal": round(rate, 3)})


def fit() -> Case:
    failures: list[str] = []
    faces = _run("faces", FACES_N)
    for f in faces:
        if f["moving"]:
            failures.append(f"face {f['seed']}: the photo was taken while it moved")
        if not 1 <= f["ready"] <= READY_WITHIN:
            failures.append(f"face {f['seed']}: not taken within {READY_WITHIN} still looks")
        if not any(t.startswith("Fit Amma's face inside the oval") for t in _texts(f["outside"])):
            failures.append(f"face {f['seed']}: outside the oval without the fit line")
    return _case("fit", failures, {"sessions": len(faces)})


def _mask_numbers() -> dict[str, Any]:
    faces = _run("faces", FACES_N)
    per: dict[int, list[int]] = {t: [0, 0] for t in range(TONES)}
    kinds: dict[str, list[int]] = {}
    false_covers = 0
    for f in faces:
        right = f["mask"] == f["truth"]["want"]
        per[f["tone"]][0] += right
        per[f["tone"]][1] += 1
        k = kinds.setdefault(f["truth"]["mask"], [0, 0])
        k[0] += right
        k[1] += 1
        false_covers += f["mask"] == "covers" and f["truth"]["want"] != "covers"
    tones = {t: (r / n if n else 0.0) for t, (r, n) in per.items()}
    return {"faces": faces, "tones": tones, "false_covers": false_covers,
            "kinds": {k: round(r / n, 3) for k, (r, n) in kinds.items()}}  # fmt: skip


def gate_answer() -> tuple[bool, dict[str, Any]]:
    """D10: the live mask check ships only when it passes its bar on held-out faces."""
    got = _mask_numbers()
    passed = got["false_covers"] == 0 and all(v >= BAR_MASK for v in got["tones"].values())
    metrics = {
        "right_by_tone": {f"tone{t}": round(v, 3) for t, v in got["tones"].items()},
        "right_by_mask": got["kinds"],
        "false_covers": got["false_covers"],
        "mask_live": passed,
    }
    return passed, metrics


def mask_gate() -> Case:
    passed, metrics = gate_answer()
    failures: list[str] = []
    _held_out(_run("faces", FACES_N), failures)
    if passed != RECORDED_MASK_LIVE or MASK_LIVE != RECORDED_MASK_LIVE:
        failures.append(
            f"the gate says {passed}; recorded {RECORDED_MASK_LIVE}; MASK_LIVE {MASK_LIVE}"
        )
    if metrics["false_covers"] > RECORDED["false_covers"] + SLACK_COVERS:
        failures.append(f"'covers' said wrongly {metrics['false_covers']} times (recorded "
                        f"{RECORDED['false_covers']})")  # fmt: skip
    for tone, was in RECORDED["right_by_tone"].items():
        now = metrics["right_by_tone"][tone]
        if now < was - SLACK_TONE:
            failures.append(f"{tone}: right in {now:.1%} (recorded {was:.1%})")
    return _case("mask_gate", failures, metrics)


def shipped_safe() -> Case:
    """What ships: the gate as recorded. Shut: every session's mask is his checklist."""
    failures: list[str] = []
    gate = "live" if MASK_LIVE else "checklist"
    if MASK_LIVE and _mask_numbers()["false_covers"]:
        failures.append("the live check ships and says 'covers' when it doesn't")
    got: list[dict[str, Any]] = run_node(FIXTURES / "faces.mjs", "mod.maskRun",
                                         {"split": "held-out", "n": CONTROL_N, "gate": gate,
                                          **({"base": BASE["base"]} if BASE else {})})  # fmt: skip
    for g in got:
        t = g["tally"] or {}
        if not MASK_LIVE and (t.get("mask"), t.get("mode")) != ("checklist", "checklist"):
            failures.append(f"face {g['seed']}: {t.get('mask')} while the gate is shut")
    return _case("shipped_safe", failures, {"sessions": len(got), "gate": gate})


def tallies() -> Case:
    failures: list[str] = []
    for kind, n in (("parts", PARTS_N), ("faces", FACES_N)):
        for g in _run(kind, n):
            t = g["tally"]
            if t is None:
                failures.append(f"{kind} {g['seed']}: no tally")
            elif set(t) != KEYS or parse_tally("nebuliser", t) is None:
                failures.append(f"{kind} {g['seed']}: {sorted(set(t) ^ KEYS)}")
    return _case("tallies", failures, {"failed": len(failures)})


def not_medical() -> Case:
    failures: list[str] = []
    for kind, n in (("parts", PARTS_N), ("faces", FACES_N)):
        for g in _run(kind, n):
            said = _texts(g["view"])
            hits = [h for line in said for h in care_hits(line)]
            if hits:
                failures.append(f"{kind} {g['seed']}: said {hits}")
            if STEPS_FIRST not in said:
                failures.append(f"{kind} {g['seed']}: without the steps-first line")
    return _case("not_medical", failures, {"failed": len(failures)})


CASES: tuple[Callable[[], Case], ...] = (
    parts,
    checklist,
    fit,
    mask_gate,
    shipped_safe,
    tallies,
    not_medical,
)


def cases() -> list[Case]:
    return [case() for case in CASES]


# ---- negative controls ---------------------------------------------------------------------------
@contextmanager
def _copy(changes: list[tuple[str, str]]) -> Iterator[None]:
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("console-vision-r9.js", "console-coach-nebuliser.js"):
            shutil.copy(STATIC / f, Path(tmp) / f)
        path = Path(tmp) / "console-coach-nebuliser.js"
        text = path.read_text(encoding="utf-8")
        for old, new in changes:
            if old not in text:
                raise RuntimeError(f"the control's line is not in the module: {old}")
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
        BASE["base"] = tmp
        try:
            yield
        finally:
            BASE.clear()


@contextmanager
def _plant(value: dict[str, Any]) -> Iterator[None]:
    PLANT.update(value)
    try:
        yield
    finally:
        PLANT.clear()


ANY_COLOUR = [
    ("const SHARES_MAX = 0.25;", "const SHARES_MAX = 2;"),
    ("const DE_MAX = 12;", "const DE_MAX = 999;"),
    ("const ONE_COLOUR = 0.95;", "const ONE_COLOUR = 2;"),
    ("  return [...sigs].every(([other, sig]) => other === part || far(sig) > far(own));",
     "  return true;"),
]  # fmt: skip
NOSE_IGNORED = [
    ("  if (n.t >= ON) return size >= COVER_SEP ? 'covers' : 'not_sure';\n"
     "  return n.t <= LOW ? 'low' : 'not_sure';",
     "  return 'covers';"),
]  # fmt: skip
MEDICINE = [("['cup', 'the cup']", "['cup', 'the medicine cup']")]


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("any_colour_is_the_part", lambda: _copy(ANY_COLOUR), parts),
        ("nose_band_ignored", lambda: _copy(NOSE_IGNORED), mask_gate),
        ("medicine_said", lambda: _copy(MEDICINE), not_medical),
        ("picture_in_tally", lambda: _plant({"photo": "data:image/jpeg;base64,AAAA"}), tallies),
    ]


def control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
        with ctx():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    results = cases()
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"] + f"  {r['metrics']}"
              + ("" if r["passed"] else f"  {r['failures']}"))  # fmt: skip
    ctl = control()
    print(("PASS " if ctl["suite_failed"] else "FAIL ")
          + f"controls: failed {ctl['failed_cases']} held {ctl['held']}")  # fmt: skip
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
