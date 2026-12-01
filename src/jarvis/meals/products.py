# src/jarvis/meals/products.py
"""R9 builder B (docs/plans/r9-kitchen.md v9.0.1 section 4.5, D6, row 242): the label's server
rules for a product he confirmed, before `ProductStore.put` keeps it. The phone's reader
(`console-coach-label.js`) already converts kJ and mg; these rules hold whatever reaches the
server (his corrections included) to what a printed FSSAI table can say:

- **Never swapped:** per serve must be per 100 g (or ml) x serve / 100, within the table's own
  rounding (6 %, or 2 kcal, 0.6 g, 5 mg); two columns read the other way round are refused as
  "swapped", never quietly turned round. A per-serve column needs the serve size.
- **Made consistent:** with the serve size known, a value printed in one column only is worked
  out for the other (rounded to 0.1), so the kept product has both columns whole.
- **kJ is not kcal:** more than 900 kcal in 100 g (pure fat) can't be (kcal, not kJ).
- **g and mg kept apart:** a g row can't hold more than 100 g in 100 g; protein,
  carbohydrate and fat together at most 100 g; sugars within carbohydrate, added sugars within
  sugars, saturated and trans fat within fat; sodium at most 40,000 mg in 100 g (table salt is
  about 39,300) and cholesterol at most 3,000 mg.
- **The barcode:** digits only (the model's rule), and an EAN-8, UPC-A, EAN-13 or ITF-14 must
  hold its GS1 check digit (a misread code is refused, never kept).

Offline: no product database is asked (Open Food Facts stays off, D6). `CheckedProductStore` is
`ProductStore` with these rules before every `put` (I1 builds it in place of the plain store).

R9 review (G76): a refusal is shown on his screen (the route's 422), so it is said in plain words:
the row's printed name and its column ("Sodium per 100 g"), what is wrong, and what to do ("Check
the number and its unit on the pack."). Never a field key, a unit's abbreviation as a question
("was it mg?": the kitchen's not-medical scan refuses it) or a library's words; a shape the model
refuses is said the same way (`said`). tests/test_r8_not_medical.py scans every refusal.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Final

from pydantic import ValidationError

from jarvis.meals.models import LabelValues, Product
from jarvis.meals.store import ProductStore

KJ_PER_KCAL = 4.184
KCAL_100_MAX = 900.0  # 9 kcal a gram of fat: nothing in 100 g holds more
G_100_MAX = 100.0
SUM_SLACK = 2.0  # printed values are rounded
SODIUM_100_MAX = 40_000.0
CHOLESTEROL_100_MAX = 3_000.0
REL = 0.06
SLACK: Final[Mapping[str, float]] = {"kcal": 2.0, "g": 0.6, "mg": 5.0}
GS1_LENGTHS = frozenset({8, 12, 13, 14})
PROBE_ID = "pr_000000000000"  # only to check a product the store has not named yet
FIELDS: tuple[str, ...] = tuple(LabelValues.model_fields)
_MASS_PARTS = (("sugars_g", "carbohydrate_g"), ("added_sugars_g", "sugars_g"))
# the words a refusal says (R9 review, G76): each row by its printed name, never its key
ROW_WORDS: Final[Mapping[str, str]] = {
    "energy_kcal": "Energy", "protein_g": "Protein", "carbohydrate_g": "Carbohydrate",
    "sugars_g": "Total sugars", "added_sugars_g": "Added sugars", "fat_g": "Total fat",
    "saturated_g": "Saturated fat", "trans_g": "Trans fat", "sodium_mg": "Sodium",
    "cholesterol_mg": "Cholesterol",
}  # fmt: skip
CHECK_UNIT = "Check the number and its unit on the pack."
CHECK_NUMBERS = "Check the numbers on the pack."
KCAL_NOT_KJ = "Check the number and its unit on the pack: kcal, not kJ."
SHAPE_WORDS: Final[Mapping[str, str]] = {
    "name": "Give it a name: one short line of words, with no long number.",
    "barcode": "The barcode is 8 to 14 digits: scan it again or type it.",
    "per": "The table is per 100 g or per 100 ml.",
    "serve": "The serve size is a number of grams or ml, up to 2,000.",
    "per_100": "The per 100 column is missing. " + CHECK_NUMBERS,
    "per_serve": "The per serve column can't be read. " + CHECK_NUMBERS,
}
SHAPE_OTHER = "That isn't a product JARVIS can keep. " + CHECK_NUMBERS


class ProductRefused(ValueError):  # noqa: N818 - a plain refusal, in the label rules' own words
    """I1: a product the label's rules refuse; the route answers 422 with these words (which row,
    which rule; never the input, a field key or library text), so he knows which number to fix."""


def _unit(field: str) -> str:
    return field.rsplit("_", 1)[1]


def column(where: str, per: str = "g") -> str:
    """A column's printed words: "per 100 g" (or ml) or "per serve"."""
    return "per serve" if where == "per_serve" else f"per 100 {per}"


