# src/jarvis/coach/home/boil_over.py
"""R9.1 row 249 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 4.6; builder H): the boil-over
early warning (an extra warning only, never a fire or gas detector), on the kitchen camera, read on
the home laptop.

I0 stub (seam S3): the final API (`make()`, the `HomeUseCase` protocol and the R9.1 hooks of
`jarvis.coach.home`) with an honest body: it reads nothing, asks for no region, keeps nothing and
its view says "Not built yet.". Builder H replaces the body: 2 looks a second inside the pot's rim
box only: the foam line, the sharp-edged white share and motion, a 20 s baseline; the urgent view
with the safety line "Your pot may boil over. Check the stove."; the extra-warning words in every
session's first view. Tally {warnings, minutes, dismissed}. No kitchen module calls a home device's
service: JARVIS never controls the stove.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from jarvis.coach.home import NOT_BUILT, MeasureAsk, Summary

ID = "boil-over"
TASKS: tuple[str, ...] = ("measure",)


class BoilOver:
    """The `boil-over` use case (row 249); a stub until builder H."""

    id = ID
    tasks = TASKS
    view_every_s = 3.0  # the open screen's 10 s lost-camera watchdog (plan 4.6)

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        return state  # not built yet: nothing is read

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        return ()  # not built yet: no region is asked for

    def summary(self, state: Any) -> Summary:
        return {"view": [{"kind": "paused", "why": NOT_BUILT}], "tally": None}


def make() -> BoilOver:
    """The registry's factory (`jarvis.coach.home.REGISTRY["boil-over"]`)."""
    return BoilOver()


__all__ = ["ID", "TASKS", "BoilOver", "make"]
