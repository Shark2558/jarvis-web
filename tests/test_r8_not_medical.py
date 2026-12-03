# tests/test_r8_not_medical.py -- R8 I0 seam S21 (docs/plans/r8-vision.md 6.5, ADR-51): no coach
# ever states a diagnosis, a medicine or a dose. The scan reads every coach's words: the fixed
# words in jarvis.coach.words, every string in every console-coach-*.js module, every home rule's
# strings (jarvis.coach.home), the blood-pressure category lines (only the published table's own
# name with its source: the owner's D7), and every `view` the evals produce (evals/r8, evals/r8_1
# call `medical_hits` on theirs). A negative control plants a line and must be caught.
# R9 I0 (docs/plans/r9-kitchen.md 6.4, seam S12): every R9 console-coach-*.js module and every
# string of jarvis.meals.words are held to the KITCHEN scan (jarvis.meals.words: R8's list plus
# diet judgement; a label's "mg" after a number is a quantity, never a dose), with its own
# negative controls.
# R9.1 I0 (docs/plans/r9-1-kitchen-camera.md 6.7, seam S14): R9.1's words (jarvis.coach.home.
# kitchen_words, the six kitchen rules, the set-ups and measure, jarvis.coach.kitchen, the routes,
# the laptop's kitchen page and its static files when builder F adds them) and its console part are
# held to the kitchen scan AND to kitchen_words.VERDICTS (never "done", "safe" or "spoiled", never
# "leave the stove", never the stove or the gas worked by JARVIS), with negative controls.
# R10 I0 (docs/plans/r10-care.md 6.3, seam S8): every R10 string (each R10 console file, every
# jarvis.coach.care module, Care's routes and wiring: the refusals and the Privacy rows' words) is
# held to the CARE scan (jarvis.coach.care.words: R8's list plus the care words; "heal" never
# matches "health"). A sourced quotation (the NHS's fever pages, the CDC's STEADI checklist, 112)
# passes only as a `Quote` in its OWN module's table, never anywhere else; every evals/r10 suite
# scans its views with `care_hits`; the six bad lines of 6.3 are caught.
from __future__ import annotations

import ast
import importlib
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from r7_jsguard import tokens

from jarvis.api.console_r9_assets import R9_ASSETS
from jarvis.api.console_r10_assets import R10_ASSETS
from jarvis.api.console_r91_assets import R91_ASSETS
from jarvis.coach import bp
from jarvis.coach.care import words as care
from jarvis.coach.home import kitchen_words as camera_words
from jarvis.coach.words import COACH_WORDS, NOT_MEDICAL, SAFETY, medical_hits, scan
from jarvis.meals import words as kitchen

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
HOME = ROOT / "src" / "jarvis" / "coach" / "home"
R9_COACHES = tuple(sorted(n for n in R9_ASSETS if n.startswith("console-coach-")))
R91_COACHES = tuple(sorted(n for n in R91_ASSETS if n.startswith("console-coach-")))
R10_JS = tuple(sorted(n for n in R10_ASSETS if n.endswith(".js")))  # R10 (S8): the care scan


def _js_strings(path: Path) -> list[str]:
    return [t.text for t in tokens(path.read_text(encoding="utf-8")) if t.kind in ("str", "tmpl")]


