# src/jarvis/coach/care/models.py
"""R10 I0 seam S2 (docs/plans/r10-care.md v10.0.1 sections 4.4, 4.5, D2, D4; frozen: a change needs
a contract line in docs/plans/r10-integration/I0-SEAMS.md): what Care keeps, as models.

- `CarePeople` (`care_people/{uid}`): up to `MAX_PEOPLE` 8 people he looks after, each with their
  own yes (`CONSENT_VERSION` cc1: an adult agrees for themselves, a child through a parent or legal
  guardian), an age group (the NHS's rows need it; never a birth date), an optional link to someone
  in Faces (to fill in the name, never to skip the yes), his clinician's bed range and the
  nebuliser's references (numbers only); and his Care settings (`keep_days` per kind, the unit).
- `Reading` (`care_readings`): one confirmed check of one person: `{id, at, use, who, tally}`, the
  tally checked by the registry's model (`jarvis.coach.usecases.parse_tally`), kept only after
  Confirm. `SkinResult` (`care_skin`, its own collection): one skin result, the strictest.

A name is his words (at most 40 characters): data, shown with textContent, never instructions.
Never a picture, a point, a box or a region: the tallies hold numbers and fixed labels only.
"""

from __future__ import annotations

import re
import secrets
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from jarvis.coach.usecases import CARE_USES, parse_tally

ME = "me"
# Q3's default (the approval stop): Care is for him until he adds a person, each with their own yes
DEFAULT_WHO = ME
PERSON_ID = re.compile(r"^cp_[0-9a-f]{12}$")
# whose skin tracking (R10 builder C's contract line on S2: the Workshop decided skin works for
# "Me" too, under the same strict rules: the passkey every time, the 5-minute door, the audit)
SKIN_WHO = re.compile(r"^(me|cp_[0-9a-f]{12})$")
FACE_ID = re.compile(r"^fp_[0-9a-f]{12}$")  # a person in Faces (R3), only to fill in the name
READING_ID = re.compile(r"^cr_[0-9a-f]{12}$")
SKIN_ID = re.compile(r"^sk_[0-9a-f]{12}$")
MAX_PEOPLE = 8
NAME_MAX = 40
CONSENT_VERSION = "cc1"
KEEP_DAYS_RANGE = (7, 365)
READINGS_KEEP_DAYS = 90  # D4: readings and checks
SKIN_KEEP_DAYS = 30  # D4, ADR-77: skin, its own (shorter) time
SKIN_USE = "skin"
READING_USES: tuple[str, ...] = tuple(u for u in CARE_USES if u != SKIN_USE)
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")

Relation = Literal["family", "friend", "helper", "other"]
AgeGroup = Literal["adult", "child", "baby_3_6m", "baby_under_3m"]  # D2; never a birth date
GivenBy = Literal["self", "parent_guardian"]
TempUnit = Literal["C", "F"]
NebPart = Literal["cup", "mask", "tubing", "compressor"]  # D10: "the cup", never "medicine"
BABIES: tuple[str, ...] = ("baby_3_6m", "baby_under_3m")  # asked again at each baby's reading
Degree = Annotated[int, Field(ge=0, le=90, strict=True)]
KeepDays = Annotated[int, Field(ge=KEEP_DAYS_RANGE[0], le=KEEP_DAYS_RANGE[1], strict=True)]
L = Annotated[float, Field(ge=0.0, le=100.0, allow_inf_nan=False)]
AB = Annotated[float, Field(ge=-128.0, le=127.0, allow_inf_nan=False)]
Share = Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
Lab = tuple[L, AB, AB]


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def is_person(who: object) -> bool:
    return isinstance(who, str) and bool(PERSON_ID.match(who))


def is_who(who: object) -> bool:
    """ "me" or a person in Care (`cp_` and 12 hex)."""
    return who == ME or is_person(who)


def new_person_id() -> str:
    return "cp_" + secrets.token_hex(6)


def new_reading_id() -> str:
    return "cr_" + secrets.token_hex(6)


def new_skin_id() -> str:
    return "sk_" + secrets.token_hex(6)


class Clinician(_Frozen):
    """D9: the bed angle his clinician set (from and to, whole degrees); JARVIS never suggests."""

    bed_from: Degree
    bed_to: Degree

    @model_validator(mode="after")
    def _range(self) -> Clinician:
        if self.bed_from >= self.bed_to:
            raise ValueError("from below to")
        return self


class PartSignature(_Frozen):
    """D10: one nebuliser part's colour signature (band shares and a mean colour): numbers only."""

    part: NebPart
    shares: tuple[Share, ...] = Field(max_length=16)
    lab: Lab


class MaskLook(_Frozen):
    """D10: the person's own "mask on, right" or "mask off" look: four bands' mean colours
    (forehead, eyes, nose and mouth, chin)."""

    look: Literal["on", "off"]
    bands: tuple[Lab, ...] = Field(min_length=4, max_length=4)


class References(_Frozen):
    parts: tuple[PartSignature, ...] = Field(default=(), max_length=4)
    mask: tuple[MaskLook, ...] = Field(default=(), max_length=2)

    @model_validator(mode="after")
    def _once(self) -> References:
        if len({p.part for p in self.parts}) != len(self.parts):
            raise ValueError("each part once")
        if len({m.look for m in self.mask}) != len(self.mask):
            raise ValueError("each look once")
        return self


