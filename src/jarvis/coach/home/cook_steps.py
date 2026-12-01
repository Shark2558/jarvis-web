# src/jarvis/coach/home/cook_steps.py
"""R9.1 row 246 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 4.6; builder H): visual
cooking-step guidance (research-grade, built last), on the kitchen camera, read on the home laptop.

I0 stub (seam S3): the final API (`make()`, the `HomeUseCase` protocol and the R9.1 hooks of
`jarvis.coach.home`) with an honest body: it reads nothing, asks for no region, keeps nothing and
its view says "Not built yet.". Builder H replaces the body: a saved recipe's steps, one event each
(added, stirring, boiling, lid_on, lid_off, none); the next step when the last one's event is seen,
if the D11 gate passed (`VISUAL`), else voice-guided ("Jarvis, next"). Always beside boil-over
watch on the same pot. Tally {steps, done, prompts, voice_only}.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from jarvis.coach.home import NOT_BUILT, MeasureAsk, Summary

ID = "cook-steps"
TASKS: tuple[str, ...] = ("measure",)
# D11: visual step-watching ships only if the join's eval (`evals/r9_1/cook_steps.py`) passes its
# gate; I1 records the answer here, held equal to the eval by a test. False: voice-guided steps.
VISUAL = False


class CookSteps:
    """The `cook-steps` use case (row 246); a stub until builder H."""

    id = ID
    tasks = TASKS

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        return state  # not built yet: nothing is read

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        return ()  # not built yet: no region is asked for

    def summary(self, state: Any) -> Summary:
        return {"view": [{"kind": "paused", "why": NOT_BUILT}], "tally": None}


def make() -> CookSteps:
    """The registry's factory (`jarvis.coach.home.REGISTRY["cook-steps"]`)."""
    return CookSteps()


__all__ = ["ID", "TASKS", "VISUAL", "CookSteps", "make"]
