# tests/test_r9_e_pane.py -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 4.8, 6, 7.2; seams S11, S16):
# static checks on the Camera -> Kitchen pane, its two parts, its stylesheet, Helpers -> Kitchen's new sections and
# row 400's wiring of the Workout pane through console-voice-safety.js (red first: R8.1's speak() returned on
# Voice off); and the parts' pure helpers in Node (the plate's split, the dish's tally, the label's product). The
# screens themselves are proved in tests/browser/test_r9_kitchen_pane.py.
# ruff: noqa: E501 -- JavaScript lines quoted word for word
from __future__ import annotations

import re
from typing import Any

import pytest
from r7_jsguard import tokens
from r9_fakes import STATIC, run_node

from jarvis.api.console import APP_ASSETS
from jarvis.api.console_r9_assets import R9_ASSETS
from jarvis.meals import words as kitchen

PANE = "console-coach-kitchen.js"
MEAL = "console-coach-kitchen-meal.js"
MEASURE = "console-coach-kitchen-measure.js"
HELPERS = "console-helpers-kitchen.js"
MINE = (PANE, MEAL, MEASURE)
GROUPS = ("veg_fruit", "cereals", "pulses_meat", "milk_curd", "fats")
# the only server paths the pane and its parts name: the kitchen's routes, the coach's, R11's pantry (the ticked items)
ALLOWED = re.compile(
    r"^/v1/(?:kitchen/(?:meals|dishes|products|containers/|stock|proposals|ask|water)"  # I1: + water
    r"|coach/(?:usecases|results|routines/)|helpers/kitchen(?:/pantry)?$)"
)
# the public-repo rule: the pane names no Indian state or territory (the starter list's cuisines are his picks, set
# in Helpers -> Kitchen; the words are "Indian regional cuisines")
STATES = re.compile(
    r"\b(?:andhra pradesh|arunachal|assam|bihar|chhattisgarh|goa|gujarat|haryana|himachal|jharkhand|karnataka"
    r"|kerala|madhya pradesh|maharashtra|manipur|meghalaya|mizoram|nagaland|odisha|orissa|odia|punjab|rajasthan"
    r"|sikkim|tamil nadu|telangana|tripura|uttar pradesh|uttarakhand|west bengal|delhi|puducherry|ladakh"
    r"|jammu|kashmir|lakshadweep|andaman|chandigarh)\b"
)


