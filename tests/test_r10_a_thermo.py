# tests/test_r10_a_thermo.py -- R10 builder A (docs/plans/r10-care.md v10.0.1 rows 260, D6, D12,
# 4.6, 6.2; ADR-79): the thermometer's server twin. `thermo.SOURCES` are the NHS's two fever pages,
# their own words as `Quote`s with each page's address and review date; the band lines name the
# page and say only its number and words ("38 °C or above: a high temperature (by NHS, ...)."),
# none below 38 °C, a baby's urgent row first; `read` turns the `digits` lines into a proposal or
# a refusal (can't read, letters, not a body temperature) exactly as console-coach-thermo.js does;
# `check_kept` holds what a confirmed or typed reading may say. Never a diagnosis or a dose.
from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import pytest

from jarvis.coach.bp import TALK_TO_DOCTOR
from jarvis.coach.care import thermo as T
from jarvis.coach.care import words as W
from jarvis.coach.care.ports import Bands, Refused

ADULT = "38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026)."
CHILD = "38 °C or more: a high temperature (by NHS, High temperature (fever) in children, 2024)."
STATIC_JS = Path(__file__).resolve().parents[1] / "src/jarvis/api/static/console-coach-thermo.js"
URGENT = ("The NHS (High temperature (fever) in children, 2024) says a baby this age with this "
          "temperature needs urgent medical advice. Talk to your doctor now.")  # fmt: skip


# ---- the sources, word for word ---------------------------------------------------------------
def test_the_two_nhs_pages_are_recorded_with_address_and_review_date() -> None:
    adults, children = T.SOURCES
    assert (adults.publisher, adults.title) == ("NHS", "High temperature (fever) in adults")
    assert adults.url.text == "https://www.nhs.uk/symptoms/fever-in-adults/"
    assert (adults.reviewed, adults.next_review) == (date(2026, 10, 19), date(2029, 10, 19))
    assert (children.publisher, children.title) == ("NHS", "High temperature (fever) in children")
    assert children.url.text == "https://www.nhs.uk/symptoms/fever-in-children/"
    assert (children.reviewed, children.next_review) == (date(2024, 1, 3), date(2027, 1, 3))
    assert [q.text for q in adults.quotes] == [
        "A high temperature is usually considered to be 38C or above."
    ]
    assert [q.text for q in children.quotes] == [
        "A high temperature is 38C or more.",
        "Urgent advice: Call 111 if your child:",
        "is under 3 months old and has a temperature of 38C or higher, or you think they have a "
        "high temperature",
        "is 3 to 6 months old and has a temperature of 39C or higher, or you think they have a "
        "high temperature",
    ]
    assert {q.source for q in adults.quotes} == {W.SOURCES[0]}
    assert {q.source for q in children.quotes} == {W.SOURCES[1]}
    assert set(W.quotes_in(T)) == {
        *adults.quotes,
        *children.quotes,
        adults.url,
        children.url,
    }  # nothing quoted elsewhere


def test_each_band_says_only_its_pages_own_number_and_words() -> None:
    assert [(b.page.title[-8:], b.ages, b.from_c10, b.urgent) for b in T.BANDS] == [
        ("children", ("baby_under_3m",), 380, True),
        ("children", ("baby_3_6m",), 390, True),
        ("n adults", ("adult",), 380, False),
        ("children", ("child", "baby_3_6m", "baby_under_3m"), 380, False),
    ]
    for band in T.BANDS:
        assert band.quote in band.page.quotes  # the row's own sentence on its own page
        number = f"{band.from_c10 // 10}C"
        assert number in band.quote.text
        if not band.urgent:  # "38 °C or above" is the page's "38C or above", the glyph aside
            assert band.words.replace(" °C", "C") in band.quote.text
            assert band.name in band.quote.text.lower()


