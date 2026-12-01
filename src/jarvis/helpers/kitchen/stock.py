# src/jarvis/helpers/kitchen/stock.py
"""R9 builder B (docs/plans/r9-kitchen.md v9.0.1 section 4.5, D7, D8, row 176; ADR-68; ports
`jarvis.meals.ports.StockRules` and `StockBrief`): the pantry's stock rules. Pure (no I/O) apart
from `StockLine`, which reads R11's kitchen document. Every rule returns a NEW Kitchen; the one it
was given is never changed.

- `set(kitchen, raw)`: his change to one pantry item: a `level` (full, half, low, out) OR `grams`
  (what is there now, which also becomes `full_grams`, the amount "a quarter" is taken of), and a
  `best_before` day (YYYY-MM-DD); a key given as null clears it. A name not in his pantry is
  refused ("Add it to your pantry first"); names match the pantry's as R11's do (the groceries
  key: any case, "tomato" is "Tomatoes", curd is yogurt) and the pantry's own spelling is kept.
- `deduct(kitchen, recipe, portion)`: the workbook's one check, "Cook a dish; its items go down":
  each recipe ingredient matched to a pantry name goes down by its grams times the portion (never
  below nothing), or one level (full -> half -> low -> out) when the pantry has no amount for it
  (an item with no amount is taken as full before its first cooking). An ingredient not in his
  pantry is left alone; one named twice is taken down once, by both amounts.
- `warnings(kitchen, today)`: "Running low" at or below `LOW_SHARE` (a quarter: level low or out,
  or grams at or below a quarter of `full_grams`, or none left) and "Use soon" from `SOON_DAYS`
  (2) days before best-before (a day already past is still "use soon", never "safe"), pantry
  names in the pantry's order.
- `stock_line(warnings)` and `StockLine.line(uid, day)`: the brief's one fixed line ("Running
  low: rice, toor dal; use soon: curd."), None for nothing or without the token key.

A stock line whose name left the pantry (R11's pantry tools don't know the stock) is never shown
and is dropped at the next change. "Use soon" is a reminder from dates, never a judgement that
food is safe ("If in doubt, throw it out.", `jarvis.meals.words.IN_DOUBT`, on the card). Nothing
here logs a pantry name or an amount.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any, Final

from jarvis.groceries.items import norm_key
from jarvis.helpers.kitchen.models import GRAMS_MAX, LEVELS, Kitchen, Level, Recipe, Stock
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.meals.models import PORTION_MAX, PORTION_MIN
from jarvis.meals.ports import StockWarnings
from jarvis.meals.words import IN_DOUBT, RUNNING_LOW, USE_SOON

LOW_SHARE = 0.25
SOON_DAYS = 2
STOCK_GRAMS_MAX = GRAMS_MAX * 10  # the model's own bound (50 kg of one thing)
STEP_DOWN: Final[Mapping[Level, Level]] = {
    "full": "half",
    "half": "low",
    "low": "out",
    "out": "out",
}
UNKNOWN: Final[Level] = "full"  # an item with no amount is taken as full before its first cooking
LOW_LEVELS: Final = frozenset({"low", "out"})
FIELDS: Final = frozenset({"name", "level", "grams", "best_before"})
NAMES_IN_LINE = 4
NOT_IN_PANTRY = "Add it to your pantry first, Sir."
WORDS: tuple[str, ...] = (RUNNING_LOW, USE_SOON, IN_DOUBT, NOT_IN_PANTRY)


def _pantry(kitchen: Kitchen) -> dict[str, str]:
    """The groceries key of each pantry name -> the pantry's own spelling (its order kept)."""
    return {norm_key(p): p for p in kitchen.pantry}


def _lines(kitchen: Kitchen) -> dict[str, Stock]:
    """The stock lines of pantry names only, by the groceries key (orphans are left out)."""
    keys = _pantry(kitchen)
    return {k: s for s in kitchen.stock if (k := norm_key(s.name)) in keys}


def _empty(line: Stock) -> bool:
    return line.level is None and line.grams is None and line.best_before is None


def _with(kitchen: Kitchen, lines: Mapping[str, Stock]) -> Kitchen:
    """A new Kitchen with these lines, in the pantry's order, named as the pantry names them."""
    out = [
        lines[k].model_copy(update={"name": name})
        for k, name in _pantry(kitchen).items()
        if k in lines and not _empty(lines[k])
    ]
    return Kitchen.model_validate({**kitchen.model_dump(), "stock": [s.model_dump() for s in out]})


