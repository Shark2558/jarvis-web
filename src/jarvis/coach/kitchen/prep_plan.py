# src/jarvis/coach/kitchen/prep_plan.py
"""R9.1 row 244 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.6, 4.8; builder G): a saved recipe's
prep plan, the `PrepPlans` port (`jarvis.coach.kitchen.ports`) behind `PUT
/v1/kitchen/camera/plans/{recipe}`.

A plan gives the recipe's first 8 ingredients, in order, the prep spot that holds each (1..8 he
marked on the home laptop; 0: no bowl, he ticks it himself). Without `spots` in the body they
are 1, 2, 3 ... in order (the console's default, which he can change). The recipe must be one he
saved in Helpers -> Kitchen (R11's recipes, read through `recipe_names`): its ingredient names
stay there and in the console; this plan keeps only the spot numbers and, for an ingredient that
is a whole banana, apple, orange, broccoli or carrot (by its name, in English or its common Hindi
name; never a juice, a paste or a powder), that COCO label in its spot, so `objects` may tick it.

Refused in plain words (the route answers 422 with them): a recipe that isn't saved, and two
ingredients on one spot. More spots than the recipe's ingredients (or than 8), a spot out of
1..8, or an unknown field is a bad request. A 51st plan is more than the camera keeps.

Logs carry class names only, never a recipe's words.
"""

from __future__ import annotations

import re
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import Any

from jarvis.coach.kitchen.models import PLANS_MAX, PREP_OBJECTS, KitchenCamera, PrepPlan
from jarvis.coach.kitchen.ports import Refused
from jarvis.coach.kitchen.store import KitchenCameraFull, KitchenCameraStore
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.home.ports import MAX_PREP_SPOTS, KitchenThing

RecipeNames = Callable[[str, str], Awaitable[Sequence[str] | None]]
ALIASES: dict[str, str] = {"gajar": "carrot", "kela": "banana", "seb": "apple", "santra": "orange"}
NOT_WHOLE = frozenset(
    {"juice", "paste", "powder", "puree", "zest", "peel", "jam", "vinegar", "chips", "sauce"}
)


def object_of(name: str) -> str | None:
    """The COCO label `objects` may see for an ingredient's name, or None ("2 carrots, sliced" ->
    "carrot"; "carrot juice" -> None)."""
    words = re.findall(r"[a-z]+", str(name).casefold())
    if NOT_WHOLE & set(words):
        return None
    for word in words:
        word = ALIASES.get(word, word)
        for label in PREP_OBJECTS:
            if word in (label, label + "s", label + "es"):
                return label
    return None


def things_of(names: Sequence[str], spots: Sequence[int]) -> tuple[KitchenThing, ...]:
    """Each whole fruit or vegetable's label in its spot (none for an ingredient he ticks)."""
    out = []
    for name, spot in zip(names, spots, strict=False):
        label = object_of(name) if spot else None
        if label is not None:
            out.append(KitchenThing.model_validate({"spot": spot, "label": label}))
    return tuple(out)


def recipe_names(store: KitchenStore) -> RecipeNames:
    """The reader I1 wires: a saved recipe's ingredient names, in order, from R11's sealed kitchen
    (None when he has no such recipe)."""

    async def names(uid: str, recipe: str) -> Sequence[str] | None:
        kitchen = await store.load(uid)
        found = next((r for r in kitchen.recipes if r.id == recipe), None)
        return None if found is None else [i.name for i in found.ingredients]

    return names


def _spots(raw: object, count: int) -> list[int]:
    """His spots (0..8, at most one per ingredient of the first 8), else 1, 2, 3 ... in order."""
    most = min(count, MAX_PREP_SPOTS)
    if raw is None:
        return list(range(1, most + 1))
    if not isinstance(raw, list | tuple) or len(raw) > most:
        raise ValueError("a spot for each of the recipe's first 8 ingredients")
    spots = [s for s in raw if isinstance(s, int) and not isinstance(s, bool)]
    if len(spots) != len(raw) or not all(0 <= s <= MAX_PREP_SPOTS for s in spots):
        raise ValueError("a spot is 0 to 8")
    return spots


class PrepPlanService:
    """The `PrepPlans` port over the sealed store and his saved recipes."""

    NOT_SAVED = "That recipe isn't saved in Helpers → Kitchen."
    ONE_SPOT = "Each prep spot holds one ingredient."

    def __init__(self, store: KitchenCameraStore, recipes: RecipeNames) -> None:
        self._store = store
        self._recipes = recipes

    async def plan(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> PrepPlan:
        """The plan as it is kept (`ValueError` when it is not one; `Refused` in plain words)."""
        if not isinstance(raw, Mapping) or set(raw) - {"spots"}:
            raise ValueError("a plan is {spots}")
        names = await self._recipes(uid, recipe)
        if names is None:
            raise Refused(self.NOT_SAVED)
        first = list(names)[:MAX_PREP_SPOTS]
        spots = _spots(raw.get("spots"), len(first))
        used = [s for s in spots if s]
        if len(set(used)) != len(used):
            raise Refused(self.ONE_SPOT)
        return PrepPlan(recipe=recipe, spots=tuple(spots), things=things_of(first, spots))

    async def put(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> PrepPlan:
        got = await self.plan(uid, recipe, raw)

        def change(doc: KitchenCamera) -> tuple[KitchenCamera, PrepPlan]:
            plans = (*(p for p in doc.plans if p.recipe != recipe), got)
            if len(plans) > PLANS_MAX:
                raise KitchenCameraFull()
            return doc.model_copy(update={"plans": plans}), got

        return await self._store.change(uid, change)


__all__ = [
    "ALIASES",
    "NOT_WHOLE",
    "PrepPlanService",
    "RecipeNames",
    "object_of",
    "recipe_names",
    "things_of",
]
