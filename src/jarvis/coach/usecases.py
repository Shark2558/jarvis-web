# src/jarvis/coach/usecases.py
"""R8 I0 seam S6 (docs/plans/r8-vision.md v8.0.3 sections 2, 4.3, 4.4; frozen: a change needs a
contract line in docs/plans/r8-integration/I0-SEAMS.md): every use case of R8 and R8.1.

Each `UseCase` has its id (the console's `JarvisVision.use` id, `^[a-z][a-z-]{1,20}$`), its
workbook row, its release, its spot (`desk`, `workout`, `table`), the camera source it runs on
(`jarvis.coach.sources`: `home` for the owner's D3 rows, which run on the home laptop), its
engine tasks and rate, whether its tally is health data (ADR-51), where its code lives (a console
module, or a `jarvis.coach.home` rule for a home use case) and its `Tally` model.

A tally is what is KEPT (D12, ADR-47): counts (whole numbers in ranges), seconds, scores 0..100,
labels from the use case's own fixed list, and the session's start and end (unix seconds).
Never a frame, a picture, a point or a box; never free text. `parse_tally(use, raw)` returns the
model or None: **a tally that doesn't fit is dropped, never repaired.** Rows 216, 217, 184, 377
and 183 have no use case (the engine, camera setup, privacy, the no-cloud check, screen time).

`VIEW_KINDS` are the widgets the panes draw from a use case's `summary(state).view` (the same
list as console-vision.js's `VIEW_KINDS`; the panes render them, a use case never touches the
page).

R9 I0 (docs/plans/r9-kitchen.md v9.0.1 section 4.3, seam S4; frozen: a change needs a contract
line in docs/plans/r9-integration/I0-SEAMS.md): the spot `kitchen`, the releases `R9` and `R9.1`,
and a `mode` per use case: `live` (R8's, and the jar's look: `JarvisVision.live`) or `still` (one
photo, or two, on his tap: `JarvisVision.still`, ADR-65). R9's 11 use cases cover its 13 rows
(rows 176, the pantry's rule, and 400, safety lines spoken even with Voice off, are
`R9_RULE_ROWS`, not use cases); R9.1's six run on the HOME LAPTOP from the fixed kitchen camera the
owner is buying (D1, option b: the kitchen spot, `source` home, a `jarvis.coach.home` rule each);
until R9.1 is built they are listed with `waits` set and never offered (`offered`). A kitchen
tally keeps counts, scores, shares (whole per cent), ΔE, ml, minutes and labels from fixed lists;
never free text, a dish's name, a fingerprint or a picture (the meal itself is kept by
`jarvis.meals`). `jar` keeps nothing.

R9.1 I0 (docs/plans/r9-1-kitchen-camera.md v9.1.1 sections 2, 4.6, seam S1; frozen: a change needs
a contract line in docs/plans/r9-1-integration/I0-SEAMS.md): the six kitchen-camera entries are
final: `prep` takes `objects measure` (`text` is not ported to the laptop, D2) at 1 a second,
`cook-steps` `measure` only; tiffin, lid clips and batter are checks (`still`: 3 looks on his tap,
or every 5 minutes for the batter), boil-over and cooking steps 2 looks a second. Their tallies
gain `unsure` (tiffin, latch), `dismissed` (boil-over: his "Not boiling over" taps) and the
batter's `per_hour` with `rise` widened to 0..300 % (a doubled batter is +100 %).
`KITCHEN_HOME_USES` are the six, in row order. R9.1 I1: all six built, so none `waits` any more
(each still starts only from his session on a kitchen camera he allowed, D6; `KITCHEN_CAMERA` is
kept for the words).

R10 I0 (docs/plans/r10-care.md v10.0.1 sections 2, 4.6, seam S1; frozen: a change needs a contract
line in docs/plans/r10-integration/I0-SEAMS.md): the spot `care` and the release `R10`: six checks
that run on the PHONE IN HIS HAND (`source` phone, a console module each), all health data, all
offered. All six are photos on his tap (`still`): the nebuliser's too, its parts measured on photos
(`measure`, no person needed), since the live mask check (a `pose` look at 5 a second, then one
`measure` photo) stays off while `MASK_LIVE` is False (D10's eval missed its bar), so the mask is a
checklist he ticks. The bed incline's sensor way needs no task (the pane reads the tilt sensor). A
care tally keeps a temperature in tenths of a degree, an angle in tenths, counts, the skin's eight
reaches as tenths of the stoma's radius and labels from fixed lists: never a picture, a point, a
box, a region or a word of his. `CARE_USES` are the six, in row order. A care tally is kept only by
`jarvis.coach.care` (sealed `care`), never by the coach store (S10).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Any, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    create_model,
    model_validator,
)

from jarvis.coach.sources import SourceKind

USE_ID = r"^[a-z][a-z-]{1,20}$"
VIEW_KINDS: tuple[str, ...] = (
    *("big", "line", "tip", "timer", "pacer", "targets", "checklist", "bar", "paused"),
)
Spot = Literal["desk", "workout", "table", "kitchen", "care"]  # R9: + kitchen; R10: + care
Release = Literal["R8", "R8.1", "R9", "R9.1", "R10"]  # R9: + R9, R9.1; R10: + R10
Mode = Literal["live", "still"]  # R9 (S4): R8's are all live; a photo coach is still
DAY_S = 86_400
# D1 (answered 1 Dec 2026, option b): a fixed RTSP/ONVIF camera over the counter, read on the home
# laptop (the no-cloud check first); R9.1 is its own pull request after R9
KITCHEN_CAMERA = "Waits for the kitchen camera: it runs on the home laptop (R9.1)."

Count = Annotated[int, Field(ge=0, le=10_000, strict=True)]
Small = Annotated[int, Field(ge=0, le=500, strict=True)]
Seconds = Annotated[float, Field(ge=0.0, le=DAY_S)]
Ms = Annotated[int, Field(ge=0, le=60_000, strict=True)]
Score = Annotated[int, Field(ge=0, le=100, strict=True)]
Degrees = Annotated[float, Field(ge=0.0, le=180.0)]
Cm = Annotated[float, Field(ge=0.0, le=200.0)]
Metres = Annotated[float, Field(ge=0.0, le=10_000.0)]
Unix = Annotated[int, Field(ge=0, lt=10**11, strict=True)]
Flag = Annotated[bool, Field(strict=True)]
# R9 (S4): the kitchen's numbers
Dishes = Annotated[int, Field(ge=0, le=12, strict=True)]  # dishes on one plate
Taps = Annotated[int, Field(ge=0, le=100, strict=True)]
Fields = Annotated[int, Field(ge=0, le=20, strict=True)]  # a label's nutrition rows
Share = Annotated[int, Field(ge=0, le=100, strict=True)]  # a whole per cent
Ml = Annotated[float, Field(ge=0.0, le=5_000.0, allow_inf_nan=False)]
Grams = Annotated[float, Field(ge=0.0, le=5_000.0, allow_inf_nan=False)]
DeltaE = Annotated[float, Field(ge=0.0, le=150.0, allow_inf_nan=False)]
Minutes = Annotated[float, Field(ge=0.0, le=1_440.0, allow_inf_nan=False)]
Hours = Annotated[float, Field(ge=0.0, le=72.0, allow_inf_nan=False)]
Slot = Annotated[int, Field(ge=1, le=10, strict=True)]  # his container 1..10, never its name
# R9.1 (S1): the batter's rise, 0..300 % in whole per cents, and its trend (per cent an hour)
Rise = Annotated[int, Field(ge=0, le=300, strict=True)]
PerHour = Annotated[float, Field(ge=-300.0, le=300.0, allow_inf_nan=False)]
PLATE_SUM_MAX = 101  # a plate's or a basket's whole per cents add up to 100 (rounding: 101)
# R10 (S1): the care checks' numbers. A body temperature 32.0..43.9 °C in tenths (D6: °F is kept
# as tenths of a °C); an angle 0..90.0° in tenths; a reach 1.0..2.9 stoma radii in tenths; ΔE in
# tenths; the nebuliser's four parts and three joins; up to 3 photos a room
TempC10 = Annotated[int, Field(ge=320, le=439, strict=True)]
Angle10 = Annotated[int, Field(ge=0, le=900, strict=True)]
Reach10 = Annotated[int, Field(ge=10, le=29, strict=True)]
Change10 = Annotated[int, Field(ge=0, le=1_500, strict=True)]
Parts = Annotated[int, Field(ge=0, le=4, strict=True)]
Joins = Annotated[int, Field(ge=0, le=3, strict=True)]
Photos = Annotated[int, Field(ge=0, le=3, strict=True)]
DIRECTIONS = 8  # the skin's directions around the stoma (D11)
TICKS_MAX = 40  # the CDC checklist's questions he can tick in one survey
CHECK_ID = r"^[a-z][a-z0-9_]{1,31}$"  # a checklist id (builder B's falls.CHECKLIST), never words


class Tally(BaseModel):
    """The kept shape every use case's tally extends: its session's start and end."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    started_at: Unix
    ended_at: Unix

    @model_validator(mode="after")
    def _span(self) -> Tally:
        if not 0 <= self.ended_at - self.started_at <= DAY_S:
            raise ValueError("a session ends after it starts, within a day")
        return self