def _read(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def _code(name: str) -> str:
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", _read(name), flags=re.S)


def _strings(name: str) -> list[str]:
    return [t.text for t in tokens(_read(name)) if t.kind in ("str", "tmpl")]


# ---- row 400 (G58): the Workout pane speaks through S16 --------------------------------------------------------
def test_row_400_the_workout_pane_speaks_only_through_the_safety_voice() -> None:
    js = _read("console-coach-workout.js")
    assert "import { speak as sayLine } from './console-voice-safety.js';" in js
    body = re.search(r"\nfunction speak\(text\) \{\n(.*?)\n\}\n", js, flags=re.S)
    assert body is not None
    assert body.group(1).strip() == "sayLine(String(text), { voice: S.voice });"
    code = _code("console-coach-workout.js")
    assert "SpeechSynthesisUtterance" not in code  # the one speak() is S16's
    assert len(js.splitlines()) <= 800  # gap G60: no split needed
    for load in (
        "const USES = Object.freeze({",
        "export { USES, VIEW, GEOM, SESSIONS, LINES_ID };",
    ):
        assert load in js


# ---- the files: listed, loaded, ASCII, under 800 lines ----------------------------------------------------------
def test_the_panes_files_are_served_loaded_ascii_and_small() -> None:
    for name in (*MINE, "console-kitchen.css", "console-voice-safety.js"):
        assert name in R9_ASSETS and APP_ASSETS[name] == R9_ASSETS[name], name
    pane = _read(PANE)
    for load in ("import('./console-coach-kitchen-meal.js')", "import('./console-coach-kitchen-measure.js')",
                 "import('./console-coach-gasket.js')", "import('./console-voice-safety.js')",
                 "'/static/console-kitchen.css'"):  # fmt: skip
        assert load in pane, load
    for name in (*MINE, HELPERS):
        js = _read(name)
        assert js.isascii() and len(js.splitlines()) <= 800, name
    css = _read("console-kitchen.css")
    assert css.isascii() and len(css.splitlines()) <= 200


def test_the_camera_tabs_are_four_columns_and_nothing_else_changed_in_that_file() -> None:
    css = _read("console-camera.css")
    assert (
        "#p-camera .hp-tabs{grid-template-columns:repeat(4,minmax(0,1fr));margin-top:10px}" in css
    )
    assert "repeat(3,minmax(0,1fr))" not in css


# ---- the guard: no network but the routes, no storage, no HTML strings -------------------------------------------
@pytest.mark.parametrize("name", [*MINE, HELPERS])
def test_no_network_storage_or_html_outside_the_routes(name: str) -> None:
    code = _code(name)
    for bad in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "sessionStorage",
                "indexedDB", "innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "console.log", "FormData"):  # fmt: skip
        assert bad not in code, (name, bad)
    paths = [s for s in _strings(name) if s.startswith("/v1/")]
    assert paths, name
    allowed = (
        ALLOWED if name in MINE else re.compile(r"^/v1/(?:kitchen|coach/results|helpers/kitchen)")
    )
    for path in paths:
        assert allowed.match(path), (name, path)


def test_the_pane_asks_only_through_its_allow_list_and_the_photo_leaves_only_by_the_paid_check() -> (
    None
):
    pane = _code(PANE)
    assert "const ASKS = /^\\/v1\\/(?:kitchen\\/[a-z]|" in pane  # every K.api(...) path passes it
    # the one send, the paid check: through R7's one picture door since I1 (counted like every picture)
    assert pane.count("chat.raw(") == 0 and "'/v1/kitchen/ask?kind='" in pane
    assert pane.count("d.kitchen(jpeg, { kind, token })") == 1
    for part in (MEAL, MEASURE):
        code = _code(part)
        assert ".raw(" not in code and "JarvisChat" not in code and "toBlob" not in code, part
        assert "K.paid(" in code, part  # the paid look goes through the pane's kit


def test_nothing_is_kept_before_confirm_every_write_sits_behind_a_tap() -> None:
    # the writes are inside the Confirm / Save / Add handlers (keepMeal, labelCard's confirm, addTicked, the Save
    # buttons): no write is made while a photo is looked at (the browser test proves it, request by request)
    meal = _code(MEAL)
    for fn in ("async function keepMeal(", "async function addTicked("):
        assert fn in meal, fn
    assert "K.keep(" in meal and "method: 'PUT'" in meal


# ---- the words: the cuisines, not medical, the honest labels -----------------------------------------------------
def test_the_cuisine_words_are_indian_regional_cuisines_and_name_no_state() -> None:
    assert "Indian regional cuisines" in _read(PANE)
    helpers = _read(HELPERS)
    mine = helpers[
        helpers.index("// ---- R9 E: meals today") : helpers.index("  function draw(v) {")
    ]
    for name, text in [*[(n, _read(n)) for n in (*MINE, "console-kitchen.css")], (HELPERS, mine)]:
        assert not STATES.search(text.lower()), (name, STATES.search(text.lower()))
    assert (
        "cuisines.placeholder = 'North Indian, Gujarati, Bengali';" in helpers
    )  # a generic example


@pytest.mark.parametrize("name", [*MINE, HELPERS])
def test_every_string_passes_the_kitchen_not_medical_scan(name: str) -> None:
    text = _read(name)
    if name == HELPERS:  # R9's new sections only (R11's own words are R11's, under R8's scan)
        text = text[text.index("// ---- R9 E: meals today") : text.index("  function draw(v) {")]
    said = [t.text for t in tokens(text) if t.kind in ("str", "tmpl")]
    assert said and kitchen.scan(said) == [], name


def test_the_panes_say_the_honest_labels_and_the_plates_source() -> None:
    meal, measure, helpers = _read(MEAL), _read(MEASURE), _read(HELPERS)
    assert "US reference values (USDA FoodData Central); Indian recipes differ." in meal
    assert "US reference values (USDA FoodData Central); Indian recipes differ." in helpers
    assert "ICMR-National Institute of Nutrition, Dietary Guidelines for Indians, 2024" in meal
    assert "A picture of your plate, never medical advice." in meal
    assert "Colour only: taste may differ." in measure and "If in doubt, throw it out." in measure
    assert "bruise" not in measure.lower().replace(
        "bruises, mould and cuts are not judged", ""
    )  # C: dark spots only
    assert (
        "2 days away or less" in helpers and "3 days" not in helpers
    )  # B: "Use soon" is 2 days (D7)


def test_the_paid_button_shows_the_computed_price_never_a_placeholder() -> None:
    pane = _read(PANE)
    assert "about \\u20b92" not in pane.lower() and "\\u20b92'" not in pane
    assert (
        "p.rupees" in pane
        and "(kind === 'gasket' ? WORDS.askSeal : WORDS.askBtn)(p.rupees)" in pane
    )


# ---- the parts' pure helpers, in Node ------------------------------------------------------------------------------
def _meal(call: str, *args: Any) -> Any:
    return run_node(MEAL, f"mod.{call}", *args)


@pytest.mark.parametrize("value", [0, 7, 40, 63, 100])
def test_a_moved_slider_keeps_its_value_and_the_five_add_up_to_100(value: int) -> None:
    start = {"veg_fruit": 25, "cereals": 48, "pulses_meat": 15, "milk_curd": 8, "fats": 4}
    out = _meal("rebalance", start, "veg_fruit", value)
    assert out["veg_fruit"] == value and sum(out[g] for g in GROUPS) == 100
    assert all(isinstance(out[g], int) and out[g] >= 0 for g in GROUPS)
    if 0 < value < 100:  # the others keep their order
        assert out["cereals"] >= out["pulses_meat"] >= out["milk_curd"] >= out["fats"]


def test_a_zero_plate_moves_the_rest_equally() -> None:
    out = _meal("rebalance", {g: 0 for g in GROUPS}, "fats", 20)
    assert out == {"fats": 20, "veg_fruit": 20, "cereals": 20, "pulses_meat": 20, "milk_curd": 20}


@pytest.mark.parametrize(
    ("acts", "want"),
    [
        ({"picked": 0, "typed": False, "listed": 5, "taps": 1, "asked": False},
         {"first_right": 1, "in_top5": 1, "corrected": 0, "named": 0, "taps": 1, "asked": False}),
        ({"picked": 3, "typed": False, "listed": 5, "taps": 2, "asked": False},
         {"first_right": 0, "in_top5": 1, "corrected": 1, "named": 0, "taps": 2, "asked": False}),
        ({"picked": 0, "typed": True, "listed": 5, "taps": 4, "asked": True},
         {"first_right": 0, "in_top5": 0, "corrected": 1, "named": 0, "taps": 4, "asked": True}),
        ({"picked": -1, "typed": True, "listed": 0, "taps": 500, "asked": False},
         {"first_right": 0, "in_top5": 0, "corrected": 1, "named": 1, "taps": 100, "asked": False}),
    ],
)  # fmt: skip
def test_the_dish_tally_counts_what_he_did_on_the_card(
    acts: dict[str, Any], want: dict[str, Any]
) -> None:
    out = _meal("dishTally", None, acts, [1764570000, 1764570040])
    assert {k: out[k] for k in want} == want and out["dishes"] == 1
    assert out["started_at"] == 1764570000 and out["ended_at"] == 1764570040


def test_the_label_body_keeps_both_columns_apart_and_his_one_field_wins() -> None:
    product = {"per": "g", "serve": 25, "barcode": "8901234567893", "best_before": "2026-12-09", "basis": "header",
               "per_100": {"energy_kcal": 452, "protein_g": 6.5, "sodium_mg": 310}, "per_serve": {"energy_kcal": 113}}  # fmt: skip
    out = _meal(
        "labelBody",
        product,
        {"energy": {"100": "450"}, "protein": {"serve": "1.6"}},
        "  Butter cookies ",
    )
    assert out == {"name": "Butter cookies", "per": "g", "barcode": "8901234567893", "serve": 25,
                   "per_100": {"energy_kcal": 450, "protein_g": 6.5, "sodium_mg": 310},
                   "per_serve": {"energy_kcal": 113, "protein_g": 1.6}}  # fmt: skip
    assert "best_before" not in out and "basis" not in out  # Product's fields only
    blank = _meal(
        "labelBody",
        {"per": "ml", "per_100": {}, "per_serve": None, "barcode": "12"},
        {"energy": {"100": ""}},
        "",
    )
    assert blank == {
        "name": "",
        "per": "ml",
        "per_100": {},
    }  # a bad barcode is dropped; a blank edit is no number


def test_the_label_keys_are_built_from_the_rows_never_written_with_a_unit() -> None:
    assert (
        _meal("keyOf", "sodium") == "sodium_" + "mg" and _meal("keyOf", "energy") == "energy_kcal"
    )
    assert _meal("keyOf", "fibre") == "" and _meal("keyOf", "toString") == ""


def test_the_plates_bars_become_his_shares_and_the_guides() -> None:
    view = [{"kind": "line", "text": "x"}] + [
        {"kind": "bar", "n": n, "word": g, "group": g, "guide": guide}
        for g, n, guide in zip(GROUPS, (25, 48, 15, 8, 4), (42, 21, 7, 25, 5), strict=True)
    ]
    out = _meal("sharesOf", view, None)
    assert out["shares"] == dict(zip(GROUPS, (25, 48, 15, 8, 4), strict=True))
    assert out["guide"] == dict(zip(GROUPS, (42, 21, 7, 25, 5), strict=True))
    tally = dict(zip(GROUPS, (30, 30, 20, 10, 10), strict=True))
    assert _meal("sharesOf", [], tally) == {
        "shares": tally,
        "guide": None,
    }  # no bars: the tally's, no guide


@pytest.mark.parametrize(
    ("hour", "slot"),
    [(7, "breakfast"), (10, "breakfast"), (13, "lunch"), (17, "snack"), (21, "dinner")],
)
def test_the_meal_slot_follows_the_hour(hour: int, slot: str) -> None:
    assert _meal("slotOf", hour) == slot


@pytest.mark.parametrize(
    ("how", "want"),
    [
        ("barcode", "code"),
        ("Read on the pack", "text"),
        ("receipt", "receipt"),
        ("seen", "objects"),
        (None, "objects"),
    ],
)
def test_how_an_item_was_found_maps_to_its_word(how: Any, want: str) -> None:
    assert _meal("howOf", how) == want
