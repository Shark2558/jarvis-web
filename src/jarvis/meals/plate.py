# src/jarvis/meals/plate.py
"""R9 builder A (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D9, row 245; port `PlateTable`):
ICMR-NIN's "My Plate for the Day" (Dietary Guidelines for Indians, 2024: Guideline 1, Figure 1.3
and Table 1.2a), copied once into `data/plate_table.json` with its source, pages and address: the
guide's raw grams of a 2,000 kcal day, and each of JARVIS's five food groups' share of that day's
raw weight (vegetables and fruit 42, cereals and millets 21, pulses, egg, meat and fish 7, milk and
curd 25, nuts, seeds, fats and oils 5: whole per cents). The card compares, never advises a diet
or a dose (the kitchen's not-medical scan, `jarvis.meals.words`), and names its source.

- `reference()`: the guide's shares and its source; None for a table without shares (nothing is
  compared then).
- `groups_of(dish)`: a dish's food groups from the starter list (a name made of starter dishes is
  read as its parts, by their raw grams); None asks him (never a guess).
- `groups_of_recipe(recipe)`: his saved recipe's groups by its ingredients' raw grams, through the
  item-to-group key (`FoodGroups`, builder D's `jarvis.meals.groups`) when it is wired; an
  ingredient the key doesn't place counts to no group; None when none is placed.

The phone's coach (`console-coach-plate.js`) carries the same guide and groups (its `GUIDE` and
`STARTERS`, kept equal to these files by `tests/test_r9_a_meals.py`), since a use case asks no
server.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType

from jarvis.helpers.kitchen.models import Recipe
from jarvis.logging import get_logger
from jarvis.meals.dishes import StarterList
from jarvis.meals.models import FOOD_GROUPS
from jarvis.meals.ports import FoodGroups, PlateReference

log = get_logger(__name__)

DATA = Path(__file__).with_name("data") / "plate_table.json"
FILE_MAX = 20_000
LABELS: Mapping[str, str] = MappingProxyType(
    {
        "veg_fruit": "Vegetables and fruit",
        "cereals": "Cereals and millets",
        "pulses_meat": "Pulses, egg, meat, fish",
        "milk_curd": "Milk and curd",
        "fats": "Nuts, seeds, fats, oils",
    }
)


def _reference(path: Path) -> PlateReference | None:
    try:
        blob = path.read_bytes()
        if len(blob) > FILE_MAX:
            raise ValueError("too large")
        raw = json.loads(blob.decode("utf-8"))
        shares = raw.get("shares") if isinstance(raw, dict) else None
        if not shares:
            return None
        if not isinstance(shares, dict) or set(shares) != set(FOOD_GROUPS):
            raise ValueError("the five groups")
        got = {g: float(shares[g]) for g in FOOD_GROUPS}
        if any(not 0 <= v <= 1 for v in got.values()) or abs(sum(got.values()) - 1) > 0.011:
            raise ValueError("shares add up to 1")
        source, url = raw.get("source"), raw.get("url")
        if not isinstance(source, str) or not source or not isinstance(url, str):
            raise ValueError("a named source")
        return PlateReference(shares=MappingProxyType(got), source=source, url=url)
    except (OSError, ValueError, TypeError) as exc:
        log.error("plate table unreadable", extra={"error": type(exc).__name__})
        return None


class PlateFile:
    """`PlateTable` over the JSON file and the starter dishes."""

    def __init__(
        self,
        path: Path = DATA,
        starters: StarterList | None = None,
        foods: FoodGroups | None = None,
    ) -> None:
        self.path, self.starters, self.foods = path, starters, foods
        self._ref: tuple[PlateReference | None] | None = None

    def reference(self) -> PlateReference | None:
        if self._ref is None:
            self._ref = (_reference(self.path),)
        return self._ref[0]

    def groups_of(self, dish: str) -> Mapping[str, float] | None:
        if self.starters is None or not isinstance(dish, str):
            return None
        return self.starters.groups(dish)  # a name made of starter dishes: by its parts

    def groups_of_recipe(self, recipe: Recipe) -> Mapping[str, float] | None:
        if self.foods is None:
            return None
        grams: dict[str, float] = {}
        for ing in recipe.ingredients:
            group = self.foods.group_of(ing.name)
            if group in FOOD_GROUPS:
                grams[group] = grams.get(group, 0.0) + ing.grams
        total = sum(grams.values())
        if not total:
            return None
        return MappingProxyType({g: round(grams[g] / total, 4) for g in FOOD_GROUPS if g in grams})


__all__ = ["DATA", "LABELS", "PlateFile"]
