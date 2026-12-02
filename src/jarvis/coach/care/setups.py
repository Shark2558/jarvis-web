# src/jarvis/coach/care/setups.py
"""R10 builder B, rows 264 and 273 (docs/plans/r10-care.md v10.0.1 sections 2, 4.6, D8, D9, 6.2;
ADR-79): the server twin of the sleep-study camera set-up and the head-of-bed incline. The checks
themselves run on the phone (`console-coach-sleepcam.js`, `console-coach-incline.js`,
`console-coach-tilt.js`); this module holds their words (the console files say them word for word:
tests hold them equal) and the rules a kept tally is checked against.

**The bed incline** (D9): the angle only, never one of JARVIS's own. `inside_of` says inside, below
or above the range HIS CLINICIAN set (`models.Clinician`, whole degrees, both ends inside); with
none, "none" and "Your clinician's angle isn't set. JARVIS never suggests one." `incline_refusal`
refuses a kept reading whose verdict doesn't agree with the person's range now (it changed since he
measured) or a photo reading that claims a zero. `incline_lines` gives the card's two lines from the
numbers.

**The sleep-study set-up** (D8): each fixed reason (`usecases.SleepReason`) and its fix, in plain
words (`SLEEP_FIX`); "Your sleep clinic's instructions come first." `sleep_lines` gives the card's
lines from a tally. Never a picture, a box or a point: a verdict, fixed labels and counts.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

from jarvis.coach.care.models import Clinician
from jarvis.coach.care.words import ABOVE, BELOW, CLINIC_FIRST, INSIDE, NO_ANGLE

# ---- the bed incline (row 273) -------------------------------------------------------------------
BACKREST = "Backrest: about {n}°."
HOLD = "Hold still."
PLACE = "Lay the phone the same way both times: flat, its top toward the head of the bed."
ZEROED = "Zeroed: the mattress tilts {n}°, taken out."
NO_ZERO = (
    "Not zeroed: the floor’s own tilt is in this angle. Tap Zero with the phone flat on the "
    "mattress first."
)
LEVEL = "Level when taken: {n}°."
TILTED = (
    "The phone was tilted {n}° from upright: hold it upright, side on to the bed, and retake. A "
    "photo tilted past 5° "
    "is refused."
)
TAPS = "Tap two points on the backrest, then two on the bed’s flat part."
DARK = "It looks too dark to see the bed: turn a light on and retake."
HOW = "Measured by the photo’s four taps."
RANGE_CHANGED = "Your clinician's angle changed since this was measured: measure again."
PHOTO_NO_ZERO = "The photo way has no zero."
VERDICTS: Mapping[str, str] = MappingProxyType({"yes": INSIDE, "below": BELOW, "above": ABOVE})


def _range(clinician: Clinician | Mapping[str, Any] | None) -> Clinician | None:
    if clinician is None or isinstance(clinician, Clinician):
        return clinician
    return Clinician.model_validate(clinician)


def inside_of(angle_d10: int, clinician: Clinician | Mapping[str, Any] | None) -> str:
    """'yes', 'below' or 'above' his clinician's range; 'none' with no range (never one of ours)."""
    c = _range(clinician)
    if c is None:
        return "none"
    if angle_d10 < c.bed_from * 10:
        return "below"
    return "above" if angle_d10 > c.bed_to * 10 else "yes"


def incline_lines(
    tally: Mapping[str, Any], clinician: Clinician | Mapping[str, Any] | None
) -> tuple[str, str]:
    """The card's two lines: the backrest's angle, then where it is against his range (or none)."""
    c, angle = _range(clinician), int(tally["angle_d10"])
    verdict = inside_of(angle, c)
    said = NO_ANGLE if c is None else VERDICTS[verdict].format(lo=c.bed_from, hi=c.bed_to)
    return BACKREST.format(n=round(angle / 10)), said