class CarePerson(_Frozen):
    id: str = Field(pattern=PERSON_ID.pattern)
    name: str = Field(min_length=1, max_length=NAME_MAX)
    relation: Relation
    age_group: AgeGroup
    child: bool
    given_by: GivenBy
    consent_version: str = Field(pattern=r"^cc[0-9]{1,3}$")
    consent_at: str = Field(min_length=10, max_length=40)  # ISO 8601, when the yes was recorded
    face: str | None = Field(default=None, pattern=FACE_ID.pattern)
    clinician: Clinician | None = None
    references: References = References()

    @field_validator("name")
    @classmethod
    def _plain(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v or _CONTROL.search(v):
            raise ValueError("a name in plain words")
        return v

    @model_validator(mode="after")
    def _yes(self) -> CarePerson:
        if self.child != (self.age_group != "adult"):
            raise ValueError("a child is any age group but adult")
        if self.given_by != ("parent_guardian" if self.child else "self"):
            raise ValueError("an adult agrees for themselves; a child through a parent or guardian")
        return self


class MeCare(_Frozen):
    """R10 I1 (S2's contract line, closing builder C's gap): his own set-up as "me", as a person's:
    the nebuliser's references (numbers only) and his clinician's bed range. "Me" needs no yes."""

    references: References = References()
    clinician: Clinician | None = None


class Keep(_Frozen):
    readings: KeepDays = READINGS_KEEP_DAYS
    skin: KeepDays = SKIN_KEEP_DAYS


class CareSettings(_Frozen):
    keep_days: Keep = Keep()
    unit: TempUnit = "C"  # the thermometer's unit when the screen shows none (D6)


class CarePeople(_Frozen):
    v: Literal[1] = 1
    rev: int = Field(default=0, ge=0)
    people: tuple[CarePerson, ...] = Field(default=(), max_length=MAX_PEOPLE)
    settings: CareSettings = CareSettings()
    me: MeCare = MeCare()  # R10 I1: his own nebuliser set-up and bed range

    @model_validator(mode="after")
    def _unique(self) -> CarePeople:
        if len({p.id for p in self.people}) != len(self.people):
            raise ValueError("each person once")
        return self

    def person(self, pid: str) -> CarePerson | None:
        return next((p for p in self.people if p.id == pid), None)

    def clinician(self, who: str) -> Clinician | None:
        """His clinician's bed range for "me" or a person in Care (None: not set, or nobody)."""
        if who == ME:
            return self.me.clinician
        found = self.person(who)
        return found.clinician if found is not None else None


class Reading(_Frozen):
    """One confirmed check of one person (`care_readings`); never skin."""

    id: str = Field(pattern=READING_ID.pattern)
    at: str = Field(min_length=10, max_length=40)
    use: str
    who: str
    tally: dict[str, Any]

    @model_validator(mode="after")
    def _fits(self) -> Reading:
        if self.use not in READING_USES or not is_who(self.who):
            raise ValueError("a care reading of a care check, for me or a person in Care")
        if parse_tally(self.use, self.tally) is None:
            raise ValueError("a tally that fits its check")
        return self


class SkinResult(_Frozen):
    """One skin result (`care_skin`, ADR-77): the eight reaches, the change, the reviewer; mine
    or a person's in Care."""

    id: str = Field(pattern=SKIN_ID.pattern)
    at: str = Field(min_length=10, max_length=40)
    who: str = Field(pattern=SKIN_WHO.pattern)
    tally: dict[str, Any]

    @model_validator(mode="after")
    def _fits(self) -> SkinResult:
        if parse_tally(SKIN_USE, self.tally) is None:
            raise ValueError("a skin tally that fits")
        return self


class Dropped(ValueError):
    """A reading that doesn't fit: nothing is kept (never repaired)."""


def reading_of(use: str, who: str, raw: object, at: str, *, confirmed: object) -> Reading:
    """The stored form of one confirmed reading, else `Dropped` (D4: nothing before Confirm)."""
    found = parse_tally(use, raw) if isinstance(use, str) else None
    if confirmed is not True or found is None or use == SKIN_USE:
        raise Dropped("a confirmed reading of a care check")
    tally = found.model_dump(mode="json")
    try:
        return Reading(id=new_reading_id(), at=at, use=use, who=who, tally=tally)
    except ValueError:
        raise Dropped("a confirmed reading of a care check") from None


def skin_of(who: str, raw: object, at: str) -> SkinResult:
    found = parse_tally(SKIN_USE, raw)
    if found is None:
        raise Dropped("a skin result that fits")
    try:
        return SkinResult(id=new_skin_id(), at=at, who=who, tally=found.model_dump(mode="json"))
    except ValueError:
        raise Dropped("a skin result that fits") from None


__all__ = [
    "BABIES",
    "CONSENT_VERSION",
    "DEFAULT_WHO",
    "KEEP_DAYS_RANGE",
    "MAX_PEOPLE",
    "ME",
    "NAME_MAX",
    "PERSON_ID",
    "READINGS_KEEP_DAYS",
    "READING_USES",
    "SKIN_KEEP_DAYS",
    "SKIN_USE",
    "SKIN_WHO",
    "AgeGroup",
    "CarePeople",
    "CarePerson",
    "CareSettings",
    "Clinician",
    "Dropped",
    "GivenBy",
    "Keep",
    "MaskLook",
    "MeCare",
    "PartSignature",
    "Reading",
    "References",
    "Relation",
    "SkinResult",
    "TempUnit",
    "is_person",
    "is_who",
    "new_person_id",
    "reading_of",
    "skin_of",
]
