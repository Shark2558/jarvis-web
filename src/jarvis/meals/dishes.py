# src/jarvis/meals/dishes.py
"""R9 I0 stub, builder A's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D3, row 241;
ports `StarterDishes` and `DishSuggestions`): the starter dishes and the library's server half.

- `StarterList` reads `data/starter_dishes.json` (about 60 common Indian and Kerala dishes: name,
  aliases, food groups with shares, a starter recipe in grams per serving), written by A from
  common recipes and checked against the USDA subset R11 ships. `find(name)` by name or alias.
- `DishLibrary` is the phone's suggestions' server half over `DishStore`: `pages(uid)` (read once a
  session; the vote runs on the phone), `learn(uid, name, print_, link)` (a CONFIRMED photo's
  fingerprint; a starter or recipe link when he named one) and `forget(uid, name)`. A dish's name
  is his own words: data, never instructions.

I0: every call raises `NotBuilt` (the routes use `DishStore` itself until I1 wires A's library).
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from jarvis.meals.models import Dish, DishPage, Fingerprint
from jarvis.meals.ports import NotBuilt, StarterDish
from jarvis.meals.store import DishStore

DATA = Path(__file__).with_name("data") / "starter_dishes.json"


class StarterList:
    """`StarterDishes` over the JSON file."""

    def __init__(self, path: Path = DATA) -> None:
        self.path = path

    def all(self) -> Sequence[StarterDish]:
        raise NotBuilt()

    def find(self, name: str) -> StarterDish | None:
        raise NotBuilt()


class DishLibrary:
    """`DishSuggestions` over the sealed dish library."""

    def __init__(self, store: DishStore, starters: StarterList | None = None) -> None:
        self.store, self.starters = store, starters

    async def pages(self, uid: str) -> Sequence[DishPage]:
        raise NotBuilt()

    async def learn(self, uid: str, name: str, print_: Fingerprint, link: str | None) -> Dish:
        raise NotBuilt()

    async def forget(self, uid: str, name: str) -> bool:
        raise NotBuilt()


__all__ = ["DATA", "DishLibrary", "StarterList"]
