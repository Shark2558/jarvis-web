# src/jarvis/coach/home/tiffin.py
"""R9.1 row 243 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 4.6; builder G): the tiffin or
lunchbox packing check, on the kitchen camera, read on the home laptop.

I0 stub (seam S3): the final API (`make()`, the `HomeUseCase` protocol and the R9.1 hooks of
`jarvis.coach.home`) with an honest body: it reads nothing, asks for no region, keeps nothing and
its view says "Not built yet.". Builder G replaces the body: a check on his tap with a list tied to
a box slot: is the box on its spot, then each expected compartment and beside spot filled, empty or
unsure (fill score; `objects` beside the box); "Please look at compartment 2." when unsure. Tally
{items, missing, unsure, confirmed}.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from jarvis.coach.home import NOT_BUILT, MeasureAsk, Summary

ID = "tiffin"
TASKS: tuple[str, ...] = ("objects", "measure")


class Tiffin:
    """The `tiffin` use case (row 243); a stub until builder G."""

    id = ID
    tasks = TASKS
    once = True  # a check on his tap: 3 looks, its tally, the end (D6)

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        return state  # not built yet: nothing is read

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        return ()  # not built yet: no region is asked for

    def summary(self, state: Any) -> Summary:
        return {"view": [{"kind": "paused", "why": NOT_BUILT}], "tally": None}


def make() -> Tiffin:
    """The registry's factory (`jarvis.coach.home.REGISTRY["tiffin"]`)."""
    return Tiffin()


__all__ = ["ID", "TASKS", "Tiffin", "make"]
