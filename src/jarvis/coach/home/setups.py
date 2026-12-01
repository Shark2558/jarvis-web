# src/jarvis/coach/home/setups.py
"""R9.1 I0 seam S5 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.5, D3, D5; the model frozen: a
change needs a contract line in docs/plans/r9-1-integration/I0-SEAMS.md): the kitchen set-ups he
marks once on the laptop's own page, kept ON THE LAPTOP only.

    /data/kitchen_setups.json   (mode 0600, like the camera check's login book)
        Setups {v, rev, frame, boxes <= 5, prep <= 1, pots <= 3, jars <= 3}

Each region is a box in 0..1 of the frame and its reference NUMBERS (mean Lab, grey spread, edge
strength and an 8-bin direction histogram), measured on the still he marked: never pixels, never
the still (that one lives in memory on the page only and is never written). A tiffin `box` has
its outline, up to 8 compartments and 4 spots beside it (taken empty and open) and up to 6 clips
(a shut and an open reference each); `prep` up to 8 spots; a `pot` its rim box (with the pot on
the burner), the pot's box and an optional lid-on reference; a `jar` its box and his three marks
(bottom, the batter's level when he marked it, top; image y, 0 at the top).

- `Setups.counts()` is all the cloud ever sees (the heartbeat's `SetupCount`s: kind, slot, how
  many parts, D5's too-small parts under 24 x 24 pixels of the frame they were marked on).
- `Setups.for_part(part)` is the runtime's `setup_of` (`jarvis.coach.home.runtime`): the set-up a
  kitchen session's coach reads, as plain data, or None when that slot is not set up.
- `SetupStore` (builder F): the 0600 file, loaded and saved whole; `forget()` deletes it
  (Privacy's "Forget": a newer `CoachState.forget_rev`). I0: the final API, "not built yet".

Kit-safe: the standard library and Pydantic only.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from jarvis.coach.home import NOT_BUILT
from jarvis.home.ports import (
    MAX_BESIDE,
    MAX_CLIPS,
    MAX_COMPARTMENTS,
    MAX_PREP_SPOTS,
    KitchenPart,
    SetupCount,
)

SETUPS_FILE = "kitchen_setups.json"
MIN_PX = 24  # D5: a part smaller than this in the picture is refused at set-up ("too small")
MAX_BOXES, MAX_POTS, MAX_JARS = 5, 3, 3
FRAME = (640, 360)  # the sub-stream's size (D5), unless the still was another
USE_KIND: dict[str, str] = {
    "tiffin": "box",
    "latch": "box",
    "prep": "prep",
    "boil-over": "pot",
    "cook-steps": "pot",
    "batter": "jar",
}
Unit = Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
Slot = Annotated[int, Field(ge=1, le=MAX_BOXES, strict=True)]


class NotBuilt(RuntimeError):
    """Builder F's part of this seam is not built yet (the store)."""

    def __init__(self) -> None:
        super().__init__(NOT_BUILT)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Box(_Strict):
    """A region: x, y, width, height in 0..1 of the frame."""

    x: Unit
    y: Unit
    w: Unit
    h: Unit

    @model_validator(mode="after")
    def _inside(self) -> Box:
        if self.w <= 0 or self.h <= 0 or self.x + self.w > 1.0001 or self.y + self.h > 1.0001:
            raise ValueError("a region is inside the frame and not empty")
        return self

    def small(self, frame: tuple[int, int]) -> bool:
        """D5: under 24 x 24 pixels of the frame it was marked on."""
        return self.w * frame[0] < MIN_PX or self.h * frame[1] < MIN_PX

    def as_tuple(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)


class Ref(_Strict):
    """Reference numbers measured on his still (never pixels)."""

    lab: tuple[
        Annotated[float, Field(ge=0.0, le=100.0, allow_inf_nan=False)],
        Annotated[float, Field(ge=-128.0, le=127.0, allow_inf_nan=False)],
        Annotated[float, Field(ge=-128.0, le=127.0, allow_inf_nan=False)],
    ]
    spread: Annotated[float, Field(ge=0.0, le=128.0, allow_inf_nan=False)] = 0.0
    strength: Annotated[float, Field(ge=0.0, le=1_000.0, allow_inf_nan=False)] = 0.0
    hist: tuple[Unit, ...] = Field(default=(), max_length=8)  # the edges' 8 directions, or none

    @model_validator(mode="after")
    def _bins(self) -> Ref:
        if len(self.hist) not in (0, 8):
            raise ValueError("an edge histogram has 8 bins")
        return self


class Part(_Strict):
    """A compartment, a spot beside the box, a prep spot or a rim: its box and its empty look."""

    box: Box
    empty: Ref | None = None


class Clip(_Strict):
    box: Box
    shut: Ref
    open: Ref | None = None  # taken on a second still, with the clips open


class BoxSetup(_Strict):
    kind: Literal["box"] = "box"
    slot: Slot
    outline: Part  # the box on its counter spot (its reference: the box there, empty and open)
    compartments: tuple[Part, ...] = Field(default=(), max_length=MAX_COMPARTMENTS)
    beside: tuple[Part, ...] = Field(default=(), max_length=MAX_BESIDE)
    clips: tuple[Clip, ...] = Field(default=(), max_length=MAX_CLIPS)


