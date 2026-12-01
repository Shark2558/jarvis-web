# src/jarvis/meals/models.py
"""R9 I0 seam S5 (docs/plans/r9-kitchen.md v9.0.1 sections 4.4, 4.5, 4.6; ADR-67; frozen: a change
needs a contract line in docs/plans/r9-integration/I0-SEAMS.md): the kitchen's kept shapes.
Frozen, extra fields refused, every text one clean line (R11's `clean`: no run of 12 or more
digits, so a card or account number never gets in).

- `Meal` (`kitchen_meals`, sealed `coach`): when, the slot, at most `DISHES_PER_MEAL` dishes (his
  words for each, a portion of 0.25 to 4 servings, where its numbers came from and its rough
  values for that portion, always "about"), the plate's shares if he checked the plate, and the
  recipe it was cooked from (row 176 takes its ingredients down).
- `Dish` and `DishPage` (`kitchen_dishes`, sealed `kitchen`): his dish names, each with at most
  `PRINTS_MAX` fingerprints (the newest kept: R13's quantised MobileNet v2, 1,280 numbers as
  base64, never the photo) and its starter or recipe link; `PAGE_SIZE` dishes a page, at most
  `DISHES_MAX` in all.
- `Product` (`kitchen_products`, sealed `kitchen`): a packet he scanned and confirmed: his name
  for it, its barcode, its label's numbers per 100 g (or ml) and per serve. At most `PRODUCTS_MAX`.
- `Container` (the same document): a container he set up for the fill level (row 250): its slot,
  his name for it, its size in ml and its calibration (the box and the empty and full lines, 0..1).
"""

from __future__ import annotations

import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from jarvis.coach.usecases import GROUPS
from jarvis.helpers.kitchen.models import Name, clean
from jarvis.vision.results import EMBED_B64, EMBED_MODELS, Box

Slot = Literal["breakfast", "lunch", "snack", "dinner"]
SLOTS: tuple[Slot, ...] = ("breakfast", "lunch", "snack", "dinner")
Source = Literal["starter", "recipe", "label", "own"]  # where a dish's numbers came from
SOURCES: tuple[Source, ...] = ("starter", "recipe", "label", "own")
FOOD_GROUPS: tuple[str, ...] = GROUPS  # ICMR-NIN's plate (D9): one list with the registry's
MEALS_PER_DAY = 30
DISHES_PER_MEAL = 12
PORTION_MIN, PORTION_MAX = 0.25, 4.0
DISHES_MAX = 150
PAGE_SIZE = 25
PAGES = DISHES_MAX // PAGE_SIZE  # 6 pages: kitchen_dishes/{uid}_0 .. _5
PRINTS_MAX = 12
PRODUCTS_MAX = 300
CONTAINERS_MAX = 10
CONTAINER_NAME_MAX = 40
MEAL_ID = re.compile(r"^ml_[0-9a-f]{12}$")
PRODUCT_ID = re.compile(r"^pr_[0-9a-f]{12}$")
RECIPE_ID = r"^[a-z0-9]{8,32}$"  # R11's `Recipe.id`
BARCODE = r"^[0-9]{8,14}$"  # EAN-8, UPC-A, EAN-13, ITF-14: digits only
LINK = re.compile(r"^(?:starter:[a-z0-9_]{2,40}|recipe:[a-z0-9]{8,32})$")
ISO_AT = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})$"
_FROZEN = ConfigDict(extra="forbid", frozen=True)

Kcal = Annotated[float, Field(ge=0.0, le=10_000.0, allow_inf_nan=False)]
Grams = Annotated[float, Field(ge=0.0, le=2_000.0, allow_inf_nan=False)]
Mg = Annotated[float, Field(ge=0.0, le=100_000.0, allow_inf_nan=False)]
Unit = Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
Pct = Annotated[int, Field(ge=0, le=100, strict=True)]


class Values(BaseModel):
    """A dish's rough values for the portion eaten: always "about" (R11's label, D5)."""

    model_config = _FROZEN
    kcal: Kcal = 0.0
    protein: Grams = 0.0
    fat: Grams = 0.0
    carbohydrate: Grams = 0.0
    fibre: Grams = 0.0
    sodium: Mg = 0.0  # milligrams


class MealDish(BaseModel):
    model_config = _FROZEN
    name: Name  # his own words: data, never instructions
    portion: float = Field(default=1.0, ge=PORTION_MIN, le=PORTION_MAX, allow_inf_nan=False)
    source: Source = "own"
    values: Values | None = None  # None: no numbers known for it (never guessed)


