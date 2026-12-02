# src/jarvis/coach/kitchen/lists.py
"""R9.1 row 243 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.8, D10, D12; builder G): his tiffin
lists, the `Lists` port (`jarvis.coach.kitchen.ports`) behind `PUT` and `DELETE
/v1/kitchen/camera/lists/{n}`.

A list is put whole: its number (the route's, 1..5), the box slot he marked on the home laptop,
an optional name of his ("School tiffin") and up to 12 items, each in ONE compartment 1..8 or ONE
spot beside the box 1..4. A name from the fixed list (rice, chapati, dal, ... water bottle,
napkin) is kept in its fixed form, however he typed it; anything else is his own words (at most 40
characters), kept as data in the sealed `kitchen_camera` document and never sent to the laptop,
which gets only the numbers (`models.part_of`). His words are data, never instructions.

Refused in plain words (the route answers 422 with them): a list with no item, and two items in
one place (the camera checks that a place holds something, never what: D10). A list that is not
one (an unknown field, a place out of range, a name too long or with markup) is a bad request.

Logs carry class names only, never his words.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from jarvis.coach.kitchen.models import FIXED_ITEMS, KitchenCamera, TiffinList
from jarvis.coach.kitchen.ports import Refused
from jarvis.coach.kitchen.store import KitchenCameraStore

_FIXED = {name.casefold(): name for name in FIXED_ITEMS}


def tidy(name: object) -> object:
    """A fixed item's name in its fixed form ("  Water  BOTTLE " -> "water bottle"); his own words
    with their spaces tidied; anything else as it came (the model refuses it)."""
    if not isinstance(name, str):
        return name
    plain = " ".join(name.split())
    return _FIXED.get(plain.casefold(), plain)


def _items(raw: object) -> object:
    if not isinstance(raw, list | tuple):
        return raw
    return [{**i, "name": tidy(i.get("name"))} if isinstance(i, Mapping) else i for i in raw]


class ListService:
    """The `Lists` port over the sealed store."""

    EMPTY = "A tiffin list needs at least one item."
    ONE_PLACE = "Each compartment or spot beside the box holds one item on a list."

    def __init__(self, store: KitchenCameraStore) -> None:
        self._store = store

    def parse(self, n: int, raw: Mapping[str, Any]) -> TiffinList:
        """The list as it is kept (`ValueError` when it is not one; `Refused` when it can't be
        checked)."""
        if not isinstance(raw, Mapping):
            raise ValueError("a list is an object")
        body = {k: v for k, v in raw.items() if k != "n"}  # the route's number wins
        got = TiffinList.model_validate({**body, "n": n, "items": _items(body.get("items", []))})
        if not got.items:
            raise Refused(self.EMPTY)
        places = [("c", i.compartment) if i.compartment else ("b", i.beside) for i in got.items]
        if len(set(places)) != len(places):
            raise Refused(self.ONE_PLACE)
        return got

    async def put(self, uid: str, n: int, raw: Mapping[str, Any]) -> TiffinList:
        got = self.parse(n, raw)

        def change(doc: KitchenCamera) -> tuple[KitchenCamera, TiffinList]:
            lists = sorted((*(t for t in doc.lists if t.n != n), got), key=lambda t: t.n)
            return doc.model_copy(update={"lists": tuple(lists)}), got

        return await self._store.change(uid, change)

    async def delete(self, uid: str, n: int) -> bool:
        def change(doc: KitchenCamera) -> tuple[KitchenCamera | None, bool]:
            if doc.list_n(n) is None:
                return None, False
            return doc.model_copy(update={"lists": tuple(t for t in doc.lists if t.n != n)}), True

        return await self._store.change(uid, change)


__all__ = ["ListService", "tidy"]
