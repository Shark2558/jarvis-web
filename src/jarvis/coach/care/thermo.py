# src/jarvis/coach/care/thermo.py
"""R10 builder A (docs/plans/r10-care.md v10.0.1 row 260, D6, D12, 4.6, 6.2; ADR-79): the
thermometer reading's server twin, and the `Bands` port.

**The sources** (`SOURCES`): the NHS's two fever pages, read on 3 Dec 2026, their own sentences
copied word for word as `Quote`s, with each page's address and review dates. A band line is the
page's own number and words and the page named, nothing added, as R8's blood-pressure categories
are: "38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026)." and
"Talk to your doctor about this reading."; none below 38 °C. The adults' page for an adult, the
children's page for a child or a baby. A baby under 3 months at 38 °C or higher, or 3 to 6 months
at 39 °C or higher, gets the children's page's urgent row first, in the plan's words naming the
page (its own row says to call the UK's 111, which is not India's: D12 keeps 112 on Care's home,
never tied to a reading). No named source makes a temperature alone an emergency (plan 12, 14).

**The rule** (`read`, the same as console-coach-thermo.js's, held equal by tests): the `digits`
lines in, one line read surely (score at least 0.8) **with one decimal point** (a thermometer
shows one; a line without it, such as 37 from a cut-off "37.8", is never a reading); its unit from
the screen's own C or F glyph, else the one he set; kept as tenths of a °C (a °F reading
converted, shown his way); a body temperature only from 32.0 to 43.9 °C (89.6 to 111.0 °F), else
"That doesn't look like a body temperature."; a screen of letters (Lo, Hi, Err: the reader's line
`{value: 0, score: 0}`) refused in its own words; anything else "I can't read that screen."

**What is kept** (`check_kept`): a camera reading is one the reader proposed (its score at least
80) and he confirmed unchanged; a number he typed or changed is `typed`, `corrected`, score 0.
Never a diagnosis, a medicine or a dose; never a band of JARVIS's own.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

from jarvis.coach.bp import TALK_TO_DOCTOR
from jarvis.coach.care import words as W
from jarvis.coach.care.ports import Refused

READ_MIN = 0.8  # the BP reading's floor (jarvis.coach.bp.READ_MIN_SCORE): a doubt is refused
BODY_C10 = (320, 439)  # 32.0 to 43.9 °C (D6)
BODY_F10 = (896, 1110)  # 89.6 to 111.0 °F
DECIMALS = 1  # a thermometer's reading shows one digit after its point
CAMERA_SCORE_MIN = 80  # a kept camera reading was proposed: the reader's score x 100
Kind = Literal["reading", "cant_read", "letters", "not_body"]
WORDS: Mapping[str, str] = {
    "cant_read": W.CANT_READ,
    "letters": W.LETTERS,
    "not_body": W.NOT_BODY,
    "talk": TALK_TO_DOCTOR,
    "camera_kept": "A camera reading is kept only as the reader proposed it.",
    "typed_kept": "A number you typed or changed is kept as typed.",
}
BAND_LINE = "{words}: {name} (by {publisher}, {title}, {year})."
URGENT_LINE = (
    "The {publisher} ({title}, {year}) says a baby this age with this temperature needs urgent "
    "medical advice. Talk to your doctor now."
)


@dataclass(frozen=True)
class Page:
    """One public page: who published it, its title and address (its own, as a `Quote`: the care
    scan reads an address's words too), when it was last reviewed and when it is next due, and its
    own sentences word for word."""

    publisher: str
    title: str
    url: W.Quote
    reviewed: date
    next_review: date
    quotes: tuple[W.Quote, ...]


@dataclass(frozen=True)
class Band:
    """A row of a page: from this temperature (tenths of a °C), for these age groups, its own
    sentence (`quote`), its number and words (`words`, `name`); `urgent` rows come first."""

    page: Page
    ages: tuple[str, ...]
    from_c10: int
    quote: W.Quote
    words: str
    name: str
    urgent: bool


_A, _C = W.SOURCES[0], W.SOURCES[1]
ADULTS = Page(
    publisher="NHS",
    title="High temperature (fever) in adults",
    url=W.Quote("https://www.nhs.uk/symptoms/fever-in-adults/", _A),
    reviewed=date(2026, 10, 19),
    next_review=date(2029, 10, 19),
    quotes=(W.Quote("A high temperature is usually considered to be 38C or above.", _A),),
)
CHILDREN = Page(
    publisher="NHS",
    title="High temperature (fever) in children",
    url=W.Quote("https://www.nhs.uk/symptoms/fever-in-children/", _C),
    reviewed=date(2024, 1, 3),
    next_review=date(2027, 1, 3),
    quotes=(
        W.Quote("A high temperature is 38C or more.", _C),
        W.Quote("Urgent advice: Call 111 if your child:", _C),
        W.Quote(
            "is under 3 months old and has a temperature of 38C or higher, or you think they "
            "have a high temperature",
            _C,
        ),
        W.Quote(
            "is 3 to 6 months old and has a temperature of 39C or higher, or you think they "
            "have a high temperature",
            _C,
        ),
    ),
)
SOURCES: tuple[Page, ...] = (ADULTS, CHILDREN)
KIDS = ("child", "baby_3_6m", "baby_under_3m")
BANDS: tuple[Band, ...] = (
    Band(CHILDREN, ("baby_under_3m",), 380, CHILDREN.quotes[2], "", "", urgent=True),
    Band(CHILDREN, ("baby_3_6m",), 390, CHILDREN.quotes[3], "", "", urgent=True),
    Band(
        ADULTS,
        ("adult",),
        380,
        ADULTS.quotes[0],
        "38 °C or above",
        "a high temperature",
        urgent=False,
    ),  # fmt: skip
    Band(
        CHILDREN, KIDS, 380, CHILDREN.quotes[0], "38 °C or more", "a high temperature", urgent=False
    ),  # fmt: skip
)


def _line(band: Band) -> str:
    p = band.page
    if band.urgent:
        return URGENT_LINE.format(publisher=p.publisher, title=p.title, year=p.reviewed.year)
    return BAND_LINE.format(words=band.words, name=band.name, publisher=p.publisher,
                            title=p.title, year=p.reviewed.year)  # fmt: skip


def lines(temp_c10: int, age_group: str) -> tuple[str, ...]:
    """The page's own lines for this reading: urgent rows first, then the band line and "Talk to
    your doctor about this reading."; () below every band (none below 38 °C)."""
    hit = [b for b in BANDS if temp_c10 >= b.from_c10 and age_group in b.ages]
    urgent = [_line(b) for b in hit if b.urgent]
    band = [_line(b) for b in hit if not b.urgent]
    return (*urgent, *band, *((TALK_TO_DOCTOR,) if band else ()))


def _day(d: date) -> str:
    return f"{d.day} {d:%B %Y}"


class NhsBands:
    """`jarvis.coach.care.ports.Bands`: the lines, and the rows the console picks them from."""

    def lines(self, temp_c10: int, age_group: str) -> tuple[str, ...]:
        return lines(temp_c10, age_group)

    def sources(self) -> list[dict[str, str]]:
        """One row per band for `GET /v1/care`'s sources (strings only): the console's thermometer
        check picks a reading's lines from them (`setup.bands`), as `lines` does here. R10 I1:
        the page under the same keys as builder B's checklist row (`use, name, publisher,
        address, reviewed`)."""
        return [
            {"use": "thermo", "name": b.page.title, "publisher": b.page.publisher,
             "address": b.page.url.text, "reviewed": _day(b.page.reviewed),
             "next_review": _day(b.page.next_review), "ages": " ".join(b.ages),
             "from_c10": str(b.from_c10), "urgent": "yes" if b.urgent else "no",
             "line": _line(b)}
            for b in BANDS
        ]  # fmt: skip


# ---- the reading's rule ------------------------------------------------------------------------
def c10_of(value: int, dp: int, unit: str) -> int | None:
    """Tenths of a °C for a line read with one decimal point in C or F, if it is a body
    temperature (D6); else None."""
    if dp != DECIMALS or unit not in ("C", "F") or not isinstance(value, int):
        return None
    if unit == "C":
        return value if BODY_C10[0] <= value <= BODY_C10[1] else None
    if not BODY_F10[0] <= value <= BODY_F10[1]:
        return None
    return math.floor((value - 320) * 5 / 9 + 0.5)  # tenths of a °F -> tenths of a °C


@dataclass(frozen=True)
class Read:
    """What the camera's lines say: a reading to confirm, or why not (`words`)."""

    kind: Kind
    temp_c10: int | None = None
    unit: str = ""
    shown: str = ""  # the number as the screen showed it, e.g. "101.3"
    score: int = 0  # the reader's score x 100
    seen: str = ""  # "screen" (its own C or F) or "setting" (the unit he set)

    @property
    def words(self) -> str:
        return "" if self.kind == "reading" else WORDS[self.kind]


def _plain(line: object) -> tuple[int, float, int, str] | None:
    if not isinstance(line, Mapping):
        return None
    value, score = line.get("value"), line.get("score")
    dp, unit = line.get("dp", 0), line.get("unit", "")
    if not (isinstance(value, int) and isinstance(score, (int, float)) and 0 <= score <= 1):
        return None
    if isinstance(value, bool) or not isinstance(dp, int) or unit not in ("", "C", "F"):
        return None
    return value, float(score), dp, str(unit)


def read(found: Any, unit: str) -> Read:
    """The proposal the camera's lines make, or a refusal (the console's rule, word for word)."""
    rows = [_plain(x) for x in found] if isinstance(found, list) else [None]
    if not rows or any(r is None for r in rows):
        return Read("cant_read")
    plain = [r for r in rows if r is not None]
    sure = [r for r in plain if r[1] >= READ_MIN and r[2] == DECIMALS]
    if not sure and any(r == (0, 0.0, 0, "") for r in plain):
        return Read("letters")
    if len(sure) != 1:
        return Read("cant_read")
    value, score, dp, seen_unit = sure[0]
    shown = f"{value // 10}.{value % 10}"
    use = seen_unit or (unit if unit in ("C", "F") else "C")
    c10, pct = c10_of(value, dp, use), math.floor(score * 100 + 0.5)
    how = "screen" if seen_unit else "setting"
    if c10 is None:
        return Read("not_body", None, use, shown, pct, how)
    return Read("reading", c10, use, shown, pct, how)


def check_kept(tally: Mapping[str, Any]) -> None:
    """A kept thermometer tally says one thing about how it was read, else `Refused`."""
    if tally.get("read") == "camera":
        if tally.get("corrected") is not False or int(tally.get("score", 0)) < CAMERA_SCORE_MIN:
            raise Refused(WORDS["camera_kept"])
    elif tally.get("corrected") is not True or tally.get("score") != 0:
        raise Refused(WORDS["typed_kept"])


__all__ = [
    "BANDS",
    "BODY_C10",
    "BODY_F10",
    "SOURCES",
    "WORDS",
    "Band",
    "NhsBands",
    "Page",
    "Read",
    "c10_of",
    "check_kept",
    "lines",
    "read",
]
