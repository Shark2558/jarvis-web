# src/jarvis/coach/kitchen/models.py
"""R9.1 I0 seam S8 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.6, 4.8, D6, D9, D10, D12; frozen:
a change needs a contract line in docs/plans/r9-1-integration/I0-SEAMS.md): what the cloud keeps
for the kitchen camera, in one sealed document per owner (`store.py`).

- `TiffinList` (up to `LISTS_MAX`): a list number 1..5 tied to a box slot 1..5, up to `ITEMS_MAX`
  items, each a name from `FIXED_ITEMS` or his own words (<= 40 characters: data, never
  instructions) in ONE compartment 1..8 or ONE spot beside the box 1..4.
- `PrepPlan` (up to `PLANS_MAX`): a saved recipe's id and, for its first 8 ingredients in order,
  the prep spot 1..8 that holds each (0: none, he ticks it), with the COCO labels `objects` may
  find inside those spots (builder G works them out from the ingredient names when he saves).
- `StepTag` (up to `TAGS_MAX`): a saved recipe's id and one camera event per step (`STEP_EVENTS`).
- `Session` (one per coach): his running session: the coach, its slot, a list or a recipe, the
  batter's target, when it started and when it ends (D6's lengths; builder H's `sessions.py`).
- `part_of(session, doc)`: the session as the laptop sees it (`KitchenPart`): numbers and fixed
  labels only, never a word of his (D10: the laptop checks "holds something", not what it is).
"""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from jarvis.home.ports import (
    MAX_BESIDE,
    MAX_COMPARTMENTS,
    MAX_PREP_SPOTS,
    MAX_SLOT,
    MAX_STEPS,
    KitchenObject,
    KitchenPart,
    KitchenThing,
    KitchenUse,
    StepEvent,
)

LISTS_MAX = 5
ITEMS_MAX = 12
PLANS_MAX = 50
TAGS_MAX = 50
SESSIONS_MAX = 6
WORDS_MAX = 40
BATTER_EVERY_S = 300  # D9: the batter is checked every 5 minutes, the stream closed between
BATTER_TARGET = (50, 200)  # his rise target, % (100: doubled)
FIXED_ITEMS: tuple[str, ...] = (
    *("rice", "chapati", "dal", "sabzi", "curry", "curd", "salad", "fruit", "sweet", "snack"),
    *("pickle", "spoon", "fork", "water bottle", "napkin"),
)
# the fixed items `objects` can see beside the box (fruit: any of three); the rest by fill only
ITEM_OBJECTS: dict[str, tuple[KitchenObject, ...]] = {
    "spoon": ("spoon",),
    "fork": ("fork",),
    "water bottle": ("bottle",),
    "fruit": ("banana", "apple", "orange"),
}
PREP_OBJECTS: tuple[str, ...] = ("banana", "apple", "orange", "broccoli", "carrot")
RECIPE_ID = r"^[a-z0-9]{8,32}$"  # R11's saved recipe ids (`helpers.kitchen.models.Recipe`)
Words = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=WORDS_MAX, pattern=r"^[^<>\x00-\x1f]+$"
    ),
]
RecipeId = Annotated[str, StringConstraints(pattern=RECIPE_ID)]
Slot = Annotated[int, Field(ge=1, le=MAX_SLOT, strict=True)]
ListNo = Annotated[int, Field(ge=1, le=LISTS_MAX, strict=True)]
Epoch = Annotated[float, Field(ge=0, le=4_102_444_800.0, allow_inf_nan=False)]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Item(_Strict):
    name: Words
    compartment: Annotated[int, Field(ge=1, le=MAX_COMPARTMENTS, strict=True)] | None = None
    beside: Annotated[int, Field(ge=1, le=MAX_BESIDE, strict=True)] | None = None

    @model_validator(mode="after")
    def _one_place(self) -> Item:
        if (self.compartment is None) == (self.beside is None):
            raise ValueError("an item is in one compartment or one spot beside the box")
        return self

    @property
    def fixed(self) -> bool:
        return self.name.casefold() in FIXED_ITEMS


class TiffinList(_Strict):
    n: ListNo
    box: Slot  # the box slot he set up on the laptop
    label: Words | None = None  # his name for the list ("School tiffin")
    items: tuple[Item, ...] = Field(default=(), max_length=ITEMS_MAX)


class PrepPlan(_Strict):
    recipe: RecipeId
    spots: tuple[Annotated[int, Field(ge=0, le=MAX_PREP_SPOTS, strict=True)], ...] = Field(
        default=(), max_length=MAX_PREP_SPOTS
    )
    things: tuple[KitchenThing, ...] = Field(default=(), max_length=MAX_PREP_SPOTS)