class Segment(BaseModel):
    """One stretch of the day strip (row 182): only its kind, start and end are kept."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["desk", "away", "phone", "eating"]
    start: Unix
    end: Unix


def _labels(*names: str) -> Any:
    return Literal[names]


def _tally(name: str, **fields: Any) -> type[Tally]:
    model: type[Tally] = create_model(name, __base__=Tally, **fields)
    return model


# the use cases' own fixed lists (a label outside them is refused)
SEATED_MOVES = _labels(
    "arm_raise", "shoulder_roll", "torso_twist", "knee_lift", "ankle_pump", "neck_turn"
)
RHYTHMS = _labels("4-4", "4-7-8", "box", "6-a-minute", "5-5")
REHAB = _labels("open_close", "finger_tap", "thumb_to_finger")
STRENGTH = _labels("squat", "push_up", "lunge", "curl", "shoulder_press", "jumping_jack")
YOGA = _labels("mountain", "tree", "warrior_i", "warrior_ii", "triangle", "chair", "cobra", "child",
               "downward_dog", "bridge", "cat_cow", "seated_forward_bend")  # fmt: skip
SIDES = _labels("left", "right")

SUPPORT = _labels("wall", "spotter")


def _unique(items: tuple[Any, ...]) -> tuple[Any, ...]:
    if len(set(items)) != len(items):
        raise ValueError("each label once")
    return items


# R10 (S1): the care checks' fixed lists (4.6)
UNITS = _labels("C", "F")
READ_BY = _labels("camera", "typed")
ROOMS = _labels("bedroom", "bathroom", "kitchen", "hall", "stairs", "living_room", "other")
SleepReason = Literal["no_bed", "bed_left", "bed_right", "bed_top", "bed_bottom", "person_out",
                      "dark", "night_unseen", "moved", "blurred"]  # fmt: skip
WAYS = _labels("sensor", "photo")
INSIDE = _labels("yes", "below", "above", "none")  # "none": his clinician set no range
MaskSeen = Literal["covers", "low", "high", "not_sure", "checklist"]
MaskMode = Literal["live", "checklist"]
REVIEWERS = _labels("person", "nurse", "owner")
Ticks = Annotated[
    tuple[Annotated[str, Field(pattern=CHECK_ID)], ...],
    Field(max_length=TICKS_MAX),
    AfterValidator(_unique),
]
Reasons = Annotated[tuple[SleepReason, ...], Field(max_length=10), AfterValidator(_unique)]
Reaches = Annotated[tuple[Reach10, ...], Field(min_length=DIRECTIONS, max_length=DIRECTIONS)]


class FallSeen(BaseModel):
    """What the camera pointed out in a room (row 261): counts and a dim photo, never a box."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    furniture: Small
    floor: Small
    pet: Small
    dim: Flag


