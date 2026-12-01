# src/jarvis/coach/home/prep.py
"""R9.1 row 244 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 4.6; builder G): the visual
ingredient preparation checklist, on the kitchen camera, read on the home laptop.

I0 stub (seam S3): the final API (`make()`, the `HomeUseCase` protocol and the R9.1 hooks of
`jarvis.coach.home`) with an honest body: it reads nothing, asks for no region, keeps nothing and
its view says "Not built yet.". Builder G replaces the body: live at 1 look a second on his prep
spots: a spot filled for 3 looks in a row ticks its ingredient (a tick stays); `objects` ticks
banana, apple, orange, broccoli or carrot inside a spot. Tally {needed, seen, corrected, minutes}.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from jarvis.coach.home import NOT_BUILT, MeasureAsk, Summary

ID = "prep"
TASKS: tuple[str, ...] = ("objects", "measure")


class Prep:
    """The `prep` use case (row 244); a stub until builder G."""

    id = ID
    tasks = TASKS

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        return state  # not built yet: nothing is read

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        return ()  # not built yet: no region is asked for

    def summary(self, state: Any) -> Summary:
        return {"view": [{"kind": "paused", "why": NOT_BUILT}], "tally": None}


def make() -> Prep:
    """The registry's factory (`jarvis.coach.home.REGISTRY["prep"]`)."""
    return Prep()


__all__ = ["ID", "TASKS", "Prep", "make"]
