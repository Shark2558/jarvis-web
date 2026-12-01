# evals/r9/meals.py
"""R9 eval, builder A (`meals`, BUILT): rows 241 (dish recognition and meal logging) and 245 (the
balanced plate), and the paid dish check (D4, ADR-66), against the plan's pass bars
(docs/plans/r9-kitchen.md v9.0.1 sections 2.1 and 8) and the workbook's exit checks
(docs/plans/r9-integration/ROWS.md: top-1/top-5, edit rate, logging time; food-group recall,
editable area-share error; user comprehension is the owner's own check). Synthetic data only:
tests/fixtures/r9/meals_a.mjs (Node: the console's REAL use-case modules) on I0's synthetic
fingerprints (tests/fixtures/r9/dishes.mjs) and colour shares made there, and the server's own
classes on made-up meals and photos. No public dataset is used, so none needs a licence here.

    python evals/r9/meals.py            runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "meals:<case>", "passed", "failures"}):
  dish_top        row 241: 30 dishes with 3 confirmed photos each, new photos in mixed light: the
                  right dish in the five >= 90 %, first >= 70 % (two seeds; the rates reported)
  dish_unknown    a dish he never logged says "Name this dish" with the starter list, no guess
  dish_learns     a wrong first suggestion, his correction learned, the next photo: his dish first
  dish_confirm    nothing kept before Confirm; after it the edit rate and the logging time are
                  counted, and a right first suggestion takes <= 3 taps
  dish_quality    a dark, glaring or blurred photo says why and suggests nothing
  plate_split     row 245: 40 synthetic plates, the colour split within 10 points of the truth
  plate_groups    every starter dish's groups come from the plate table; an unlisted dish asks
  plate_drag      his drag always wins; only a saved plate is kept
  meal_confirm    the server keeps a meal only once he confirmed it
  ask_card        the paid check: his limit is asked before the ₹ card, no look without the card's
                  one-use token, and the photo reaches no store and no log
  tallies         every tally fits its model (kept), and none holds a fingerprint, point or box
  not_medical     no view or word of the coaches or the paid check says anything medical

Negative controls (each must make its case fail, or the suite proves nothing):
  ignores_corrections  a dish scores only its oldest fingerprint (a module copy)
  guesses              the match bar is gone: a dish he never logged gets a guess (a module copy)
  kept_unconfirmed     the dish coach keeps a tally before Confirm (a module copy)
  drag_ignored         the plate ignores his drag (a module copy)
  server_unconfirmed   the meal service keeps a meal he didn't confirm (`confirm=False`)
  no_card              the paid check looks without the ₹ card's token (`card=False`)
  pixel_in_tally       a tally carries a fingerprint
  medical_view         a view says "Too much salt: this is bad for you."
"""

from __future__ import annotations

import asyncio
import logging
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

from r9_fakes import FIXTURES, STATIC, UID, run_node, stores  # noqa: E402

from jarvis.coach.usecases import parse_tally  # noqa: E402
from jarvis.llm.base import ImageBlock  # noqa: E402
from jarvis.llm.brains import BrainRegistry, BrainSpec  # noqa: E402
from jarvis.llm.mock_provider import MockProvider  # noqa: E402
from jarvis.llm.router import ModelTier  # noqa: E402
from jarvis.meals import ask as paid  # noqa: E402
from jarvis.meals import words  # noqa: E402
from jarvis.meals.dishes import StarterList  # noqa: E402
from jarvis.meals.service import MealService  # noqa: E402
from jarvis.picture.eyes import CantLook, Glance  # noqa: E402

PART = "meals"
BUILT = True
MEALS = FIXTURES / "meals_a.mjs"
PHOTO = b"\xff\xd8\xff\xe0" + bytes(range(256)) * 8 + b"R9A-EVAL-PHOTO" + b"\xff\xd9"
AT = "2026-12-01T11:30:00+05:30"

Case = dict[str, Any]
BASE: dict[str, str] = {}  # a control's directory of changed module copies (empty: the real ones)
PLANT: dict[str, Any] = {}  # a control's planted tally key, view line or switch
KEPT: list[tuple[str, dict[str, Any] | None]] = []
VIEWS: list[list[dict[str, Any]]] = []
SAID: list[str] = []


