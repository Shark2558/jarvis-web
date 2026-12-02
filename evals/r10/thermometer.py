# evals/r10/thermometer.py
"""R10 eval, builder A (`thermometer`): row 260's pass bars (docs/plans/r10-care.md v10.0.1
sections 2 and 8; docs/plans/r10-integration/ROWS.md: "Numeric transcription error; manual
correction rate"), on made-up screens only: tests/fixtures/r10/thermo.mjs draws each thermometer
screen and reads it through the engine's real `digits` reader (console-vision-r8.js, digits v2)
and the real use case (console-coach-thermo.js) in Node; the server's rules are
jarvis.coach.care.thermo and readings. No public dataset, so none needs a licence.

**Every bar is measured on HELD-OUT seeds only** (tests/fixtures/r10/seeds.mjs: 5000-9999); the
reader's thresholds were tuned on the tuning seeds (1000-4999), never these (ADD G88). Each set's
seeds are checked to be held-out before its bar counts.

    python evals/r10/thermometer.py     the cases and the controls; exit 1 on a failure

Cases (each {"id": "thermometer:<case>", "passed", "failures", "metrics"}):
  exit_20     the release's exit check: 20 of 20 plain screens (a grey or green LCD, segments or a
              printed C or F, mild slant, tilt, noise and light) proposed right: number and unit
  harder_200  200 harder screens (each with one or two of: a glare spot, a tilt of 3-8 degrees, a
              blur, dim or bright light, low contrast, ghost segments, heavy noise; LCDs, backlit
              ones and LEDs; memory and battery icons): NO wrong number is ever proposed and the
              screens refused stay at most 10 %
  refuse      60 screens that can't be read (Lo, Hi, Err; a digit cut off at either edge; a lamp's
              glare over a digit): no wrong number proposed; letters said as letters where seen
  corrected   the manual correction rate (a typed or corrected reading counts in `corrected`):
              each refused screen typed as he would, kept with corrected true and score 0; the
              rate reported over the plain and harder screens
  bands       every band line names its NHS page; none below 38 C; a baby's urgent row first
  confirm     nothing is kept before Confirm; a confirmed reading is kept as tenths of a C
  tallies     every proposal's tally fits ThermoTally and the server's check_kept
  care_scan   no view says a diagnosis, a dose or a medicine (care_hits on every view's words)

Negative controls (each must make its case fail, or the suite proves nothing):
  drops_point     the reader never keeps a decimal point (so 38.5 would be 385): exit_20
  doubt_proposed  the use case proposes a line read with doubt (READ_MIN 0): refuse
  f_as_c          the use case takes every screen as C (98.6 F as 98.6 C): exit_20
  band_unsourced  a band line without its source: bands
  kept_early      a reading kept before Confirm: confirm
"""

from __future__ import annotations

import asyncio
import shutil
import sys
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from r10_fakes import FIXTURES, STATIC, UID, Clock, care_store, run_node  # noqa: E402

from jarvis.coach.care import thermo  # noqa: E402
from jarvis.coach.care.ports import Refused  # noqa: E402
from jarvis.coach.care.readings import ReadingsService  # noqa: E402
from jarvis.coach.care.words import LETTERS, care_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402

PART = "thermometer"
BUILT = True
THERMO = FIXTURES / "thermo.mjs"
SPLIT = "held-out"
EXIT_N, HARD_N, REFUSE_N = 20, 200, 60
REFUSED_MAX = 0.10  # of the harder screens
AGES = ("adult", "child", "baby_3_6m", "baby_under_3m")
Case = dict[str, Any]
COPY: dict[str, Path | None] = {"reader": None, "module": None}  # the controls' broken copies
LINES: dict[str, Callable[[int, str], tuple[str, ...]]] = {"lines": thermo.lines}
KEEP: dict[str, Callable[[Any], Any]] = {"wrap": lambda svc: svc}
_SETS: dict[tuple[str, str, str], list[dict[str, Any]]] = {}


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures,
            "metrics": metrics}  # fmt: skip


def c10_of(truth: dict[str, Any]) -> int | None:
    value, unit = truth.get("value"), truth.get("unit")
    if not isinstance(value, int):
        return None
    return value if unit != "F" else int((value - 320) * 5 / 9 + 0.5)


def read_set(kind: str, n: int) -> list[dict[str, Any]]:
    """One held-out set through the reader and the use case (or the controls' copies)."""
    key = (kind, str(COPY["reader"]), str(COPY["module"]))
    if key not in _SETS:
        bands = thermo.NhsBands().sources()
        _SETS[key] = run_node(THERMO, "mod.readSet", {
            "kind": kind, "split": SPLIT, "n": n, "unit": "C", "age": "adult", "bands": bands,
            "reader": str(COPY["reader"]) if COPY["reader"] else None,
            "module": str(COPY["module"]) if COPY["module"] else None,
        })  # fmt: skip
    return _SETS[key]


def _held_out(rows: list[dict[str, Any]]) -> list[str]:
    return [f"seed {r['seed']} is not held-out" for r in rows if r["split"] != SPLIT]


