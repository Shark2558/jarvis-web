# src/jarvis/meals/service.py
"""R9 I0 stub, builder A's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.4, row 241;
port `jarvis.meals.ports.MealLog`): logging a meal he CONFIRMED.

`MealService.log(uid, raw)`: `raw` is the Kitchen pane's confirmed meal (`at`, `slot`, dishes with
his names, portions and where each one's numbers come from: his saved recipe first, else the
starter dish's recipe, else a scanned product's per-serve label numbers; the plate's split if he
checked it; `cooked_from` when it was cooked from a saved recipe). It fills each dish's rough
values (R11's `Nutrition.dish` on the recipe, times the portion; always "about", never guessed: a
dish with nothing known keeps `values` None), keeps the meal through `MealStore.keep`, and, with
`cooked_from`, takes the recipe's ingredients down in the pantry (`StockRules.deduct` inside R11's
`KitchenStore.change`). ValueError for a body that is not a meal. Logs carry class names only:
never a dish's name or a value.

I0: every call raises `NotBuilt` (its route answers 501).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from jarvis.helpers.kitchen.nutrition import Nutrition
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.meals.models import Meal
from jarvis.meals.ports import NotBuilt, StarterDishes, StockRules
from jarvis.meals.store import MealStore, ProductStore


class MealService:
    """`MealLog` over the meal store, R11's nutrition and the pantry's stock."""

    def __init__(
        self,
        store: MealStore,
        *,
        nutrition: Nutrition | None = None,
        starters: StarterDishes | None = None,
        products: ProductStore | None = None,
        kitchen: KitchenStore | None = None,
        stock: StockRules | None = None,
    ) -> None:
        self.store, self.nutrition, self.starters = store, nutrition, starters
        self.products, self.kitchen, self.stock = products, kitchen, stock

    async def log(self, uid: str, raw: Mapping[str, Any]) -> Meal:
        raise NotBuilt()


__all__ = ["MealService"]