def _day(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError("best_before: a day reads YYYY-MM-DD, such as 2026-12-03")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise ValueError("best_before: that day isn't in the calendar") from None


def _grams(value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= STOCK_GRAMS_MAX:
        raise ValueError(f"grams: a whole number from 0 to {STOCK_GRAMS_MAX}")
    return value


def _level(value: object) -> Level | None:
    if value is None:
        return None
    if value not in LEVELS:
        raise ValueError("level: full, half, low or out")
    return next(lv for lv in LEVELS if lv == value)


def _changes(raw: Mapping[str, Any], old: Stock) -> dict[str, Any]:
    """The fields his change sets (a level and grams replace each other, never both at once)."""
    if "level" in raw and "grams" in raw and raw["level"] is not None and raw["grams"] is not None:
        raise ValueError("Give a level or grams, Sir, not both.")
    out: dict[str, Any] = {}
    if "level" in raw:
        out["level"] = level = _level(raw["level"])
        if level is not None:
            out |= {"grams": None, "full_grams": None}
    if "grams" in raw:
        out["grams"] = grams = _grams(raw["grams"])
        if grams is not None:
            out |= {"level": None, "full_grams": grams or old.full_grams}
        else:
            out["full_grams"] = None
    if "best_before" in raw:
        out["best_before"] = _day(raw["best_before"])
    return out


def _down(line: Stock, grams: int) -> Stock:
    """One cooking: the grams it used, or one level step when there is no amount."""
    if line.grams is not None:
        return line.model_copy(update={"grams": max(0, line.grams - grams)})
    return line.model_copy(update={"level": STEP_DOWN[line.level or UNKNOWN]})


def _portion(value: object) -> float:
    bad = ValueError(f"portion: {PORTION_MIN} to {PORTION_MAX} servings")
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise bad
    times = float(value)
    if not math.isfinite(times) or not PORTION_MIN <= times <= PORTION_MAX:
        raise bad
    return times


def _low(line: Stock) -> bool:
    if line.level in LOW_LEVELS:
        return True
    if line.grams is None:
        return False
    full = line.full_grams
    return line.grams <= 0 or (full is not None and line.grams <= LOW_SHARE * full)


def _soon(line: Stock, today: date) -> bool:
    if line.best_before is None:
        return False
    try:
        return (date.fromisoformat(line.best_before) - today).days <= SOON_DAYS
    except ValueError:
        return False  # the model holds the shape; a day not in the calendar says nothing


class PantryStock:
    """`StockRules`: pure, a new Kitchen each time."""

    def set(self, kitchen: Kitchen, raw: Mapping[str, Any]) -> Kitchen:
        if not isinstance(raw, Mapping):
            raise ValueError("A change names one pantry item.")
        if unknown := set(raw) - FIELDS:
            raise ValueError(f"{sorted(map(str, unknown))[0]}: not a stock field")
        name = raw.get("name")
        key = norm_key(name) if isinstance(name, str) else ""
        pantry = _pantry(kitchen)
        if not key or key not in pantry:
            raise ValueError(NOT_IN_PANTRY)
        lines = _lines(kitchen)
        old = lines.get(key) or Stock(name=pantry[key])
        new = Stock.model_validate({**old.model_dump(), **_changes(raw, old), "name": pantry[key]})
        return _with(kitchen, {**lines, key: new})

    def deduct(self, kitchen: Kitchen, recipe: Recipe, portion: float) -> Kitchen:
        times = _portion(portion)
        pantry, lines = _pantry(kitchen), _lines(kitchen)
        used: dict[str, int] = {}
        for ing in recipe.ingredients:
            if (key := norm_key(ing.name)) in pantry:
                used[key] = used.get(key, 0) + math.ceil(ing.grams * times - 1e-9)
        changed = {
            key: _down(lines.get(key) or Stock(name=pantry[key]), grams)
            for key, grams in used.items()
        }
        return _with(kitchen, {**lines, **changed})

    def warnings(self, kitchen: Kitchen, today: date) -> StockWarnings:
        lines = _lines(kitchen)
        named = [
            (pantry_name, lines[k]) for k, pantry_name in _pantry(kitchen).items() if k in lines
        ]
        return StockWarnings(
            low=tuple(n for n, s in named if _low(s)),
            soon=tuple(n for n, s in named if _soon(s, today)),
        )


def _names(names: Iterable[str]) -> str:
    got = list(names)
    head = ", ".join(got[:NAMES_IN_LINE])
    more = len(got) - NAMES_IN_LINE
    return f"{head} and {more} more" if more > 0 else head


def stock_line(w: StockWarnings) -> str | None:
    """The brief's one fixed line from the warnings, or None for nothing to say."""
    parts = []
    if w.low:
        parts.append(f"{RUNNING_LOW}: {_names(w.low)}")
    if w.soon:
        parts.append(f"{USE_SOON.lower() if parts else USE_SOON}: {_names(w.soon)}")
    return "; ".join(parts) + "." if parts else None


class StockLine:
    """`StockBrief`: the brief's kitchen line from R11's document and the rules."""

    def __init__(self, store: KitchenStore, rules: PantryStock) -> None:
        self.store, self.rules = store, rules

    async def line(self, uid: str, day: date) -> str | None:
        if not self.store.sealed:
            return None  # no token key: the kitchen isn't kept, so there is no stock to read
        return stock_line(self.rules.warnings(await self.store.load(uid), day))


__all__ = [
    "LOW_SHARE",
    "NOT_IN_PANTRY",
    "SOON_DAYS",
    "WORDS",
    "PantryStock",
    "StockLine",
    "stock_line",
]
