# evals/r9/labels.py
"""R9 eval, builder B (`labels`, BUILT): row 242's pass bars (docs/plans/r9-kitchen.md v9.0.1
sections 2.1 and 8; ROWS.md: "OCR field accuracy; unit extraction accuracy; correction time"), on
synthetic data only: tests/fixtures/r9/labels_b.mjs (30 made-up FSSAI tables with OCR noise, and
the edge cases) through the console's real use-case module (console-coach-label.js) in Node, and
the label's server rules (jarvis.meals.products). No public dataset is used, so none needs a
licence here.

    python evals/r9/labels.py            runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "labels:<case>", "passed", "failures"}):
  field_accuracy  the nine FSSAI rows read right in >= 95 % of fields, both columns, 30 tables
  units           per 100 and per serve never swapped, kJ to kcal, g and mg kept right: 100 %
  cant_read       glare, dark, blurred and no table say "I can't read this label" and read nothing
  barcode         a code with a wrong GS1 check digit is dropped; a scanned product is named
  correction      every row its own field (one tap and typing); a one-field correction is kept
                  whole by the server's rules; a swapped, kJ-as-kcal or mg-as-g product refused
  tallies         every tally fits LabelTally, keeps nothing before Confirm (`kept` False) and
                  holds no box, point or picture
  not_medical     no view says anything medical (jarvis.meals.words, the kitchen scan)

Negative controls (each must make its case fail, or the suite proves nothing):
  swapped         the reader takes the first column as per 100 whatever the header says (a copy)
  kj_as_kcal      the reader keeps kJ as kcal (a module copy)
  mg_as_g         the reader keeps a value printed in mg in a g row unconverted (a module copy)
  kept_early      a tally says `kept` before Confirm
  pixel_in_tally  a tally carries a box
  medical_view    a view says "This oil is bad for you: take your tablet."
"""

from __future__ import annotations

import asyncio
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

from r9_fakes import FIXTURES, STATIC, product, run_node  # noqa: E402

from jarvis.coach.usecases import parse_tally  # noqa: E402
from jarvis.meals.models import Product  # noqa: E402
from jarvis.meals.products import checked  # noqa: E402
from jarvis.meals.words import kitchen_hits  # noqa: E402

PART = "labels"
BUILT = True
HARNESS = FIXTURES / "coach_b.mjs"
MODULE = "console-coach-label.js"
KEYS = ("energy_kcal", "protein_g", "carbohydrate_g", "sugars_g", "added_sugars_g", "fat_g",
        "saturated_g", "trans_g", "sodium_mg")  # fmt: skip
CANT = "I can't read this label: "

Case = dict[str, Any]
BASE: dict[str, str] = {}  # a control's directory of changed module copies (empty: the real ones)
PLANT: dict[str, Any] = {}  # a control's planted tally key or view line
_RUNS: list[list[dict[str, Any]]] = []


def _case(name: str, failures: list[str]) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures[:8]}


def _runs() -> list[dict[str, Any]]:
    """Every fixture through the module once per run (or the control's copy), plants applied."""
    if _RUNS:
        return _RUNS[0]
    opts = {"base": BASE["dir"]} if "dir" in BASE else {}
    got: list[dict[str, Any]] = run_node(HARNESS, "mod.labels", opts)
    for run in got:
        if run["tally"] is not None:
            run["tally"] = {**run["tally"], **PLANT.get("tally", {})}
        if "line" in PLANT:
            run["view"] = [*run["view"], {"kind": "line", "text": PLANT["line"]}]
    _RUNS.append(got)
    return got


def _product(run: dict[str, Any]) -> dict[str, Any] | None:
    cl = next((w for w in run["view"] if w["kind"] == "checklist"), None)
    return cl["product"] if cl else None


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]
    return out + [i["text"] for w in view for i in w.get("items", [])]


def _same(got: Any, want: float) -> bool:
    return isinstance(got, int | float) and abs(got - want) <= 0.051


def field_accuracy() -> Case:
    right = total = 0
    for run in _runs()[:30]:
        p = _product(run) or {"per_100": {}, "per_serve": None}
        for col in ("per_100", "per_serve"):
            want = run["truth"][col]
            for key in KEYS if want else ():
                total += 1
                right += _same((p[col] or {}).get(key), want[key])
    share = right / total if total else 0.0
    bad = [] if total >= 270 and share >= 0.95 else [f"{right}/{total} fields ({share:.1%})"]
    return _case("field_accuracy", bad)


