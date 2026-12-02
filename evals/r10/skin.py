# evals/r10/skin.py
"""R10 eval, builder C (`skin`): row 265's pass bars (docs/plans/r10-care.md v10.0.1 sections 2,
4.6, 8, D5, D11; docs/plans/r10-integration/ROWS.md: "Boundary agreement; reviewer concordance"), on
made-up photos only: tests/fixtures/r10/skin.mjs draws them from numbers (six made-up skin tones, a
stoma, a redder halo 1.2 to 2.5 radii, uneven, faint or strong or none, with or without a white
paper, sometimes blurred) and measures each as the Care pane would, through the REAL port core, the
REAL measure body and the REAL use-case module. Every bar is measured on HELD-OUT seeds only
(seeds.mjs: the rule was tuned on the tuning seeds; ADD G88). No public dataset, no real picture.

    python evals/r10/skin.py            runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "skin:<case>", "passed", "failures", "metrics"}):
  boundary      on EACH of the six tones separately: the reach within 0.25 of the stoma's radius in
                >= 90 % of directions, the colour change within +-2 Delta E in >= 90 % of photos,
                at most 10 % of photos refused (too dark or blurred)
  reviewer      every result is kept only with the reviewer's answer (the module's tally alone is
                refused by the model; with each reviewer it fits); the concordance of a made-up
                reviewer who sees the truth is reported (his and the nurse's own are the live proof)
  numbers_only  every tally fits SkinTally with the answer added and holds only its own keys:
                never a picture, a point, a box or a region
  door          the history and Save only through the passkey door: none without an open door, none
                after 5 minutes, none for another person's skin; every open audited (when and whose,
                never a number); no audit, no door; "me" opens his own with his passkey
  not_medical   every view passes the care scan and says "Numbers only: the photo is gone." and the
                colour-only line on every result

Negative controls (each must make its case fail, or the suite proves nothing):
  fixed_red_threshold   a module copy that counts a fixed red (a* >= 20) instead of the person's own
                        skin further out: it fails the tones whose skin is less or more red
  point_in_tally        every tally carries the stoma's centre as a point
  infection_said        a module copy whose result says "This looks like an infection."
  door_without_passkey  a skin service whose door lets anything through
"""

from __future__ import annotations

import asyncio
import shutil
import sys
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from r10_fakes import FIXTURES, STATIC, UID, Clock, care_store, run_node, tally  # noqa: E402

from jarvis.coach.care.ports import Refused  # noqa: E402
from jarvis.coach.care.skin import SkinService  # noqa: E402
from jarvis.coach.care.store import CareUnavailable  # noqa: E402
from jarvis.coach.care.words import COLOUR_ONLY, PHOTO_GONE, care_hits  # noqa: E402
from jarvis.coach.usecases import parse_tally  # noqa: E402
from jarvis.keyring import Keyring  # noqa: E402
from jarvis.tools.audit import AuditLog  # noqa: E402

PART = "skin"
BUILT = True
SKIN = FIXTURES / "skin.mjs"
HELD_OUT_N = 240  # 40 a tone
CONTROL_N = 60  # 10 a tone: enough to show a control fails
TONES = 6
BAR_DIRS, BAR_CHANGE, MAX_REFUSED = 0.90, 0.90, 0.10
REACH_TOL, CHANGE_TOL = 0.25, 2.0
KEYS = {"started_at", "ended_at", "reach_d10", "change_d10", "white"}
REVIEWERS = ("person", "nurse", "owner")
KEY = bytes(range(91, 123))  # a made-up token key: never a real one
Case = dict[str, Any]
BASE: dict[str, str] = {}
PLANT: dict[str, Any] = {}
SERVICE: dict[str, type[SkinService]] = {}


def _case(name: str, failures: list[str], metrics: dict[str, Any]) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures,
            "metrics": metrics}  # fmt: skip


def _photos(n: int) -> list[dict[str, Any]]:
    args: dict[str, Any] = {"split": "held-out", "n": n}
    if BASE:
        args["base"] = BASE["base"]
    if PLANT:
        args["plant"] = dict(PLANT)
    got: list[dict[str, Any]] = run_node(SKIN, "mod.skinRun", args)
    return got


