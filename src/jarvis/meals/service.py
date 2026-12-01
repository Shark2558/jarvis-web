# src/jarvis/meals/service.py
"""R9 builder A (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D5, D7, rows 241 and 176; port
`jarvis.meals.ports.MealLog`): logging a meal he CONFIRMED.

`MealService.log(uid, raw)`: `raw` is the Kitchen pane's confirmed meal:

    {"confirmed": true, "at": ISO, "slot": "breakfast" | "lunch" | "snack" | "dinner",
     "dishes": [{"name": his words, "portion": 0.25..4,
                 "recipe": a saved recipe's id?, "servings": the servings it makes (1..20)?,
                 "product": a scanned product's id?}],
     "plate": {group: whole per cent}? (if he checked the plate), "cooked_from": a recipe id?}

Nothing is kept unless `confirmed` is true (the pane sets it on his Confirm tap only). Each dish's
rough values are worked out HERE, never taken from the phone: his saved recipe first (R11's
`Nutrition.dish` on its ingredients, per serving, times the portion), else a scanned product's
label (per serve, times the portion), else the starter list's recipe (a name made of starter
dishes adds its parts), else none: a dish JARVIS knows nothing about keeps `values` None (never
guessed), and so does a recipe less than `MATCHED_MIN` of whose raw weight the nutrition data
knows. Always "about", with R11's honest label where the numbers are shown. The meal is kept by
`MealStore.keep` (sealed under `coach`). With `cooked_from`, a recipe he saved, the pantry goes
down once AFTER the meal is kept (`StockRules.deduct` inside R11's `KitchenStore.change`, the
saved recipe as one batch); a pantry that can't be changed just now leaves the meal kept and is
logged. ValueError for a body that is not a confirmed meal. Logs carry counts and class names
only: never a dish's name or a value.

`confirm=False` exists only so an eval can show its negative control (a meal kept before
Confirm); it is never read from settings.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from jarvis.helpers.kitchen.models import Ingredient, Kitchen, Recipe
from jarvis.helpers.kitchen.nutrition import DishNutrition, Nutrition
from jarvis.helpers.kitchen.store import KitchenOff, KitchenStore, KitchenUnavailable
from jarvis.logging import get_logger
from jarvis.meals.dishes import StarterList
from jarvis.meals.models import DISHES_PER_MEAL, LabelValues, Meal, MealIn, Product
from jarvis.meals.ports import NotBuilt, StockRules
from jarvis.meals.store import MealStore, ProductStore

log = get_logger(__name__)

CONFIRM_FIRST = "A meal is kept only after you confirm it."
NO_RECIPE = "That recipe isn't one of your saved recipes."
NO_PRODUCT = "That product isn't one of your scanned products."
MATCHED_MIN = 0.9  # the share of a recipe's raw weight the nutrition data must know
SERVINGS_MAX = 20
BATCH = 1.0  # cooked from a saved recipe: the recipe as saved, once
# Values' own ranges
LIMITS = {"kcal": 10_000.0, "protein": 2_000.0, "fat": 2_000.0, "carbohydrate": 2_000.0,
          "fibre": 2_000.0, "sodium": 100_000.0}  # fmt: skip
FROM_NUTRITION = {"kcal": "kcal", "protein": "protein_g", "fat": "fat_g",
                  "carbohydrate": "carb_g", "fibre": "fibre_g", "sodium": "sodium_mg"}  # fmt: skip
# a label's rows (an FSSAI table prints no fibre)
FROM_LABEL = {"kcal": "energy_kcal", "protein": "protein_g", "fat": "fat_g",
              "carbohydrate": "carbohydrate_g", "sodium": "sodium_mg"}  # fmt: skip


def _number(v: object, what: str) -> float:
    if isinstance(v, bool) or not isinstance(v, int | float) or not math.isfinite(v):
        raise ValueError(what)
    return float(v)


def _values(totals: Mapping[str, float], factor: float) -> dict[str, float]:
    return {k: round(min(LIMITS[k], max(0.0, totals.get(k, 0.0) * factor)), 1) for k in LIMITS}


def _from_nutrition(
    dn: DishNutrition, ingredients: tuple[Ingredient, ...]
) -> dict[str, float] | None:
    """The six values of the whole list, or None when too little of its weight is known."""
    if not dn.installed or not dn.matched or not dn.grams:
        return None
    missing = set(dn.unmatched)
    unknown = sum(i.grams for i in ingredients if i.name in missing)
    if (dn.grams - unknown) / dn.grams < MATCHED_MIN:
        return None
    return {ours: float(dn.totals.get(theirs, 0.0)) for ours, theirs in FROM_NUTRITION.items()}


def _from_label(product: Product) -> dict[str, float] | None:
    """One serve's values from the packet's own label (per serve, else per 100 times the serve)."""
    serve: LabelValues | None = product.per_serve
    scale = 1.0
    if serve is None and product.serve:
        serve, scale = product.per_100, product.serve / 100
    if serve is None or serve.energy_kcal is None:
        return None
    return {
        ours: float(getattr(serve, theirs) or 0.0) * scale for ours, theirs in FROM_LABEL.items()
    }


class _Found:
    """His kitchen document and products, read at most once a meal, only when a dish names one."""

    def __init__(self, service: MealService, uid: str) -> None:
        self._s, self._uid = service, uid
        self._kitchen: Kitchen | None = None
        self._products: list[Product] | None = None

    async def recipe(self, rid: object) -> Recipe | None:
        """His saved recipe; None when the kitchen isn't wired; ValueError when it isn't saved."""
        if self._s.kitchen is None:
            return None
        if not isinstance(rid, str):
            raise ValueError(NO_RECIPE)
        if self._kitchen is None:
            self._kitchen = await self._s.kitchen.load(self._uid)
        found = next((r for r in self._kitchen.recipes if r.id == rid), None)
        if found is None:
            raise ValueError(NO_RECIPE)
        return found

    async def product(self, pid: object) -> Product:
        if self._s.products is None or not isinstance(pid, str):
            raise ValueError(NO_PRODUCT)
        if self._products is None:
            self._products = await self._s.products.products(self._uid)
        found = next((p for p in self._products if p.id == pid), None)
        if found is None:
            raise ValueError(NO_PRODUCT)
        return found


class MealService:
    """`MealLog` over the meal store, R11's nutrition and the pantry's stock."""

    def __init__(
        self,
        store: MealStore,
        *,
        nutrition: Nutrition | None = None,
        starters: StarterList | None = None,
        products: ProductStore | None = None,
        kitchen: KitchenStore | None = None,
        stock: StockRules | None = None,
        confirm: bool = True,
    ) -> None:
        self.store, self.nutrition, self.starters = store, nutrition, starters
        self.products, self.kitchen, self.stock = products, kitchen, stock
        self.confirm = confirm

    async def log(self, uid: str, raw: Mapping[str, Any]) -> Meal:
        if not isinstance(raw, Mapping):
            raise ValueError("a meal")
        if self.confirm and raw.get("confirmed") is not True:
            raise ValueError(CONFIRM_FIRST)
        rows = raw.get("dishes")
        if not isinstance(rows, list) or not 1 <= len(rows) <= DISHES_PER_MEAL:
            raise ValueError("dishes")
        found = _Found(self, uid)
        dishes = [await self._dish(found, row) for row in rows]
        cooked = raw.get("cooked_from")
        recipe = await found.recipe(cooked) if cooked is not None else None
        meal = MealIn.model_validate(
            {"at": raw.get("at"), "slot": raw.get("slot"), "dishes": dishes,
             "plate": raw.get("plate"), "cooked_from": cooked}
        )  # fmt: skip
        kept = await self.store.keep(uid, meal)
        if recipe is not None:
            await self._take_down(uid, recipe)
        valued = sum(d.values is not None for d in kept.dishes)
        log.info("meal logged", extra={"dishes": len(kept.dishes), "valued": valued,
                                        "cooked": recipe is not None})  # fmt: skip
        return kept

    async def _dish(self, found: _Found, row: object) -> dict[str, Any]:
        if not isinstance(row, Mapping):
            raise ValueError("a dish")
        name = row.get("name")
        portion = _number(row.get("portion", 1.0), "portion")
        source, values = await self._numbers(found, row, name if isinstance(name, str) else "")
        return {"name": name, "portion": portion, "source": source,
                "values": None if values is None else _values(values, portion)}  # fmt: skip

    async def _numbers(
        self, found: _Found, row: Mapping[str, Any], name: str
    ) -> tuple[str, dict[str, float] | None]:
        """Where a serving's numbers come from, and the numbers (None: not known)."""
        if row.get("recipe") is not None:
            recipe = await found.recipe(row.get("recipe"))
            if recipe is not None:
                servings = _number(row.get("servings", 1), "servings")
                if not 1 <= servings <= SERVINGS_MAX:
                    raise ValueError("servings")
                got = self._of(recipe.ingredients)
                return ("recipe", None) if got is None else ("recipe", _scale(got, 1 / servings))
        if row.get("product") is not None:
            return "label", _from_label(await found.product(row.get("product")))
        grams = self.starters.grams(name) if self.starters is not None and name else None
        if grams is not None:
            return "starter", self._of(tuple(Ingredient(name=k, grams=v) for k, v in grams.items()))
        return "own", None

    def _of(self, ingredients: tuple[Ingredient, ...]) -> dict[str, float] | None:
        if self.nutrition is None:
            return None
        return _from_nutrition(self.nutrition.dish(ingredients), ingredients)

    async def _take_down(self, uid: str, recipe: Recipe) -> None:
        """Row 176: cooked from his recipe, its ingredients go down in the pantry (once)."""
        if self.kitchen is None or self.stock is None:
            log.info("pantry not wired; nothing taken down")
            return
        rules = self.stock
        try:
            await self.kitchen.change(uid, lambda k: rules.deduct(k, recipe, BATCH))
        except (NotBuilt, KitchenOff, KitchenUnavailable, ValueError) as exc:
            log.warning("pantry not taken down", extra={"error": type(exc).__name__})


def _scale(values: Mapping[str, float], factor: float) -> dict[str, float]:
    return {k: v * factor for k, v in values.items()}


__all__ = ["CONFIRM_FIRST", "MATCHED_MIN", "NO_PRODUCT", "NO_RECIPE", "MealService"]