def said(exc: ValidationError, per: str = "g") -> ProductRefused:
    """A shape the model refuses, in the label's own words: the row and its column, or the part
    of the product; never the field's key or the library's words (R9 review, G76)."""
    errors = exc.errors(include_url=False, include_input=False, include_context=False)
    loc = [str(x) for x in errors[0].get("loc", ())] if errors else []
    if len(loc) >= 2 and loc[1] in ROW_WORDS:
        return ProductRefused(f"{ROW_WORDS[loc[1]]} {column(loc[0], per)} isn't a number a pack "
                              f"prints. {CHECK_UNIT}")  # fmt: skip
    if len(loc) == 1 and loc[0] in ROW_WORDS:  # a worked-out column: its own row
        return ProductRefused(f"{ROW_WORDS[loc[0]]} comes out too large. {CHECK_UNIT}")
    return ProductRefused(SHAPE_WORDS.get(loc[0], SHAPE_OTHER) if loc else SHAPE_OTHER)


def gs1_ok(code: str) -> bool:
    """The GS1 check digit holds (EAN-8, UPC-A, EAN-13, ITF-14); other lengths aren't GS1's."""
    if len(code) not in GS1_LENGTHS:
        return True
    body = [int(c) for c in reversed(code[:-1])]
    total = sum(d * (3 if i % 2 == 0 else 1) for i, d in enumerate(body))
    return (10 - total % 10) % 10 == int(code[-1])


def _bounds(v: LabelValues, scale: float, where: str) -> None:
    """One column against what 100 g (x `scale` for a serve) can hold. `where` is the column's
    printed words ("per 100 g", "per serve")."""
    got = v.model_dump()
    kcal = got["energy_kcal"]
    if kcal is not None and kcal > KCAL_100_MAX * scale + SUM_SLACK:
        raise ValueError(f"Energy {where} is more than any food holds. {KCAL_NOT_KJ}")
    for field in FIELDS:
        value = got[field]
        if _unit(field) == "g" and value is not None and value > G_100_MAX * scale + SUM_SLACK:
            raise ValueError(
                f"{ROW_WORDS[field]} {where} is more than the food weighs. {CHECK_UNIT}"
            )
    main = [got[f] or 0.0 for f in ("protein_g", "carbohydrate_g", "fat_g")]
    if sum(main) > G_100_MAX * scale + SUM_SLACK:
        raise ValueError(f"Protein, carbohydrate and fat {where} add up to more than the food. "
                         f"{CHECK_NUMBERS}")  # fmt: skip
    _parts(got, where)
    for field, most in (("sodium_mg", SODIUM_100_MAX), ("cholesterol_mg", CHOLESTEROL_100_MAX)):
        if got[field] is not None and got[field] > most * scale + SLACK["mg"]:
            raise ValueError(
                f"{ROW_WORDS[field]} {where} is more than a food can hold. {CHECK_UNIT}"
            )


