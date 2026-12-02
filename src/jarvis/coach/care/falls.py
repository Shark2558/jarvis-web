# src/jarvis/coach/care/falls.py
"""R10 builder B, row 261 (docs/plans/r10-care.md v10.0.1 sections 2, 4.6, D7, 6.2; ADR-79): the
home fall-hazard survey's server half, the `Checklist` port (`jarvis.coach.care.ports`).

**The CDC's checklist, word for word.** The camera knows furniture, bags and pets, never rugs,
cords, wet floors, steps or handrails (plan 11.2), so he ticks the rest from the CDC's STEADI
brochure "Check for Safety: A Home Fall Prevention Checklist for Older Adults" (2017, a US
government work): its questions and its tips exactly as printed, each a `Quote` naming its source
(`words.SOURCES`), kept in this module's own table (`CHECKLIST`) and nowhere else, each by a short
id (`usecases.CHECK_ID`). "When you walk through a room, do you have to walk around furniture?" is
the camera's own finding ("Furniture in the way"), so it is never a tick. A room gets the brochure's
floor questions and its own section's (the stairs only their own): `ROOM_CHECKS`.

**A kept survey** (`FallSurveyTally`): `refusal` says, in plain words, why one can't be kept: a tick
that is not on that room's list, more "Not a hazard" answers than findings, or no photo. The console
shows the questions from `GET /v1/care` (`checklist`), never its own copies. Never a picture, a box
or a point: the room, counts, his answers and his ticks only.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, get_args

from jarvis.coach.care.words import SOURCES, Quote
from jarvis.coach.usecases import ROOMS

SOURCE = SOURCES[2]  # CDC, STEADI, Check for Safety (2017)
NAME = "Check for Safety: A Home Fall Prevention Checklist for Older Adults"
PUBLISHER = "CDC (STEADI: Stopping Elderly Accidents, Deaths and Injuries)"
ADDRESS = "https://www.cdc.gov/steadi/pdf/steadi_checkforsafety_brochure-print.pdf"
YEAR = "2017"
ROOM_IDS: tuple[str, ...] = get_args(ROOMS)
NOT_THIS_ROOM = "Those ticks aren't on this room's checklist."
TOO_MANY_NOT = "There are more 'Not a hazard' answers than things the camera pointed out."
NO_PHOTO = "A survey needs at least one photo of the room."


@dataclass(frozen=True)
class Check:
    """One of the brochure's questions with its tip, by id; `section` is the brochure's own."""

    id: str
    section: str  # floors, stairs, kitchen, bedrooms, bathrooms
    question: Quote
    tip: Quote


def _c(cid: str, section: str, question: str, tip: str) -> Check:
    return Check(cid, section, Quote(question, SOURCE), Quote(tip, SOURCE))


CHECKLIST: tuple[Check, ...] = (
    # FLOORS
    _c(
        "rugs",
        "floors",
        "Do you have throw rugs on the floor?",
        "Remove the rugs, or use double-sided tape or a non-slip backing so the rugs won't slip.",
    ),
    _c(
        "floor_things",
        "floors",
        "Are there papers, shoes, books, or other objects on the floor?",
        "Pick up things that are on the floor. Always keep objects off the floor.",
    ),
    _c(
        "cords",
        "floors",
        "Do you have to walk over or around wires or cords (like lamp, telephone, or extension "
        "cords)?",
        "Coil or tape cords and wires next to the wall so you can't trip over them. If needed, "
        "have an "
        "electrician put in another outlet.",
    ),
    # STAIRS & STEPS (INDOORS & OUTDOORS)
    _c(
        "stair_things",
        "stairs",
        "Are there papers, shoes, books, or other objects on the stairs?",
        "Always keep objects off the stairs.",
    ),
    _c("broken_steps", "stairs", "Are some steps broken or uneven?", "Fix loose or uneven steps."),
    _c(
        "stair_light",
        "stairs",
        "Is there a light and light switch at the top and bottom of the stairs?",
        "Have an electrician put in an overhead light and light switch at the top and bottom of "
        "the "
        "stairs. You can get light switches that glow.",
    ),
    _c(
        "stair_bulb",
        "stairs",
        "Has a stairway light bulb burned out?",
        "Have a friend or family member change the light bulb.",
    ),
    _c(
        "stair_carpet",
        "stairs",
        "Is the carpet on the steps loose or torn?",
        "Make sure the carpet is firmly attached to every step, or remove the carpet and attach "
        "non-slip rubber treads to the stairs.",
    ),
    _c(
        "handrails",
        "stairs",
        "Are the handrails loose or broken? Is there a handrail on only one side of the stairs?",
        "Fix loose handrails, or put in new ones. Make sure handrails are on both sides of the "
        "stairs, "
        "and are as long as the stairs.",
    ),
    # KITCHEN
    _c(
        "high_shelves",
        "kitchen",
        "Are the things you use often on high shelves?",
        "Keep things you use often on the lower shelves (about waist high).",
    ),
    _c(
        "step_stool",
        "kitchen",
        "Is your step stool sturdy?",
        "If you must use a step stool, get one with a bar to hold on to. Never use a chair as a "
        "step "
        "stool.",
    ),
    # BEDROOMS
    _c(
        "bed_light",
        "bedrooms",
        "Is the light near the bed hard to reach?",
        "Place a lamp close to the bed where it's easy to reach.",
    ),
    _c(
        "night_path",
        "bedrooms",
        "Is the path from your bed to the bathroom dark?",
        "Put in a nightlight so you can see where you're walking. Some nightlights go on by "
        "themselves "
        "after dark.",
    ),
    # BATHROOMS
    _c(
        "slippery_tub",
        "bathrooms",
        "Is the tub or shower floor slippery?",
        "Put a non-slip rubber mat or self-stick strips on the floor of the tub or shower.",
    ),
    _c(
        "tub_support",
        "bathrooms",
        "Do you need some support when you get in and out of the tub, or up from the toilet?",
        "Have grab bars put in next to and inside the tub, and next to the toilet.",
    ),
)
BY_ID: Mapping[str, Check] = MappingProxyType({c.id: c for c in CHECKLIST})
_SECTIONS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "bedroom": ("floors", "bedrooms"),
        "bathroom": ("floors", "bathrooms"),
        "kitchen": ("floors", "kitchen"),
        "hall": ("floors",),
        "stairs": ("stairs",),
        "living_room": ("floors",),
        "other": ("floors",),
    }
)
ROOM_CHECKS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {room: tuple(c.id for c in CHECKLIST if c.section in secs) for room, secs in _SECTIONS.items()}
)

_ROOMS_OF: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {c.id: tuple(r for r in ROOM_IDS if c.id in ROOM_CHECKS[r]) for c in CHECKLIST}
)


class FallChecklist:
    """The `Checklist` port: the brochure's questions for a room, each with its tip, by id."""

    def room(self, room: str) -> list[dict[str, str]]:
        ids = ROOM_CHECKS.get(room)
        if ids is None:
            raise ValueError("not a room the survey knows")
        return [
            {"id": i, "question": BY_ID[i].question.text, "tip": BY_ID[i].tip.text} for i in ids
        ]

    def sources(self) -> list[dict[str, str]]:
        """R10 I1 (D's screens): one row a question, the source named on each (the keys A's rows
        carry), with its id, the rooms it is asked in (space-separated), the question and the tip
        word for word: `{use: "fall-survey", name, publisher, address, reviewed, id, rooms,
        question, tip}`. Never a copy in the console: it shows these rows."""
        return [
            {"use": "fall-survey", "name": NAME, "publisher": PUBLISHER, "address": ADDRESS,
             "reviewed": YEAR, "id": c.id, "rooms": " ".join(_ROOMS_OF[c.id]),
             "question": c.question.text, "tip": c.tip.text}
            for c in CHECKLIST
        ]  # fmt: skip


def refusal(tally: Mapping[str, Any]) -> str | None:
    """Why a fall survey's tally (already a valid `FallSurveyTally`) can't be kept, in plain words;
    None when it can. I1 wires it into the kept readings beside the registry's model."""
    room, ticks = tally.get("room"), tally.get("ticks") or ()
    allowed = ROOM_CHECKS.get(str(room), ())
    if any(t not in allowed for t in ticks):
        return NOT_THIS_ROOM
    seen = tally.get("seen") or {}
    found = sum(int(seen.get(k, 0)) for k in ("furniture", "floor", "pet")) + bool(seen.get("dim"))
    if int(tally.get("said_not", 0)) > found:
        return TOO_MANY_NOT
    if int(tally.get("photos", 0)) < 1:
        return NO_PHOTO
    return None


__all__ = [
    "ADDRESS",
    "BY_ID",
    "CHECKLIST",
    "NAME",
    "NOT_THIS_ROOM",
    "NO_PHOTO",
    "ROOM_CHECKS",
    "ROOM_IDS",
    "SOURCE",
    "TOO_MANY_NOT",
    "Check",
    "FallChecklist",
    "refusal",
]
