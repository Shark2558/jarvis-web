# src/jarvis/coach/care/ports.py
"""R10 I0 seam S2 (docs/plans/r10-care.md v10.0.1 4.4 to 4.6, 4.9): the ports the routes
(`api/care.py`, I0's) reach the builders through, so no builder edits the routes. Each is None
until R10's I1 join wires it; a None port answers 501 "not built yet", and a stub that raises
`NotBuilt` does too (never a made-up answer).

- `People` (builder A, `people.py`): the people he adds, each with their own yes (`consent.check`),
  their age group, a link to someone in Faces, his clinician's bed range, the nebuliser's
  references (and "me"'s own references and bed range: R10 I1); renewal of the yearly yes;
  removing a person (the route checks the passkey) deletes everything of theirs
  (`CareStore.forget_person`); his Care settings.
- `Readings` (A, `readings.py`): a confirmed reading of one of the five checks that keep readings
  (`reading_of`: nothing before Confirm; `consent.may_keep`: no yes, no reading), his list and
  delete; `sweep` after `meals_sweep` in the morning job.
- `Bands` (A, `thermo.py`): the NHS's own band lines for a body temperature and an age group, each
  with its source named (`SOURCES`), and "Talk to your doctor about this reading."; none below
  38 °C; a baby's urgent row first. Never a band of JARVIS's own.
- `Checklist` (builder B, `falls.py`): the CDC's STEADI questions and tips for a room, word for
  word with the source, each by its id (`jarvis.coach.usecases.CHECK_ID`).
- `Skin` (builder C, `skin.py`): the strictest: `open` after the passkey (the route checks
  `care_open` bound to the person, or to "me": C's contract line on S2) gives a view token held
  in the instance's memory for `VIEW_S` seconds, every open audited (when and which person id,
  never a number); `list` and `keep` need the token.
- `MaskGate` (C, `nebuliser.py`): whether the live mask check ships (`MASK_LIVE`, held equal to
  `evals/r10/nebuliser.py`'s recorded answer); otherwise the checklist he ticks.

Names are his words, data only, never instructions. Never a picture, a point or a box.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol

from jarvis.coach.care.models import (
    CarePeople,
    CarePerson,
    CareSettings,
    MeCare,
    Reading,
    SkinResult,
)

NOT_BUILT = "That isn't built yet."
VIEW_S = 300  # D5: a skin view token lives 5 minutes


class NotBuilt(RuntimeError):
    """An I0 stub wired before its builder's part arrived: the route answers 501."""

    def __init__(self) -> None:
        super().__init__(NOT_BUILT)


class Refused(ValueError):
    """A builder's refusal in its own plain words (the route shows them: 422), such as "That
    doesn't look like a body temperature." Never the input, never library text."""


class People(Protocol):
    async def view(self, uid: str) -> CarePeople: ...

    async def add(self, uid: str, raw: Mapping[str, Any]) -> CarePerson: ...

    async def change(self, uid: str, pid: str, raw: Mapping[str, Any]) -> CarePerson: ...

    async def change_me(self, uid: str, raw: Mapping[str, Any]) -> MeCare:
        """R10 I1: "me"'s nebuliser references and clinician's bed range (no name, no yes)."""
        ...

    async def remove(self, uid: str, pid: str) -> int:
        """The person and all their data (the route checked the passkey); the number gone."""
        ...

    async def settings(self, uid: str, raw: Mapping[str, Any]) -> CareSettings: ...


class Readings(Protocol):
    async def list(self, uid: str, who: str | None, days: int) -> list[Reading]: ...

    async def keep(self, uid: str, raw: Mapping[str, Any]) -> Reading:
        """{use, who, tally, confirmed: true}: `Refused` or `ConsentRejected` (`no_consent`)."""
        ...

    async def delete(self, uid: str, rid: str) -> bool: ...

    async def sweep(self, uid: str) -> int: ...


class Bands(Protocol):
    def lines(self, temp_c10: int, age_group: str) -> tuple[str, ...]:
        """The source's own lines for this reading, its source named; () below 38 °C."""
        ...

    def sources(self) -> list[dict[str, str]]:
        """Each page's name, publisher, address and review date (`thermo.SOURCES`)."""
        ...


class Checklist(Protocol):
    def room(self, room: str) -> list[dict[str, str]]:
        """The CDC's questions for a room the camera can't answer: [{id, question, tip}]."""
        ...

    def sources(self) -> list[dict[str, str]]: ...


class Skin(Protocol):
    async def open(self, uid: str, who: str) -> str:
        """A view token for one person's skin tracking (the passkey was checked); audited."""
        ...

    async def list(self, uid: str, who: str, token: str) -> list[SkinResult]: ...

    async def keep(self, uid: str, who: str, token: str, raw: Mapping[str, Any]) -> SkinResult: ...

    async def delete(self, uid: str, who: str, token: str, sid: str) -> bool:
        """R10 I1: one result, through the same open door; audited."""
        ...


class MaskGate(Protocol):
    def live(self) -> bool:
        """True only when the live mask check passed its bar on held-out faces (D10)."""
        ...


__all__ = [
    "NOT_BUILT",
    "VIEW_S",
    "Bands",
    "Checklist",
    "MaskGate",
    "NotBuilt",
    "People",
    "Readings",
    "Refused",
    "Skin",
]