class StepTag(_Strict):
    recipe: RecipeId
    events: tuple[StepEvent, ...] = Field(min_length=1, max_length=MAX_STEPS)


class Session(_Strict):
    use: KitchenUse
    slot: Slot
    started: Epoch
    until: Epoch
    list_no: ListNo | None = None  # tiffin: his list
    recipe: RecipeId | None = None  # prep, cook-steps: his saved recipe
    target: Annotated[int, Field(ge=BATTER_TARGET[0], le=BATTER_TARGET[1], strict=True)] = 100

    @model_validator(mode="after")
    def _ends(self) -> Session:
        if self.until <= self.started:
            raise ValueError("a session ends after it starts")
        if self.use == "tiffin" and self.list_no is None:
            raise ValueError("a tiffin check names his list")
        if self.use in ("prep", "cook-steps") and self.recipe is None:
            raise ValueError("this coach names a saved recipe")
        return self


def _unique(items: Any, key: str, what: str) -> None:
    keys = [getattr(i, key) for i in items]
    if len(set(keys)) != len(keys):
        raise ValueError(f"each {what} once")


class KitchenCamera(_Strict):
    """The one sealed document: his lists, plans and tags, and the running sessions."""

    v: int = 1
    rev: Annotated[int, Field(ge=0)] = 0
    lists: tuple[TiffinList, ...] = Field(default=(), max_length=LISTS_MAX)
    plans: tuple[PrepPlan, ...] = Field(default=(), max_length=PLANS_MAX)
    tags: tuple[StepTag, ...] = Field(default=(), max_length=TAGS_MAX)
    sessions: tuple[Session, ...] = Field(default=(), max_length=SESSIONS_MAX)
    # R9.1 I1 (contract line, S8): Privacy's last "Forget" of the laptop's set-ups, centiseconds
    # since 1970 (so it only grows, even after this document is deleted); 0: never
    forget_rev: Annotated[int, Field(ge=0, le=10**12, strict=True)] = 0

    @model_validator(mode="after")
    def _once(self) -> KitchenCamera:
        _unique(self.lists, "n", "list")
        _unique(self.plans, "recipe", "recipe's plan")
        _unique(self.tags, "recipe", "recipe's steps")
        _unique(self.sessions, "use", "coach's session")
        return self

    def list_n(self, n: int | None) -> TiffinList | None:
        return next((t for t in self.lists if t.n == n), None)

    def plan(self, recipe: str | None) -> PrepPlan | None:
        return next((p for p in self.plans if p.recipe == recipe), None)

    def tag(self, recipe: str | None) -> StepTag | None:
        return next((t for t in self.tags if t.recipe == recipe), None)


def _things(items: tuple[Item, ...]) -> tuple[KitchenThing, ...]:
    out: list[KitchenThing] = []
    for item in items:
        labels = ITEM_OBJECTS.get(item.name.casefold(), ())
        if item.beside is not None:
            out += [KitchenThing(spot=item.beside, label=label) for label in labels]
    return tuple(out[:MAX_PREP_SPOTS])


def part_of(session: Session, doc: KitchenCamera) -> KitchenPart:
    """The session as the laptop sees it: numbers and fixed labels, never his words."""
    base: dict[str, Any] = {"use": session.use, "slot": session.slot, "until": session.until}
    if session.use == "tiffin":
        items = t.items if (t := doc.list_n(session.list_no)) is not None else ()
        base |= {
            "compartments": tuple(sorted({i.compartment for i in items if i.compartment})),
            "beside": tuple(sorted({i.beside for i in items if i.beside})),
            "things": _things(items),
            "once": True,
        }
    elif session.use == "latch":
        base["once"] = True
    elif session.use == "prep" and (plan := doc.plan(session.recipe)) is not None:
        base |= {"spots": tuple(sorted({s for s in plan.spots if s})), "things": plan.things}
    elif session.use == "cook-steps" and (tag := doc.tag(session.recipe)) is not None:
        base["steps"] = tag.events
    elif session.use == "batter":
        base |= {"every_s": BATTER_EVERY_S, "target": session.target}
    return KitchenPart(**base)


__all__ = [
    "BATTER_EVERY_S",
    "BATTER_TARGET",
    "FIXED_ITEMS",
    "ITEMS_MAX",
    "ITEM_OBJECTS",
    "LISTS_MAX",
    "PLANS_MAX",
    "PREP_OBJECTS",
    "RECIPE_ID",
    "SESSIONS_MAX",
    "TAGS_MAX",
    "Item",
    "KitchenCamera",
    "PrepPlan",
    "Session",
    "StepTag",
    "TiffinList",
    "part_of",
]