def incline_refusal(
    tally: Mapping[str, Any], clinician: Clinician | Mapping[str, Any] | None
) -> str | None:
    """Why a bed incline reading (a valid `BedInclineTally`) can't be kept; None when it can."""
    if tally.get("way") == "photo" and tally.get("zeroed"):
        return PHOTO_NO_ZERO
    if tally.get("inside") != inside_of(int(tally["angle_d10"]), clinician):
        return RANGE_CHANGED
    return None


# ---- the sleep-study camera set-up (row 264) -----------------------------------------------------
SLEEP_FIX: Mapping[str, str] = MappingProxyType(
    {
        "no_bed": "I can't find the bed: point the camera at the whole bed, then retake.",
        "bed_left": "The bed is cut off on the left: move the camera back or turn it left.",
        "bed_right": "The bed is cut off on the right: move the camera back or turn it right.",
        "bed_top": "The bed is cut off at the top: move the camera back or tilt it up.",
        "bed_bottom": "The bed is cut off at the bottom: move the camera back or tilt it down.",
        "person_out": (
            "Part of the person lying on the bed is out of view: move the camera back so their "
            "head "
            "and feet show."
        ),
        "dark": "The room is too dark by day: open the curtains or turn a light on, then retake.",
        "night_unseen": (
            "The bed isn’t visible at night: it can’t be told from the room. Turn on a dim night "
            "light or the camera’s night view, then retake the night photo."
        ),
        "moved": (
            "The picture moved between the two day photos: fix the camera so it can’t shift, then "
            "retake both."
        ),
        "blurred": (
            "The day photo is blurred: wipe the lens and hold the camera still, then retake."
        ),
    }
)
USABLE = (
    "Usable: the bed and the person lying on it are fully in view; lit by day, visible at night, "
    "steady and sharp."
)
NOBODY = "Nobody was lying on the bed, so the bed alone was checked."
NOT_USABLE = "Not usable yet: {n} {things} to fix."
TAKE_DAY = "Take the day photo from where the sleep-study camera will stand."
TAKE_DAY2 = "Take the second day photo 10 seconds after the first, without moving the phone."
TAKE_NIGHT = "Now make the room as dark as at night and take the night photo."
NIGHT_MISSING = "Not checked at night: without the night photo the set-up is not usable yet."
MEASURING = "Measuring the photo…"
NIGHT_FIRST = "A set-up is usable only once its night photo is checked."


def sleep_lines(tally: Mapping[str, Any]) -> tuple[str, ...]:
    """The card's lines from a sleep set-up tally: the verdict, each reason's fix, the clinic's."""
    reasons = tuple(tally.get("reasons") or ())
    if tally.get("usable"):
        return USABLE, CLINIC_FIRST
    n = len(reasons)
    head = NOT_USABLE.format(n=n, things="thing" if n == 1 else "things")
    fixes = tuple(
        NIGHT_MISSING if r == "night_unseen" and not tally.get("night") else SLEEP_FIX[r]
        for r in reasons
    )
    return head, *fixes, CLINIC_FIRST


def sleep_refusal(tally: Mapping[str, Any]) -> str | None:
    """Why a sleep set-up tally (a valid `SleepSetupTally`) can't be kept; None when it can: a
    set-up whose night photo wasn't checked is never usable, and says so."""
    reasons = tuple(tally.get("reasons") or ())
    if not tally.get("night") and (tally.get("usable") or "night_unseen" not in reasons):
        return NIGHT_FIRST
    return None


__all__ = [
    "BACKREST",
    "MEASURING",
    "NIGHT_FIRST",
    "NIGHT_MISSING",
    "NOBODY",
    "NOT_USABLE",
    "SLEEP_FIX",
    "TAKE_DAY",
    "TAKE_DAY2",
    "TAKE_NIGHT",
    "USABLE",
    "DARK",
    "HOLD",
    "HOW",
    "LEVEL",
    "NO_ZERO",
    "PHOTO_NO_ZERO",
    "PLACE",
    "RANGE_CHANGED",
    "TAPS",
    "TILTED",
    "VERDICTS",
    "ZEROED",
    "incline_lines",
    "incline_refusal",
    "inside_of",
    "sleep_lines",
    "sleep_refusal",
]
