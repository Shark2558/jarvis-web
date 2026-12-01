# tests/r9_fakes_d.py -- R9 builder D (docs/plans/r9-kitchen.md v9.0.1 section 4.7; rows 251 and
# 253): the basket's and the jar's synthetic fixtures, shared by tests/test_r9_d_coaches.py and
# evals/r9/basket_jar.py. The Node drivers run the REAL use-case modules (console-coach-basket.js,
# console-coach-jar.js) through tests/fixtures/r9/basket_jar.mjs. Every line, label and barcode
# here is made up (brands included); nothing is a real person's data. ASCII only.
from __future__ import annotations

from pathlib import Path
from typing import Any

from r9_fakes import FIXTURES, run_node

DRIVER = FIXTURES / "basket_jar.mjs"
AT = 1764567000  # 1 Dec 2026, 11:00 IST
STEP_S = 0.5  # the jar's live look at 2 a second

Step = dict[str, Any]


def _node(call: str, opts: dict[str, Any], base: str | Path | None) -> Any:
    extra = {"base": str(base)} if base else {}
    return run_node(DRIVER, f"mod.{call}", {**opts, **extra})


def basket(steps: list[Step], base: str | Path | None = None) -> dict[str, Any]:
    out: dict[str, Any] = _node("basket", {"steps": steps}, base)
    return out


def jar(steps: list[Step], base: str | Path | None = None) -> dict[str, Any]:
    out: dict[str, Any] = _node("jar", {"steps": steps}, base)
    return out


def groups_js(lines: list[str], base: str | Path | None = None) -> list[dict[str, Any]]:
    """Each line alone as a receipt's item line: the group the basket gives it, and whether it
    asks him."""
    out: list[dict[str, Any]] = _node("groupsOf", {"lines": lines}, base)
    return out


def text(words: str, confidence: float | None = 0.9, **over: Any) -> Step:
    return {"task": "text", "text": words, "confidence": confidence, **over}


def objects(*things: tuple[str, float], **over: Any) -> Step:
    return {"task": "objects", "objects": [list(t) for t in things], **over}


def codes(*values: str, **over: Any) -> Step:
    return {"task": "code", "codes": list(values), **over}


def failed(task: str = "text", **over: Any) -> Step:
    return {"task": "bad", "of": task, **over}


# ---- row 251: grocery lines and their food groups (None: Other) -------------------------------
# Receipt-style lines (made-up brands, a quantity, a unit), one per group and the hard cases:
# a longer phrase wins (gram flour, peanut butter, butter milk, sweet corn), the last word is the
# head (milk bread, coconut oil, egg noodles), plurals and the groceries key's synonyms.
GROCERY_LINES: tuple[tuple[str, str | None], ...] = (
    ("Fresh Farm Toned Milk 500 ml", "milk_curd"),
    ("Dairy Dew Curd 400 g", "milk_curd"),
    ("Malai Paneer 200g", "milk_curd"),
    ("Dahi cup 2 x 80 g", "milk_curd"),
    ("Spiced Butter Milk 1 L", "milk_curd"),
    ("Cottage cheese slices", "milk_curd"),
    ("Robusta Bananas 1 kg", "veg_fruit"),
    ("Tomatoes - Hybrid 500 g", "veg_fruit"),
    ("Onion 2 kg", "veg_fruit"),
    ("Lady Finger 250 g", "veg_fruit"),
    ("Brinjal (Long) 500g", "veg_fruit"),
    ("Coriander Leaves 1 bunch", "veg_fruit"),
    ("Curry leaves 50 g", "veg_fruit"),
    ("Sweet Corn 2 pcs", "veg_fruit"),
    ("Drumstick 250 g", "veg_fruit"),
    ("Raw Banana 3 pcs", "veg_fruit"),
    ("Alphonso Mangoes 1 dozen", "veg_fruit"),
    ("Green Peas Frozen 500 g", "veg_fruit"),
    ("Spinach (Palak) 1 bunch", "veg_fruit"),
    ("Sona Masoori Rice 5 kg", "cereals"),
    ("Basmati rice 1kg", "cereals"),
    ("Golden Wheat Atta 5 kg", "cereals"),
    ("Milk Bread 400 g", "cereals"),
    ("Rolled Oats 1 kg", "cereals"),
    ("Masala Oats 500 g", "cereals"),
    ("Ragi Flour 1 kg", "cereals"),
    ("Bombay Rava 1kg", "cereals"),
    ("Thick Poha 500 g", "cereals"),
    ("Egg Noodles 2 pack", "cereals"),
    ("Idli Dosa Batter 1 kg", "cereals"),
    ("Puttu Podi 1 kg", "cereals"),
    ("Toor Dal 1 kg", "pulses_meat"),
    ("Moong Dal Yellow 500 g", "pulses_meat"),
    ("Kabuli Chana 500 g", "pulses_meat"),
    ("Rajma Chitra 500 g", "pulses_meat"),
    ("Besan 500 g", "pulses_meat"),
    ("Gram Flour 1 kg", "pulses_meat"),
    ("Farm Eggs 12 pcs", "pulses_meat"),
    ("Chicken Curry Cut 500 g", "pulses_meat"),
    ("Seer Fish Steaks 500 g", "pulses_meat"),
    ("Prawns medium 250 g", "pulses_meat"),
    ("Soya Chunks 200 g", "pulses_meat"),
    ("Sunflower Oil 1 L", "fats"),
    ("Pure Coconut Oil 500 ml", "fats"),
    ("Cow Ghee 500 ml", "fats"),
    ("Salted Butter 100 g", "fats"),
    ("Peanut Butter Crunchy 340 g", "fats"),
    ("Cashew Nuts W320 200 g", "fats"),
    ("Grated Coconut 200 g", "fats"),
    ("Almonds 250 g", "fats"),
    ("Sugar 1 kg", None),
    ("Iodised Salt 1 kg", None),
    ("Assam Tea 250 g", None),
    ("Filter Coffee 200 g", None),
    ("Cream Biscuits 150 g", None),
    ("Potato Chips 52 g", None),
    ("Tomato Ketchup 950 g", None),
    ("Mango Pickle 400 g", None),
    ("Red Chilli Powder 100 g", None),
    ("Turmeric Powder 200 g", None),
    ("Orange Juice 1 L", None),
    ("Dishwash Liquid 500 ml", None),
)
# lines nothing in the key names: Other, and the basket asks him
UNKNOWN_LINES: tuple[str, ...] = (
    "Glitter Pens 10 pcs",
    "AA Batteries 4 pack",
    "Zxq Brand Item 3",
    "Gift Wrap Roll",
)

