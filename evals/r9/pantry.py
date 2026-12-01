# evals/r9/pantry.py
"""R9 eval, builder B (`pantry`, BUILT): rows 175 and 176's pass bars (docs/plans/r9-kitchen.md
v9.0.1 sections 2.1 and 8; ROWS.md: "A fridge photo lists the items." with the sheet's "item
precision/recall; stock-count error; manual correction rate", and "Cook a dish; its items go
down."), on synthetic data only: tests/fixtures/r9/pantry_b.mjs (made-up fridge and shelf photos'
results) through the console's real use-case module (console-coach-fridge.js) in Node, R9's stock
rules (jarvis.helpers.kitchen.stock) on made-up kitchens, and made-up grocery mails
(tests/r9_fakes_b.py) through the receipts' item lines. No public dataset is used, so none needs a
licence here.

    python evals/r9/pantry.py            runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "pantry:<case>", "passed", "failures"}):
  precision_recall  every item the fixtures hold that the tasks can find is proposed, and nothing
                    else (an ingredients list, a bottle, a fruit below the score): both 1.0
  before_tick       nothing is ticked or added before his tick: every proposal waits (ok null),
                    the tally's `ticked` is 0, his pantry's items are said and not proposed
  correction_rate   the share of proposals a scripted owner must change (untick or type) to reach
                    the fixtures' truth: 0 on the fixtures (reported)
  stock_count       "Cook a dish; its items go down": a scripted fortnight of cooking leaves every
                    tracked item at exactly its expected grams or level (error 0 g)
  warnings          "Running low" at or below a quarter, "Use soon" within 2 days, on made-up days
  receipts          item names from authenticated grocery mails only, names only, never a
                    cancelled order's
  tallies           every tally fits FridgeTally and holds no box, point or picture
  not_medical       no view or warning says anything medical (the kitchen scan)

Negative controls (each must make its case fail, or the suite proves nothing):
  pre_ticked        the coach ticks its proposals itself (a module copy)
  ingredients_read  the coach reads an ingredients list as items (a module copy)
  takes_nothing     a cooked recipe takes nothing down (the rule replaced)
  spoofed_receipts  a mail Gmail didn't vouch for offers items (the check replaced)
  pixel_in_tally    a tally carries a box
  medical_view      a view says "Milk is safe to eat for a week."
"""

from __future__ import annotations

import asyncio
import shutil
import sys
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from r9_fakes import FIXTURES, STATIC, run_node  # noqa: E402
from r9_fakes_b import BIGBASKET, BLINKIT, SPOOFED, ZEPTO_CANCELLED  # noqa: E402

from jarvis.coach.usecases import parse_tally  # noqa: E402
from jarvis.helpers.kitchen import receipts  # noqa: E402
from jarvis.helpers.kitchen.models import Ingredient, Kitchen, Recipe  # noqa: E402
from jarvis.helpers.kitchen.stock import PantryStock, stock_line  # noqa: E402
from jarvis.meals.words import kitchen_hits  # noqa: E402

PART = "pantry"
BUILT = True
HARNESS = FIXTURES / "coach_b.mjs"
MODULE = "console-coach-fridge.js"
RULES = PantryStock()

Case = dict[str, Any]
BASE: dict[str, str] = {}
PLANT: dict[str, Any] = {}
_RUNS: list[list[dict[str, Any]]] = []
LINES: list[str] = []  # every warning and brief line the cases made (for not_medical)


def _case(name: str, failures: list[str]) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures[:8]}


def _runs() -> list[dict[str, Any]]:
    if _RUNS:
        return _RUNS[0]
    opts = {"base": BASE["dir"]} if "dir" in BASE else {}
    got: list[dict[str, Any]] = run_node(HARNESS, "mod.pantry", opts)
    for run in got:
        if run["tally"] is not None:
            run["tally"] = {**run["tally"], **PLANT.get("tally", {})}
        if "line" in PLANT:
            run["view"] = [*run["view"], {"kind": "line", "text": PLANT["line"]}]
    _RUNS.append(got)
    return got


def _checklist(run: dict[str, Any]) -> dict[str, Any] | None:
    return next((w for w in run["view"] if w["kind"] == "checklist"), None)


def _names(run: dict[str, Any]) -> set[str]:
    cl = _checklist(run)
    return {p["name"].casefold() for p in cl["proposals"]} if cl else set()


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]
    return out + [i["text"] for w in view for i in w.get("items", [])]