def _verdict(row: dict[str, Any]) -> str:
    """right | wrong | refused (a proposal whose number or unit differs from the screen: wrong)."""
    tally = row["tally"]
    if tally is None:
        return "refused"
    truth = row["truth"]
    unit_ok = truth["unit"] in ("", tally["unit"])
    return "right" if tally["temp_c10"] == c10_of(truth) and unit_ok else "wrong"


def exit_20() -> Case:
    rows = read_set("plain", EXIT_N)
    verdicts = [_verdict(r) for r in rows]
    failures = _held_out(rows) + [
        f"seed {r['seed']} {r['truth']['text']} {r['truth']['unit']}: {v}"
        for r, v in zip(rows, verdicts, strict=True)
        if v != "right"
    ]
    return _case("exit_20", failures, right=verdicts.count("right"), n=len(rows))


def harder_200() -> Case:
    rows = read_set("hard", HARD_N)
    verdicts = [_verdict(r) for r in rows]
    refused, wrong = verdicts.count("refused"), verdicts.count("wrong")
    failures = _held_out(rows)
    failures += [f"seed {r['seed']} {r['truth']['text']}: proposed {r['tally']['temp_c10']}"
                 for r, v in zip(rows, verdicts, strict=True) if v == "wrong"]  # fmt: skip
    if refused > REFUSED_MAX * len(rows):
        failures.append(f"refused {refused} of {len(rows)} (bar {REFUSED_MAX:.0%})")
    return _case("harder_200", failures, n=len(rows), right=verdicts.count("right"), wrong=wrong,
                 refused=refused, refused_rate=round(refused / len(rows), 3))  # fmt: skip


def refuse() -> Case:
    rows = read_set("refuse", REFUSE_N)
    failures = _held_out(rows)
    letters = [r for r in rows if r["truth"]["letters"]]
    said = sum(1 for r in letters if r["tally"] is None and r["view"][0]["text"] == LETTERS)
    for r in rows:
        tally, truth = r["tally"], r["truth"]
        if tally is not None and (truth["letters"] or tally["temp_c10"] != c10_of(truth)):
            failures.append(f"seed {r['seed']} {truth['text']}: proposed {tally['temp_c10']}")
    still_right = sum(1 for r in rows if r["tally"] is not None)
    return _case("refuse", failures, n=len(rows), refused=len(rows) - still_right,
                 read_right_anyway=still_right, letters=len(letters),
                 letters_said=said)  # fmt: skip


def _typed(row: dict[str, Any]) -> dict[str, Any]:
    """What he types for a screen JARVIS refused: the number on it, in its unit (the pane's)."""
    truth, at = row["truth"], 1764750000
    return {"started_at": at, "ended_at": at + 30, "temp_c10": c10_of(truth),
            "unit": truth["unit"] or "C", "read": "typed", "corrected": True,
            "score": 0}  # fmt: skip


