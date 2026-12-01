# src/jarvis/meals/ports.py
"""R9 I0 seam S10 (docs/plans/r9-kitchen.md v9.0.1 sections 4.4, 4.5, 7.1; frozen: a change needs
a contract line in docs/plans/r9-integration/I0-SEAMS.md): the ports the builders implement and
I1 wires (`api/r9_wiring.py`). Each is a Protocol; nothing here does I/O.

| Port              | By | In                                 | Over                             |
|-------------------|----|------------------------------------|----------------------------------|
| `StarterDishes`   | A  | `jarvis.meals.dishes`              | `meals/data/starter_dishes.json` |
| `PlateTable`      | A  | `jarvis.meals.plate`               | `meals/data/plate_table.json`    |
| `DishSuggestions` | A  | `jarvis.meals.dishes`              | `DishStore` (the library pages)  |
| `MealLog`         | A  | `jarvis.meals.service`             | `MealStore`, R11's `Nutrition`   |
| `PaidLook`        | A  | `jarvis.meals.ask`                 | R11.1's `jarvis.picture.eyes`    |
| `StockRules`      | B  | `jarvis.helpers.kitchen.stock`     | R11's `Kitchen` (pure)           |
| `StockBrief`      | B  | `jarvis.helpers.kitchen.stock`     | the brief's kitchen line         |
| `ReceiptLines`    | B  | `jarvis.helpers.kitchen.receipts`  | R11's grocery mails              |
| `FoodGroups`      | D  | `jarvis.meals.groups`              | the plate table's groups         |

A port that is not wired is None on `KitchenVisionApp` and its route answers 501 "That isn't
built yet." (`api/kitchen_vision.py`), never a made-up answer.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Literal, Protocol

from jarvis.helpers.kitchen.models import Kitchen, Recipe
from jarvis.meals.models import Dish, DishPage, Fingerprint, Meal

AskKind = Literal["dish", "gasket"]  # D4: the paid check serves a dish and the fridge's seal
NOT_BUILT = "That isn't built yet."


class NotBuilt(RuntimeError):  # noqa: N818 - a plain refusal: the builder's part is not here yet
    """An I0 stub's only answer (its route answers 501), never a made-up result."""

    def __init__(self) -> None:
        super().__init__(NOT_BUILT)


@dataclass(frozen=True)
class StarterDish:
    """One of about 60 common Indian and Kerala dishes (D3, D5): its id, name and aliases, its
    food groups' shares (summing to 1) and a starter recipe in grams per serving."""

    id: str  # `starter:<id>` in a dish's link
    name: str
    aliases: tuple[str, ...] = ()
    groups: Mapping[str, float] = field(default_factory=dict)
    grams: Mapping[str, int] = field(default_factory=dict)  # ingredient -> grams per serving


@dataclass(frozen=True)
class PlateReference:
    """ICMR-NIN's "My Plate for the Day" (D9): each group's share of the plate, and where from."""

    shares: Mapping[str, float]
    source: str  # the publication's own name, year and page
    url: str


@dataclass(frozen=True)
class StockWarnings:
    """Row 176: what is running low (at or below a quarter, or "low" / "out") and what to use
    soon (a best-before day within 2 days); pantry names only."""

    low: tuple[str, ...] = ()
    soon: tuple[str, ...] = ()


@dataclass(frozen=True)
class Proposal:
    """One item line from an authenticated grocery mail (D12): offered unticked for 7 days."""

    name: str
    merchant: str
    day: str  # YYYY-MM-DD


@dataclass(frozen=True)
class PaidPrice:
    """The ₹ card before the paid check (D4): the words, the price and a one-use token."""

    words: str
    rupees: str
    token: str


@dataclass(frozen=True)
class PaidAnswer:
    """At most 3 dish names (a suggestion he confirms), or `jarvis.meals.words.COULDNT_TELL`."""

    names: tuple[str, ...] = ()
    words: str = ""


class StarterDishes(Protocol):
    def all(self) -> Sequence[StarterDish]: ...

    def find(self, name: str) -> StarterDish | None:
        """By name or alias, any case; None for a dish not on the starter list."""
        ...


class PlateTable(Protocol):
    def reference(self) -> PlateReference | None:
        """None until the table is filled (nothing is compared before then)."""
        ...

    def groups_of(self, dish: str) -> Mapping[str, float] | None:
        """A dish's food groups (from the starter list or his recipe); None: ask him."""
        ...


class DishSuggestions(Protocol):
    """The server half of row 241's suggestions: the phone reads the pages once a session and
    votes on the phone (cosine, top 5); a confirmed photo's fingerprint is learned here."""

    async def pages(self, uid: str) -> Sequence[DishPage]: ...

    async def learn(self, uid: str, name: str, print_: Fingerprint, link: str | None) -> Dish: ...

    async def forget(self, uid: str, name: str) -> bool: ...


class MealLog(Protocol):
    async def log(self, uid: str, raw: Mapping[str, Any]) -> Meal:
        """A meal he confirmed: its dishes' rough values from his recipe, the starter's or a
        scanned label, times the portion (always "about"); kept by `MealStore`; a meal cooked
        from a saved recipe takes its ingredients down (`StockRules.deduct`). Raises ValueError
        for a body that isn't a meal."""
        ...


class PaidLook(Protocol):
    async def price(self, uid: str, kind: AskKind) -> PaidPrice:
        """The ₹ card's words and a token; refuses (CantLook) when No-AI is on, the monthly
        limit is reached or no seeing, non-training brain is set (R11.1's rule)."""
        ...

    async def ask(self, uid: str, kind: AskKind, jpeg: bytes, token: str) -> PaidAnswer:
        """One look at one photo he just took, only with the token of the card he saw; the photo
        is held for the call alone and never written to a store, a log or the audit."""
        ...


class StockRules(Protocol):
    def set(self, kitchen: Kitchen, raw: Mapping[str, Any]) -> Kitchen:
        """His change to one item's level, grams or best-before day (a new Kitchen)."""
        ...

    def deduct(self, kitchen: Kitchen, recipe: Recipe, portion: float) -> Kitchen:
        """Cooked from a saved recipe: each matched ingredient goes down by its grams times the
        portion, or one level when the pantry has no amount (a new Kitchen)."""
        ...

    def warnings(self, kitchen: Kitchen, today: date) -> StockWarnings: ...


class StockBrief(Protocol):
    async def line(self, uid: str, day: date) -> str | None:
        """The brief's one kitchen line ("Running low: ...; use soon: ..."), None for nothing."""
        ...


class ReceiptLines(Protocol):
    def item_lines(self, text: str, merchant: str) -> tuple[str, ...]:
        """Item names from one authenticated grocery mail (R11's masking and checks): names
        only, never a price, a card or an address."""
        ...

    async def proposals(self, uid: str) -> Sequence[Proposal]:
        """The last 7 days' unticked item lines; nothing is kept unless he ticks it."""
        ...


class FoodGroups(Protocol):
    def group_of(self, item: str) -> str | None:
        """An item's food group (`jarvis.meals.models.FOOD_GROUPS`), None for "Other"."""
        ...


__all__ = [
    "NOT_BUILT",
    "AskKind",
    "NotBuilt",
    "DishSuggestions",
    "FoodGroups",
    "MealLog",
    "PaidAnswer",
    "PaidLook",
    "PaidPrice",
    "PlateReference",
    "PlateTable",
    "Proposal",
    "ReceiptLines",
    "StarterDish",
    "StarterDishes",
    "StockBrief",
    "StockRules",
    "StockWarnings",
]
