# src/jarvis/coach/care/words.py
"""R10 I0 seams S2 and S8 (docs/plans/r10-care.md v10.0.1 6.2, 6.3, D12, ADR-79): Care's fixed
lines and the care scan that holds every R10 string (tests/test_r8_not_medical.py).

Care never states a diagnosis, a medicine, a dose or a treatment, and never a band or an angle of
its own: bands only from the named source, angles only from his clinician. `CARE_NOT_MEDICAL` is
R8's `NOT_MEDICAL` plus the care words of 6.3, matched as R8's are (lower case, plain substrings,
on a word's start). `heal` never matches "health" (Privacy's "Health and fitness" is a name).

**Sourced quotations.** The NHS's fever pages, the CDC's STEADI checklist ("Do you have ...")
and India's 112 are quoted word for word, each with its source named (`Quote`). The scan lets a
quoted line through **only from its own module's table** (`quotes_in(module)`, found by walking
the module's globals), never anywhere else: the same words copied into a console file or another
module are scanned like any other string. Each quote's `source` is one of `SOURCES` (6.3).

The fixed lines below are 6.2's; builders import them, never copy them. The NHS band lines are
builder A's (`thermo.SOURCES`), the CDC's questions and tips builder B's (`falls.CHECKLIST`).
"""

from __future__ import annotations

import dataclasses
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType, ModuleType

from jarvis.coach.bp import TALK_TO_DOCTOR  # the same words as the BP card's
from jarvis.coach.words import NOT_MEDICAL

# ---- 6.2 · the fixed lines -----------------------------------------------------------------------
PROMISE = "Pictures stay on this device. Only the numbers you confirm are kept."
NOT_ADVICE = "Not medical advice. Talk to your doctor about any care decision."
EMERGENCY = "In an emergency, call 112 (India's Emergency Response Support System)."
EMPTY = "Care is for you until you add someone, with their yes."
FIT_SCREEN = "Fit the thermometer's screen inside the corners, flat and steady."
IS_THIS_RIGHT = "Is this right?"
CANT_READ = "I can't read that screen. Please type the number, or hold it steady and retake."
LETTERS = "The screen shows letters, not a number. Measure again, then retake."
NOT_BODY = "That doesn't look like a body temperature. Check the screen, then retake or type it."
NOT_INSPECTION = (
    "This is not a safety inspection. It points out what the camera can see; you decide what to "
    "change."
)
CANT_SEE = (
    "I can't see rugs, cords or wires, wet floors, loose steps or handrails: please tick those "
    "yourself."
)
BLURRED = "Faces and personal things are blurred on this screen. The photo is never kept or sent."
CDC_CREDIT = "Questions and tips from the CDC's STEADI checklist, Check for Safety (2017)."
DIM = "The photo looks dim: is the room this dark at night?"
CLINIC_FIRST = (
    "Your sleep clinic's instructions come first. This checks only what the camera will see."
)
ANGLE_ONLY = "This measures the angle only. Your clinician decides the angle."
NO_ANGLE = "Your clinician's angle isn't set. JARVIS never suggests one."
INSIDE = "Inside the {lo}–{hi}° your clinician set."
BELOW = "Below the {lo}–{hi}° your clinician set."
ABOVE = "Above the {lo}–{hi}° your clinician set."
STEPS_FIRST = (
    "Your nurse's or the leaflet's steps come first. This checks the parts you show and where "
    "the mask sits."
)
MIRROR = "Not sure: please check the mask in a mirror."
CHECKLIST_ONLY = (
    "Checking the mask live isn't reliable enough yet, so this is a checklist you tick."
)
SKIN_DOOR = "Skin tracking is the most private part of Care: open it with your passkey."
AGREEMENT = "Only with {name}'s agreement."
COLOUR_ONLY = (
    "This measures colour only. It can't tell why the skin changed. Show your stoma nurse any "
    "change that worries you."
)
PHOTO_GONE = "Numbers only: the photo is gone."
FOR_SOMEONE = "For someone at home who uses one"  # D3: the set-up and skin checks' group

