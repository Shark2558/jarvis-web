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
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest
from r7_jsguard import tokens

from jarvis.api.console_r9_assets import R9_ASSETS
from jarvis.coach import bp
from jarvis.coach.words import COACH_WORDS, NOT_MEDICAL, SAFETY, medical_hits, scan
from jarvis.meals import words as kitchen

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
HOME = ROOT / "src" / "jarvis" / "coach" / "home"
R9_COACHES = tuple(sorted(n for n in R9_ASSETS if n.startswith("console-coach-")))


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
    if path.name in R9_COACHES:  # R9: the kitchen scan, stricter (below)
        assert kitchen.scan(_js_strings(path)) == [], path.name
        return
    assert scan(_js_strings(path)) == [], path.name


# ---- R9 (S12): the kitchen's words ------------------------------------------------------------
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


@pytest.mark.parametrize("path", sorted(HOME.glob("*.py")), ids=lambda p: p.name)
def test_no_home_rule_says_anything_medical(path: Path) -> None:
    assert scan(_py_strings(path)) == [], path.name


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
