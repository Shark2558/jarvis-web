# src/jarvis/coach/care/privacy.py
"""R10 I0 seam S2 (docs/plans/r10-care.md v10.0.1 4.5, D4, D5): Privacy's three Care rows, in
"Health and fitness" after R8's coach rows. R10's wiring registers them after R9.1's
(`r10_wiring.r10_privacy_sources`).

- `care_people`    "People in Care and their yes": the people he looks after and their yes (the
                   consent records), his clinician's bed angles, the nebuliser's reference
                   numbers and his Care settings; deleting removes every person and all their
                   care data (his own readings stay).
- `care_readings`  "Care readings and checks": the numbers he confirmed, for him and for them.
- `care_skin`      "Skin tracking": the count only; opened in Care with the passkey each time.

Each row counts, exports JSON of numbers (and the names he typed) and deletes with the passkey;
each says what is never kept: a picture, a point or a box. Without a keyring nothing is kept.
"""

from __future__ import annotations

from typing import Any

from jarvis.coach.care.models import READINGS_KEEP_DAYS, SKIN_KEEP_DAYS, MeCare
from jarvis.coach.care.store import PEOPLE, READINGS, SKIN, CareStore
from jarvis.coach.privacy import SECTION
from jarvis.privacy.sources import OURS_ENC, CallbackSource, Look, Spec

PEOPLE_ID, READINGS_ID, SKIN_ID = PEOPLE, READINGS, SKIN
ROW_IDS: tuple[str, ...] = (PEOPLE_ID, READINGS_ID, SKIN_ID)
OFF_NOTE = "Off: JARVIS has no token key, so Care keeps nothing."
NEVER = (
    "Never kept: a picture, a point or a box. Only the numbers you confirmed, fixed labels and "
    "when."
)
PEOPLE_WHAT = (
    "The people you look after in Care: the name you typed, relation, age group and their yes "
    "(when, and whether a parent or guardian gave it), the clinician's bed angle and the "
    "nebuliser's reference numbers (theirs and your own), and your Care settings. Deleting removes "
    "every person, all their care readings and checks, and your own bed angle and nebuliser "
    "numbers; your own readings and checks stay."
)
READINGS_WHAT = (
    "The numbers you confirmed in Care, for you and the people you look after: thermometer "
    "readings, fall-hazard surveys, sleep-study camera set-ups, bed angles and nebuliser checks, "
    "each with when and whose."
)
SKIN_WHAT = (
    "How many skin results are kept: how far the colour change reaches and how much, as numbers, "
    "with the reviewer's answer. Care opens them only with your passkey, each time."
)


def _keeps(days: int) -> str:
    return f"{days} days, unless you change it in Care, Settings."


def _row(store: CareStore, spec: Spec, at: int) -> CallbackSource:
    async def look(uid: str) -> Look:
        if not store.sealed:
            return Look(0, deletable=False, note=OFF_NOTE)
        counts = await store.counts(uid)
        held = counts[at] > 0
        if spec.id == PEOPLE_ID and not held:  # R10 I1: "me"'s own set-up alone is held here too
            held = (await store.people(uid)).me != MeCare()
        # held: the class stays "passkey", so its export asks for the passkey as its delete does
        return Look(counts[at], [counts[at]], deletable=held)

    async def export(uid: str) -> dict[str, Any]:
        return await store.export(uid, spec.id)

    async def delete(uid: str) -> int:
        if spec.id == PEOPLE_ID:
            return await store.delete_people(uid)
        if spec.id == READINGS_ID:
            return await store.delete_readings(uid)
        return await store.drop_skin(uid)

    return CallbackSource(spec, look, export, delete)


def care_privacy(store: CareStore) -> tuple[CallbackSource, ...]:
    """The three rows, in the dashboard's order."""
    specs = (
        Spec(PEOPLE_ID, SECTION, "People in Care and their yes", PEOPLE_WHAT, "people",
             "Until you delete them.", OURS_ENC, encrypted_by_jarvis=True, delete="passkey",
             note=NEVER),
        Spec(READINGS_ID, SECTION, "Care readings and checks", READINGS_WHAT, "readings",
             _keeps(READINGS_KEEP_DAYS), OURS_ENC, encrypted_by_jarvis=True, delete="passkey",
             note=NEVER),
        Spec(SKIN_ID, SECTION, "Skin tracking", SKIN_WHAT, "results", _keeps(SKIN_KEEP_DAYS),
             OURS_ENC, encrypted_by_jarvis=True, delete="passkey", note=NEVER),
    )  # fmt: skip
    return tuple(_row(store, spec, at) for at, spec in enumerate(specs))


__all__ = [
    "PEOPLE_ID",
    "READINGS_ID",
    "ROW_IDS",
    "SKIN_ID",
    "care_privacy",
]