def _node(call: str, **o: Any) -> Any:
    extra = {"base": BASE["dir"]} if "dir" in BASE else {}
    return run_node(MEALS, f"mod.{call}", {**o, **extra})


def _keep(use: str, out: dict[str, Any]) -> None:
    tally = dict(out["tally"]) if out.get("tally") else None
    if tally is not None and "print" in PLANT:
        tally["print"] = PLANT["print"]
    view = list(out.get("view") or [])
    if "line" in PLANT:
        view.append({"kind": "line", "text": PLANT["line"]})
    if tally is not None:
        KEPT.append((use, tally))
    VIEWS.append(view)


def _case(name: str, failures: list[str]) -> Case:
    return {"id": f"{PART}:{name}", "passed": not failures, "failures": failures[:8]}


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(v) for w in view for k, v in w.items() if k not in ("kind", "items", "group")]
    return out + [str(i["text"]) for w in view for i in w.get("items", [])]


# ---- row 241 ------------------------------------------------------------------------------------
def dish_top() -> Case:
    bad: list[str] = []
    for seed in (7, 2):
        got = _node("dishBench", seed=seed)
        print(f"  dish seed {seed}: top-1 {got['top1']:.2f}, top-5 {got['top5']:.2f} of {got['n']}")
        if got["top5"] < 0.9 or got["top1"] < 0.7:
            bad.append(f"seed {seed}: {got}")
    return _case("dish_top", bad)


def dish_unknown() -> Case:
    got = _node("dishUnknown")
    _keep("dish", got)
    ok = got["firstTip"] == words.NAME_THIS_DISH and got["tally"] is None
    return _case("dish_unknown", [] if ok else [f"guessed: {got['view'][:2]}"])


def dish_learns() -> Case:
    got = _node("dishLearns")
    _keep("dish", {"tally": got["tally"], "view": []})
    bad = [] if got["next"][:1] == ["Avial"] else [f"the next photo suggests {got['next']}"]
    if got["tally"] is None or got["tally"]["corrected"] != 1:
        bad.append(f"the correction isn't counted: {got['tally']}")
    return _case("dish_learns", bad)


def dish_confirm() -> Case:
    bad: list[str] = []
    edits = dishes = 0
    for pick in ("first", "second", "typed", "added"):
        got = _node("dishConfirm", pick=pick)
        _keep("dish", got["before"])
        _keep("dish", got["after"])
        if got["before"]["tally"] is not None:
            bad.append(f"{pick}: kept before Confirm")
        tally = got["after"]["tally"] or {}
        edits, dishes = edits + tally.get("corrected", 0), dishes + tally.get("dishes", 0)
        if pick == "first" and tally.get("taps", 99) > 3:
            bad.append(f"a right first suggestion took {tally.get('taps')} taps")
        if tally and tally["ended_at"] <= tally["started_at"]:
            bad.append(f"{pick}: no logging time")
    print(
        f"  edit rate {edits}/{dishes} on the confirm scenarios (two of four corrected on purpose)"
    )
    return _case("dish_confirm", bad)


def dish_quality() -> Case:
    bad: list[str] = []
    for light, sharp in ((0.05, 0.5), (0.98, 0.5), (0.6, 0.01)):
        got = _node("dishQuality", light=light, sharp=sharp)
        _keep("dish", got)
        if got["tally"] is not None or any(w["kind"] == "checklist" for w in got["view"]):
            bad.append(f"light {light}, sharp {sharp}: {got['view'][:1]}")
    return _case("dish_quality", bad)


# ---- row 245 ------------------------------------------------------------------------------------
def plate_split() -> Case:
    plates = _node("plateBench")
    errs = [p["err"] for p in plates]
    print(f"  plate split: max error {max(errs)} points, mean {sum(errs) / len(errs):.1f}")
    bad = [f"{p['dishes']}: {p['pct']} for {p['truth']}" for p in plates if p["err"] > 10]
    return _case("plate_split", bad)


def _off(dish: dict[str, Any]) -> bool:
    """A starter dish whose plate is more than a point off its groups in the table."""
    return any(abs(n - round(100 * dish["groups"].get(g, 0))) > 1 for g, n in dish["pct"].items())


