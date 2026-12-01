# src/jarvis/helpers/kitchen/stock.py
"""R9 I0 stub, builder B's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.5, D7, D8, row
176; ADR-68; ports `jarvis.meals.ports.StockRules` and `StockBrief`): the pantry's stock rules.
Pure (no I/O) apart from `StockLine`, which reads R11's kitchen document.

- `set(kitchen, raw)`: his change to one pantry item's `level` (full, half, low, out), `grams` or
  `best_before` (YYYY-MM-DD); a name not in his pantry is refused (a new Kitchen; nothing mutated).
- `deduct(kitchen, recipe, portion)`: "cook a dish; its items go down": each recipe ingredient
  matched to a pantry name goes down by its grams times the portion, or one level (full -> half ->
  low -> out) when the pantry has no amount.
- `warnings(kitchen, today)`: "Running low" at or below `LOW_SHARE` (a quarter: level low or out,
  or grams at or below a quarter of the last full amount) and "Use soon" `SOON_DAYS` (2) days
  before best-before. A stock line whose name left the pantry is not shown.
- `StockLine.line(uid, day)`: the brief's one fixed line from the warnings, or None.
"Use soon" is a reminder from dates, never a judgement that food is safe ("If in doubt, throw it
out.", `jarvis.meals.words.IN_DOUBT`).

I0: every call raises `NotBuilt` (its routes answer 501; the brief has no stock line).
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from typing import Any

from jarvis.helpers.kitchen.models import Kitchen, Recipe
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.meals.ports import NotBuilt, StockWarnings

LOW_SHARE = 0.25
SOON_DAYS = 2


class PantryStock:
    """`StockRules`: pure, a new Kitchen each time."""

    def set(self, kitchen: Kitchen, raw: Mapping[str, Any]) -> Kitchen:
        raise NotBuilt()

    def deduct(self, kitchen: Kitchen, recipe: Recipe, portion: float) -> Kitchen:
        raise NotBuilt()

    def warnings(self, kitchen: Kitchen, today: date) -> StockWarnings:
        raise NotBuilt()


class StockLine:
    """`StockBrief`: the brief's kitchen line from R11's document and the rules."""

    def __init__(self, store: KitchenStore, rules: PantryStock) -> None:
        self.store, self.rules = store, rules

    async def line(self, uid: str, day: date) -> str | None:
        raise NotBuilt()


__all__ = ["LOW_SHARE", "SOON_DAYS", "StockLine", "PantryStock"]