class PrepSetup(_Strict):
    kind: Literal["prep"] = "prep"
    slot: Annotated[int, Field(ge=1, le=1, strict=True)] = 1
    spots: tuple[Part, ...] = Field(default=(), max_length=MAX_PREP_SPOTS)


class PotSetup(_Strict):
    kind: Literal["pot"] = "pot"
    slot: Annotated[int, Field(ge=1, le=MAX_POTS, strict=True)]
    rim: Part
    pot: Box | None = None  # the pot's whole box (cooking steps: its colour and motion)
    lid: Ref | None = None  # the rim band with the lid on ("Lid on: I can't see inside the pot.")


class JarSetup(_Strict):
    kind: Literal["jar"] = "jar"
    slot: Annotated[int, Field(ge=1, le=MAX_JARS, strict=True)]
    box: Box
    bottom: Unit  # image y of the jar's bottom (larger y is lower)
    level: Unit  # the batter's level when he marked it
    top: Unit  # the jar's top

    @model_validator(mode="after")
    def _marks(self) -> JarSetup:
        if not self.top < self.bottom or not self.top <= self.level <= self.bottom:
            raise ValueError("the top is above the level, the level above the bottom")
        return self


AnySetup = BoxSetup | PrepSetup | PotSetup | JarSetup


def _parts(s: AnySetup) -> list[Box]:
    if isinstance(s, BoxSetup):
        regions = [s.outline, *s.compartments, *s.beside]
        return [p.box for p in regions] + [c.box for c in s.clips]
    if isinstance(s, PrepSetup):
        return [p.box for p in s.spots]
    if isinstance(s, PotSetup):
        return [s.rim.box, *([s.pot] if s.pot else [])]
    return [s.box]


class Setups(_Strict):
    v: Literal[1] = 1
    rev: Annotated[int, Field(ge=0)] = 0
    frame: tuple[Annotated[int, Field(ge=16, le=8192)], Annotated[int, Field(ge=16, le=8192)]] = (
        FRAME
    )
    boxes: tuple[BoxSetup, ...] = Field(default=(), max_length=MAX_BOXES)
    prep: tuple[PrepSetup, ...] = Field(default=(), max_length=1)
    pots: tuple[PotSetup, ...] = Field(default=(), max_length=MAX_POTS)
    jars: tuple[JarSetup, ...] = Field(default=(), max_length=MAX_JARS)

    @model_validator(mode="after")
    def _once(self) -> Setups:
        for group in (self.boxes, self.prep, self.pots, self.jars):
            if len({s.slot for s in group}) != len(group):
                raise ValueError("each slot once")
        return self

    def all(self) -> tuple[AnySetup, ...]:
        return (*self.boxes, *self.prep, *self.pots, *self.jars)

    def slot(self, kind: str, slot: int) -> AnySetup | None:
        return next((s for s in self.all() if s.kind == kind and s.slot == slot), None)

    def counts(self) -> tuple[SetupCount, ...]:
        """The heartbeat's summary: kinds, slots and counts, never a box or a reference."""
        out = []
        for s in self.all():
            small = sum(b.small(self.frame) for b in _parts(s))
            if isinstance(s, BoxSetup):
                count = SetupCount(
                    kind="box",
                    slot=s.slot,
                    parts=len(s.compartments),
                    beside=len(s.beside),
                    clips=len(s.clips),
                    small=small,
                )
            elif isinstance(s, PrepSetup):
                count = SetupCount(kind="prep", slot=s.slot, parts=len(s.spots), small=small)
            elif isinstance(s, PotSetup):
                lid = s.lid is not None
                count = SetupCount(kind="pot", slot=s.slot, parts=1, small=small, lid=lid)
            else:
                count = SetupCount(kind="jar", slot=s.slot, parts=1, small=small)
            out.append(count)
        return tuple(out)

    def for_part(self, part: KitchenPart) -> dict[str, Any] | None:
        """The runtime's `setup_of`: the set-up this session's coach reads (plain data), or None
        when its slot is not set up."""
        found = self.slot(USE_KIND[part.use], part.slot)
        return None if found is None else {**found.model_dump(mode="json"), "frame": self.frame}


class SetupStore:
    """Builder F: `/data/kitchen_setups.json` (mode 0600), read and written whole, never a
    picture. I0: the final API; every method says "not built yet" (`NotBuilt`)."""

    def __init__(self, data_dir: Path) -> None:
        self.path = data_dir / SETUPS_FILE

    def load(self) -> Setups:
        """The saved set-ups (an empty `Setups()` when there is no file)."""
        raise NotBuilt

    def save(self, setups: Setups) -> Setups:
        """Saved whole as `rev + 1` (mode 0600, written to a temporary file, then renamed)."""
        raise NotBuilt

    def forget(self) -> None:
        """Privacy's "Forget": the file is deleted."""
        raise NotBuilt

    def counts(self) -> tuple[SetupCount, ...]:
        """`load().counts()`, for the heartbeat."""
        raise NotBuilt

    def for_part(self, part: KitchenPart) -> dict[str, Any] | None:
        """`load().for_part(part)`, for the runtime's `setup_of`."""
        raise NotBuilt


__all__ = [
    "FRAME",
    "MIN_PX",
    "SETUPS_FILE",
    "USE_KIND",
    "AnySetup",
    "Box",
    "BoxSetup",
    "Clip",
    "JarSetup",
    "NotBuilt",
    "Part",
    "PotSetup",
    "PrepSetup",
    "Ref",
    "SetupStore",
    "Setups",
]
