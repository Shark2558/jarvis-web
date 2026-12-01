# src/jarvis/meals/words.py
"""R9 I0 seam S12 (docs/plans/r9-kitchen.md v9.0.1 section 6.4, 6.5, 6.7, D9, D13; ADR-67): the
kitchen's fixed words, and the kitchen's not-medical scan (tests/test_r8_not_medical.py runs it on
this module's words and on every R9 `console-coach-*.js` module; evals/r9 run it on their views).

A kitchen coach says only fixed sentences: what it read or counted, "about" with R11's honest
label, the plate's source, "Colour only: taste may differ.", "If in doubt, throw it out." It never
says a diet is right or wrong for him, never names a condition or a medicine, never gives a dose,
and never says a food is safe to eat. The kitchen scan is R8's `NOT_MEDICAL` list plus
`DIET_JUDGEMENT`, with one difference: a label's unit "mg" after a number ("Sodium 400 mg") or
alone (a unit in a list) is a quantity on a packet, not a dose; "dose", "tablet", "take your" and
the rest still catch any talk of a medicine.

Builders add their words here (`KITCHEN_WORDS`) or to a `const WORDS = Object.freeze([...])` list
in their console module; both are scanned.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from types import MappingProxyType

from jarvis.coach.words import NOT_MEDICAL, PRACTICE

# ---- the fixed sentences (D5, D9, 6.7, D13, rows 241-259) ---------------------------------------
ABOUT = "about"  # every number of a dish is "about" (R11's label says why)
NAME_THIS_DISH = "Name this dish"
COULDNT_TELL = "I couldn't tell."  # the paid check's answer when its reply is not the fixed form
NOT_MEDICAL_PLATE = "A picture of your plate, never medical advice."
PLATE_SOURCE = (
    'Compared with "My Plate for the Day" (ICMR-National Institute of Nutrition, Dietary '
    "Guidelines for Indians, 2024)."
)
COLOUR_ONLY = "Colour only: taste may differ."
IN_DOUBT = "If in doubt, throw it out."
USE_SOON = "Use soon"
RUNNING_LOW = "Running low"
CANT_READ_LEVEL = "I can't read the level."
CANT_READ = "I can't read it."
TECHNICIAN = "Two sides are loose: a technician should look at the door seal."
EXTRA_WARNING = "This is an extra warning only. It is not a fire or gas detector."  # R9.1, D13
NOTHING_KEPT = "Nothing is kept until you confirm."

KITCHEN_WORDS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "meal": (ABOUT, NAME_THIS_DISH, COULDNT_TELL, NOTHING_KEPT),
        "plate": (NOT_MEDICAL_PLATE, PLATE_SOURCE, PRACTICE),
        "pantry": (USE_SOON, RUNNING_LOW, IN_DOUBT),
        "measures": (COLOUR_ONLY, IN_DOUBT, CANT_READ_LEVEL, TECHNICIAN),
        "jar": (CANT_READ,),
        "boil-over": (EXTRA_WARNING,),
    }
)

# ---- the kitchen's not-medical scan --------------------------------------------------------------
DIET_JUDGEMENT: tuple[str, ...] = (
    *("you should eat", "you should not eat", "you shouldn't eat", "you must eat", "avoid eating"),
    *("good for you", "bad for you", "unhealthy", "healthy diet", "healthy food", "eat healthy"),
    *("lose weight", "weight loss", "fat loss", "burn fat", "overweight", "underweight"),
    *("diabet", "obes", "deficien", "safe to eat", "is safe", "detox", "superfood", "cheat meal"),
    *("calorie deficit", "too much sugar", "too much salt", "cut down on", "diet plan"),
)
KITCHEN_NOT_MEDICAL: tuple[str, ...] = (*NOT_MEDICAL, *DIET_JUDGEMENT)
UNITS: tuple[str, ...] = ("g", "mg", "kcal", "kJ", "ml")
_MG_QUANTITY = re.compile(r"(?<=\d)\s*mg(?![a-z])|(?<![a-z])mg(?=\s*/\s*100)")
_WORDISH = {w: re.compile(rf"(?<![a-z]){re.escape(w)}") for w in KITCHEN_NOT_MEDICAL}


def kitchen_hits(text: str) -> list[str]:
    """The entries a kitchen text contains (empty: it may be said). A bare unit ("mg") or a
    quantity ("400 mg", "mg/100 g") is a label's, never a dose."""
    low = str(text).lower()
    if low.strip() in {u.lower() for u in UNITS}:
        return []
    low = _MG_QUANTITY.sub(" ", low)
    return [w for w, rx in _WORDISH.items() if rx.search(low)]


def scan(lines: Iterable[str]) -> list[tuple[str, list[str]]]:
    """Every line a kitchen coach may not say, with what it said."""
    return [(line, hits) for line in lines if (hits := kitchen_hits(line))]


__all__ = [
    "ABOUT",
    "CANT_READ",
    "CANT_READ_LEVEL",
    "COLOUR_ONLY",
    "COULDNT_TELL",
    "DIET_JUDGEMENT",
    "EXTRA_WARNING",
    "IN_DOUBT",
    "KITCHEN_NOT_MEDICAL",
    "KITCHEN_WORDS",
    "NAME_THIS_DISH",
    "NOTHING_KEPT",
    "NOT_MEDICAL_PLATE",
    "PLATE_SOURCE",
    "RUNNING_LOW",
    "TECHNICIAN",
    "UNITS",
    "USE_SOON",
    "kitchen_hits",
    "scan",
]
