# tests/test_r63_modules.py -- R6.3 I0 seam 4 (docs/plans/r6-3-book-content.md D3, Phase A §9.4):
# the module map `buildbook/gen/modules.py`. Nineteen modules (Phase A's 17, Wardrobe & Try-on,
# C69-C73, and R18's Phone calls, C74-C78; R5.2's C79-C83 extend Voice); every card of the real
# guide in exactly one; a card in no module or in two is a GenError, so a new card is placed before
# its release's book builds. A and D read it.
from __future__ import annotations

import re
from pathlib import Path

import pytest

from jarvis.buildbook.facts_model import PAGE_ID
from jarvis.buildbook.gen import modules
from jarvis.buildbook.gen.repo import GenError
from jarvis.buildbook.tour_model import HIGHLIGHTS

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "architecture" / "JARVIS-Architecture.md"


def test_twenty_modules_with_wardrobe_phone_calls_then_the_coaches_last() -> None:
    assert len(modules.MODULES) == 20 and len({m.id for m in modules.MODULES}) == 20
    wardrobe, calls, coach = modules.MODULES[-3:]
    assert (wardrobe.id, wardrobe.title) == ("wardrobe", "Wardrobe & Try-on")
    assert wardrobe.cards == ("C69", "C70", "C71", "C72", "C73")
    assert (calls.id, calls.title) == ("calls", "Phone calls")  # R18
    assert calls.cards == ("C74", "C75", "C76", "C77", "C78")
    assert (coach.id, coach.title) == ("coach", "Camera coaches and vision")  # R8
    assert coach.cards == (
        "C84",
        "C85",
        "C86",
        "C87",
        "C88",
        "C89",
        "C91",
        "C92",
        "C93",
        "C94",
        "C95",
        "C96",
        "C97",
        "C98",
        "C99",
        "C100",  # R9.1: the kitchen camera
        "C101",
        "C102",
        "C103",
        "C104",  # R10: Care
        "C105",
        "C106",
        "C107",
        "C108",
        "C109",
    )
    # R5.2 extends Voice (its laptop parts sit with their domain, as C17, C39 and C77 do)
    voice = next(m for m in modules.MODULES if m.id == "voice")
    assert voice.title == "Voice"
    assert voice.cards == ("C05", "C06", "C79", "C80", "C81", "C82", "C83")
    assert all(re.fullmatch(PAGE_ID, f"pg_module_{m.id}") for m in modules.MODULES)


def test_every_card_of_the_real_guide_is_in_exactly_one_module() -> None:
    cards = modules.guide_cards(GUIDE.read_text(encoding="utf-8"))
    assert (
        len(cards) == 109 and cards[0] == "C01" and cards[-1] == "C109"
    )  # R8: C84-C90; R8.1: C91-C95; R9: C96-C99; R9.1: C100-C103, the first three-digit ids;
    # R10: C104-C109
    modules.check(cards)  # no GenError
    assert modules.module_of("C16") == "brain" and modules.module_of("C57") == "book"
    assert modules.module_of("C76") == "calls" and modules.module_of("C81") == "voice"
    assert modules.module_of("C87") == "coach" and modules.module_of("C90") == "console"  # R8"
    assert modules.module_of("C91") == "coach" and modules.module_of("C95") == "coach"  # R8.1
    assert modules.module_of("C96") == "coach" and modules.module_of("C99") == "coach"  # R9
    assert modules.module_of("C100") == "coach" and modules.module_of("C103") == "coach"  # R9.1
    assert modules.module_of("C104") == "coach" and modules.module_of("C109") == "coach"  # R10


def test_a_card_in_no_module_fails_the_generator() -> None:
    # R9 placed C96-C99, the last two-digit ids: C00, never a card, stands for a new one
    with pytest.raises(GenError, match="cards in no module.*C00"):
        modules.check(("C00", "C01"), table=(modules.Module("console", "Console", ("C01",)),))


def test_a_card_in_two_modules_fails_the_generator() -> None:
    twice = (*modules.MODULES, modules.Module("extra", "Extra", ("C16",)))
    with pytest.raises(GenError, match="C16"):
        modules.check(("C16",), table=twice)


def test_a_module_naming_a_card_the_guide_lacks_fails_too() -> None:
    with pytest.raises(GenError, match="C02"):
        modules.check(("C01",), table=(modules.Module("console", "Console", ("C01", "C02")),))


def test_the_tours_seven_highlights_and_the_thirteen_others() -> None:
    assert len(modules.TOUR_HIGHLIGHTS) == len(HIGHLIGHTS) == 7
    assert modules.TOUR_HIGHLIGHTS == (
        "voice",
        "approvals",
        "memory",
        "vault",
        "home",
        "android",
        "wardrobe",
    )
    others = modules.others()
    assert len(others) == 13 and not set(others) & set(modules.TOUR_HIGHLIGHTS)
    assert others[-2:] == ("calls", "coach")  # R18, R8: neither is one of his seven highlights
    assert [m.id for m in modules.MODULES if m.id in others] == list(others)  # the map's order


def test_the_guide_reader_takes_card_headings_only() -> None:
    text = "#### C02 · Two\n\n### C03 · not a card\n#### C01 · One (R6)\n#### Not a card\n"
    assert modules.guide_cards(text) == ("C01", "C02")