def _py_strings(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docs = {
        id(n.body[0].value)
        for n in ast.walk(tree)
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and n.body
        and isinstance(n.body[0], ast.Expr)
        and isinstance(n.body[0].value, ast.Constant)
    }
    return [
        n.value
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs
    ]


def test_the_list_holds_the_plans_words() -> None:
    for word in ("you have", "diagnos", "hypertension", "normal range", "mg", "dose", "take your",
                 "prescri", "treat"):  # fmt: skip
        assert word in NOT_MEDICAL, word


def test_every_fixed_coach_word_may_be_said() -> None:
    lines = [line for words in COACH_WORDS.values() for line in words]
    assert set(SAFETY) <= set(lines)
    assert scan(lines) == []


@pytest.mark.parametrize("path", sorted(STATIC.glob("console-coach-*.js")), ids=lambda p: p.name)
def test_no_console_coach_says_anything_medical(path: Path) -> None:
    if path.name in R10_JS:  # R10 (S8): the care scan, stricter (below)
        assert care.scan(_js_strings(path)) == [], path.name
        return
    if path.name in R91_COACHES:  # R9.1 (S14): the kitchen scan and the cooking verdicts
        assert camera_problems(_js_strings(path)) == [], path.name
        return
    if path.name in R9_COACHES:  # R9: the kitchen scan, stricter (below)
        assert kitchen.scan(_js_strings(path)) == [], path.name
        return
    assert scan(_js_strings(path)) == [], path.name


# ---- R9 (S12): the kitchen's words ---------------------------------------------------------------
def test_the_kitchen_scan_covers_every_r9_coach_and_its_own_words() -> None:
    assert len(R9_COACHES) == 14 and all((STATIC / n).is_file() for n in R9_COACHES)
    assert set(NOT_MEDICAL) <= set(kitchen.KITCHEN_NOT_MEDICAL)
    said = [v for k, v in vars(kitchen).items() if k.isupper() and isinstance(v, str)]
    lines = [line for words in kitchen.KITCHEN_WORDS.values() for line in words]
    assert len(said) >= 14 and set(lines) <= set(said)
    assert kitchen.scan(said) == []
    for path in R9_COACHES:
        assert kitchen.scan(_js_strings(STATIC / path)) == [], path


@pytest.mark.parametrize(
    "planted",
    [
        "This dal is good for you, Sir.",
        "Avoid eating rice at night.",
        "You may have diabetes.",
        "The mango is safe to eat.",
        "Take your tablet with lunch.",
        "A 5 mg dose may help.",
        "This plate helps weight loss.",
    ],
)
def test_the_kitchen_negative_controls_are_caught(planted: str) -> None:
    assert kitchen.kitchen_hits(planted) != []
    assert kitchen.scan(["Rice: about 210 kcal.", planted]) == [
        (planted, kitchen.kitchen_hits(planted))
    ]


def test_a_labels_units_are_quantities_not_doses() -> None:
    fine = ["Sodium 400 mg", "mg", "mg/100 g", "Energy 120 kcal per 100 g", "Use soon",
            "Colour only: taste may differ.", "If in doubt, throw it out."]  # fmt: skip
    assert kitchen.scan(fine) == []
    assert medical_hits("Sodium 400 mg") == ["mg"]  # R8's own list would refuse it


# ---- R9 review (G76): every refusal and error an R9 route or module can show ---------------------
# A label refusal on screen said "...: was it mg?" and named a field key ("per_100.sodium_mg"), and
# no test read the words the R9 routes and modules show. Now every one of them is held to the
# kitchen scan, and none may carry a field key or a library's words: the static strings of each
# module below (sentences only: a data key has no space), each refusal its rules make at run time,
# and every string of the R9 browser files that are not coaches. The brain's own instructions (the
# meals tool's description, the paid check's prompts) are never shown, so they are left out.
R9_SHOWN_PY = tuple(
    ROOT / "src" / "jarvis" / p
    for p in (
        "api/kitchen_vision.py", "meals/ask.py", "meals/dishes.py", "meals/plate.py",
        "meals/privacy.py", "meals/products.py", "meals/service.py", "meals/store.py",
        "meals/tools.py", "helpers/kitchen/stock.py", "helpers/nudges/expiry.py",
    )
)  # fmt: skip
R9_SHOWN_JS = ("console-helpers-kitchen.js", "console-voice-safety.js", "console-vision-r9.js")
# R11's own pantry hint (not R9's words): "what you have" is the pantry, never a diagnosis
R11_LINES = frozenset(
    {'Nothing yet. Add what you have, or tell JARVIS "add rice and dal to my pantry".'}
)
NOT_SHOWN_WORDS = re.compile(
    r"\b[a-z]+_(?:g|mg|kcal)\b|\bper_(?:100|serve)\b|Input should|Field required|validation error"
    r"|was it mg"
)


# R11.1's No-AI words (the paid check's 409) name the top bar's "Brain pill": a switch, not a
# medicine
UI_NAMES = ("Brain pill",)


def refusal_problems(line: str) -> list[str]:
    """What a shown refusal may not hold: the kitchen scan's hits, a field key, library words."""
    words = line
    for name in UI_NAMES:
        words = words.replace(name, "Brain switch")
    return [*kitchen.kitchen_hits(words), *NOT_SHOWN_WORDS.findall(words)]


def _bad_products() -> list[dict[str, object]]:
    """Every way the label's rules refuse a product (one rule each), and shapes the model
    refuses."""
    from r9_fakes import product

    over = {"energy_kcal": 950.0, "sodium_mg": 82000.0, "cholesterol_mg": 5000.0}
    bad: list[dict[str, object]] = []
    for field in ("energy_kcal", "protein_g", "carbohydrate_g", "sugars_g", "added_sugars_g",
                  "fat_g", "saturated_g", "trans_g", "sodium_mg", "cholesterol_mg"):  # fmt: skip
        bad.append(product(per_100={field: over.get(field, 150.0)}, per_serve=None))
        bad.append(product(per_100={field: -1.0}, per_serve=None))
        bad.append(product(per_100={field: 10.0}, per_serve={field: 30.0}))  # not per 100 x serve
    bad += [
        product(per_100={"energy_kcal": 152.0}, per_serve={"energy_kcal": 380.0}),  # swapped
        product(per_100={"protein_g": 60.0, "carbohydrate_g": 50.0, "fat_g": 10.0}, per_serve=None),
        product(per_100={"carbohydrate_g": 10.0, "sugars_g": 30.0}, per_serve=None),
        product(per_100={"sugars_g": 5.0, "added_sugars_g": 9.0}, per_serve=None),
        product(per_100={"fat_g": 5.0, "saturated_g": 4.0, "trans_g": 2.0}, per_serve=None),
        product(per_100={"energy_kcal": 5.0}, per_serve={"protein_g": 30.0}, serve=1.0),
        product(serve=None),
        product(barcode="8901234567891"),
        product(barcode="12ab"),
        product(name=""),
        product(name="Pack 123456789012345"),
        product(per="kg"),
        product(serve=0.0),
        product(per_100=None),
        product(colour="red"),
        product(per="ml", per_100={"fat_g": 150.0}, per_serve=None),
    ]
    return bad


async def _r9_refusals() -> list[str]:
    from r9_fakes import KEY, Clock

    from jarvis.api import kitchen_vision as kv
    from jarvis.helpers.kitchen.store import KitchenOff, KitchenUnavailable
    from jarvis.helpers.nudges.store import OFF_WORDS, WellbeingOff
    from jarvis.keyring import Keyring
    from jarvis.meals import ask, store
    from jarvis.meals.products import CheckedProductStore, ProductRefused
    from jarvis.picture import eyes
    from jarvis.storage.docs import MemoryDocs

    said = [kv.OFF["detail"], kv.ASK_OFF["detail"], kv.NOT_BUILT, kv.UNAVAILABLE]
    said += [str(e()) for e in (store.MealsOff, store.MealsUnavailable, store.MealDayFull,
                                store.TooLarge, store.LibraryFull, ask.CardStale)]  # fmt: skip
    said += [str(store.LibraryFull("products", 300)), str(KitchenOff()), str(KitchenUnavailable())]
    said += [str(WellbeingOff(OFF_WORDS)), eyes.NO_AI, eyes.BLIND, eyes.UNREACHABLE]
    said += [eyes.LIMIT.format(why=ask.NO_LIMIT), *ask.SEAL_WORDS.values(), ask.DISH_WORDS]
    checked_store = CheckedProductStore(MemoryDocs(), Keyring(KEY), now=Clock())
    refused = []
    for raw in _bad_products():
        with pytest.raises(ProductRefused) as got:
            await checked_store.put("owner-r9", raw)
        refused.append(str(got.value))
    assert len(set(refused)) >= 20, "each rule says what it refused"
    return [*said, *refused]


def _shown_py_strings(path: Path) -> list[str]:
    from jarvis.meals import ask
    from jarvis.meals.store import MealStore
    from jarvis.meals.tools import meals_tool
    from jarvis.storage.docs import MemoryDocs

    tool = meals_tool(MealStore(MemoryDocs(), None, now=lambda: datetime.now(UTC)))
    brain_only = {*ask.SYSTEMS.values(), tool.description}
    return [s for s in _py_strings(path) if " " in s.strip() and s not in brain_only]


async def test_every_refusal_an_r9_route_or_module_shows_passes_the_kitchen_scan() -> None:
    shown = await _r9_refusals()
    for path in R9_SHOWN_PY:
        shown += _shown_py_strings(path)
    for name in R9_SHOWN_JS:
        shown += [s for s in _js_strings(STATIC / name) if s not in R11_LINES]
    assert len(shown) > 150
    assert [(line, refusal_problems(line)) for line in shown if refusal_problems(line)] == []


@pytest.mark.parametrize(
    "planted",
    [
        "per_100.fat_g: more than the food itself weighs: was it mg?",  # the G76 wording
        "Fat per 100 g: more than the food weighs: was it mg?",
        "per_100.sodium_mg: more than a food can hold: was it in g?",
        "per_100.protein_g: Input should be less than or equal to 2000",
        "This pack is safe to eat, Sir.",
        "Take a pill with the Brain pill on.",  # the UI name hides only itself
    ],
)
def test_a_refusal_with_a_field_key_mg_or_library_words_is_caught(planted: str) -> None:
    assert refusal_problems(planted) != []
    assert refusal_problems("Sodium per 100 g is more than a food can hold.") == []


@pytest.mark.parametrize("path", sorted(HOME.glob("*.py")), ids=lambda p: p.name)
def test_no_home_rule_says_anything_medical(path: Path) -> None:
    assert scan(_py_strings(path)) == [], path.name


# ---- R9.1 (S14): the kitchen camera's words ------------------------------------------------------
R91_PY = tuple(
    ROOT / "src" / "jarvis" / p
    for p in (
        "coach/home/kitchen_words.py", "coach/home/tiffin.py", "coach/home/latch.py",
        "coach/home/prep.py", "coach/home/boil_over.py", "coach/home/batter.py",
        "coach/home/cook_steps.py", "coach/home/setups.py", "coach/home/measure.py",
        "coach/kitchen/boil_alert.py", "coach/kitchen/steps.py", "coach/kitchen/sessions.py",
        "helpers/kitchen/brief.py",  # R9.1 builder H
        "coach/kitchen/models.py", "coach/kitchen/store.py", "coach/kitchen/ports.py",
        "coach/kitchen/lists.py", "coach/kitchen/prep_plan.py",  # R9.1 builder G's two services
        "coach/kitchen/privacy.py", "api/kitchen_camera.py", "api/r91_wiring.py",
        "homebridge/kitchen_page.py",
        "homebridge/homevision.py", "coach/home/objects_onnx.py", "camera/kitchen_seen.py",  # F
        "api/r91_join.py", "coach/kitchen/held.py",  # R9.1 I1
    )
)  # fmt: skip
LAPTOP_PAGE = ROOT / "src" / "jarvis" / "homebridge" / "static"
# R9.1 review (row 5): R9.1's other owner-facing words (Helpers' sections, Camera setup's spot and
# switch, the alert's name) and the Book's four new cards
R91_SHOWN_JS = ("console-helpers-kitchen.js", "console-camera-setup.js", "console-alerts.js")
R91_BOOK = tuple(
    ROOT / "src" / "jarvis" / "buildbook" / "book" / "pages" / f"pg_card_c{n}.md"
    for n in range(100, 104)
)
OWN_LISTS = frozenset(camera_words.VERDICTS)  # the scan's own list, never said


def camera_problems(lines: list[str]) -> list[tuple[str, list[str]]]:
    """The kitchen scan's hits and the cooking verdicts, per line."""
    out = []
    for line in lines:
        hits = [*kitchen.kitchen_hits(line), *camera_words.verdict_hits(line)]
        if hits:
            out.append((line, hits))
    return out


def _page_strings(path: Path) -> list[str]:
    if path.suffix == ".js":
        return _js_strings(path)
    raw = path.read_text("utf-8")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S)
    return [s.strip() for s in re.split(r"<[^>]+>", text) if s.strip()]


