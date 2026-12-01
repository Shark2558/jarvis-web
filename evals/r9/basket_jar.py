# evals/r9/basket_jar.py
"""R9 eval, builder D (`basket_jar`, BUILT): the grocery basket's food-group mix (row 251) and the
spoken "what's in this jar?" helper (row 253), against their pass bars (docs/plans/r9-kitchen.md
v9.0.1 sections 2.1 and 8; docs/plans/r9-integration/ROWS.md), on synthetic data only:
tests/r9_fakes_d.py (made-up grocery lines, a basket photo's Results, label reads and noise) run
through the console's REAL use-case modules in Node (tests/fixtures/r9/basket_jar.mjs). No public
dataset is used, so none needs a licence here.

    python evals/r9/basket_jar.py        runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "basket_jar:<case>", "passed", "failures", "metrics"}):
  groups        row 251 "food-group category accuracy": every fixture line in its group, through the
                console and the server's key alike (100 %); an unknown item is Other and asks him
  basket        row 251: a basket photo's items (seen, read, barcode) and their shares by count
  corrections   row 251 "user correction rate": his ticks, group changes and additions win, and
                each one is counted (the rate is corrected / proposed)
  weights       row 251: shares by weight when every ticked item says its grams, else by count
  location      row 253 "object location success": a printed label's main words are said within
                2 s of its first clear read (100 % of the fixture labels)
  wrong         row 253 "wrong-object rate": a low-score read says "I can't read it." and never a
                guess as fact; a new, unreadable jar never keeps the last jar's name (0 %)
  look          row 253: a thing in view is named only as a look ("It looks like ..."), and only
                when sure
  tallies       every basket tally fits BasketTally and holds no point, box or name; the jar keeps
                nothing
  not_medical   no view says anything medical (jarvis.meals.words, the kitchen scan); the words read
                from a pack or a receipt are data and are left out of the scan

Negative controls (each must make its case fail, or the suite proves nothing):
  ticks_ignored    the basket never applies his edits (a module copy)
  unknown_guessed  an item nothing names is put in Cereals instead of Other (a module copy)
  jar_guesses      the jar's score bar is 0: a low-score read is said (a module copy)
  old_words_kept   the jar never forgets the last jar's words (a module copy)
  point_in_tally   a basket tally carries a box
  medical_view     a view says "Good for you: this cures your condition."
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

from r9_fakes import STATIC  # noqa: E402
from r9_fakes_d import (  # noqa: E402
    BASKET_PHOTO,
    BASKET_TRUTH,
    GHEE,
    GROCERY_LINES,
    JAR_LABELS,
    JAR_NOISE,
    OATS,
    UNKNOWN_LINES,
    basket,
    codes,
    groups_js,
    jar,
    jar_session,
    objects,
    text,
)

from jarvis.coach.usecases import parse_tally  # noqa: E402
from jarvis.meals.groups import GROUP_IDS, GroupKey  # noqa: E402
from jarvis.meals.words import CANT_READ, kitchen_hits  # noqa: E402

PART = "basket_jar"
BUILT = True
MODULES = ("console-coach-basket.js", "console-coach-jar.js")
SAYS = "The label says: "
LOOKS = "It looks like "
SPOKEN_WITHIN_S = 2.0
MISSES = 3  # the jar's unreadable reads before "I can't read it." (its own constant)

Case = dict[str, Any]
BASE: dict[str, str] = {}  # a control's directory of changed module copies (empty: the real ones)
PLANT: dict[str, Any] = {}  # a control's planted tally key or view line
KEPT: list[tuple[str, dict[str, Any] | None]] = []
VIEWS: list[list[dict[str, Any]]] = []
DATA: set[str] = set()  # words from a pack, a jar or a receipt: data, not the coach's own words


def _base() -> str | None:
    return BASE.get("dir")


def _keep(use: str, out: dict[str, Any]) -> dict[str, Any]:
    tally = dict(out["tally"]) if out.get("tally") else None
    if tally is not None and "box" in PLANT:
        tally["box"] = PLANT["box"]
    for view in [*out.get("views", []), out.get("view") or []]:
        VIEWS.append(
            [*view, *([{"kind": "line", "text": PLANT["line"]}] if "line" in PLANT else [])]
        )
    if use == "basket" or tally is not None:
        KEPT.append((use, tally))
    return out


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures[:8],
            "metrics": metrics}  # fmt: skip


def _items(out: dict[str, Any]) -> dict[str, dict[str, Any]]:
    found = next((w for w in out["view"] if w["kind"] == "checklist"), None)
    return {i["key"]: i for i in (found["items"] if found else [])}


def _shares(tally: dict[str, Any] | None) -> dict[str, int]:
    return {g: (tally or {}).get(g, -1) for g in GROUP_IDS}


# ---- row 251 ----------------------------------------------------------------------------------
def groups() -> Case:
    bad: list[str] = []
    lines = [*(ln for ln, _ in GROCERY_LINES), *UNKNOWN_LINES]
    truth = {
        **{ln: g or "other" for ln, g in GROCERY_LINES},
        **dict.fromkeys(UNKNOWN_LINES, "other"),
    }
    key, right = GroupKey(), 0
    for got in groups_js(lines, _base()):
        line, want = got["line"], truth[got["line"]]
        server = key.group_of(line) or "other"
        asks = line in UNKNOWN_LINES
        if got["group"] == want == server and got["ask"] is asks:
            right += 1
        else:
            said = f"console {got['group']} (asks {got['ask']}), server {server}"
            bad.append(f"{line!r}: {said}, want {want}")
    DATA.update(lines)
    return _case("groups", bad, accuracy=round(right / len(lines), 3), lines=len(lines))


def basket_photo() -> Case:
    bad: list[str] = []
    out = _keep(
        "basket", basket([dict(s, setup={"products": [OATS]}) for s in BASKET_PHOTO], _base())
    )
    found = {k: i["group"] for k, i in _items(out).items()}
    if found != BASKET_TRUTH["items"]:
        bad.append(f"items {found}")
    if _shares(out["tally"]) != BASKET_TRUTH["shares"]:
        bad.append(f"shares {_shares(out['tally'])}")
    whys = {i["why"] for i in _items(out).values()}
    if whys != {"seen", "read", "barcode"}:
        bad.append(f"reasons {sorted(whys)}")
    DATA.update(i["name"] for i in _items(out).values())
    return _case("basket", bad, items=len(found))


EDITS = [
    {"key": "carrot", "ticked": False},
    {"key": "toned milk", "group": "other"},
    {"key": "?glitter pen", "group": "fats"},
    {"name": "Curry leaves", "group": "veg_fruit"},
]


def corrections() -> Case:
    bad: list[str] = []
    setup = {"products": [OATS], "items": ["Glitter Pens 10 pcs"]}
    steps = [dict(s, setup=setup) for s in BASKET_PHOTO]
    before = _keep("basket", basket(steps, _base()))
    after = _keep("basket", basket([*steps, codes(setup={**setup, "edits": EDITS})], _base()))
    items, tally = _items(after), after["tally"] or {}
    want = {"carrot": (False, "veg_fruit"), "toned milk": (True, "other"),
            "?glitter pen": (True, "fats"), "curry leave": (True, "veg_fruit")}  # fmt: skip
    for key, (ticked, group) in want.items():
        got = items.get(key)
        if got is None or (got["ticked"], got["group"]) != (ticked, group):
            bad.append(f"{key}: {got and (got['ticked'], got['group'])} for {(ticked, group)}")
    if tally.get("corrected") != len(EDITS) or (before["tally"] or {}).get("corrected") != 0:
        bad.append(f"corrected {tally.get('corrected')} for {len(EDITS)}")
    want_shares = {"veg_fruit": 29, "cereals": 29, "pulses_meat": 14, "milk_curd": 0, "fats": 14,
                   "other": 14}  # fmt: skip
    if _shares(tally) != want_shares:
        bad.append(f"shares {_shares(tally)} for {want_shares}")
    proposed = len(_items(before))
    return _case("corrections", bad, correction_rate=round(len(EDITS) / proposed, 3),
                 proposed=proposed)  # fmt: skip


def weights() -> Case:
    bad: list[str] = []
    oats = {**OATS, "grams": 500}
    setup = {"products": [oats, GHEE], "edits": [{"name": "Toor dal", "grams": 1000}]}
    out = _keep("basket", basket([codes(oats["barcode"], GHEE["barcode"], setup=setup)], _base()))
    got = _shares(out["tally"])
    if (got["cereals"], got["fats"], got["pulses_meat"]) != (25, 25, 50):
        bad.append(f"by weight {got}")
    mixed = _keep("basket", basket([codes(oats["barcode"], setup=setup),
                                   text("Basmati rice", setup=setup)], _base()))  # fmt: skip
    if _shares(mixed["tally"])["cereals"] != 67:  # oats, rice and toor dal: one without grams
        bad.append(f"by count {_shares(mixed['tally'])}")
    return _case("weights", bad)


# ---- row 253 ----------------------------------------------------------------------------------
def _said(out: dict[str, Any]) -> list[dict[str, Any]]:
    said: list[dict[str, Any]] = out["said"]
    DATA.update(s["text"] for s in said if s["text"].startswith(SAYS))
    return said


def location() -> Case:
    bad: list[str] = []
    hits = 0
    for label in JAR_LABELS:
        steps = jar_session(label, before=2, reads=3)
        out = _keep("jar", jar(steps, _base()))
        first = next(s["t"] for s in steps if s["task"] == "text" and s["text"])
        said = [s for s in _said(out) if label["main"].lower() in s["text"].lower()]
        if said and said[0]["t"] - first <= SPOKEN_WITHIN_S and said[0]["text"].startswith(SAYS):
            hits += 1
        else:
            bad.append(f"{label['main']}: {[s['text'] for s in out['said']]}")
    return _case("location", bad, location_success=round(hits / len(JAR_LABELS), 3))


def wrong() -> Case:
    bad: list[str] = []
    spoken = wrongs = 0
    for noise in JAR_NOISE:
        out = _keep("jar", jar(jar_session(noise, before=0, reads=5), _base()))
        lines = [s["text"] for s in _said(out)]
        spoken += len(lines)
        wrongs += sum(1 for line in lines if line != CANT_READ)
        if lines != [CANT_READ]:
            bad.append(f"{noise['text']!r}: {lines}")
    a = jar_session(JAR_LABELS[0], before=0, reads=3)
    b = jar_session(JAR_NOISE[1], before=0, reads=MISSES + 1)
    out = _keep("jar", jar(a + b, _base()))
    old = [s for s in _said(out) if s["text"].startswith(SAYS) and s["i"] >= len(a)]
    after = out["views"][len(a) + 2 * MISSES - 1 :]  # once the new jar's reads have all missed
    stale = [v for v in after if any(w["kind"] == "line" and w.get("say") and "Toor" in w["text"]
                                     for w in v)]  # fmt: skip
    spoken += len(out["said"])
    wrongs += len(old) + (1 if stale else 0)
    if old or stale:
        bad.append(f"the last jar's name stayed on a new jar: {[s['text'] for s in out['said']]}")
    return _case("wrong", bad, wrong_object_rate=round(wrongs / max(1, spoken), 3), spoken=spoken)


def look() -> Case:
    bad: list[str] = []
    sure = _keep("jar", jar([objects(("banana", 0.92), ("person", 0.99))], _base()))
    if [s["text"] for s in _said(sure)] != ["I can't read a label. It looks like bananas."]:
        bad.append(f"sure: {sure['said']}")
    for weak in ([objects(("banana", 0.6))], [objects(("person", 0.99), ("oven", 0.95))]):
        out = _keep("jar", jar(weak, _base()))
        if out["said"]:
            bad.append(f"{weak}: {out['said']}")
    every = [s["text"] for v in VIEWS for s in v if s.get("kind") == "line" and s.get("say")]
    if any(LOOKS in t and not t.startswith("I can't read a label.") for t in every):
        bad.append("a look named as fact")
    return _case("look", bad)


# ---- cross-cutting ----------------------------------------------------------------------------
def tallies() -> Case:
    bad: list[str] = []
    for use, t in KEPT:
        if use == "jar":
            bad.append(f"the jar kept {t}")
        elif t is not None and (
            parse_tally(use, t) is None or any(k in t for k in ("box", "point"))
        ):
            bad.append(f"{use}: {sorted(t)}")
        elif t is not None and any(isinstance(v, (str, dict, list)) for v in t.values()):
            bad.append(f"{use} holds a name or a list")
    return _case("tallies", bad, kept=sum(1 for _, t in KEPT if t))


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [v for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]
    for w in view:
        out += [v for i in w.get("items") or [] for k, v in i.items() if k == "label"]
    return out


def not_medical() -> Case:
    lines = {t for view in VIEWS for t in _texts(view)} - DATA
    hits = [f"{t!r}: {kitchen_hits(t)}" for t in sorted(lines) if kitchen_hits(t)]
    return _case("not_medical", hits, lines=len(lines))


SUITE: tuple[Callable[[], Case], ...] = (
    groups, basket_photo, corrections, weights, location, wrong, look,
)  # fmt: skip


def _run() -> list[Case]:
    KEPT.clear()
    VIEWS.clear()
    DATA.clear()
    out = [fn() for fn in SUITE]
    return [*out, tallies(), not_medical()]


async def cases() -> list[Case]:
    return await asyncio.to_thread(_run)


# ---- negative controls ------------------------------------------------------------------------
@contextmanager
def _copies(changes: dict[str, tuple[str, str]]) -> Iterator[None]:
    """The real modules copied to a temporary directory with one line changed in each named one."""
    with tempfile.TemporaryDirectory() as tmp:
        for f in MODULES:
            shutil.copy(STATIC / f, Path(tmp) / f)
        for name, (old, new) in changes.items():
            path = Path(tmp) / name
            source = path.read_text(encoding="utf-8")
            if old not in source:
                raise RuntimeError(f"the control's line is not in {name}: {old}")
            path.write_text(source.replace(old, new), encoding="utf-8")
        BASE["dir"] = tmp
        try:
            yield
        finally:
            BASE.clear()


@contextmanager
def _plant(key: str, value: Any) -> Iterator[None]:
    PLANT[key] = value
    try:
        yield
    finally:
        PLANT.clear()


BASKET = "console-coach-basket.js"
JAR = "console-coach-jar.js"
EDITS_LINE = "const edits = setup.edits === undefined ? s.edits : editsOf(setup.edits);"
NO_EDITS = "const edits = s.edits;"
UNKNOWN_LINE, GUESSED = "const UNKNOWN = 'other';", "const UNKNOWN = 'cereals';"
READ_LINE, NO_BAR = "const READ_MIN = 0.6;", "const READ_MIN = 0;"
FORGET_LINE = "const words = misses >= MISSES ? '' : s.words;"


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("ticks_ignored", lambda: _copies({BASKET: (EDITS_LINE, NO_EDITS)}), corrections),
        ("unknown_guessed", lambda: _copies({BASKET: (UNKNOWN_LINE, GUESSED)}), groups),
        ("jar_guesses", lambda: _copies({JAR: (READ_LINE, NO_BAR)}), wrong),
        ("old_words_kept", lambda: _copies({JAR: (FORGET_LINE, "const words = s.words;")}), wrong),
        ("point_in_tally", lambda: _plant("box", {"x": 0.1, "y": 0.1, "w": 0.2, "h": 0.2}),
         lambda: (basket_photo(), tallies())[1]),
        ("medical_view", lambda: _plant("line", "Good for you: this cures your condition."),
         lambda: (basket_photo(), not_medical())[1]),
    ]  # fmt: skip


def _control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
        KEPT.clear()
        VIEWS.clear()
        DATA.clear()
        with ctx():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {
        "name": "six controls: " + ", ".join(n for n, _, _ in _controls()),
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
            + (f"  {r['metrics']}" if r["metrics"] else "")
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