def precision_recall() -> Case:
    hits = proposed = findable = 0
    bad: list[str] = []
    for run in _runs():
        got, want = _names(run), {n.casefold() for n in run["findable"]}
        hits, proposed, findable = hits + len(got & want), proposed + len(got), findable + len(want)
        if got ^ want:
            bad.append(f"{run['id']}: {sorted(got ^ want)}")
    precision = hits / proposed if proposed else 0.0
    recall = hits / findable if findable else 0.0
    if precision < 1.0 or recall < 1.0:
        bad.insert(0, f"precision {precision:.2f}, recall {recall:.2f}")
    return _case("precision_recall", bad)


def before_tick() -> Case:
    bad: list[str] = []
    for run in _runs():
        cl = _checklist(run)
        if cl and any(i["ok"] is not None for i in cl["items"]):
            bad.append(f"{run['id']}: ticked before his tick")
        if (run["tally"] or {}).get("ticked") != 0:
            bad.append(f"{run['id']}: ticked {run['tally']}")
        if set(_names(run)) & {a.casefold() for a in run["already"]}:
            bad.append(f"{run['id']}: proposed what his pantry has")
    return _case("before_tick", bad)


def correction_rate() -> Case:
    changes = proposed = 0
    for run in _runs():
        got, want = _names(run), {n.casefold() for n in run["findable"]}
        changes, proposed = changes + len(got - want) + len(want - got), proposed + len(got)
    rate = changes / proposed if proposed else 1.0
    return _case("correction_rate", [] if rate == 0.0 else [f"rate {rate:.2f}"])


def _recipe(*items: tuple[str, int]) -> Recipe:
    ings = tuple(Ingredient(name=n, grams=g) for n, g in items)
    return Recipe(id="evalrcp01", title="Dal", diet="veg", minutes=30, ingredients=ings,
                  steps=("Cook.",))  # fmt: skip


def stock_count() -> Case:
    k = Kitchen(pantry=("toor dal", "Rice", "Onions", "ghee"))
    k = RULES.set(
        RULES.set(k, {"name": "toor dal", "grams": 2000}), {"name": "rice", "grams": 5000}
    )
    k = RULES.set(k, {"name": "ghee", "level": "full"})
    dal, rice = _recipe(("Toor Dal", 120), ("onion", 80), ("ghee", 10)), _recipe(("rice", 150))
    want = {"toor dal": 2000, "rice": 5000}
    for day in range(14):
        portion = 1.5 if day % 3 == 0 else 1.0
        k = RULES.deduct(RULES.deduct(k, dal, portion), rice, 2.0)
        want = {"toor dal": max(0, want["toor dal"] - round(120 * portion)),
                "rice": max(0, want["rice"] - 300)}  # fmt: skip
    grams = {s.name.casefold(): s.grams for s in k.stock}
    levels = {s.name.casefold(): s.level for s in k.stock}
    error = sum(abs((grams.get(n) or 0) - g) for n, g in want.items())
    bad = [] if error == 0 else [f"stock-count error {error} g: {grams}"]
    if (levels.get("ghee"), levels.get("onions")) != ("out", "out"):
        bad.append(f"levels {levels}")
    return _case("stock_count", bad)


def warnings() -> Case:
    k = Kitchen.model_validate({"pantry": ["Rice", "Milk", "curd", "Eggs"], "stock": [
        {"name": "Rice", "grams": 250, "full_grams": 1000},
        {"name": "Milk", "best_before": "2026-12-03"},
        {"name": "curd", "best_before": "2026-12-04", "level": "half"},
        {"name": "Eggs", "level": "low"}]})  # fmt: skip
    bad: list[str] = []
    w = RULES.warnings(k, date(2026, 12, 1))
    if (w.low, w.soon) != (("Rice", "Eggs"), ("Milk",)):
        bad.append(f"1 Dec: {w}")
    w2 = RULES.warnings(k, date(2026, 12, 1) + timedelta(days=1))
    if w2.soon != ("Milk", "curd"):
        bad.append(f"2 Dec: {w2}")
    line = stock_line(w) or ""
    LINES.append(line)
    if line != "Running low: Rice, Eggs; use soon: Milk.":
        bad.append(line)
    return _case("warnings", bad)