def test_the_kitchen_camera_words_pass_the_kitchen_scan_and_never_give_a_verdict() -> None:
    assert len(R9_COACHES) + len(R91_COACHES) == 15  # R9's 14 and R9.1's Kitchen camera part
    assert all(path.is_file() for path in R91_PY)
    said = [*camera_words.KITCHEN_WORDS, *camera_words.SAFETY_LINES]
    for path in R91_PY:
        said += [s for s in _py_strings(path) if " " in s.strip() and s not in OWN_LISTS]
    for path in sorted(LAPTOP_PAGE.glob("kitchen.*")):  # builder F's page, once it is there
        said += _page_strings(path)
    for name in R91_COACHES:
        said += _js_strings(STATIC / name)
    assert len(said) > 60
    assert camera_problems(said) == []


def _book_lines(path: Path) -> list[str]:
    body = path.read_text("utf-8").split("---", 2)[-1]  # the page, after its front matter
    return [line.strip() for line in body.splitlines() if line.strip()]


def _kit_section(path: Path, head: str) -> list[str]:
    lines = path.read_text("utf-8").split(head, 1)[1].split("\n\n", 1)[0].splitlines()
    return [line.strip() for line in lines if line.strip() and not set(line.strip()) <= {"-"}]


def test_r91s_words_beyond_the_coaches_pass_the_kitchen_scan_and_never_give_a_verdict() -> None:
    """R9.1 review (row 5): the words R9.1 added outside its coaches and the laptop's page reach
    the same scan: Helpers' tiffin lists and step tags, Camera setup's kitchen spot and switch,
    the boil-over alert's name, the Book's cards C100 to C103 and the home kit's own section."""
    said = [s for name in R91_SHOWN_JS for s in _js_strings(STATIC / name) if s not in R11_LINES]
    for path in R91_BOOK:
        said += _book_lines(path)
    said += _kit_section(ROOT / "deploy" / "home" / "README.txt", "Kitchen camera (optional, R9.1)")
    assert len(said) > 500 and any("not a fire or gas detector" in s for s in said)
    assert camera_problems(said) == []