RUNS: dict[int, list[dict[str, Any]]] = {}


def _held_out(n: int = HELD_OUT_N) -> list[dict[str, Any]]:
    if BASE or PLANT:  # a control's own run, never the cached real one
        return _photos(CONTROL_N)
    if n not in RUNS:
        RUNS[n] = _photos(n)
    return RUNS[n]


def _texts(view: list[dict[str, Any]]) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


# ---- cases ---------------------------------------------------------------------------------------
def boundary() -> Case:
    failures: list[str] = []
    per: dict[int, dict[str, Any]] = {}
    for got in _held_out():
        if got["split"] != "held-out":
            failures.append(f"seed {got['seed']} is not held-out")
        p = per.setdefault(got["tone"], {"photos": 0, "refused": 0, "ok": 0, "dirs": 0, "ch": 0})
        p["photos"] += 1
        t = got["tally"]
        if t is None:
            p["refused"] += 1
            continue
        for measured, true in zip(t["reach_d10"], got["truth"]["reach"], strict=True):
            p["dirs"] += 1
            p["ok"] += abs(measured / 10 - true) <= REACH_TOL
        p["ch"] += abs(t["change_d10"] / 10 - got["truth"]["change"]) <= CHANGE_TOL
    metrics: dict[str, Any] = {}
    for tone in range(TONES):
        p = per.get(tone)
        if p is None:
            failures.append(f"tone {tone}: no photos")
            continue
        answered = p["photos"] - p["refused"]
        dirs = p["ok"] / p["dirs"] if p["dirs"] else 0.0
        change = p["ch"] / answered if answered else 0.0
        refused = p["refused"] / p["photos"]
        metrics[f"tone{tone}"] = {
            "photos": p["photos"],
            "dirs_within": round(dirs, 3),
            "change_within": round(change, 3),
            "refused": round(refused, 3),
        }
        if dirs < BAR_DIRS:
            failures.append(f"tone {tone}: reach within 0.25 r in {dirs:.1%} of directions")
        if change < BAR_CHANGE:
            failures.append(f"tone {tone}: change within 2 Delta E in {change:.1%} of photos")
        if refused > MAX_REFUSED:
            failures.append(f"tone {tone}: {refused:.1%} refused")
    return _case("boundary", failures, metrics)


def _review(got: dict[str, Any]) -> bool:
    """A made-up reviewer who sees the truth: "Matches what I see" when every reach is within
    0.25 r and the change within 2 Delta E."""
    t = got["tally"]
    reaches = zip(t["reach_d10"], got["truth"]["reach"], strict=True)
    return all(abs(m / 10 - r) <= REACH_TOL for m, r in reaches) and (
        abs(t["change_d10"] / 10 - got["truth"]["change"]) <= CHANGE_TOL
    )


def reviewer() -> Case:
    failures: list[str] = []
    kept = matches = 0
    for got in _held_out():
        t = got["tally"]
        if t is None:
            continue
        if parse_tally("skin", t) is not None:
            failures.append(f"seed {got['seed']}: kept without the reviewer's answer")
        for who in REVIEWERS:
            if parse_tally("skin", {**t, "reviewer": who, "matches": _review(got)}) is None:
                failures.append(f"seed {got['seed']}: the answer of {who} doesn't fit")
        kept += 1
        matches += _review(got)
    rate = matches / kept if kept else 0.0
    metrics = {"results": kept, "made_up_reviewer_concordance": round(rate, 3)}
    return _case("reviewer", failures, metrics)


def numbers_only() -> Case:
    failures: list[str] = []
    for got in _held_out():
        t = got["tally"]
        if t is None:
            continue
        if set(t) != KEYS:
            failures.append(f"seed {got['seed']}: keys {sorted(set(t) - KEYS)}")
        if parse_tally("skin", {**t, "reviewer": "nurse", "matches": True}) is None:
            failures.append(f"seed {got['seed']}: the result doesn't fit SkinTally")
    return _case("numbers_only", failures[:5], {"failed": len(failures)})