class SleepSetupTally(Tally):
    """Row 264: usable exactly when no reason is given; each reason a fixed label."""

    usable: Flag
    reasons: Reasons
    retakes: Small
    night: Flag

    @model_validator(mode="after")
    def _reasons(self) -> SleepSetupTally:
        if self.usable == bool(self.reasons):
            raise ValueError("a usable set-up has no reason; an unusable one names one")
        return self


class NebuliserTally(Tally):
    """Row 278: four parts at most in all; the checklist fallback says so in both fields (D10)."""

    parts_seen: Parts
    parts_ticked: Parts
    joins: Joins
    mask: MaskSeen
    mode: MaskMode

    @model_validator(mode="after")
    def _parts(self) -> NebuliserTally:
        if self.parts_seen + self.parts_ticked > 4:
            raise ValueError("four parts at most")
        if (self.mode == "checklist") != (self.mask == "checklist"):
            raise ValueError("the checklist fallback is its own mode")
        return self


# R9 (S4): ripeness's fruit (the list can grow by a contract line) and stages; the seal's sides
FRUIT = _labels("banana", "mango", "tomato", "papaya", "guava")
STAGE = _labels("unripe", "ripe", "very_ripe")
SEAL = _labels("firm", "loose", "falls", "skipped")
GROUPS: tuple[str, ...] = ("veg_fruit", "cereals", "pulses_meat", "milk_curd", "fats")


class _Sum(Tally):
    """A tally whose food-group shares (whole per cents) add up to 100 at most."""

    @model_validator(mode="after")
    def _shares(self) -> _Sum:
        named = [g for g in (*GROUPS, "other") if g in type(self).model_fields]
        if sum(int(getattr(self, g)) for g in named) > PLATE_SUM_MAX:
            raise ValueError("the shares add up to 100 at most")
        return self


def _sum_tally(name: str, **fields: Any) -> type[Tally]:
    model: type[Tally] = create_model(name, __base__=_Sum, **fields)
    return model


