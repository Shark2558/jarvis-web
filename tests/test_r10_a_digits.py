# tests/test_r10_a_digits.py -- R10 builder A (docs/plans/r10-care.md v10.0.1 4.7, D6, 11 item 8;
# ADR-76; seam S6's body): `digits` v2 in console-vision-r8.js, in Node. A thermometer's screen is
# read with its decimal point (`dp`), up to four digits and the C or F glyph at the line's right
# end (as segments after a degree square, or as a printed icon); a screen of letters (Lo, Hi, Err)
# is the line {value: 0, score: 0}, never a number; a digit cut off at the edge never reads as a
# sure number. **The BP reading must not change**: R8's own screens read exactly as the v1 body
# read them at r10-i0 (tests/fixtures/r10/bp_v1.mjs), and the BP rule still refuses a decimal.
# Every screen here is made up (tests/fixtures/r10/thermo.mjs).
from __future__ import annotations

from typing import Any

import pytest
from r10_fakes import FIXTURES, run_node

from jarvis.coach import bp
from jarvis.coach.care import thermo

THERMO = FIXTURES / "thermo.mjs"
SURE = 0.8


def _read(*screens: dict[str, Any]) -> list[dict[str, Any]]:
    got: list[dict[str, Any]] = run_node(THERMO, "mod.readScreens", list(screens))
    return got


def _sure(lines: list[dict[str, Any]]) -> list[tuple[int, int, str]]:
    return [(x["value"], x.get("dp", 0), x.get("unit", "")) for x in lines if x["score"] >= SURE]


@pytest.mark.parametrize(
    ("screen", "want"),
    [
        ({"text": "37.8", "unit": "C"}, (378, 1, "C")),
        ({"text": "36.4", "unit": "C", "kind": "led"}, (364, 1, "C")),
        ({"text": "38.1", "unit": "C", "kind": "green", "slant": 0}, (381, 1, "C")),
        ({"text": "39.0", "unit": "C", "kind": "blue", "ghost": 0.12}, (390, 1, "C")),
        ({"text": "101.3", "unit": "F"}, (1013, 1, "F")),
        ({"text": "98.6", "unit": "F", "unitStyle": "icon"}, (986, 1, "F")),
        (
            {"text": "37.2", "unit": "C", "unitStyle": "icon", "battery": True, "memory": True},
            (372, 1, "C"),
        ),  # fmt: skip
        ({"text": "35.9", "unit": "", "unitStyle": "none"}, (359, 1, "")),
        ({"text": "37.1", "unit": "C"}, (371, 1, "C")),  # a one after the point
        ({"text": "41.7", "unit": "C", "tilt": 6}, (417, 1, "C")),
    ],
)
def test_a_thermometers_reading_with_its_point_and_its_unit(
    screen: dict[str, Any], want: tuple[int, int, str]
) -> None:
    (got,) = _read({**screen, "seed": 3})
    assert _sure(got["lines"]) == [want], got


@pytest.mark.parametrize("text", ["Lo", "Hi", "Err"])
def test_a_screen_of_letters_is_the_letters_line_never_a_number(text: str) -> None:
    (got,) = _read({"text": text, "unit": "", "unitStyle": "none", "seed": 5})
    assert got["lines"] == [{"value": 0, "score": 0, "dp": 0, "unit": ""}], got
    assert thermo.read(got["lines"], "C").kind == "letters"


@pytest.mark.parametrize("cut", ["left", "right"])
@pytest.mark.parametrize("text", ["37.8", "38.6", "101.3", "36.0"])
def test_a_digit_cut_off_at_the_edge_is_never_a_reading(cut: str, text: str) -> None:
    (got,) = _read({"text": text, "unit": "F" if len(text) == 5 else "C", "cut": cut, "seed": 9})
    assert thermo.read(got["lines"], "C").kind != "reading", got


def test_what_the_reader_gives_passes_the_engines_own_check() -> None:
    screens = [{"text": "37.8"}, {"text": "101.3", "unit": "F"}, {"text": "Lo", "unit": ""}]
    assert run_node(THERMO, "mod.linesPassTheCore", screens) == [True, True, True]


def test_the_bp_reading_is_unchanged_on_r8s_own_screens() -> None:
    """R8's 300 desk screens, its three accuracy sets and its two monitor sets, read again with
    digits v2's body: every line the same value and score as the v1 body read (r10-i0)."""
    was = run_node(THERMO, "mod.bpBaseline")
    now = run_node(THERMO, "mod.bpSets")
    assert sorted(now["sets"]) == sorted(was["sets"]) and len(now["sets"]["desk-77"]) == 300
    for name, screens in was["sets"].items():
        changed = [i for i, lines in enumerate(screens) if now["sets"][name][i] != lines]
        assert changed == [], (name, changed[:5], [now["sets"][name][i] for i in changed[:3]])
    assert now["monitors"] == was["monitors"]


def test_the_bp_rule_still_refuses_a_decimal_or_a_unit() -> None:
    lines = [(128, 0.97, 0, ""), (82, 0.95, 0, ""), (71, 0.9, 0, "")]
    assert bp.proposal_from_digits(lines) is not None
    assert bp.proposal_from_digits([(1280, 0.97, 1, ""), *lines[1:]]) is None
    assert bp.proposal_from_digits([(128, 0.97, 0, "C"), *lines[1:]]) is None
