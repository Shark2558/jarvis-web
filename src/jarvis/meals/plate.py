# src/jarvis/meals/plate.py
"""R9 I0 stub, builder A's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D9, row 245;
port `PlateTable`): ICMR-NIN's "My Plate for the Day" (Dietary Guidelines for Indians, 2024), its
proportions copied once into `data/plate_table.json` with the source, the page and its address,
and each dish's food groups (`FOOD_GROUPS`: the starter list's, or his saved recipe's by its
ingredients; None asks him). The card compares, never advises a diet or a dose (the kitchen's
not-medical scan, `jarvis.meals.words`).

I0: every call raises `NotBuilt`.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from jarvis.meals.ports import NotBuilt, PlateReference, StarterDishes

DATA = Path(__file__).with_name("data") / "plate_table.json"


class PlateFile:
    """`PlateTable` over the JSON file and the starter dishes."""

    def __init__(self, path: Path = DATA, starters: StarterDishes | None = None) -> None:
        self.path, self.starters = path, starters

    def reference(self) -> PlateReference | None:
        raise NotBuilt()

    def groups_of(self, dish: str) -> Mapping[str, float] | None:
        raise NotBuilt()


__all__ = ["DATA", "PlateFile"]