def _groups(*, other: bool = False) -> dict[str, Any]:
    return {g: (Share, ...) for g in (*GROUPS, *(("other",) if other else ()))}


TALLIES: Mapping[str, type[Tally] | None] = MappingProxyType(
    {
        # ---- R8: the desk (home camera for posture, activity, seated, bp-posture: D3) --------
        "posture": _tally(
            "PostureTally",
            slouch_spans=(Small, ...),
            slouch_seconds=(Seconds, ...),
            nudges=(Small, ...),
            upright=(Score, ...),
        ),  # fmt: skip
        "activity": _tally("ActivityTally", segments=(tuple[Segment, ...], Field(max_length=200))),
        "reaction-game": _tally(
            "ReactionTally",
            targets=(Small, ...),
            hits=(Small, ...),
            best_ms=(Ms, ...),
            mean_ms=(Ms, ...),
            score=(Score, ...),
        ),  # fmt: skip
        "seated": _tally(
            "SeatedTally",
            move=(SEATED_MOVES, ...),
            sets=(Small, ...),
            reps=(Small, ...),
            target=(Small, ...),
            finished=(Flag, ...),
        ),  # fmt: skip
        "breath": _tally(
            "BreathTally",
            rhythm=(RHYTHMS, ...),
            minutes=(Seconds, ...),
            breaths=(Small, ...),
            per_minute=(Annotated[float, Field(ge=0, le=60)], ...),
        ),  # fmt: skip
        "water": _tally(
            "WaterTally",
            sips=(Small, ...),
            glasses=(Annotated[int, Field(ge=0, le=30, strict=True)], ...),
        ),
        "bp-posture": _tally(
            "BpPostureTally",
            back=(Flag, ...),
            feet=(Flag, ...),
            legs=(Flag, ...),
            arm=(Flag, ...),
            rested=(Flag, ...),
            still=(Flag, ...),
            score=(Score, ...),
        ),  # fmt: skip
        "hand-rehab": _tally(
            "HandRehabTally", exercise=(REHAB, ...), reps=(Small, ...), range_deg=(Degrees, ...)
        ),  # fmt: skip
        "reach-grasp": _tally(
            "ReachTally", reaches=(Small, ...), mean_ms=(Ms, ...), score=(Score, ...)
        ),
        # ---- R8.1: the workout spot (the tripod phone) and the table ---------------------------
        "reps": _tally(
            "RepsTally",
            exercise=(STRENGTH, ...),
            sets=(Small, ...),
            reps=(Small, ...),
            down_s=(Seconds, ...),
            up_s=(Seconds, ...),
        ),  # fmt: skip
        "warm-up": _tally("WarmUpTally", done=(Small, ...), of=(Small, ...)),
        "band": _tally("BandTally", reps=(Small, ...), prompts=(Small, ...)),
        "form": _tally(
            "FormTally",
            exercise=(STRENGTH, ...),
            reps=(Small, ...),
            clean=(Small, ...),
            tips=(Small, ...),
        ),  # fmt: skip
        "yoga": _tally("YogaTally", pose=(YOGA, ...), holds=(Small, ...), hold_s=(Seconds, ...)),
        "plank": _tally("PlankTally", hold_s=(Seconds, ...), sags=(Small, ...), pikes=(Small, ...)),
        "space-check": None,  # row 223: runs once before a session and keeps nothing
        "balance": _tally(
            "BalanceTally", side=(SIDES, ...), hold_s=(Seconds, ...), sway=(Score, ...)
        ),
        "boxing": _tally(
            "BoxingTally",
            punches=(Count, ...),
            jabs=(Count, ...),
            crosses=(Count, ...),
            hooks=(Count, ...),
            uppercuts=(Count, ...),
            about=(Flag, ...),
        ),  # fmt: skip
        "agility": _tally(
            "AgilityTally",
            marks=(Annotated[int, Field(ge=2, le=12, strict=True)], ...),
            splits=(Small, ...),
            best_s=(Seconds, ...),
            total_s=(Seconds, ...),
        ),  # fmt: skip
        "pilates": _tally("PilatesTally", done=(Small, ...), out_of_order=(Small, ...)),
        "tai-chi": _tally("TaiChiTally", done=(Small, ...), smooth=(Score, ...)),
        "jump": _tally(
            "JumpTally",
            jumps=(Small, ...),
            best_cm=(Cm, ...),
            stiff=(Small, ...),
            knees_in=(Small, ...),
            about=(Flag, ...),
        ),  # fmt: skip
        "dance": _tally(
            "DanceTally",
            routine=(Annotated[int, Field(ge=1, le=20, strict=True)], ...),
            sync=(Score, ...),
        ),  # fmt: skip
        "handstand": _tally(
            "HandstandTally", support=(SUPPORT, ...), hold_s=(Seconds, ...), drifts=(Small, ...)
        ),  # fmt: skip
        "kettlebell": _tally("KettlebellTally", swings=(Count, ...), hinge=(Score, ...)),
        "partner-stretch": _tally(
            "PartnerStretchTally",
            stretches=(Small, ...),
            hold_s=(Seconds, ...),
            range_deg=(Degrees, ...),
        ),  # fmt: skip
        "walk-test": _tally(
            "WalkTestTally",
            course_m=(Annotated[float, Field(ge=1, le=100)], ...),
            laps=(Small, ...),
            turns=(Small, ...),
            metres=(Metres, ...),
        ),  # fmt: skip
        "sit-to-stand": _tally("SitToStandTally", in_30s=(Small, ...), five_s=(Seconds, ...)),
        "meal": _tally(
            "MealTally",
            bites=(Count, ...),
            minutes=(Seconds, ...),
            per_minute=(Annotated[float, Field(ge=0, le=60)], ...),
        ),  # fmt: skip
        # ---- R9: the kitchen, the phone in his hand (S4) ---------------------------------------
        "dish": _tally(
            "DishTally",
            dishes=(Dishes, ...),
            first_right=(Dishes, ...),
            in_top5=(Dishes, ...),
            corrected=(Dishes, ...),
            named=(Dishes, ...),
            taps=(Taps, ...),
            asked=(Flag, ...),
        ),  # fmt: skip
        "label": _tally(
            "LabelTally",
            fields_read=(Fields, ...),
            fields_corrected=(Fields, ...),
            per_serve=(Flag, ...),
            barcode=(Flag, ...),
            kept=(Flag, ...),
        ),  # fmt: skip
        "plate": _sum_tally("PlateTally", **_groups(), edited=(Flag, ...), unlisted=(Dishes, ...)),
        "fridge": _tally(
            "FridgeTally",
            proposed=(Small, ...),
            ticked=(Small, ...),
            from_words=(Small, ...),
            from_codes=(Small, ...),
            from_objects=(Small, ...),
            from_receipts=(Small, ...),
        ),  # fmt: skip
        "fill": _tally(
            "FillTally",
            container=(Slot, ...),
            ml=(Ml, ...),
            level=(Share, ...),
            logged=(Flag, ...),
            corrected=(Flag, ...),
            refused=(Flag, ...),
        ),  # fmt: skip
        "basket": _sum_tally(
            "BasketTally",
            **_groups(other=True),
            items=(Small, ...),
            corrected=(Small, ...),
            from_receipt=(Flag, ...),
        ),  # fmt: skip
        "ripeness": _tally(
            "RipenessTally",
            fruit=(FRUIT, ...),
            stage=(STAGE, ...),
            spots=(Share, ...),
            white_ref=(Flag, ...),
        ),  # fmt: skip
        "jar": None,  # row 253: reads aloud, keeps nothing
        "gasket": _tally(
            "GasketTally",
            top=(SEAL, ...),
            bottom=(SEAL, ...),
            hinge=(SEAL, ...),
            handle=(SEAL, ...),
            technician=(Flag, ...),
            asked=(Flag, ...),
        ),  # fmt: skip
        "trim": _tally(
            "TrimTally",
            before_area=(Share, ...),
            after_area=(Share, ...),
            kept=(Share, ...),
            before_g=(Grams | None, None),
            after_g=(Grams | None, None),
        ),  # fmt: skip
        "browning": _tally(
            "BrowningTally",
            delta_e=(DeltaE, ...),
            score=(Score, ...),
            minutes=(Minutes, ...),
            photos=(Small, ...),
        ),  # fmt: skip
        # ---- R9.1: the kitchen camera (D1: listed, never offered until he confirms one) --------
        "tiffin": _tally(
            "TiffinTally",
            items=(Small, ...),
            missing=(Small, ...),
            unsure=(Small, ...),  # R9.1 (S1): asked him, "Please look at compartment 2."
            confirmed=(Flag, ...),
        ),  # fmt: skip
        "prep": _tally(
            "PrepTally",
            needed=(Small, ...),
            seen=(Small, ...),
            corrected=(Small, ...),
            minutes=(Minutes, ...),
        ),  # fmt: skip
        "cook-steps": _tally(
            "CookStepsTally",
            steps=(Small, ...),
            done=(Small, ...),
            prompts=(Small, ...),
            voice_only=(Flag, ...),
        ),  # fmt: skip
        "boil-over": _tally(
            "BoilOverTally",
            warnings=(Small, ...),
            minutes=(Minutes, ...),
            dismissed=(Small, ...),  # R9.1 (S1): his "Not boiling over" taps
        ),  # fmt: skip
        "batter": _tally(
            "BatterTally",
            rise=(Rise, ...),  # R9.1 (S1): 0..300 % (was 0..100)
            bubbles=(Count, ...),
            hours=(Hours, ...),
            per_hour=(PerHour, ...),  # R9.1 (S1): the trend, least squares over 2 hours
        ),  # fmt: skip
        "latch": _tally(
            "LatchTally",
            clips=(Dishes, ...),
            open=(Dishes, ...),
            unsure=(Dishes, ...),  # R9.1 (S1): "Please look at clip 3."
            asked=(Flag, ...),
        ),  # fmt: skip
        # ---- R10: care, the phone in his hand (S1; kept only by jarvis.coach.care) -------------
        "thermo": _tally(
            "ThermoTally",
            temp_c10=(TempC10, ...),
            unit=(UNITS, ...),  # the unit the screen showed (or he set), for his view
            read=(READ_BY, ...),
            corrected=(Flag, ...),
            score=(Score, ...),  # the reader's score x 100; 0 when typed
        ),  # fmt: skip
        "fall-survey": _tally(
            "FallSurveyTally",
            room=(ROOMS, ...),
            seen=(FallSeen, ...),
            said_not=(Small, ...),  # his "Not a hazard" taps
            ticks=(Ticks, ...),
            photos=(Photos, ...),
        ),  # fmt: skip
        "sleep-setup": SleepSetupTally,
        "skin": _tally(
            "SkinTally",
            reach_d10=(Reaches, ...),
            change_d10=(Change10, ...),
            white=(Flag, ...),
            reviewer=(REVIEWERS, ...),
            matches=(Flag, ...),  # "Matches what I see" (D11)
        ),  # fmt: skip
        "bed-incline": _tally(
            "BedInclineTally",
            angle_d10=(Angle10, ...),
            way=(WAYS, ...),
            zeroed=(Flag, ...),
            inside=(INSIDE, ...),
        ),  # fmt: skip
        "nebuliser": NebuliserTally,
    }
)


