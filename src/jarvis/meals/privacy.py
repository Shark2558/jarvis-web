# src/jarvis/meals/privacy.py
"""R9 I0 seam S8 (docs/plans/r9-kitchen.md v9.0.1 sections 6.2, 6.3; ADR-67): Privacy's three R9
rows. I1 registers them where the dashboard's sources are listed (`r9_wiring.r9_privacy_sources`).

- `kitchen_meals`     "Meals you logged" (section "Health and fitness", beside the coaches' rows:
                      meals are health data, sealed under `coach`): count, export as JSON, delete
                      with the passkey; kept `keep_days` (90 by default).
- `kitchen_dishes`    "Dishes JARVIS learned" (section "Helpers", beside R11's kitchen rows): his
                      dish names and how many fingerprints each holds; export, delete all with the
                      passkey (one dish: Camera -> Kitchen, or `DELETE /v1/kitchen/dishes/{name}`).
- `kitchen_products`  "Products you scanned" (section "Helpers"): his scanned packets' label
                      numbers and the containers he set up for the fill level; export, delete.

Each row says what is never kept: a picture (photos are looked at on the phone and let go; the
paid check's one photo is never stored), and that a fingerprint is numbers, not a picture.
Without a keyring each row shows nothing kept (nothing can be).
"""

from __future__ import annotations

from typing import Any

from jarvis.coach.privacy import SECTION as HEALTH
from jarvis.helpers.kinds import PRIVACY_SECTION as HELPERS
from jarvis.meals.store import DishStore, MealStore, ProductStore
from jarvis.privacy.sources import OURS_ENC, CallbackSource, Look, Spec

MEALS_ID, DISHES_ID, PRODUCTS_ID = "kitchen_meals", "kitchen_dishes", "kitchen_products"
ROW_IDS: tuple[str, ...] = (MEALS_ID, DISHES_ID, PRODUCTS_ID)
OFF_NOTE = "Off: JARVIS has no token key, so nothing is kept."
NO_PICTURE = "Never kept: a photo. Photos are looked at on your phone and let go."
MEALS_WHAT = (
    "Each meal you confirmed: when, breakfast, lunch, snack or dinner, the dishes in your own "
    "words with their portions and rough nutrition, the plate's food-group split if you checked "
    "it, and the recipe it was cooked from."
)
DISHES_WHAT = (
    "The dishes JARVIS learned from your confirmed meal photos: each name and its fingerprints "
    "(numbers made from a photo on your phone, at most 12 a dish), so it can suggest them."
)
PRODUCTS_WHAT = (
    "The packets you scanned and confirmed (your name for each, its barcode and its label's "
    "numbers) and the containers you set up for the fill level (their sizes and lines)."
)
DISHES_NOTE = NO_PICTURE + " A fingerprint is numbers, not a picture: it can't show the photo."


def meals_row(store: MealStore) -> CallbackSource:
    async def look(uid: str) -> Look:
        if not store.sealed:
            return Look(0, deletable=False, note=OFF_NOTE)
        count = await store.count(uid)
        return Look(count, [count], deletable=count > 0)

    async def export(uid: str) -> dict[str, Any]:
        return await store.export(uid)

    spec = Spec(
        MEALS_ID,
        HEALTH,
        "Meals you logged",
        MEALS_WHAT,
        "meals",
        f"{store.keep_days} days",
        OURS_ENC,
        encrypted_by_jarvis=True,
        delete="passkey",
        note=NO_PICTURE + " The paid dish check's photo is never stored.",
    )
    return CallbackSource(spec, look, export, store.delete_all)


def dishes_row(store: DishStore) -> CallbackSource:
    async def look(uid: str) -> Look:
        if not store.sealed:
            return Look(0, deletable=False, note=OFF_NOTE)
        dishes, prints = await store.count(uid)
        return Look(dishes, [dishes, prints], deletable=dishes > 0)

    async def export(uid: str) -> dict[str, Any]:
        return await store.export(uid)

    spec = Spec(
        DISHES_ID,
        HELPERS,
        "Dishes JARVIS learned",
        DISHES_WHAT,
        "dishes",
        "Until you delete them.",
        OURS_ENC,
        encrypted_by_jarvis=True,
        delete="passkey",
        note=DISHES_NOTE,
    )
    return CallbackSource(spec, look, export, store.delete_all)


def products_row(store: ProductStore) -> CallbackSource:
    async def look(uid: str) -> Look:
        if not store.sealed:
            return Look(0, deletable=False, note=OFF_NOTE)
        products, containers = await store.count(uid)
        return Look(products, [products, containers], deletable=bool(products or containers))

    async def export(uid: str) -> dict[str, Any]:
        return await store.export(uid)

    spec = Spec(
        PRODUCTS_ID,
        HELPERS,
        "Products you scanned",
        PRODUCTS_WHAT,
        "products",
        "Until you delete them.",
        OURS_ENC,
        encrypted_by_jarvis=True,
        delete="confirm",
        note=NO_PICTURE,
    )
    return CallbackSource(spec, look, export, store.delete_all)


def meals_privacy(
    meals: MealStore, dishes: DishStore, products: ProductStore
) -> tuple[CallbackSource, ...]:
    """The three rows, in the dashboard's order."""
    return (meals_row(meals), dishes_row(dishes), products_row(products))


__all__ = [
    "DISHES_ID",
    "MEALS_ID",
    "PRODUCTS_ID",
    "ROW_IDS",
    "dishes_row",
    "meals_privacy",
    "meals_row",
    "products_row",
]