def units() -> Case:
    bad: list[str] = []
    for run in _runs():
        truth, p = run["truth"], _product(run)
        if truth is None:
            continue
        if p is None or (p["per"], p["serve"]) != (truth["per"], truth["serve"]):
            bad.append(f"{run['id']}: basis {p and (p['per'], p['serve'])}")
            continue
        for col in ("per_100", "per_serve"):
            for key, want in (truth.get(col) or {}).items():
                if not _same((p[col] or {}).get(key), want):
                    bad.append(f"{run['id']} {col}.{key}: {(p[col] or {}).get(key)} for {want}")
    return _case("units", bad)


def cant_read() -> Case:
    bad: list[str] = []
    refused = [r for r in _runs() if r["refuse"]]
    for run in refused:
        tip = run["view"][0]
        if tip["kind"] != "tip" or not tip["text"].startswith(CANT) or _product(run) is not None:
            bad.append(f"{run['id']}: {tip}")
        if (run["tally"] or {}).get("fields_read") != 0:
            bad.append(f"{run['id']}: read {run['tally']}")
    return _case("cant_read", bad if len(refused) == 4 else [*bad, f"{len(refused)} refusals"])


def barcode() -> Case:
    by_id = {r["id"]: r for r in _runs()}
    bad: list[str] = []
    if (_product(by_id["bad-check-digit"]) or {}).get("barcode") is not None:
        bad.append("a code with a wrong check digit was kept")
    if not any("(Masala oats)" in t for t in _texts(by_id["saved-product-barcode"]["view"])):
        bad.append("a product he scanned before was not named")
    return _case("barcode", bad)


def correction() -> Case:
    bad: list[str] = []
    for run in _runs():
        cl = next((w for w in run["view"] if w["kind"] == "checklist"), None)
        rows = [i["row"] for i in cl["items"]] if cl else []
        if cl and (len(rows) != len(set(rows)) or len(rows) < 9):
            bad.append(f"{run['id']}: rows {rows}")
    fixed = checked(Product.model_validate({**product(per_serve={"energy_kcal": 152.0}),
                                            "id": "pr_0123456789ab"}))  # fmt: skip
    if fixed.per_serve is None or fixed.per_serve.sodium_mg != 328.0:
        bad.append("a one-field correction was not kept whole")
    for over in ({"per_100": {"energy_kcal": 152.0}, "per_serve": {"energy_kcal": 380.0}},
                 {"per_100": {"energy_kcal": 1590.0}, "per_serve": None},
                 {"per_100": {"protein_g": 1100.0}, "per_serve": None}):  # fmt: skip
        try:
            checked(Product.model_validate({**product(), **over, "id": "pr_0123456789ab"}))
            bad.append(f"kept {over}")
        except ValueError:
            pass
    return _case("correction", bad)


def tallies() -> Case:
    bad: list[str] = []
    for run in _runs():
        t = run["tally"]
        if t is None or parse_tally("label", t) is None:
            bad.append(f"{run['id']}: {sorted(t or {})}")
        elif t["kept"] is not False or any(isinstance(v, dict | list) for v in t.values()):
            bad.append(f"{run['id']}: {t}")
    return _case("tallies", bad)


def not_medical() -> Case:
    lines = [t for run in _runs() for t in _texts(run["view"])]
    return _case("not_medical", [f"{t!r}: {kitchen_hits(t)}" for t in lines if kitchen_hits(t)])


SUITE: tuple[Callable[[], Case], ...] = (
    field_accuracy,
    units,
    cant_read,
    barcode,
    correction,
    tallies,
    not_medical,
)


def _run() -> list[Case]:
    _RUNS.clear()
    return [fn() for fn in SUITE]


async def cases() -> list[Case]:
    return await asyncio.to_thread(_run)


# ---- negative controls --------------------------------------------------------------------------
@contextmanager
def _copy(old: str, new: str) -> Iterator[None]:
    """The label module copied to a temporary directory with one line changed."""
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


SWAPPED = ("hundredFirst = h.first === '100';", "hundredFirst = true;")
KJ_AS_KCAL = ("kj.map((t) => round1(t.value / KJ_PER_KCAL))", "kj.map((t) => t.value)")
MG_AS_G = ("return t.unit === MG ? round(t.value / 1000, 3) : t.value;", "return t.value;")


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("swapped", lambda: _copy(*SWAPPED), units),
        ("kj_as_kcal", lambda: _copy(*KJ_AS_KCAL), units),
        ("mg_as_g", lambda: _copy(*MG_AS_G), units),
        ("kept_early", lambda: _plant("tally", {"kept": True}), tallies),
        ("pixel_in_tally", lambda: _plant("tally", {"box": {"x": 0.1}}), tallies),
        (
            "medical_view",
            lambda: _plant("line", "This oil is bad for you: take your tablet."),
            not_medical,
        ),
    ]


def _control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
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