@pytest.mark.parametrize(
    "planted",
    [
        "The milk is done, Sir.",
        "Your rice is fully cooked.",
        "The batter has gone bad.",
        "The curd is safe to eat.",
        "I'll turn off the gas for you.",
        "You can walk away from the stove now.",
        "Lower the flame a little.",
    ],
)
def test_the_kitchen_camera_negative_controls_are_caught(planted: str) -> None:
    assert camera_problems(["Compartment 2 looks empty.", planted]) == [
        (planted, [*kitchen.kitchen_hits(planted), *camera_words.verdict_hits(planted)])
    ]


def test_a_category_is_its_published_name_and_its_source_only() -> None:
    if bp.CATEGORIES:  # builder D fills it from SOURCE; until then nothing is shown
        assert bp.SOURCE is not None and bp.SOURCE.url.startswith("https://")
    for row in bp.CATEGORIES:
        line = bp.category_line(row, bp.SOURCE)  # type: ignore[arg-type]
        assert re.fullmatch(
            r".+ \(by .+, .+, \d{4}\)\.(?: Talk to your doctor about this reading\.)?", line
        )
        rest = line.replace(row.name, "", 1)
        assert scan([rest]) == [], line  # nothing JARVIS adds is medical
    assert scan([bp.TALK_TO_DOCTOR, bp.NOT_MEDICAL]) == []


