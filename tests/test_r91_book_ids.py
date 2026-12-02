# tests/test_r91_book_ids.py -- R9.1 I0 seam S16 (docs/plans/r9-1-kitchen-camera.md v9.1.1, 7.1):
# the Book's card ids take three digits (C99 was the last two-digit one; R9.1's cards start at
# C100), every pattern accepts C100, and card ids sort by number, not text, so C100 follows C99.
from __future__ import annotations

import re

import pytest
from pydantic import ValidationError

from jarvis.buildbook import facts_model
from jarvis.buildbook.facts_model import CARD_ID, CardFact, by_card, card_key
from jarvis.buildbook.gen import facts_guide, modules, pages_index
from jarvis.buildbook.writer import checks, packs

IDS = ("C100", "C99", "C01", "C10", "C101", "C11", "C09")
NUMBERED = ("C01", "C09", "C10", "C11", "C99", "C100", "C101")
GUIDE = "\n".join(
    f"#### {cid} · Part {cid}\n\n| Field | Value |\n|---|---|\n| Purpose | p |\n" for cid in IDS
)


def test_the_card_id_pattern_takes_two_or_three_digits_and_nothing_else() -> None:
    for good in ("C01", "C99", "C100", "C999"):
        assert re.fullmatch(CARD_ID.strip("^$"), good), good
        assert CardFact(id=good, title="t", module="coach").id == good
    for bad in ("C1", "C1000", "c100", "C10a", "100", ""):
        with pytest.raises(ValidationError):
            CardFact(id=bad, title="t", module="coach")


def test_c100_sorts_after_c99_by_number_not_text() -> None:
    assert sorted(IDS, key=card_key) == list(NUMBERED)
    assert by_card(IDS) == NUMBERED
    assert sorted(IDS) != list(NUMBERED)  # the control: text order puts C100 between C10 and C11
    assert card_key("C100") > card_key("C99") > card_key("C10")


def test_every_guide_reader_finds_a_three_digit_card() -> None:
    # gen/modules.py: the catalogue's ids, in number order
    assert modules.guide_cards(GUIDE) == NUMBERED
    # gen/facts_guide.py: the card heading (an old two-digit pattern would end C99's card at C100)
    assert facts_guide._HEAD.match("#### C100 · Kitchen camera on the home laptop")
    assert not facts_guide._HEAD.match("#### C1000 · Too many")
    # writer/packs.py: the card's block for a page's pack, and a page's card sources
    found = packs.cards(GUIDE, ["C100", "C99"])
    assert set(found) == {"C100", "C99"} and found["C100"].startswith("#### C100 · Part C100")
    assert "C99" not in found["C100"] and "C100" not in found["C99"]


def test_a_three_digit_card_id_is_no_stray_number_in_a_page() -> None:
    # writer/checks.py: a card id in a page's words is a name, never an unchecked number
    assert checks._CID.sub(" ", "See C100 and C99, not C1000.") == "See   and  , not C1000."


def test_the_pages_index_lists_its_cards_by_number() -> None:
    refs_of = {cid: ("src/x.py",) for cid in IDS}
    assert pages_index._citing(["src/x.py"], refs_of) == NUMBERED


def test_the_pack_reads_a_three_digit_card_source() -> None:
    assert packs.CARD_SOURCE.fullmatch("C100") and not packs.CARD_SOURCE.fullmatch("C1000")
    assert "card_key" in facts_model.__all__ and "by_card" in facts_model.__all__