def _parts(got: Mapping[str, Any], where: str) -> None:
    """Sugars within carbohydrate, added within sugars, saturated and trans within fat."""
    for part, whole in _MASS_PARTS:
        if got[part] is not None and got[whole] is not None and got[part] > got[whole] + 0.6:
            raise ValueError(f"{ROW_WORDS[part]} {where} is more than its "
                             f"{ROW_WORDS[whole].lower()}. {CHECK_NUMBERS}")  # fmt: skip
    fat, kinds = got["fat_g"], [got["saturated_g"], got["trans_g"]]
    if fat is not None and sum(k or 0.0 for k in kinds) > fat + 0.6:
        raise ValueError(f"Saturated and trans fat {where} are more than the total fat. "
                         f"{CHECK_NUMBERS}")  # fmt: skip


def _off(field: str, per_100: float, per_serve: float, serve: float) -> bool:
    want = per_100 * serve / 100
    return abs(per_serve - want) > max(SLACK[_unit(field)], REL * want)


def _columns(p: Product, serve: float) -> tuple[dict[str, float | None], dict[str, float | None]]:
    """Both columns whole: a value in one column only is worked out for the other."""
    a, b = p.per_100.model_dump(), (p.per_serve or LabelValues()).model_dump()
    per_100 = column("per_100", p.per)
    for field in FIELDS:
        x, y = a[field], b[field]
        if x is not None and y is not None and _off(field, x, y, serve):
            if not _off(field, y, x, serve) and serve != 100:
                raise ValueError(f"{ROW_WORDS[field]}: {per_100} and per serve look swapped. "
                                 "Check which column is which.")  # fmt: skip
            raise ValueError(f"{ROW_WORDS[field]} per serve isn't the {per_100} number times the "
                             f"serve size. {CHECK_NUMBERS}")  # fmt: skip
        if x is None and y is not None:
            a[field] = round(y * 100 / serve, 1)
        elif y is None and x is not None:
            b[field] = round(x * serve / 100, 1)
    return a, b


def checked(product: Product) -> Product:
    """The product with its columns made consistent, or ValueError in plain words: the row, its
    column and the rule (R9 review, G76: never a field key)."""
    if product.barcode is not None and not gs1_ok(product.barcode):
        raise ValueError("The barcode's check digit doesn't match: scan it again or type it.")
    if product.per_serve is not None and product.serve is None:
        raise ValueError("Give the serve size too: the pack prints a per serve column.")
    per_100 = column("per_100", product.per)
    _bounds(product.per_100, 1.0, per_100)
    if product.serve is None:
        return product
    a, b = _columns(product, product.serve)
    try:
        out = product.model_copy(
            update={
                "per_100": LabelValues.model_validate(a),
                "per_serve": LabelValues.model_validate(b),
            }
        )
    except ValidationError as exc:
        raise said(exc, product.per) from None
    _bounds(out.per_100, 1.0, per_100)
    if out.per_serve is not None:
        _bounds(out.per_serve, product.serve / 100, column("per_serve"))
    return out


class CheckedProductStore(ProductStore):
    """`ProductStore` with the label's rules before every `put` (`ProductRefused`: the route's 422
    in these words)."""

    async def put(self, uid: str, raw: dict[str, Any]) -> Product:
        if not isinstance(raw, dict):
            raise ProductRefused(SHAPE_OTHER)
        given = raw.get("id")
        per = raw.get("per") if raw.get("per") in ("g", "ml") else "g"
        try:
            probe = Product.model_validate({**raw, "id": given or PROBE_ID})
            body = checked(probe).model_dump(mode="json", exclude={"updated_at"})
        except ValidationError as exc:
            raise said(exc, str(per)) from None
        except ProductRefused:
            raise
        except ValueError as exc:  # `checked`'s own words: the row, its column and the rule
            raise ProductRefused(str(exc)) from None
        if not given:
            body.pop("id")
        return await super().put(uid, body)


__all__ = [
    "KJ_PER_KCAL",
    "CheckedProductStore",
    "ProductRefused",
    "checked",
    "column",
    "gs1_ok",
    "said",
]
