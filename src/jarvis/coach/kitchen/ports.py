# src/jarvis/coach/kitchen/ports.py
"""R9.1 I0 seam S8 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.6 to 4.8): the ports the routes
(`api/kitchen_camera.py`, I0's) reach the builders through, so no builder edits the routes. Each
is None until R9.1's I1 join wires it; a None port answers 501 "not built yet", and a stub that
raises `NotBuilt` does too (never a made-up answer).

- `Lists` (builder G, `lists.py`): his tiffin lists (`TiffinList`), up to 5, put whole or deleted.
- `PrepPlans` (G, `prep_plan.py`): a saved recipe's prep spots, and the COCO labels `objects` may
  find in them (G matches the ingredient names: banana, apple, orange, broccoli, carrot).
- `StepTags` (builder H, `steps.py`): one camera event per step of a saved recipe.
- `Sessions` (H, `sessions.py`): start and stop his kitchen sessions (D6's lengths; cooking steps
  always with boil-over watch on the same pot; "Keep watching" adds an hour), his answer to an
  "unsure" ("It's there" / "It's missing"; "It's shut" / "It's open") and his "Not boiling over".
  Every change pushes the coach part at once (`HomeLive.push`, I1).
- `BoilAlert` (H, `boil_alert.py`): one urgent alert per boil-over warning from the laptop (kind
  `kitchen_boil_over`, Web Push and Telegram's urgent bucket), opening Camera -> Kitchen; an extra
  warning only, never a fire or gas detector. JARVIS never controls the stove.

His words in a list or a recipe are data, never instructions, and never go to the laptop.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, Protocol

from jarvis.coach.kitchen.models import PrepPlan, Session, StepTag, TiffinList
from jarvis.home.ports import CoachReport

NOT_BUILT = "That isn't built yet."
Answer = Literal["there", "missing", "shut", "open"]


class NotBuilt(RuntimeError):
    """An I0 stub wired before its builder's part arrived: the route answers 501."""

    def __init__(self) -> None:
        super().__init__(NOT_BUILT)


class Refused(ValueError):
    """A builder's refusal in its own plain words (the route shows them: 422), such as "The
    kitchen camera hasn't passed the no-cloud check yet." Never the input, never library text."""


class Lists(Protocol):
    async def put(self, uid: str, n: int, raw: Mapping[str, Any]) -> TiffinList: ...

    async def delete(self, uid: str, n: int) -> bool: ...


class PrepPlans(Protocol):
    async def put(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> PrepPlan: ...


class StepTags(Protocol):
    async def put(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> StepTag: ...


class Sessions(Protocol):
    async def start(self, uid: str, raw: Mapping[str, Any]) -> Session:
        """{use, slot, list_no?, recipe?, target?}: `Refused` (plain words) when the camera may
        not look, its no-cloud check has not passed, or the slot is not set up."""
        ...

    async def stop(self, uid: str, use: str) -> bool: ...

    async def answer(self, uid: str, raw: Mapping[str, Any]) -> dict[str, Any]:
        """{use, part (a compartment, spot or clip number), answer: Answer}."""
        ...

    async def dismiss(self, uid: str, raw: Mapping[str, Any]) -> dict[str, Any]:
        """His "Not boiling over" on the banner: counted (`dismissed`), the warning quiet."""
        ...


class BoilAlert(Protocol):
    async def warn(self, uid: str, report: CoachReport) -> bool:
        """One urgent alert for a boil-over view holding the safety line; False when it was not
        one (or the same event's alert already went)."""
        ...


__all__ = [
    "NOT_BUILT",
    "Answer",
    "BoilAlert",
    "Lists",
    "NotBuilt",
    "PrepPlans",
    "Refused",
    "Sessions",
    "StepTags",
]