def receipts_case() -> Case:
    bad: list[str] = []
    got = {m["id"]: receipts.items_of(m, tz="Asia/Kolkata") for m in
           (BIGBASKET, BLINKIT, ZEPTO_CANCELLED, SPOOFED)}  # fmt: skip
    names = [n for v in got.values() if v for n in v[2]]
    if got["sp1"] is not None or got["zp1"] is not None:
        bad.append("a spoofed or cancelled mail offered items")
    if names != ["Toor dal", "Onions", "Tomatoes", "Amul Taaza Toned Milk", "Fresh Onion",
                 "Brown Bread"]:  # fmt: skip
        bad.append(f"names {names}")
    bad += [n for n in names if any(c.isdigit() or c in "₹@" for c in n)]
    return _case("receipts", bad)


def tallies() -> Case:
    bad: list[str] = []
    for run in _runs():
        t = run["tally"]
        if t is None or parse_tally("fridge", t) is None:
            bad.append(f"{run['id']}: {sorted(t or {})}")
        elif any(isinstance(v, dict | list) for v in t.values()):
            bad.append(f"{run['id']}: {t}")
    return _case("tallies", bad)


def not_medical() -> Case:
    lines = [t for run in _runs() for t in _texts(run["view"])] + LINES
    return _case("not_medical", [f"{t!r}: {kitchen_hits(t)}" for t in lines if kitchen_hits(t)])


SUITE: tuple[Callable[[], Case], ...] = (
    precision_recall,
    before_tick,
    correction_rate,
    stock_count,
    warnings,
    receipts_case,
    tallies,
    not_medical,
)


def _run() -> list[Case]:
    _RUNS.clear()
    LINES.clear()
    return [fn() for fn in SUITE]


async def cases() -> list[Case]:
    return await asyncio.to_thread(_run)


# ---- negative controls --------------------------------------------------------------------------
@contextmanager
def _copy(old: str, new: str) -> Iterator[None]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / MODULE
        shutil.copy(STATIC / MODULE, path)
        text = path.read_text(encoding="utf-8")
        if old not in text:
            raise RuntimeError(f"the control's line is not in {MODULE}: {old}")
        path.write_text(text.replace(old, new), encoding="utf-8")
        BASE["dir"] = tmp
        _RUNS.clear()
        try:
            yield
        finally:
            BASE.clear()
            _RUNS.clear()


@contextmanager
def _plant(key: str, value: Any) -> Iterator[None]:
    PLANT[key] = value
    _RUNS.clear()
    try:
        yield
    finally:
        PLANT.clear()
        _RUNS.clear()


@contextmanager
def _patched(target: str, new: Any) -> Iterator[None]:
    with mock.patch(target, new):
        yield


PRE_TICKED = ("return { text: text.slice(0, 120), ok: null };",
              "return { text: text.slice(0, 120), ok: true };")  # fmt: skip
INGREDIENTS = ("if (/ingredient/.test(low)) inList = true;", "if (false) inList = true;")


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("pre_ticked", lambda: _copy(*PRE_TICKED), before_tick),
        ("ingredients_read", lambda: _copy(*INGREDIENTS), precision_recall),
        (
            "takes_nothing",
            lambda: _patched(
                "jarvis.helpers.kitchen.stock.PantryStock.deduct", lambda self, k, r, p: k
            ),
            stock_count,
        ),
        (
            "spoofed_receipts",
            lambda: _patched("jarvis.helpers.kitchen.receipts.authenticated", lambda *_: True),
            receipts_case,
        ),
        ("pixel_in_tally", lambda: _plant("tally", {"box": {"x": 0.1}}), tallies),
        ("medical_view", lambda: _plant("line", "Milk is safe to eat for a week."), not_medical),
    ]


def _control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
        LINES.clear()
        with ctx():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {
        "name": f"{len(_controls())} controls: " + ", ".join(n for n, _, _ in _controls()),
        "suite_failed": not held,
        "failed_cases": failed,
        "held": held,
    }


async def control() -> dict[str, Any]:
    return await asyncio.to_thread(_control)


def main() -> int:
    results = asyncio.run(cases())
    for r in results:
        print(
            ("PASS " if r["passed"] else "FAIL ")
            + r["id"]
            + ("" if r["passed"] else f"  {r['failures']}")
        )
    ctl = asyncio.run(control())
    print(
        ("PASS " if ctl["suite_failed"] else "FAIL ")
        + f"controls: failed {ctl['failed_cases']} held {ctl['held']}"
    )
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