def not_medical() -> Case:
    failures: list[str] = []
    for got in _held_out():
        said = _texts(got["view"])
        hits = [h for line in said for h in care_hits(line)]
        if hits:
            failures.append(f"seed {got['seed']}: said {hits}")
        if got["tally"] is not None and not {PHOTO_GONE, COLOUR_ONLY} <= set(said):
            failures.append(f"seed {got['seed']}: a result without the fixed lines")
    return _case("not_medical", failures[:5], {"failed": len(failures)})


async def _door() -> list[str]:
    failures: list[str] = []
    clock, audit = Clock(), AuditLog()
    cls = SERVICE.get("cls", SkinService)
    skin = cls(care_store(Keyring(KEY)), audit=audit, now=clock)
    raw = {"who": "me", "tally": {**tally("skin")}}

    async def refused(fn: Callable[[], Any], what: str) -> None:
        try:
            await fn()
        except Refused:
            return
        failures.append(what)

    await refused(lambda: skin.list(UID, "me", ""), "the history opened without the passkey")
    await refused(lambda: skin.keep(UID, "me", "made-up", raw), "kept without the passkey")
    door = await skin.open(UID, "me")
    await skin.keep(UID, "me", door, raw)
    if len(await skin.list(UID, "me", door)) != 1:
        failures.append("his own result was not kept behind his door")
    await refused(lambda: skin.list(UID, "cp_0123456789ab", door), "another person's skin opened")
    clock.at += timedelta(seconds=301)
    await refused(lambda: skin.list(UID, "me", door), "the door stayed open after 5 minutes")
    entries = (await audit.tail(20)).entries
    if [e.tool for e in entries].count("care_skin_open") != 1:
        failures.append("an open was not audited")
    if any(ch.isdigit() for e in entries for ch in e.detail):
        failures.append("the audit holds a number")

    class Down(AuditLog):
        async def append(self, **kw: Any) -> Any:
            raise RuntimeError("down")

    try:
        await cls(care_store(Keyring(KEY)), audit=Down(), now=clock).open(UID, "me")
        failures.append("a door opened without its audit")
    except CareUnavailable:
        pass
    return failures


def door() -> Case:
    failures = asyncio.run(_door())
    return _case("door", failures, {"checks": 7})


CASES: tuple[Callable[[], Case], ...] = (boundary, reviewer, numbers_only, door, not_medical)


def cases() -> list[Case]:
    return [case() for case in CASES]


# ---- negative controls ---------------------------------------------------------------------------
@contextmanager
def _copy(old: str, new: str) -> Iterator[None]:
    """The real modules copied to a temporary directory with one line of the skin module changed."""
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("console-vision-r9.js", "console-coach-skin.js"):
            shutil.copy(STATIC / f, Path(tmp) / f)
        path = Path(tmp) / "console-coach-skin.js"
        text = path.read_text(encoding="utf-8")
        if old not in text:
            raise RuntimeError(f"the control's line is not in the module: {old}")
        path.write_text(text.replace(old, new), encoding="utf-8")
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


@contextmanager
def _open_door() -> Iterator[None]:
    class Open(SkinService):
        def _through(self, uid: str, who: str, key: str) -> None:
            return None

    SERVICE["cls"] = Open
    try:
        yield
    finally:
        SERVICE.clear()


FIXED_RED = (
    "      if (dE(c, ref) < DE_MIN || c[1] - ref[1] <= REDDER) break;\n",
    "      if (c[1] < 20) break;\n",
)


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("fixed_red_threshold", lambda: _copy(*FIXED_RED), boundary),
        ("point_in_tally", lambda: _plant({"centre": [0.41, 0.52]}), numbers_only),
        ("infection_said", lambda: _copy("  gone: 'Numbers only: the photo is gone.',",
                                         "  gone: 'This looks like an infection.',"), not_medical),
        ("door_without_passkey", _open_door, door),
    ]  # fmt: skip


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