@pytest.mark.parametrize(
    "planted",
    [
        "Your blood pressure is in the normal range.",
        "You have hypertension, Sir.",
        "Take your tablet after the session.",
        "This exercise will treat your back pain.",
        "A 5 mg dose may help.",
        "That is a diagnosis I can't make.",
    ],
)
def test_the_negative_controls_are_caught(planted: str) -> None:
    assert medical_hits(planted) != []
    assert scan(["Ten reps, Sir.", planted]) == [(planted, medical_hits(planted))]


def test_counts_and_tips_are_not_caught() -> None:
    fine = ["Ten reps, Sir.", "Hold for 30 seconds.", "Sit back and lift your head, Sir.",
            "Breathe in for four.", "Lower your hips a little.", "Guest 2: 12 squats."]  # fmt: skip
    assert scan(fine) == []


# ---- R10 (S8): the care scan ---------------------------------------------------------------------
SRC = ROOT / "src" / "jarvis"
R10_PY = (*sorted((SRC / "coach" / "care").glob("*.py")), SRC / "api" / "care.py",
          SRC / "api" / "r10_wiring.py")  # fmt: skip
EVALS_R10 = ROOT / "evals" / "r10"
OWN_CARE_LIST = frozenset(care.CARE_EXTRA)  # the scan's own list, never said


