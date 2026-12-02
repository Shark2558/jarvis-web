# src/jarvis/coach/kitchen/steps.py
"""R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.6, 4.8, D11; seam S8's `StepTags`
port): what the camera looks for in each step of a saved recipe (Helpers -> Kitchen -> the recipe ->
"What the camera looks for"). One event per step, from the fixed list only (`STEP_EVENTS`: added,
stirring, boiling, lid_on, lid_off, none), up to 10 steps; `none` is a step said by voice only.

The body is `{"events": [...]}` and nothing else: never his words (a step's words stay with the
recipe in R11's helpers; the laptop gets the events only, `models.part_of`). A recipe's events are
put whole (a new list replaces the old); up to `TAGS_MAX` recipes, then `KitchenCameraFull`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from jarvis.coach.kitchen.models import TAGS_MAX, KitchenCamera, StepTag
from jarvis.coach.kitchen.store import KitchenCameraFull, KitchenCameraStore


class StepTagsService:
    """The `StepTags` port (`jarvis.coach.kitchen.ports`)."""

    def __init__(self, store: KitchenCameraStore) -> None:
        self._store = store

    async def put(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> StepTag:
        if not isinstance(raw, Mapping) or set(raw) != {"events"}:
            raise ValueError("a recipe's step events, nothing else")
        events = raw["events"]
        if not isinstance(events, list):
            raise ValueError("events")
        tag = StepTag.model_validate({"recipe": recipe, "events": tuple(events)})

        def change(cur: KitchenCamera) -> tuple[KitchenCamera, StepTag]:
            kept = tuple(t for t in cur.tags if t.recipe != recipe)
            if len(kept) >= TAGS_MAX:
                raise KitchenCameraFull()
            return cur.model_copy(update={"tags": (*kept, tag)}), tag

        return await self._store.change(uid, change)


__all__ = ["StepTagsService"]
