# src/jarvis/meals/products.py
"""R9 I0 stub, builder B's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.5, D6, row 242):
the label's server rules for a product he confirmed, before `ProductStore.put` keeps it: the FSSAI
table's rows, per 100 g (or ml) and per serve never swapped (per serve = per 100 x serve / 100,
within rounding), kJ to kcal (`KJ_PER_KCAL`), g and mg kept apart (sodium and cholesterol in mg),
and a barcode of digits only. Offline: no product database is asked (Open Food Facts stays off).

I0: `checked` raises `NotBuilt`; `ProductStore` keeps what the `Product` model allows until B's
rules are wired (I1).
"""

from __future__ import annotations

from jarvis.meals.models import Product
from jarvis.meals.ports import NotBuilt

KJ_PER_KCAL = 4.184


def checked(product: Product) -> Product:
    """The product with its columns made consistent, or ValueError naming the field."""
    raise NotBuilt()


__all__ = ["KJ_PER_KCAL", "checked"]