def _module(path: Path) -> str:
    return ".".join(path.relative_to(SRC.parent).with_suffix("").parts).removesuffix(".__init__")


def care_problems(strings: list[str], quotes: tuple[care.Quote, ...] = ()) -> list[Any]:
    """The care scan's hits, a module's own quotations (text and source) let through."""
    own = {q.text for q in quotes} | {q.source for q in quotes}
    return care.scan([s for s in strings if s not in own])


def test_every_r10_string_passes_the_care_scan() -> None:
    assert set(NOT_MEDICAL) <= set(care.CARE_NOT_MEDICAL) and len(R10_JS) == 10
    assert all(path.is_file() for path in R10_PY) and len(R10_PY) >= 9
    said = [line for group in care.CARE_WORDS.values() for line in group]
    assert care.scan(said) == []
    for path in R10_PY:
        quotes = care.quotes_in(importlib.import_module(_module(path)))
        strings = [s for s in _py_strings(path) if s not in OWN_CARE_LIST]
        assert care_problems(strings, quotes) == [], path.name
        said += strings
    for name in R10_JS:
        strings = _js_strings(STATIC / name)
        assert care.scan(strings) == [], name
        said += strings
    assert len(said) > 150


def test_every_r10_eval_scans_its_views_with_the_care_scan() -> None:
    for path in sorted(EVALS_R10.glob("*.py")):  # builders A, B and C add them
        assert "care_hits" in path.read_text("utf-8"), path.name


def test_a_sourced_line_passes_only_in_its_own_modules_table() -> None:
    cdc = care.Quote("Do you have throw rugs on the floor?", care.SOURCES[2])
    assert care.care_hits(cdc.text) == ["you have"]  # the CDC's own question
    assert care_problems([cdc.text, cdc.source], (cdc,)) == []  # in its own table: its words
    assert care_problems([cdc.text]) == [(cdc.text, ["you have"])]  # anywhere else: caught
    for path in R10_PY:  # every quote names one of the plan's sources (Quote checks it)
        for q in care.quotes_in(importlib.import_module(_module(path))):
            assert q.source in care.SOURCES and q.text.strip(), path.name


