# src/jarvis/coach/home/kitchen_words.py
"""R9.1 I0 seam S12 (docs/plans/r9-1-kitchen-camera.md v9.1.1 sections 4.6, 4.7 and 6; frozen: a
change needs a contract line in docs/plans/r9-1-integration/I0-SEAMS.md): the kitchen camera's
fixed words, in Python, and the safety list the runtime reads.

- `SAFETY_LINES` is the console's list (`console-voice-safety.js`, row 400, ADR-70), word for word
  and in the same order; a test holds the two equal. A line in it is spoken even with Voice off,
  and a home view that holds one is urgent (`jarvis.coach.home.runtime`: it goes up at once,
  outside the view pacing). R9.1 adds two: the boil-over warning and the lost-pot line (D7, D8).
- The rest are the coaches' fixed sentences (builders G and H use these, never their own copies):
  plain words, no verdict on food, never "safe", "done" or "spoiled" (the not-medical scan holds
  them, `tests/test_r8_not_medical.py`). Boil-over is an extra warning only, never a fire or gas
  detector, and JARVIS never controls the stove.

Kit-safe: the standard library only.
"""

from __future__ import annotations

from typing import Final

BOIL_OVER: Final = "Your pot may boil over. Check the stove."  # urgent, spoken even with Voice off
LOST_POT: Final = "I can't see the pot now. Please watch it yourself."  # the screen's watchdog
SAFETY_LINES: tuple[str, ...] = (
    "Come down now.",  # R8.1 handstand: past his hold's limit
    "Come down now. Confirm a wall or a spotter first.",  # R8.1 handstand: no wall or spotter
    "I cannot see you. Come down safely.",  # R8.1 handstand: lost from view while upside down
    BOIL_OVER,  # R9.1 row 249 (D7)
    LOST_POT,  # R9.1 row 249 (D8)
)
EXTRA_WARNING: Final = "This is an extra warning only. It is not a fire or gas detector."
LID_ON: Final = "Lid on: I can't see inside the pot."
NOT_BOILING: Final = "Not boiling over"  # his Dismiss on the banner (counted: `dismissed`)
BATTER_DOUBLED: Final = "Your batter has doubled."
PUT_THE_BOX: Final = "Put the box on its spot."
LOOK_AT_COMPARTMENT: Final = "Please look at compartment {n}."
LOOK_AT_SPOT: Final = "Please look at spot {n}."
LOOK_AT_CLIP: Final = "Please look at clip {n}."
LOOKS_EMPTY: Final = "Compartment {n} looks empty."
VOICE_GUIDED: Final = (
    "Watching the pot isn't reliable enough yet, so I go step by step when you say 'Jarvis, next'."
)
NOT_PASSED: Final = "The kitchen camera hasn't passed the no-cloud check yet."
TOO_SMALL: Final = "Too small in the picture: bring the box closer or use the main stream."
WATCHING: Final = "Kitchen camera: watching"
NOT_IN_VIEW: Final = "I can't see it now."
KITCHEN_WORDS: tuple[str, ...] = (
    *SAFETY_LINES[3:],
    EXTRA_WARNING,
    LID_ON,
    NOT_BOILING,
    BATTER_DOUBLED,
    PUT_THE_BOX,
    LOOK_AT_COMPARTMENT,
    LOOK_AT_SPOT,
    LOOK_AT_CLIP,
    LOOKS_EMPTY,
    VOICE_GUIDED,
    NOT_PASSED,
    TOO_SMALL,
    WATCHING,
    NOT_IN_VIEW,
)


def is_safety(text: object) -> bool:
    """The line is in `SAFETY_LINES`, word for word (the console's `isSafety`)."""
    return isinstance(text, str) and text in SAFETY_LINES


__all__ = [
    "BATTER_DOUBLED",
    "BOIL_OVER",
    "EXTRA_WARNING",
    "KITCHEN_WORDS",
    "LID_ON",
    "LOOKS_EMPTY",
    "LOOK_AT_CLIP",
    "LOOK_AT_COMPARTMENT",
    "LOOK_AT_SPOT",
    "LOST_POT",
    "NOT_BOILING",
    "NOT_IN_VIEW",
    "NOT_PASSED",
    "PUT_THE_BOX",
    "SAFETY_LINES",
    "TOO_SMALL",
    "VOICE_GUIDED",
    "WATCHING",
    "is_safety",
]