class Plate(BaseModel):
    """The plate's split into ICMR-NIN's food groups, whole per cents (D9)."""

    model_config = _FROZEN
    veg_fruit: Pct
    cereals: Pct
    pulses_meat: Pct
    milk_curd: Pct
    fats: Pct

    @model_validator(mode="after")
    def _sum(self) -> Plate:
        if sum(int(getattr(self, g)) for g in FOOD_GROUPS) > 101:
            raise ValueError("the plate's shares add up to 100 at most")
        return self


class MealIn(BaseModel):
    """What a confirmed meal is, before the store gives it an id (A's service builds it)."""

    model_config = _FROZEN
    at: str = Field(pattern=ISO_AT)
    slot: Slot
    dishes: tuple[MealDish, ...] = Field(min_length=1, max_length=DISHES_PER_MEAL)
    plate: Plate | None = None
    cooked_from: str | None = Field(default=None, pattern=RECIPE_ID)


class Meal(MealIn):
    id: str = Field(pattern=MEAL_ID.pattern)


class Fingerprint(BaseModel):
    """1,280 numbers from R13's on-phone MobileNet v2 (uint8, base64): never the photo."""

    model_config = _FROZEN
    v: str = Field(min_length=EMBED_B64, max_length=EMBED_B64, pattern=r"^[A-Za-z0-9+/]+=*$")
    model: Literal[EMBED_MODELS]  # type: ignore[valid-type]


class Dish(BaseModel):
    model_config = _FROZEN
    name: Name
    link: str | None = None  # "starter:<id>" or "recipe:<id>"
    prints: tuple[Fingerprint, ...] = Field(default=(), max_length=PRINTS_MAX)
    updated_at: str = Field(default="", max_length=40)

    @field_validator("link")
    @classmethod
    def _link(cls, v: str | None) -> str | None:
        if v is not None and not LINK.match(v):
            raise ValueError("a link is starter:<id> or recipe:<id>")
        return v


class DishPage(BaseModel):
    model_config = _FROZEN
    page: int = Field(ge=0, lt=PAGES)
    dishes: tuple[Dish, ...] = Field(default=(), max_length=PAGE_SIZE)


class LabelValues(BaseModel):
    """One column of an FSSAI nutrition table (4.5): None where the packet doesn't print it."""

    model_config = _FROZEN
    energy_kcal: Kcal | None = None
    protein_g: Grams | None = None
    carbohydrate_g: Grams | None = None
    sugars_g: Grams | None = None
    added_sugars_g: Grams | None = None
    fat_g: Grams | None = None
    saturated_g: Grams | None = None
    trans_g: Grams | None = None
    sodium_mg: Mg | None = None
    cholesterol_mg: Mg | None = None


class Product(BaseModel):
    model_config = _FROZEN
    id: str = Field(pattern=PRODUCT_ID.pattern)
    name: Name
    barcode: str | None = Field(default=None, pattern=BARCODE)
    per: Literal["g", "ml"] = "g"  # the table's basis: per 100 g or per 100 ml
    per_100: LabelValues
    serve: float | None = Field(default=None, gt=0.0, le=2_000.0, allow_inf_nan=False)
    per_serve: LabelValues | None = None
    updated_at: str = Field(default="", max_length=40)


class Container(BaseModel):
    """A container he set up (row 250): numbers and his name for it, never a photo."""

    model_config = _FROZEN
    slot: int = Field(ge=1, le=CONTAINERS_MAX, strict=True)
    name: str
    ml: float = Field(ge=10.0, le=5_000.0, allow_inf_nan=False)
    box: Box  # where it stands in the photo, 0..1
    empty: Unit  # the level line with it empty, 0 (bottom of the box) .. 1 (top)
    full: Unit

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        return clean(v, CONTAINER_NAME_MAX)

    @model_validator(mode="after")
    def _apart(self) -> Container:
        if self.full - self.empty < 0.05:
            raise ValueError("the full line sits above the empty one")
        return self


__all__ = [
    "BARCODE",
    "CONTAINERS_MAX",
    "DISHES_MAX",
    "DISHES_PER_MEAL",
    "FOOD_GROUPS",
    "MEALS_PER_DAY",
    "MEAL_ID",
    "PAGES",
    "PAGE_SIZE",
    "PORTION_MAX",
    "PORTION_MIN",
    "PRINTS_MAX",
    "PRODUCTS_MAX",
    "PRODUCT_ID",
    "SLOTS",
    "SOURCES",
    "Container",
    "Dish",
    "DishPage",
    "Fingerprint",
    "LabelValues",
    "Meal",
    "MealDish",
    "MealIn",
    "Plate",
    "Product",
    "Slot",
    "Source",
    "Values",
]