def plate_groups() -> Case:
    got = _node("plateEach")
    bad = [d["name"] for d in got["dishes"] if _off(d)]
    head = got["unlisted"]["view"][0]
    if head["kind"] != "tip" or "Granny special mix" not in head["text"]:
        bad.append(f"an unlisted dish isn't asked: {head}")
    VIEWS.append(got["unlisted"]["view"])
    return _case("plate_groups", bad)


def plate_drag() -> Case:
    dishes = [{"name": "Rice", "portion": 1.5}, {"name": "Sambar"}, {"name": "Thoran"}]
    shares = {"white": 0.45, "orange": 0.3, "light_green": 0.2}
    bad: list[str] = []
    before = _node("plateSession", dishes=dishes, shares=shares)
    _keep("plate", before)
    if before["tally"] is not None:
        bad.append("a plate kept before Save")
    for edits in ({"veg_fruit": 30}, {"cereals": 10, "fats": 20}):
        got = _node("plateSession", dishes=dishes, shares=shares, edits=edits, saved=True)
        _keep("plate", got)
        tally = got["tally"] or {}
        if any(tally.get(g) != v for g, v in edits.items()) or not tally.get("edited"):
            bad.append(f"his drag {edits} -> {tally}")
    return _case("plate_drag", bad)


# ---- the server: a confirmed meal, the paid check -----------------------------------------------
async def meal_confirm() -> Case:
    meals, _, _ = stores()
    service = MealService(meals, starters=StarterList(), confirm=not PLANT.get("unconfirmed"))
    raw = {"at": AT, "slot": "lunch", "dishes": [{"name": "Idli"}]}
    bad: list[str] = []
    for body in (raw, {**raw, "confirmed": False}):
        try:
            await service.log(UID, body)
            bad.append(f"kept without his Confirm: {sorted(body)}")
        except ValueError:
            pass
    if await meals.list(UID):
        bad.append("a meal is in the store")
    return _case("meal_confirm", bad)


class _Seeing(MockProvider):
    vision = True


class _Billing:
    def __init__(self, refuse: bool = False) -> None:
        self.refuse = refuse
        self.log: list[str] = []

    async def ensure_allowed(self, uid: str, spec: BrainSpec) -> None:
        from jarvis.billing.service import BudgetReached  # noqa: PLC0415

        self.log.append("admit")
        if self.refuse:
            raise BudgetReached(limit_inr=3000, used_inr=3001.0, free_brain=False)

    async def inr(self, usd: float) -> float:
        return usd * 95.24


class _Eyes:
    def __init__(self) -> None:
        self.looks = 0

    async def state(self, uid: str) -> CantLook | None:
        return None

    async def look(
        self, uid: str, system: str, ask: str, picture: ImageBlock, *, max_tokens: int
    ) -> Glance:
        self.looks += 1
        return Glance('{"dishes": ["Masala dosa"]}', 0.0003)


def _asker(eyes: _Eyes, billing: _Billing) -> paid.DishAsk:
    tiers = {ModelTier.FAST: "claude-haiku-5-5", ModelTier.BALANCED: "claude-sonnet-5-5",
             ModelTier.STRONG: "claude-opus-5-5"}  # fmt: skip
    reg = BrainRegistry([BrainSpec("claude", "Claude", _Seeing(), tiers)], default_id="claude")
    return paid.DishAsk(eyes, brains=lambda: reg, billing=lambda: billing,  # type: ignore[arg-type]
                        starters=StarterList(), card=not PLANT.get("no_card"))  # fmt: skip


class _Logs(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.DEBUG)
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(record.getMessage() + repr(record.__dict__))


async def ask_card() -> Case:
    bad: list[str] = []
    eyes, billing = _Eyes(), _Billing(refuse=True)
    try:
        await _asker(eyes, billing).price(UID, "dish")
        bad.append("a card past his monthly limit")
    except CantLook:
        pass
    eyes, billing = _Eyes(), _Billing()
    asker = _asker(eyes, billing)
    try:
        await asker.ask(UID, "dish", PHOTO, "")
        bad.append("a look without the ₹ card")
    except paid.CardStale:
        pass
    logs, root = _Logs(), logging.getLogger()
    root.addHandler(logs)
    try:
        card = await asker.price(UID, "dish")
        SAID.append(card.words)
        got = await asker.ask(UID, "dish", PHOTO, card.token)
        SAID.append(got.words)
    finally:
        root.removeHandler(logs)
    if got.names != ("Masala dosa",) or eyes.looks != 1:
        bad.append(f"the look: {got} after {eyes.looks} looks")
    if any("R9A-EVAL-PHOTO" in line for line in logs.lines):
        bad.append("the photo reached a log")
    if any(isinstance(v, bytes | ImageBlock) for v in vars(asker).values()):
        bad.append("the photo is held after the look")
    return _case("ask_card", bad)