# ---- the lines --------------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("c10", "age", "want"),
    [
        (379, "adult", ()),
        (379, "baby_under_3m", ()),  # none below 38 °C (D6)
        (380, "adult", (ADULT, TALK_TO_DOCTOR)),
        (439, "adult", (ADULT, TALK_TO_DOCTOR)),
        (380, "child", (CHILD, TALK_TO_DOCTOR)),
        (389, "baby_3_6m", (CHILD, TALK_TO_DOCTOR)),  # 3 to 6 months: urgent from 39 °C
        (390, "baby_3_6m", (URGENT, CHILD, TALK_TO_DOCTOR)),
        (380, "baby_under_3m", (URGENT, CHILD, TALK_TO_DOCTOR)),  # under 3 months: from 38 °C
        (395, "child", (CHILD, TALK_TO_DOCTOR)),
    ],
)
def test_the_lines_for_a_reading_and_an_age_group(
    c10: int, age: str, want: tuple[str, ...]
) -> None:
    assert T.lines(c10, age) == want
    assert T.NhsBands().lines(c10, age) == want


def test_the_bands_port_and_its_sources_for_the_console() -> None:
    port: Bands = T.NhsBands()
    rows = port.sources()
    assert all(isinstance(v, str) for row in rows for v in row.values())
    assert {r["use"] for r in rows} == {"thermo"} and len(rows) == len(T.BANDS)
    assert rows[0]["address"] == "https://www.nhs.uk/symptoms/fever-in-children/"
    assert rows[0]["name"] == "High temperature (fever) in children"  # I1: B's source keys
    assert {r["reviewed"] for r in rows} == {"19 October 2026", "3 January 2024"}

    def pick(c10: int, age: str) -> tuple[str, ...]:  # what the console does with these rows
        hit = [r for r in rows if c10 >= int(r["from_c10"]) and age in r["ages"].split()]
        urgent = [r["line"] for r in hit if r["urgent"] == "yes"]
        band = [r["line"] for r in hit if r["urgent"] == "no"]
        return (*urgent, *band, *([TALK_TO_DOCTOR] if band else []))

    for c10 in range(320, 440):
        for age in ("adult", "child", "baby_3_6m", "baby_under_3m"):
            assert pick(c10, age) == T.lines(c10, age), (c10, age)


def test_every_thermometer_line_passes_the_care_scan() -> None:
    said = [line for c10 in (380, 390) for age in ("adult", "baby_under_3m", "baby_3_6m")
            for line in T.lines(c10, age)]  # fmt: skip
    said += [T.WORDS[k] for k in T.WORDS]
    assert len(said) > 10 and W.scan(said) == []


# ---- the reading's rule -----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("value", "dp", "unit", "c10"),
    [
        (378, 1, "C", 378),
        (320, 1, "C", 320),
        (439, 1, "C", 439),
        (319, 1, "C", None),
        (440, 1, "C", None),
        (1004, 1, "F", 380),  # 100.4 °F is 38.0 °C
        (1003, 1, "F", 379),
        (986, 1, "F", 370),
        (896, 1, "F", 320),  # 89.6 °F to 111.0 °F (D6)
        (1110, 1, "F", 439),
        (895, 1, "F", None),
        (1111, 1, "F", None),
        (378, 1, "", None),
        (378, 0, "C", None),  # a thermometer shows a decimal point: none, no reading
        (3780, 2, "C", None),
    ],
)
def test_tenths_of_a_degree_c_from_a_lines_digits(
    value: int, dp: int, unit: str, c10: int | None
) -> None:
    assert T.c10_of(value, dp, unit) == c10


def _line(value: int, score: float = 0.93, dp: int = 1, unit: str = "") -> dict[str, Any]:
    return {"value": value, "score": score, "dp": dp, "unit": unit}


