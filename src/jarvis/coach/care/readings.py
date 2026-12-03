# src/jarvis/coach/care/readings.py
"""R10 builder A (docs/plans/r10-care.md v10.0.1 4.5, D4, 6.1; ADR-75): the `Readings` port.

A reading of one of the five checks that keep readings (`models.READING_USES`; skin has its own
door) is kept only when **he confirmed it** (`confirmed: true`: nothing before Confirm) and only
for **him or a person with their yes on record** (`consent.may_keep`: `no_consent` otherwise; "me"
needs none). The tally is checked by the registry's model (numbers and fixed labels only: never a
picture, a point or a box) and, for the thermometer, by `thermo.check_kept` (how it was read).
R10 I1 (the join) adds each check's own rule, its refusal in the plan's words: builder B's
`falls.refusal` (the room's own CDC ticks), `setups.incline_refusal` (the verdict against the
person's clinician's range now, "me"'s included) and `setups.sleep_refusal` (no usable set-up
without its night photo); builder C's D10 gate (`MaskGateService.allows`: while `MASK_LIVE` is
False a live mask result is refused in `words.CHECKLIST_ONLY`'s words). Each is stamped now and
sealed by the store under `care`. His list (one person or everyone, newest first, the last `days`
days), a delete, and the morning sweep (readings past his keep days; skin past its own:
`CareStore.sweep`). Refusals are plain words; logs carry classes only.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any

from jarvis.coach.care import consent, falls, setups, thermo
from jarvis.coach.care.models import (
    READING_USES,
    SKIN_USE,
    CarePeople,
    Dropped,
    Reading,
    is_who,
    reading_of,
)
from jarvis.coach.care.nebuliser import MaskGateService
from jarvis.coach.care.ports import Refused
from jarvis.coach.care.store import CareStore
from jarvis.coach.care.words import CHECKLIST_ONLY

CONFIRM_WORDS = "Nothing is kept until you confirm."
SKIN_WORDS = "Skin results are kept only in skin tracking, behind your passkey."
FIT_WORDS = "That reading doesn't fit its check, so nothing was kept."
BAD_WORDS = "That isn't something Care keeps."
_KEYS = frozenset({"use", "who", "tally", "confirmed"})


class ReadingsService:
    """`jarvis.coach.care.ports.Readings` over the sealed store (I1 wires it into `CareApp`)."""

    def __init__(
        self,
        store: CareStore,
        *,
        now: Callable[[], datetime],
        mask: MaskGateService | None = None,
    ) -> None:
        self._store, self._now = store, now
        self._mask = mask if mask is not None else MaskGateService()  # D10: shut unless passed

    async def list(self, uid: str, who: str | None, days: int) -> list[Reading]:
        if who is not None and not is_who(who):
            raise ValueError(BAD_WORDS)
        return await self._store.readings(uid, days=days, who=who)

    async def keep(self, uid: str, raw: Mapping[str, Any]) -> Reading:
        """{use, who, tally, confirmed: true} -> the kept reading; `Refused`, `NoConsent`."""
        if not isinstance(raw, Mapping) or not set(raw) <= _KEYS:
            raise Refused(BAD_WORDS)
        if raw.get("confirmed") is not True:
            raise Refused(CONFIRM_WORDS)
        use, who, found = raw.get("use"), raw.get("who"), raw.get("tally")
        if use == SKIN_USE:
            raise Refused(SKIN_WORDS)
        if use not in READING_USES or not is_who(who):
            raise Refused(BAD_WORDS)
        people = await self._store.people(uid)
        consent.may_keep(people, str(who))
        try:
            reading = reading_of(str(use), str(who), found, self._now().isoformat(),
                                 confirmed=True)  # fmt: skip
        except Dropped:
            raise Refused(FIT_WORDS) from None
        said = self._refusal(reading, people)
        if said is not None:
            raise Refused(said)
        return await self._store.keep(uid, reading)

    def _refusal(self, reading: Reading, people: CarePeople) -> str | None:
        """Each check's own rule (R10 I1): None when it may be kept, else its plain words."""
        tally = reading.tally
        if reading.use == "thermo":
            thermo.check_kept(tally)
        elif reading.use == "fall-survey":
            return falls.refusal(tally)
        elif reading.use == "bed-incline":
            return setups.incline_refusal(tally, people.clinician(reading.who))
        elif reading.use == "sleep-setup":
            return setups.sleep_refusal(tally)
        elif reading.use == "nebuliser" and not self._mask.allows(tally):
            return CHECKLIST_ONLY
        return None

    async def delete(self, uid: str, rid: str) -> bool:
        return await self._store.delete_reading(uid, rid)

    async def sweep(self, uid: str) -> int:
        return await self._store.sweep(uid)


__all__ = ["ReadingsService"]