@dataclass(frozen=True)
class UseCase:
    id: str
    row: int
    release: Release
    spot: Spot
    source: SourceKind
    tasks: tuple[str, ...]
    rate: float  # frames a second it asks for (the engine caps it at the task's own)
    health: bool  # ADR-51: sealed health data, its own Privacy rows, never interpreted
    module: str  # a console module (console-coach-<x>.js) or a home rule (jarvis.coach.home.<x>)
    mode: Mode = "live"  # R9 (S4): still = one photo (or two) on his tap, `JarvisVision.still`
    waits: str = ""  # R9 (S4): why it is listed but never offered ("" = offered)

    @property
    def tally(self) -> type[Tally] | None:
        return TALLIES[self.id]

    @property
    def keeps(self) -> bool:
        return TALLIES[self.id] is not None

    @property
    def offered(self) -> bool:
        return not self.waits


def _uc(uid: str, row: int, release: Release, spot: Spot, source: SourceKind, tasks: str,
        rate: float, health: bool, module: str) -> UseCase:  # fmt: skip
    return UseCase(uid, row, release, spot, source, tuple(tasks.split()), rate, health, module)


def _kit(uid: str, row: int, tasks: str, health: bool, module: str) -> UseCase:
    """An R9 photo coach: the kitchen spot, his phone, one photo on his tap (still, rate 0)."""
    return UseCase(uid, row, "R9", "kitchen", "phone", tuple(tasks.split()), 0, health, module,
                   "still")  # fmt: skip