@pytest.mark.parametrize(
    ("lines", "unit", "want"),
    [
        ([_line(378, unit="C")], "F", ("reading", 378, "C", "37.8", 93, "screen")),
        ([_line(378)], "C", ("reading", 378, "C", "37.8", 93, "setting")),
        ([_line(1013, 0.88, unit="F")], "C", ("reading", 385, "F", "101.3", 88, "screen")),
        ([_line(986)], "F", ("reading", 370, "F", "98.6", 93, "setting")),
        ([_line(986)], "C", ("not_body", None, "C", "98.6", 93, "setting")),  # 98.6 °C: no
        ([_line(254, unit="C")], "C", ("not_body", None, "C", "25.4", 93, "screen")),
        ([_line(385, dp=0, unit="C")], "C", ("cant_read", None, "", "", 0, "")),  # 385 °C
        ([_line(378, 0.79, unit="C")], "C", ("cant_read", None, "", "", 0, "")),  # a doubt
        ([_line(378), _line(371)], "C", ("cant_read", None, "", "", 0, "")),  # which one?
        (
            [_line(12, 0.9, dp=0), _line(378, unit="C")],
            "C",
            ("reading", 378, "C", "37.8", 93, "screen"),
        ),  # fmt: skip
        ([], "C", ("cant_read", None, "", "", 0, "")),
        ([{"value": 0, "score": 0, "dp": 0, "unit": ""}], "C", ("letters", None, "", "", 0, "")),
        ([{"value": 0, "score": 0.0}], "C", ("letters", None, "", "", 0, "")),  # a v1-shaped line
        ([_line(378, 1.5)], "C", ("cant_read", None, "", "", 0, "")),  # not a score
        ("37.8", "C", ("cant_read", None, "", "", 0, "")),
    ],
)
def test_the_rule_reads_one_sure_line_with_a_decimal_point_or_refuses(
    lines: Any, unit: str, want: tuple[Any, ...]
) -> None:
    got = T.read(lines, unit)
    assert (got.kind, got.temp_c10, got.unit, got.shown, got.score, got.seen) == want
    assert got.words == {"reading": "", "cant_read": W.CANT_READ, "letters": W.LETTERS,
                         "not_body": W.NOT_BODY}[got.kind]  # fmt: skip


# ---- what is kept -----------------------------------------------------------------------------
def _tally(**kw: Any) -> dict[str, Any]:
    return {"started_at": 1764730000, "ended_at": 1764730060, "temp_c10": 378, "unit": "C",
            "read": "camera", "corrected": False, "score": 92, **kw}  # fmt: skip


@pytest.mark.parametrize(
    "kw",
    [
        {},
        {"read": "typed", "corrected": True, "score": 0},
        {"unit": "F", "temp_c10": 385},
        {"score": 80},
    ],
)
def test_a_kept_reading_says_how_it_was_read(kw: dict[str, Any]) -> None:
    T.check_kept(_tally(**kw))  # no refusal


@pytest.mark.parametrize(
    "kw",
    [
        {"score": 79},  # the camera proposes only a line read surely
        {"corrected": True},  # a changed number is a typed one
        {"read": "typed", "corrected": True, "score": 40},  # typed: no reader's score
        {"read": "typed", "corrected": False, "score": 0},  # typed counts as corrected
    ],
)
def test_a_kept_reading_that_says_two_things_is_refused(kw: dict[str, Any]) -> None:
    with pytest.raises(Refused) as got:
        T.check_kept(_tally(**kw))
    assert W.scan([str(got.value)]) == [] and "pydantic" not in str(got.value).lower()


# ---- console-coach-thermo.js: the same rule, the NHS's lines from the server, the plan's words --
THERMO_JS = "tests/fixtures/r10/thermo.mjs"
SETUP = {"box": {"x": 0.1, "y": 0.2, "w": 0.8, "h": 0.4}, "unit": "C", "age_group": "adult"}


def _propose(lines: Any, **setup: Any) -> dict[str, Any]:
    from r10_fakes import ROOT, run_node

    got: dict[str, Any] = run_node(ROOT / THERMO_JS, "mod.propose", lines, {**SETUP, **setup})
    return got


def _texts(view: list[dict[str, Any]]) -> list[str]:
    return [w["text"] for w in view if "text" in w]


def test_the_use_case_registers_thermo_and_says_fit_the_screen_first() -> None:
    from r10_fakes import ROOT, run_node

    got = run_node(ROOT / THERMO_JS, "mod.empty")
    for state in (got["none"], got["other"]):
        assert state == {"view": [{"kind": "tip", "text": W.FIT_SCREEN}], "tally": None}
    shown = _propose([_line(378, unit="C")])
    assert (shown["id"], shown["tasks"]) == ("thermo", ["digits", "quality"])


