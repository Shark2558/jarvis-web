# tests/test_r8_review_book_numbers.py
"""R8 review, must-fix 5: the Book's typed-number check (`buildbook.writer.checks._numbers_ok`)
took the pack's release words (`release.label` "R8", its version and date) out of a page's text
as SUBSTRINGS, so while the release is R8 "R8.1" became " .1" and failed as a typed number.
Release ids are matched as whole tokens now; a release label like R8.1 is a label, not a number,
and a real typed number next to a release id still fails."""

from __future__ import annotations

from jarvis.buildbook.facts_model import FactPack, FactValue
from jarvis.buildbook.writer import checks

PACK = FactPack(
    values={
        "release.label": FactValue(value="R8", source="src/jarvis/__init__.py"),
        "release.version": FactValue(value="8.0.0", source="src/jarvis/__init__.py"),
        "release.date": FactValue(value="2026-11-30", source="the commit's date"),
    }
)


def test_review_the_next_release_is_a_label_while_the_release_is_r8() -> None:
    assert checks._numbers_ok("R8.1 builds the workout coaches after R8.", PACK)
    assert checks._numbers_ok("R8.1's coaches run on the phone.", PACK)
    assert checks._numbers_ok("From R8 to R8.1 nothing is lost.", PACK)


def test_review_the_release_words_still_go_as_whole_tokens() -> None:
    assert checks._numbers_ok("R8 is current; version 8.0.0, built on 2026-11-30.", PACK)
    assert checks._numbers_ok("R8's desk coach (v8.0.0).", PACK)


def test_review_a_number_glued_to_a_release_word_is_still_a_typed_number() -> None:
    assert not checks._numbers_ok("code 2026-11-301 here", PACK)  # not the date 2026-11-30
    assert not checks._numbers_ok("12026-11-30 rows", PACK)  # nor glued in front
    assert not checks._numbers_ok("R8 keeps 90 days.", PACK)  # a typed number beside it


def test_review_without_a_pack_release_a_label_is_still_a_label() -> None:
    assert checks._numbers_ok("R8.1 and R13.1 are labels.", FactPack())