async def _kept(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for i, r in enumerate(rows):
        if i % 150 == 0:  # a store a day (Care keeps at most 200 readings a day)
            svc = KEEP["wrap"](ReadingsService(care_store(), now=Clock()))
        tally = r["tally"] if r["tally"] is not None else _typed(r)
        kept = await svc.keep(
            UID, {"use": "thermo", "who": "me", "tally": tally, "confirmed": True}
        )
        out.append(kept.tally)
    return out


def corrected() -> Case:
    rows = [
        r for r in read_set("plain", EXIT_N) + read_set("hard", HARD_N) if _verdict(r) != "wrong"
    ]
    kept = asyncio.run(_kept(rows))
    typed = [k for k in kept if k["read"] == "typed"]
    failures = [f"a typed reading kept as {k}" for k in typed if not k["corrected"] or k["score"]]
    failures += [f"seed {r['seed']}: kept {k['temp_c10']}"
                 for r, k in zip(rows, kept, strict=True)
                 if k["temp_c10"] != c10_of(r["truth"])]  # fmt: skip
    rate = round(sum(1 for k in kept if k["corrected"]) / max(1, len(kept)), 3)
    return _case("corrected", failures, kept=len(kept), corrected=len(typed), rate=rate)


def bands() -> Case:
    failures = []
    pages = ("(by NHS, High temperature (fever) in adults, ", "(by NHS, High temperature (fever)"
             " in children, ", "The NHS (High temperature (fever) in children, ")  # fmt: skip
    for c10 in range(320, 440):
        for age in AGES:
            said = LINES["lines"](c10, age)
            if c10 < 380 and said:
                failures.append(f"{c10} {age}: a line below 38 C")
            for line in said:
                if line != thermo.WORDS["talk"] and not any(p in line for p in pages):
                    failures.append(f"{c10} {age}: no source in {line!r}")
            urgent = [i for i, line in enumerate(said) if line.startswith("The NHS (")]
            if urgent and urgent != [0]:
                failures.append(f"{c10} {age}: the urgent row is not first")
    return _case("bands", failures[:20], checked=120 * len(AGES))


async def _confirm() -> list[str]:
    svc = KEEP["wrap"](ReadingsService(care_store(), now=Clock()))
    tally = {"started_at": 1764750000, "ended_at": 1764750030, "temp_c10": 385, "unit": "F",
             "read": "camera", "corrected": False, "score": 93}  # fmt: skip
    failures = []
    for flag in (False, None, "true"):
        try:
            await svc.keep(UID, {"use": "thermo", "who": "me", "tally": tally, "confirmed": flag})
            failures.append(f"kept with confirmed={flag!r}")
        except (Refused, ValueError):
            pass
    kept = await svc.keep(UID, {"use": "thermo", "who": "me", "tally": tally, "confirmed": True})
    if kept.tally["temp_c10"] != 385 or kept.tally["unit"] != "F":
        failures.append(f"kept {kept.tally}")
    return failures


def confirm() -> Case:
    return _case("confirm", asyncio.run(_confirm()))


def tallies() -> Case:
    rows = read_set("plain", EXIT_N) + read_set("hard", HARD_N)
    failures = []
    for r in rows:
        t = r["tally"]
        if t is None:
            continue
        if parse_tally("thermo", t) is None:
            failures.append(f"seed {r['seed']}: {t} doesn't fit ThermoTally")
        try:
            thermo.check_kept(t)
        except Refused as exc:
            failures.append(f"seed {r['seed']}: {exc}")
    return _case("tallies", failures, proposals=sum(1 for r in rows if r["tally"]))


def care_scan() -> Case:
    rows = read_set("plain", EXIT_N) + read_set("hard", HARD_N) + read_set("refuse", REFUSE_N)
    texts = {w["text"] for r in rows for w in r["view"] if "text" in w}
    texts |= {line for c10 in (380, 385, 390, 400) for a in AGES for line in thermo.lines(c10, a)}
    hits = [(t, care_hits(t)) for t in sorted(texts) if care_hits(t)]
    return _case("care_scan", [f"{t!r}: {h}" for t, h in hits], lines=len(texts))


CASES: tuple[Callable[[], Case], ...] = (exit_20, harder_200, refuse, corrected, bands, confirm,
                                         tallies, care_scan)  # fmt: skip


def _all() -> list[Case]:
    return [case() for case in CASES]


# ---- negative controls ------------------------------------------------------------------------
@contextmanager
def _copy(kind: str, name: str, old: str, new: str) -> Iterator[None]:
    """A broken copy of a console file (the reader or the use case), read in its place."""
    src = (STATIC / name).read_text(encoding="utf-8")
    if old not in src:
        raise RuntimeError(f"{name} changed shape: update the {PART} control")
    tmp = Path(tempfile.mkdtemp(prefix="r10-thermo-"))
    path = tmp / name
    path.write_text(src.replace(old, new), encoding="utf-8")
    COPY[kind] = path
    try:
        yield
    finally:
        COPY[kind] = None
        shutil.rmtree(tmp, ignore_errors=True)


@contextmanager
def _unsourced() -> Iterator[None]:
    LINES["lines"] = lambda c10, age: tuple(
        line.split(" (by ")[0] + "." if " (by " in line else line for line in thermo.lines(c10, age)
    )
    try:
        yield
    finally:
        LINES["lines"] = thermo.lines


class _Early:
    """A Readings service that keeps a reading whether or not he confirmed it."""

    def __init__(self, svc: ReadingsService) -> None:
        self._svc = svc

    async def keep(self, uid: str, raw: dict[str, Any]) -> Any:
        return await self._svc.keep(uid, {**raw, "confirmed": True})


@contextmanager
def _early() -> Iterator[None]:
    KEEP["wrap"] = _Early
    try:
        yield
    finally:
        KEEP["wrap"] = lambda svc: svc


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    reader, module = "console-vision-r8.js", "console-coach-thermo.js"
    return [
        ("drops_point", lambda: _copy("reader", reader, "const dots = (sl.marks || [])",
                                      "const dots = [].concat([])"), exit_20),
        ("doubt_proposed", lambda: _copy("module", module, "const READ_MIN = 0.8,",
                                         "const READ_MIN = 0,"), refuse),
        ("f_as_c", lambda: _copy("module", module, "unit = seenUnit || (his === 'F' ? 'F' : 'C')",
                                 "unit = 'C'"), exit_20),
        ("band_unsourced", _unsourced, bands),
        ("kept_early", _early, confirm),
    ]  # fmt: skip


def control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, broken, case in _controls():
        with broken():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"suite_failed": not held, "failed_cases": failed, "held": held}


def main() -> int:
    print(f"made-up screens, {SPLIT} seeds; the reader: console-vision-r8.js digits v2")
    results = _all()
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"] + f"  {r['metrics']}"
              + ("" if r["passed"] else f"  {r['failures'][:6]}"))  # fmt: skip
    ctl = control()
    print(("PASS " if ctl["suite_failed"] else "FAIL ")
          + f"controls: failed {ctl['failed_cases']} held {ctl['held']}")  # fmt: skip
    print(f"at {datetime.now(UTC).isoformat(timespec='seconds')}")
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