def _cam(uid: str, row: int, tasks: str, mode: Mode, rule: str, rate: float = 0.0) -> UseCase:
    """An R9.1 use case: the kitchen camera through the home laptop (offered since R9.1's I1
    join). A `still` one is a check (3 looks, `once` or every 5 minutes: rate 0)."""
    return UseCase(uid, row, "R9.1", "kitchen", "home", tuple(tasks.split()), rate, False,
                   f"jarvis.coach.home.{rule}", mode)  # fmt: skip


def _care(uid: str, row: int, tasks: str, mode: Mode, js: str, rate: float = 0.0) -> UseCase:
    """An R10 care check: the care spot, the phone in his hand, health data (ADR-75)."""
    return UseCase(uid, row, "R10", "care", "phone", tuple(tasks.split()), rate, True,
                   f"console-coach-{js}.js", mode)  # fmt: skip


def _js(name: str) -> str:
    return f"console-coach-{name}.js"


def _home(name: str) -> str:
    return f"jarvis.coach.home.{name}"


B: SourceKind = "browser"
P: SourceKind = "phone"
H: SourceKind = "home"
USE_CASES: tuple[UseCase, ...] = (
    # R8 (14 rows; 216, 217, 184, 377 and 183 have no use case)
    _uc("posture", 181, "R8", "desk", H, "pose", 1, True, _home("posture")),
    _uc("activity", 182, "R8", "desk", H, "pose objects", 1, False, _home("activity")),
    _uc("reaction-game", 224, "R8", "desk", B, "hands", 15, True, _js("reaction")),
    _uc("seated", 227, "R8", "desk", H, "pose", 15, True, _home("seated")),
    _uc("breath", 238, "R8", "desk", B, "pose", 10, True, _js("breath")),
    _uc("water", 248, "R8", "desk", B, "hands objects", 2, False, _js("water")),
    _uc("bp-posture", 262, "R8", "desk", H, "pose objects", 2, True, _home("bp_posture")),
    _uc("hand-rehab", 268, "R8", "desk", B, "hands", 15, True, _js("handrehab")),
    _uc("reach-grasp", 276, "R8", "desk", B, "hands objects", 15, True, _js("reach")),
    # R8.1 (20 rows): the tripod phone, and the table for 247
    _uc("reps", 132, "R8.1", "workout", P, "pose", 15, True, _js("reps")),
    _uc("warm-up", 218, "R8.1", "workout", P, "pose", 15, True, _js("warmup")),
    _uc("band", 219, "R8.1", "workout", P, "pose", 15, True, _js("band")),
    _uc("form", 220, "R8.1", "workout", P, "pose", 15, True, _js("form")),
    _uc("yoga", 221, "R8.1", "workout", P, "pose", 10, True, _js("yoga")),
    _uc("plank", 222, "R8.1", "workout", P, "pose", 10, True, _js("plank")),
    _uc("space-check", 223, "R8.1", "workout", P, "objects pose", 2, False, _js("space")),
    _uc("balance", 226, "R8.1", "workout", P, "pose", 15, True, _js("balance")),
    _uc("boxing", 228, "R8.1", "workout", P, "pose", 15, True, _js("boxing")),
    _uc("agility", 230, "R8.1", "workout", P, "pose", 15, True, _js("agility")),
    _uc("pilates", 231, "R8.1", "workout", P, "pose", 10, True, _js("pilates")),
    _uc("tai-chi", 232, "R8.1", "workout", P, "pose", 10, True, _js("taichi")),
    _uc("jump", 235, "R8.1", "workout", P, "pose", 15, True, _js("jump")),
    _uc("dance", 236, "R8.1", "workout", P, "pose", 15, True, _js("dance")),
    _uc("handstand", 237, "R8.1", "workout", P, "pose", 10, True, _js("handstand")),
    _uc("kettlebell", 239, "R8.1", "workout", P, "pose", 15, True, _js("kettlebell")),
    _uc("partner-stretch", 240, "R8.1", "workout", P, "pose", 10, True, _js("partner")),
    _uc("walk-test", 263, "R8.1", "workout", P, "pose", 10, True, _js("walk")),
    _uc("sit-to-stand", 269, "R8.1", "workout", P, "pose", 15, True, _js("sitstand")),
    _uc("meal", 247, "R8.1", "table", P, "pose hands", 10, True, _js("meal")),
    # R9 (11 use cases for 12 rows; row 176 is the pantry's rule): his phone, a photo on his tap
    _kit("dish", 241, "embed quality", True, _js("dish")),
    _kit("label", 242, "text code quality", False, _js("label")),
    # R9 A (contract line, I0-SEAMS S4): the plate's shares are measure's colour bands, not `colour`
    _kit("plate", 245, "measure quality", True, _js("plate")),
    _kit("fridge", 175, "objects text code", False, _js("fridge")),
    _kit("fill", 250, "measure quality", False, _js("fill")),
    _kit("basket", 251, "objects text code", False, _js("basket")),
    _kit("ripeness", 252, "measure", False, _js("ripe")),
    _uc("jar", 253, "R9", "kitchen", P, "text objects", 2, False, _js("jar")),  # a live look
    _kit("gasket", 255, "", False, _js("gasket")),  # a guided paper test: no task
    _kit("trim", 256, "measure", False, _js("trim")),
    _kit("browning", 258, "measure", False, _js("browning")),
    # R9.1 (6 rows): the fixed kitchen camera, read on the home laptop (D1 option b); R9.1 I0 S1:
    # final (prep objects measure at 1 a second, cook-steps measure only; D9's rates); I1: offered
    _cam("tiffin", 243, "objects measure", "still", "tiffin"),
    _cam("prep", 244, "objects measure", "live", "prep", 1.0),
    _cam("cook-steps", 246, "measure", "live", "cook_steps", 2.0),
    _cam("boil-over", 249, "measure", "live", "boil_over", 2.0),
    _cam("batter", 257, "measure", "still", "batter"),
    _cam("latch", 259, "measure", "still", "latch"),
    # R10 (6 rows): care, the phone in his hand (S1); the pane runs `face` and `objects` itself to
    # blur (never a use case's task: tests/test_r13_d_scan.py TASK_USERS)
    _care("thermo", 260, "digits quality", "still", "thermo"),
    _care("fall-survey", 261, "objects quality", "still", "fallsurvey"),
    # R10 B (S1 contract line): no `pose` task; the pane runs pose itself and hands the lying
    # person's points in `setup.person` (a pose-asking use case has no state with nobody in view)
    _care("sleep-setup", 264, "objects quality measure", "still", "sleepcam"),
    _care("skin", 265, "measure quality", "still", "skin"),
    _care("bed-incline", 273, "quality", "still", "incline"),  # the sensor way needs no task
    # R10 I1 (I0-SEAMS.md S1): photos measured, no person needed; `pose measure` live with MASK_LIVE
    _care("nebuliser", 278, "measure", "still", "nebuliser", 0.0),
)
BY_ID: Mapping[str, UseCase] = MappingProxyType({u.id: u for u in USE_CASES})
ROWS_WITHOUT_USE_CASE: tuple[int, ...] = (216, 217, 184, 377, 183)
R8_ROWS: tuple[int, ...] = (216, 217, 184, 377, 181, 182, 183, 224, 227, 238, 248, 262, 268, 276)
R81_ROWS: tuple[int, ...] = tuple(u.row for u in USE_CASES if u.release == "R8.1")
# rows that are a rule, not a use case: 176 running low and expiry (the pantry's), 400 safety lines
# spoken even with Voice off (G58: console-voice-safety.js)
R9_RULE_ROWS: tuple[int, ...] = (176, 400)
R9_ROWS: tuple[int, ...] = (*(175, 176, 241, 242, 245, 250, 251, 252, 253, 255, 256, 258), 400)
R91_ROWS: tuple[int, ...] = tuple(u.row for u in USE_CASES if u.release == "R9.1")
KITCHEN_USES: tuple[str, ...] = tuple(u.id for u in USE_CASES if u.spot == "kitchen")
# R9.1 I0 (S1): the kitchen camera's six coaches, run on the home laptop (in row order)
KITCHEN_HOME_USES: tuple[str, ...] = tuple(
    u.id for u in sorted(USE_CASES, key=lambda c: c.row) if u.release == "R9.1"
)
# R10 I0 (S1): the six care checks, in row order; their rows
CARE_USES: tuple[str, ...] = tuple(
    u.id for u in sorted(USE_CASES, key=lambda c: c.row) if u.spot == "care"
)
R10_ROWS: tuple[int, ...] = tuple(BY_ID[c].row for c in CARE_USES)