@pytest.mark.parametrize(
    ("lines", "unit"),
    [
        ([_line(378, unit="C")], "F"),
        ([_line(378)], "C"),
        ([_line(1013, 0.88, unit="F")], "C"),
        ([_line(986)], "F"),
        ([_line(986)], "C"),
        ([_line(254, unit="C")], "C"),
        ([_line(385, dp=0, unit="C")], "C"),
        ([_line(378, 0.79, unit="C")], "C"),
        ([_line(378), _line(371)], "C"),
        ([_line(12, 0.9, dp=0), _line(378, unit="C")], "C"),
        ([], "C"),
        ([{"value": 0, "score": 0, "dp": 0, "unit": ""}], "C"),
        ([_line(378, 0.885, unit="C")], "C"),  # x.5 rounds the same way on both sides
        ([_line(1004, unit="F")], "C"),
        (None, "C"),  # the task failed its check: no lines
    ],
)
def test_the_console_rule_is_the_servers_rule(lines: Any, unit: str) -> None:
    shown = _propose(lines, unit=unit)
    want = T.read(lines if lines is not None else [], unit)
    texts = _texts(shown["view"])
    if want.kind != "reading":
        assert shown["tally"] is None and texts == [want.words]
        return
    tally = shown["tally"]
    assert (tally["temp_c10"], tally["unit"], tally["score"]) == (
        want.temp_c10,
        want.unit,
        want.score,
    )
    assert (tally["read"], tally["corrected"]) == ("camera", False)
    from jarvis.coach.usecases import parse_tally

    assert parse_tally("thermo", tally) is not None
    T.check_kept(tally)  # what the pane sends on Confirm is what the server keeps
    big = next(w for w in shown["view"] if w["kind"] == "big")
    assert (str(big["n"]), big["word"]) == (want.shown, f"°{want.unit}")
    assert W.IS_THIS_RIGHT in texts
    how = "from the screen" if want.seen == "screen" else "as you set it"
    assert f"read by the camera · °{want.unit} {how}" in texts


@pytest.mark.parametrize("age", ["adult", "child", "baby_3_6m", "baby_under_3m"])
@pytest.mark.parametrize("c10", [375, 379, 380, 389, 390, 401])
def test_the_band_lines_are_the_servers_nhs_lines_urgent_first(age: str, c10: int) -> None:
    bands = [r for r in T.NhsBands().sources() if r["use"] == "thermo"]
    shown = _propose([_line(c10, unit="C")], age_group=age, bands=bands)
    roles = [(w.get("role"), w["text"]) for w in shown["view"] if w["kind"] == "line"]
    want = T.lines(c10, age)
    urgent = [t for r, t in roles if r == "urgent"]
    told = urgent + [t for r, t in roles if r in ("band", "talk")]
    assert tuple(told) == want
    if urgent:  # a baby's urgent row comes before anything else
        assert shown["view"][0] == {"kind": "line", "role": "urgent", "text": urgent[0]}
    assert len(shown["view"]) <= 8 and W.scan(_texts(shown["view"])) == []


def test_without_the_servers_rows_no_band_line_is_made_up() -> None:
    shown = _propose([_line(395, unit="C")], age_group="baby_under_3m", bands=[])
    assert [w.get("role") for w in shown["view"]] == ["ask", "reading", "how"]
    assert shown["tally"]["temp_c10"] == 395


def test_the_console_words_are_the_plans_fixed_lines() -> None:
    js = (STATIC_JS).read_text(encoding="utf-8")
    for line in (W.FIT_SCREEN, W.IS_THIS_RIGHT, W.CANT_READ, W.LETTERS, W.NOT_BODY, TALK_TO_DOCTOR):
        assert f'"{line}"' in js or f"'{line}'" in js, line
    from r7_jsguard import tokens

    strings = " ".join(t.text for t in tokens(js) if t.kind in ("str", "tmpl"))
    for word in ("NHS", "High temperature", "38C", "112", "fever"):
        assert word not in strings, word  # a source's words come only from the server's rows