# a basket photo's Results (the made-up product is one he scanned before)
OATS = {"barcode": "8900000000017", "name": "Masala oats"}
GHEE = {"barcode": "8900000000024", "name": "Cow ghee", "grams": 500}
BASKET_PHOTO: list[Step] = [
    objects(("banana", 0.91), ("carrot", 0.82), ("apple", 0.41), ("bottle", 0.9), ("person", 0.8)),
    text("TOOR DAL\nNet Wt 1 kg\nBASMATI RICE\nFresh Farm\nTONED MILK", 0.86),
    codes(OATS["barcode"], "8900000009999"),
]
# what it holds: banana and carrot (seen), toor dal, basmati rice and toned milk (read), the oats
# (barcode); the apple scored too low, the bottle and the person are no food, the second barcode
# is no product of his
BASKET_TRUTH: dict[str, Any] = {
    "items": {
        "banana": "veg_fruit",
        "carrot": "veg_fruit",
        "toor dal": "pulses_meat",
        "basmati rice": "cereals",
        "toned milk": "milk_curd",
        "oat": "cereals",
    },
    "shares": {"veg_fruit": 33, "cereals": 33, "pulses_meat": 17, "milk_curd": 17, "fats": 0,
               "other": 0},
}  # fmt: skip

# jar fixtures: a label's OCR text, its main words (what must be said), and how it is read
JAR_LABELS: tuple[dict[str, Any], ...] = (
    {"text": "TOOR DAL\nUnpolished\nNet Wt 1 kg\nMRP Rs 165.00", "main": "Toor Dal"},
    {"text": "SPICE HUT\nTurmeric Powder\nNet Wt 200 g\nBest before 12 months",
     "main": "Turmeric Powder"},
    {"text": "GOLDEN\nHARVEST\nSona Masoori Rice\nPacked on 01/11/2026",
     "main": "Sona Masoori Rice"},
    {"text": "Ingredients: sugar, cocoa\nMANGO PICKLE\nFSSAI Lic No 10014011000123",
     "main": "Mango Pickle"},
    {"text": "~~ | ::\nGARAM MASALA\nMfd by Hill Spices", "main": "Garam Masala"},
    {"text": "Ghee\n500 ml", "main": "Ghee"},
)  # fmt: skip
# reads that must never be said as fact: junk, a misread at a low score, no score at all, nothing
JAR_NOISE: tuple[dict[str, Any], ...] = (
    {"text": "T0OR DA| ~ 1kq", "confidence": 0.9},
    {"text": "Tuar Dah\nNet Wq 1 kq", "confidence": 0.3},
    {"text": "Sona Masoori Rice", "confidence": None},
    {"text": "", "confidence": 0.9},
    {"text": "#@!% |||| ;;;; 0O0O", "confidence": 0.95},
)


def jar_session(label: dict[str, Any], *, before: int = 2, reads: int = 3) -> list[Step]:
    """`before` unreadable frames (the jar coming into view), then `reads` frames of the label,
    each text Result followed by an objects Result, at 2 a second."""
    steps: list[Step] = []
    t = 0.0
    for i in range(before + reads):
        conf = 0.2 if i < before else label.get("confidence", 0.88)
        words = "" if i < before else label["text"]
        steps.append(text(words, conf, t=t))
        steps.append(objects(("bottle", 0.62), t=t))
        t += STEP_S
    return steps


__all__ = [
    "AT",
    "BASKET_PHOTO",
    "BASKET_TRUTH",
    "DRIVER",
    "GHEE",
    "GROCERY_LINES",
    "JAR_LABELS",
    "JAR_NOISE",
    "OATS",
    "STEP_S",
    "UNKNOWN_LINES",
    "basket",
    "codes",
    "failed",
    "groups_js",
    "jar",
    "jar_session",
    "objects",
    "text",
]
