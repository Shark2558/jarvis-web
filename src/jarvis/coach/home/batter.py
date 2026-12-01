# src/jarvis/coach/home/batter.py
"""R9.1 row 257 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 4.6; builder H): the dosa or idli
batter fermentation check, on the kitchen camera, read on the home laptop.

I0 stub (seam S3): the final API (`make()`, the `HomeUseCase` protocol and the R9.1 hooks of
`jarvis.coach.home`) with an honest body: it reads nothing, asks for no region, keeps nothing and
its view says "Not built yet.". Builder H replaces the body: a check every 5 minutes for up to 16
hours: the batter's top line between his bottom and top marks (lightness only), rise = (level -
start) / (start - bottom), bubble events, the trend (least squares over 2 hours). Tally {rise,
bubbles, hours, per_hour}.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from jarvis.coach.home import NOT_BUILT, MeasureAsk, Summary

ID = "batter"
TASKS: tuple[str, ...] = ("measure",)


class Batter:
    """The `batter` use case (row 257); a stub until builder H."""

    id = ID
    tasks = TASKS
    every_s = 300.0  # a check every 5 minutes; the stream is closed between (D9)
    check_gap_s = 1.0  # its 3 looks 1 s apart (bubbles appear and vanish between them)
    tally_every_s = 3600.0  # a tally every hour, and at the end

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        return state  # not built yet: nothing is read

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        return ()  # not built yet: no region is asked for

    def summary(self, state: Any) -> Summary:
        return {"view": [{"kind": "paused", "why": NOT_BUILT}], "tally": None}


def make() -> Batter:
    """The registry's factory (`jarvis.coach.home.REGISTRY["batter"]`)."""
    return Batter()


__all__ = ["ID", "TASKS", "Batter", "make"]