CARE_WORDS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "every": (PROMISE, NOT_ADVICE),
        "home": (EMERGENCY, EMPTY, FOR_SOMEONE),
        "thermo": (FIT_SCREEN, IS_THIS_RIGHT, CANT_READ, LETTERS, NOT_BODY, TALK_TO_DOCTOR),
        "fall-survey": (NOT_INSPECTION, CANT_SEE, BLURRED, CDC_CREDIT, DIM),
        "sleep-setup": (CLINIC_FIRST,),
        "bed-incline": (ANGLE_ONLY, NO_ANGLE, INSIDE, BELOW, ABOVE),
        "nebuliser": (STEPS_FIRST, MIRROR, CHECKLIST_ONLY),
        "skin": (SKIN_DOOR, AGREEMENT, COLOUR_ONLY, PHOTO_GONE),
    }
)

# ---- 6.3 · the care scan -------------------------------------------------------------------------
CARE_EXTRA: tuple[str, ...] = (
    *("infection", "infected", "inflam", "ulcer", "heal", "wound is", "leak", "allerg"),
    *("dermatit", "rash is", "fever is", "febrile", "apnoea", "apnea", "you need", "should be"),
    *("is safe", "safe home", "puff", "drug", "steroid", "antibiotic", "paracetamol", "ml of"),
)
CARE_NOT_MEDICAL: tuple[str, ...] = (*NOT_MEDICAL, *CARE_EXTRA)
_AFTER = {"heal": "(?!th)"}  # "heal", "healing", never "health"
_WORDISH = {
    w: re.compile(rf"(?<![a-z]){re.escape(w)}{_AFTER.get(w, '')}") for w in CARE_NOT_MEDICAL
}


def care_hits(text: str) -> list[str]:
    """The care scan's entries a text contains (empty: it may be said)."""
    low = str(text).lower()
    return [w for w, rx in _WORDISH.items() if rx.search(low)]


def scan(lines: Iterable[str]) -> list[tuple[str, list[str]]]:
    """Every line that says something Care may not, with what it said."""
    return [(line, hits) for line in lines if (hits := care_hits(line))]


# ---- sourced quotations --------------------------------------------------------------------------
SOURCES: tuple[str, ...] = (
    "NHS, High temperature (fever) in adults",
    "NHS, High temperature (fever) in children",
    "CDC, STEADI, Check for Safety: A Home Fall Prevention Checklist for Older Adults (2017)",
    "Ministry of Home Affairs, 112 India (Emergency Response Support System)",
)


@dataclass(frozen=True)
class Quote:
    """Words copied word for word from a named public source (`SOURCES`), shown with it."""

    text: str
    source: str

    def __post_init__(self) -> None:
        if self.source not in SOURCES or not self.text.strip():
            raise ValueError("a quote names one of the plan's sources")


def _walk(value: object, seen: set[int]) -> Iterable[Quote]:
    if id(value) in seen:
        return
    seen.add(id(value))
    if isinstance(value, Quote):
        yield value
    elif isinstance(value, Mapping):
        for v in value.values():
            yield from _walk(v, seen)
    elif isinstance(value, (tuple, list, frozenset, set)):
        for v in value:
            yield from _walk(v, seen)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        for f in dataclasses.fields(value):
            yield from _walk(getattr(value, f.name), seen)


def quotes_in(module: ModuleType) -> tuple[Quote, ...]:
    """Every `Quote` in a module's own tables (its upper-case globals)."""
    seen: set[int] = set()
    found = [q for k, v in vars(module).items() if k.isupper() for q in _walk(v, seen)]
    return tuple(found)


__all__ = [
    "CARE_EXTRA",
    "CARE_NOT_MEDICAL",
    "CARE_WORDS",
    "SOURCES",
    "Quote",
    "care_hits",
    "quotes_in",
    "scan",
]
