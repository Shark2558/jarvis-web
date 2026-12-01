# src/jarvis/meals/groups.py
"""R9 I0 stub, builder D's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.7, row 251; port
`FoodGroups`): an item (a word read on a packet, a receipt's item line, a COCO label such as
banana or carrot, or a product he scanned) to its food group (`jarvis.meals.models.FOOD_GROUPS`)
from the plate table's group list and the groceries key; None is "Other", which asks him.

I0: `group_of` raises `NotBuilt`.
"""

from __future__ import annotations

from jarvis.meals.ports import NotBuilt


class GroupKey:
    """`FoodGroups` over the plate table's groups and the groceries key."""

    def group_of(self, item: str) -> str | None:
        raise NotBuilt()


__all__ = ["GroupKey"]