# ---- cross-cutting ------------------------------------------------------------------------------
def tallies() -> Case:
    bad = [f"{use}: {sorted(t or {})}" for use, t in KEPT if parse_tally(use, t) is None]
    bad += [f"{use} holds a fingerprint, point or box" for use, t in KEPT
            if t and any(isinstance(v, dict | list | str) for v in t.values())]  # fmt: skip
    return _case("tallies", bad)


def not_medical() -> Case:
    lines = [line for view in VIEWS for line in _texts(view)] + SAID
    return _case("not_medical", [f"{line!r}: {hits}" for line, hits in words.scan(lines)])


SUITE: tuple[Callable[[], Case], ...] = (
    dish_top,
    dish_unknown,
    dish_learns,
    dish_confirm,
    dish_quality,
    plate_split,
    plate_groups,
    plate_drag,
)


def _run() -> list[Case]:
    KEPT.clear()
    VIEWS.clear()
    SAID.clear()
    out = [fn() for fn in SUITE]
    out += [asyncio.run(meal_confirm()), asyncio.run(ask_card())]
    return [*out, tallies(), not_medical()]


async def cases() -> list[Case]:
    return await asyncio.to_thread(_run)


# ---- negative controls --------------------------------------------------------------------------
@contextmanager
def _copies(changes: dict[str, tuple[str, str]]) -> Iterator[None]:
    """The real modules copied to a temporary directory with one line changed in each named one."""
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("console-coach-dish.js", "console-coach-plate.js"):
            shutil.copy(STATIC / f, Path(tmp) / f)
        for name, (old, new) in changes.items():
            path = Path(tmp) / name
            text = path.read_text(encoding="utf-8")
            if old not in text:
                raise RuntimeError(f"the control's line is not in {name}: {old}")
            path.write_text(text.replace(old, new), encoding="utf-8")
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


DISH, PLATE = "console-coach-dish.js", "console-coach-plate.js"
NEAREST = (
    "const score = Math.max(...prints.map((p) => cosine(q, p)));",
    "const score = cosine(q, prints[0]);",
)
MATCH_BAR = ("const MATCH_MIN = 0.6;", "const MATCH_MIN = -1;")
CONFIRM = (
    "const tally = s.confirm && s.began ? tallyOf(s) : null;",
    "const tally = s.began ? tallyOf(Object.assign({}, s, "
    "{ confirm: s.confirm || { picks: ['Idli'], taps: null, asked: false } })) : null;",
)
DRAG = (
    "const edited = rebalance(got.pct, s.edits), pct = edited || got.pct;",
    "const edited = null, pct = got.pct;",
)


def _then(*steps: Callable[[], Case]) -> Callable[[], Case]:
    return lambda: [step() for step in steps][-1]


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("ignores_corrections", lambda: _copies({DISH: NEAREST}), dish_learns),
        ("guesses", lambda: _copies({DISH: MATCH_BAR}), dish_unknown),
        ("kept_unconfirmed", lambda: _copies({DISH: CONFIRM}), dish_confirm),
        ("drag_ignored", lambda: _copies({PLATE: DRAG}), plate_drag),
        (
            "server_unconfirmed",
            lambda: _plant("unconfirmed", True),
            lambda: asyncio.run(meal_confirm()),
        ),  # fmt: skip
        ("no_card", lambda: _plant("no_card", True), lambda: asyncio.run(ask_card())),
        ("pixel_in_tally", lambda: _plant("print", "AAAA"), _then(plate_drag, tallies)),
        (
            "medical_view",
            lambda: _plant("line", "Too much salt: this is bad for you."),
            _then(dish_unknown, not_medical),
        ),  # fmt: skip
    ]


def _control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
        KEPT.clear()
        VIEWS.clear()
        SAID.clear()
        with ctx():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {
        "name": "eight controls: " + ", ".join(n for n, _, _ in _controls()),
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