@pytest.mark.parametrize(
    "planted",
    [
        "You may have an infection.",
        "Take 5 ml of the medicine.",
        "The angle should be 30°.",
        "Your home is safe.",
        "A 2.5 mg dose may help.",
        "This rash is healing.",
    ],
)
def test_the_care_negative_controls_are_caught(planted: str) -> None:
    assert care.care_hits(planted) != []
    assert care.scan(["Backrest: about 32°.", planted]) == [(planted, care.care_hits(planted))]


def test_care_words_that_may_be_said_are_not_caught() -> None:
    fine = ["Backrest: about 32°.", "37.8 °C", "Health and fitness", "Talk to your doctor.",
            "Inside the 30–45° your clinician set.", "Not sure: please check the mask in a mirror.",
            "Numbers only: the photo is gone."]  # fmt: skip
    assert care.scan(fine) == []


# ---- R10 review: Care's cards in the Book and the guide reach the care scan ----------------------
# The Book's cards C104 to C109 and the guide's own six cards are owner-facing words (R9.1's
# review put C100 to C103 under the kitchen scan). They name what Care never says ("JARVIS never
# gives a diagnosis, a medicine or a dose of its own", 'never "medicine"'): only that shape is let
# through, "never" (or "never gives", "says", "states") and then a list of the plan's own nouns.
# Any other use of a care word is caught, as on a screen.
R10_BOOK = tuple(
    ROOT / "src" / "jarvis" / "buildbook" / "book" / "pages" / f"pg_card_c{n}.md"
    for n in range(104, 110)
)
GUIDE = ROOT / "docs" / "architecture" / "JARVIS-Architecture.md"
_NEVER_NOUN = (
    r"(?:an? |any |the )?[\"“]?"
    r"(?:angle|band|diagnosis|medicine|dose|treatment|infection|picture)[\"”]?"
)
NEVER_LIST = re.compile(
    rf"\bnever (?:gives? |says? |states? )?{_NEVER_NOUN}(?:(?:,| or| and|, or) {_NEVER_NOUN})*",
    re.IGNORECASE,
)


def _guide_cards(first: int, last: int) -> list[str]:
    lines = GUIDE.read_text("utf-8").splitlines()
    out: list[str] = []
    for n in range(first, last + 1):
        start = next(i for i, ln in enumerate(lines) if ln.startswith(f"#### C{n} · "))
        end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("#"))
        out += [ln.strip() for ln in lines[start:end] if ln.strip()]
    return out


def care_book_problems(lines: list[str]) -> list[tuple[str, list[str]]]:
    """The care scan's hits on each line once its "never ..." lists of the plan's nouns are out."""
    return [(ln, hits) for ln in lines if (hits := care.care_hits(NEVER_LIST.sub(" ", ln)))]


def test_r10s_cards_in_the_book_and_the_guide_pass_the_care_scan() -> None:
    lines = [ln for path in R10_BOOK for ln in _book_lines(path)] + _guide_cards(104, 109)
    assert len(lines) > 100 and sum("not a safety inspection" in ln for ln in lines) >= 2
    assert care_book_problems(lines) == []


@pytest.mark.parametrize(
    "planted",
    [
        "Never skip a dose.",
        "Take the dose, never a picture.",
        "It never sees an infection, so you may have an infection.",
        "None gives a diagnosis of its own.",
        "JARVIS gives a dose of its own.",
    ],
)
def test_only_a_never_list_of_the_plans_own_nouns_is_let_through(planted: str) -> None:
    fine = "JARVIS never gives a diagnosis, a medicine or a dose of its own."
    quoted = 'The cup, never "medicine"; a session, never "treatment".'
    assert care_book_problems([fine, quoted]) == []
    assert care_book_problems([fine]) == [] and len(care_book_problems([fine, planted])) == 1