def parse_tally(use: str, raw: object) -> Tally | None:
    """The use case's tally, else None: an unknown use case, one that keeps nothing, or a tally
    that doesn't fit its model (dropped, never repaired)."""
    model = TALLIES.get(use) if isinstance(use, str) else None
    if model is None or not isinstance(raw, dict):
        return None
    try:
        return model.model_validate(raw)
    except ValidationError:
        return None


def listing() -> list[dict[str, Any]]:
    """`GET /v1/coach/usecases`: what the panes need (never a tally)."""
    return [
        {
            "id": u.id,
            "row": u.row,
            "release": u.release,
            "spot": u.spot,
            "source": u.source,
            "tasks": list(u.tasks),
            "rate": u.rate,
            "health": u.health,
            "keeps": u.keeps,
            "module": u.module if u.module.endswith(".js") else "",
            "mode": u.mode,  # R9 (S4)
            "offered": u.offered,
            "waits": u.waits,
        }
        for u in USE_CASES
    ]


__all__ = [
    "BY_ID",
    "CARE_USES",
    "CHECK_ID",
    "DIRECTIONS",
    "GROUPS",
    "KITCHEN_CAMERA",
    "KITCHEN_HOME_USES",
    "KITCHEN_USES",
    "R10_ROWS",
    "R81_ROWS",
    "R8_ROWS",
    "R91_ROWS",
    "R9_ROWS",
    "R9_RULE_ROWS",
    "ROWS_WITHOUT_USE_CASE",
    "TICKS_MAX",
    "TALLIES",
    "USE_CASES",
    "USE_ID",
    "VIEW_KINDS",
    "Mode",
    "FallSeen",
    "NebuliserTally",
    "Release",
    "Segment",
    "SleepSetupTally",
    "Spot",
    "Tally",
    "UseCase",
    "listing",
    "parse_tally",
]
