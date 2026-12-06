# tests/test_r10_seams.py -- R10 I0 seams (docs/plans/r10-care.md v10.0.1 section 7.1): S1 the
# registry's six care entries and their tallies, S3 the keyring purpose `care`, S4 the passkey
# purpose `care_open` bound to one person in Care, S6 `digits` v2's contract (a decimal point, four
# digits, the C or F glyph; the BP reading refuses both), S10 the coach store and the AI's
# coach_results tool refuse every care use case. Numbers and fixed labels only: never a word of
# his, a box, a point or a picture kept.
from __future__ import annotations

from pathlib import Path
from typing import Any, get_args

import pytest

from jarvis import keyring
from jarvis.coach import bp
from jarvis.coach import usecases as u
from jarvis.permissions.groups import PermissionRejected
from jarvis.permissions.models import CARE_OPEN_TARGET, TARGETED_PURPOSES, Purpose
from jarvis.permissions.service import purpose_binding

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "tests" / "fixtures" / "r10" / "core.mjs"
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
PERSON = "cp_0123456789ab"
NOON = 1764743400  # 3 Dec 2026, 12:00 IST
SIX = ("thermo", "fall-survey", "sleep-setup", "skin", "bed-incline", "nebuliser")


def _tally(**fields: Any) -> dict[str, Any]:
    return {"started_at": NOON, "ended_at": NOON + 120, **fields}


# ---- S1 · the registry ---------------------------------------------------------------------------
def test_the_six_care_entries_run_on_the_phone_in_his_hand() -> None:
    assert u.CARE_USES == SIX and u.R10_ROWS == (260, 261, 264, 265, 273, 278)
    want = {
        "thermo": (260, ("digits", "quality"), "still", 0.0, "thermo"),
        "fall-survey": (261, ("objects", "quality"), "still", 0.0, "fallsurvey"),
        # R10 B (S1 contract line): pose is the pane's own run, handed over in setup.person
        "sleep-setup": (264, ("objects", "quality", "measure"), "still", 0.0, "sleepcam"),
        "skin": (265, ("measure", "quality"), "still", 0.0, "skin"),
        "bed-incline": (273, ("quality",), "still", 0.0, "incline"),
        "nebuliser": (278, ("measure",), "still", 0.0, "nebuliser"),  # I1: pose only with MASK_LIVE
    }
    for uid, (row, tasks, mode, rate, js) in want.items():
        c = u.BY_ID[uid]
        assert (c.row, c.tasks, c.mode, c.rate) == (row, tasks, mode, rate), uid
        assert (c.release, c.spot, c.source) == ("R10", "care", "phone"), uid
        assert c.health and c.keeps and c.offered and c.module == f"console-coach-{js}.js", uid
        assert not {"face", "person", "embed", "colour"} & set(c.tasks)  # the pane runs `face`
    assert {c.id for c in u.USE_CASES if c.spot == "care"} == set(SIX)
    assert not set(SIX) & set(u.KITCHEN_USES)


@pytest.mark.parametrize(
    ("use", "good"),
    [
        ("thermo", _tally(temp_c10=378, unit="C", read="camera", corrected=False, score=93)),
        ("thermo", _tally(temp_c10=386, unit="F", read="typed", corrected=True, score=0)),
        ("fall-survey", _tally(room="bedroom", seen={"furniture": 1, "floor": 2, "pet": 0,
         "dim": True}, said_not=1, ticks=["rugs", "cords"], photos=2)),
        ("sleep-setup", _tally(usable=True, reasons=[], retakes=0, night=True)),
        ("sleep-setup", _tally(usable=False, reasons=["bed_left", "dark"], retakes=1, night=True)),
        ("bed-incline", _tally(angle_d10=321, way="sensor", zeroed=True, inside="yes")),
        ("bed-incline", _tally(angle_d10=0, way="photo", zeroed=False, inside="none")),
        ("nebuliser", _tally(parts_seen=3, parts_ticked=1, joins=3, mask="covers", mode="live")),
        ("nebuliser", _tally(parts_seen=0, parts_ticked=4, joins=2, mask="checklist",
         mode="checklist")),
        ("skin", _tally(reach_d10=[10, 12, 15, 29, 11, 10, 13, 14], change_d10=64, white=True,
         reviewer="nurse", matches=True)),
    ],
)  # fmt: skip
def test_each_care_tally_fits_its_model(use: str, good: dict[str, Any]) -> None:
    assert u.parse_tally(use, good) is not None


@pytest.mark.parametrize(
    ("use", "bad"),
    [
        ("thermo", _tally(temp_c10=385, unit="C", read="camera", corrected=False)),  # no score
        ("thermo", _tally(temp_c10=3850, unit="C", read="camera", corrected=False, score=90)),
        ("thermo", _tally(temp_c10=378, unit="K", read="camera", corrected=False, score=90)),
        ("thermo", _tally(temp_c10=37.8, unit="C", read="camera", corrected=False, score=90)),
        ("thermo", _tally(temp_c10=378, unit="C", read="camera", corrected=False, score=90,
         photo="data:image/jpeg;base64,AAAA")),
        ("fall-survey", _tally(room="garage", seen={"furniture": 0, "floor": 0, "pet": 0,
         "dim": False}, said_not=0, ticks=[], photos=1)),
        ("fall-survey", _tally(room="hall", seen={"furniture": 0, "floor": 0, "pet": 0,
         "dim": False, "box": [0.1, 0.2, 0.3, 0.4]}, said_not=0, ticks=[], photos=1)),
        ("fall-survey", _tally(room="hall", seen={"furniture": 0, "floor": 0, "pet": 0,
         "dim": False}, said_not=0, ticks=["Rugs on the floor"], photos=1)),
        ("fall-survey", _tally(room="hall", seen={"furniture": 0, "floor": 0, "pet": 0,
         "dim": False}, said_not=0, ticks=["rugs", "rugs"], photos=1)),
        ("fall-survey", _tally(room="hall", seen={"furniture": 0, "floor": 0, "pet": 0,
         "dim": False}, said_not=0, ticks=[], photos=4)),
        ("sleep-setup", _tally(usable=True, reasons=["moved"], retakes=0, night=True)),
        ("sleep-setup", _tally(usable=False, reasons=[], retakes=0, night=True)),
        ("sleep-setup", _tally(usable=False, reasons=["too_far"], retakes=0, night=True)),
        ("bed-incline", _tally(angle_d10=901, way="sensor", zeroed=True, inside="yes")),
        ("bed-incline", _tally(angle_d10=300, way="sensor", zeroed=True, inside="ok")),
        ("bed-incline", _tally(angle_d10=300, way="guess", zeroed=True, inside="yes")),
        ("nebuliser", _tally(parts_seen=3, parts_ticked=2, joins=3, mask="covers", mode="live")),
        ("nebuliser", _tally(parts_seen=4, parts_ticked=0, joins=3, mask="covers",
         mode="checklist")),
        ("nebuliser", _tally(parts_seen=4, parts_ticked=0, joins=4, mask="covers", mode="live")),
        ("skin", _tally(reach_d10=[10] * 7, change_d10=64, white=True, reviewer="nurse",
         matches=True)),
        ("skin", _tally(reach_d10=[9] + [10] * 7, change_d10=64, white=True, reviewer="nurse",
         matches=True)),
        ("skin", _tally(reach_d10=[10] * 8, change_d10=64, white=True, reviewer="doctor",
         matches=True)),
        ("skin", _tally(reach_d10=[10] * 8, change_d10=64, white=True, reviewer="person",
         matches=True, points=[[0.5, 0.5]])),
    ],
)  # fmt: skip
def test_a_care_tally_that_doesnt_fit_is_dropped(use: str, bad: dict[str, Any]) -> None:
    assert u.parse_tally(use, bad) is None


def test_the_listing_offers_the_care_checks() -> None:
    listed = {r["id"]: r for r in u.listing()}
    for uid in SIX:
        assert listed[uid]["spot"] == "care" and listed[uid]["release"] == "R10"
        assert listed[uid]["offered"] and listed[uid]["module"].endswith(".js")


# ---- S3 · the keyring purpose `care` -------------------------------------------------------------
def test_care_is_its_own_key_never_the_coachs() -> None:
    assert keyring.PURPOSES[-1] == "care" and keyring.PURPOSES[-2] == "coach"
    ring = keyring.Keyring(bytes(range(11, 43)))
    blob = ring.cipher("care").encrypt(b"x", aad="care_readings/u/v1")
    with pytest.raises(Exception):  # noqa: B017 - each purpose is its own key
        ring.cipher("coach").decrypt(blob, aad="care_readings/u/v1")
    assert ring.cipher("care").decrypt(blob, aad="care_readings/u/v1") == b"x"


# ---- S4 · the passkey purpose `care_open` --------------------------------------------------------
def test_care_open_is_a_targeted_purpose_bound_to_one_person() -> None:
    assert "care_open" in get_args(Purpose) and "care_open" in TARGETED_PURPOSES
    assert CARE_OPEN_TARGET == r"^(me|cp_[0-9a-f]{12})$"  # C's contract line: "me" too
    assert purpose_binding("u", "care_open", PERSON)
    other = purpose_binding("u", "care_open", "cp_ba9876543210")
    assert other != purpose_binding("u", "care_open", PERSON)  # one person's proof only


@pytest.mark.parametrize(
    "target", [None, "", "ME", "fp_0123456789ab", "cp_0123456789AB", "cp_0123", "pl_0123456789ab"]
)
def test_care_open_refuses_any_other_target(target: str | None) -> None:
    with pytest.raises(PermissionRejected):
        purpose_binding("u", "care_open", target)


def test_the_console_passkey_helper_knows_care_open() -> None:
    js = (STATIC / "console-permissions.js").read_text(encoding="utf-8")
    allowed = js.split("prove: (purpose, target)")[1][:400]
    assert "'care_open'" in allowed
    assert "'phone_link', 'device_unlock'].includes(purpose)" in js  # R7's pin holds


# ---- S10 · the coach store refuses care ----------------------------------------------------------
@pytest.mark.parametrize("use", SIX)
def test_the_coach_store_never_keeps_a_care_tally(use: str) -> None:
    from jarvis.coach.store import Dropped, item_of

    good = {
        "thermo": _tally(temp_c10=378, unit="C", read="camera", corrected=False, score=93),
        "fall-survey": _tally(room="hall", seen={"furniture": 0, "floor": 1, "pet": 0,
                              "dim": False}, said_not=0, ticks=["rugs"], photos=1),
        "sleep-setup": _tally(usable=True, reasons=[], retakes=0, night=True),
        "skin": _tally(reach_d10=[10] * 8, change_d10=12, white=True, reviewer="person",
                       matches=True),
        "bed-incline": _tally(angle_d10=321, way="sensor", zeroed=True, inside="none"),
        "nebuliser": _tally(parts_seen=4, parts_ticked=0, joins=3, mask="covers", mode="live"),
    }[use]  # fmt: skip
    assert u.parse_tally(use, good) is not None  # a good care tally...
    with pytest.raises(Dropped):  # ...is never kept under `coach` (it would reach the AI)
        item_of(use, "me", "cs_0123456789ab", good, "2026-12-03T12:00:00+05:30")


def test_the_coach_store_still_keeps_a_kitchen_tally() -> None:
    from jarvis.coach.store import item_of

    raw = _tally(items=4, missing=1, unsure=0, confirmed=True)
    got = item_of("tiffin", "me", "cs_0123456789ab", raw, "2026-12-03T12:00:00+05:30")
    assert got["use"] == "tiffin" and got["tally"]["items"] == 4


def test_the_ais_coach_results_tool_never_names_a_care_check() -> None:
    from jarvis.coach import tools

    assert not set(SIX) & set(tools.USES)
    assert not set(SIX) & set(tools.SCHEMA["properties"]["use"]["enum"])
    assert "tiffin" in tools.USES and "bp-reading" in tools.USES


# ---- S6 · `digits` v2's contract -----------------------------------------------------------------
DIGITS_GOOD = [
    {"lines": [{"value": 378, "score": 0.95, "dp": 1, "unit": "C"}]},  # 37.8 °C
    {"lines": [{"value": 1013, "score": 0.9, "dp": 1, "unit": "F"}]},  # 101.3 °F
    {"lines": [{"value": 9999, "score": 0.5, "dp": 2, "unit": ""}]},
    {"lines": [{"value": 128, "score": 0.97}, {"value": 82, "score": 0.95}]},  # v1 still fits
    {"lines": []},
]
DIGITS_BAD = [
    {"lines": [{"value": 10000, "score": 0.9, "dp": 0, "unit": ""}]},  # five digits
    {"lines": [{"value": 378, "score": 0.9, "dp": 3, "unit": "C"}]},
    {"lines": [{"value": 378, "score": 0.9, "dp": -1, "unit": "C"}]},
    {"lines": [{"value": 378, "score": 0.9, "dp": 1, "unit": "K"}]},
    {"lines": [{"value": 378, "score": 0.9, "dp": 1.5, "unit": "C"}]},
    {"lines": [{"value": 378, "score": 0.9, "dp": 1, "unit": "C", "text": "Lo"}]},
    {"lines": [{"value": 37.8, "score": 0.9}]},
    {"lines": [{"value": 1, "score": 0.9}] * 5},
]


def test_a_digit_line_carries_a_decimal_point_four_digits_and_a_unit() -> None:
    from jarvis.vision.results import DIGIT_MAX, DigitLine, DigitsData

    assert DIGIT_MAX == 9999
    line = DigitLine.model_validate({"value": 378, "score": 0.95, "dp": 1, "unit": "C"})
    assert (line.value, line.dp, line.unit) == (378, 1, "C")
    v1 = DigitLine.model_validate({"value": 128, "score": 0.97})
    assert (v1.dp, v1.unit) == (0, "")  # a v1 line reads as whole and unitless
    for good in DIGITS_GOOD:
        DigitsData.model_validate(good)
    for bad in DIGITS_BAD:
        with pytest.raises(ValueError):
            DigitsData.model_validate(bad)


def test_the_cores_digits_check_matches_the_servers() -> None:
    from r8_fakes import run_node

    assert run_node(CORE, "mod.digitsChecks", DIGITS_GOOD) == [True] * len(DIGITS_GOOD)
    assert run_node(CORE, "mod.digitsChecks", DIGITS_BAD) == [False] * len(DIGITS_BAD)
    assert run_node(CORE, "mod.taskVersion", "digits") == 2


def test_the_bp_reading_refuses_a_decimal_point_or_a_unit() -> None:
    from r8_fakes import run_node

    whole = [(128, 0.97, 0, ""), (82, 0.95, 0, ""), (71, 0.9, 0, "")]
    assert bp.proposal_from_digits(whole) == bp.BpProposal(systolic=128, diastolic=82, pulse=71)
    assert bp.proposal_from_digits([(128, 0.97), (82, 0.95), (71, 0.9)]) is not None  # v1 pairs
    cases = [
        whole,
        [(128, 0.97, 1, ""), (82, 0.95, 0, ""), (71, 0.9, 0, "")],  # 12.8 is never a guess
        [(128, 0.97, 0, ""), (82, 0.95, 0, "C"), (71, 0.9, 0, "")],  # a monitor shows no C
        [(128, 0.97, 0, ""), (82, 0.95, 0, ""), (71, 0.9, 2, "F")],
    ]
    for lines in cases[1:]:
        assert bp.proposal_from_digits(lines) is None, lines
    for lines in cases:
        js = run_node(
            "console-coach-bp.js",
            "mod.proposal",
            [{"value": v, "score": s, "dp": d, "unit": n} for v, s, d, n in lines],
        )
        py = bp.proposal_from_digits(lines)
        assert js == (py.model_dump() if py else None), lines


def test_the_contract_line_names_digits_v2() -> None:
    doc = (ROOT / "docs" / "plans" / "r7-integration" / "INTEGRATION-B.md").read_text("utf-8")
    contract = doc[doc.index("## 3. Contract files") : doc.index("## Change log")]
    assert "R10 I0's contract lines" in contract and "`digits` v2" in contract
    assert "| v10.0.1 |" in doc[doc.index("## Change log") :]


# ---- S13 · the seams notes and the rows' words ---------------------------------------------------
def test_the_seams_notes_and_the_rows_are_written() -> None:
    import re

    notes = ROOT / "docs" / "plans" / "r10-integration"
    seams = (notes / "I0-SEAMS.md").read_text(encoding="utf-8")
    rows = (notes / "ROWS.md").read_text(encoding="utf-8")
    for text in (seams, rows):
        # v10.0.1 (the hotfix's contract lines): a later edition carries its own day
        assert re.match(r"Version v10\.0\.\d+ · \d{1,2} Dec 2026, ", text)
        assert "· Release R10 ·" in text
        assert "## Change log" in text and "| v10.0.1 |" in text
    for s in range(1, 15):
        assert f"### S{s} ·" in seams, s
    assert "## Contract lines" in seams and "## Differences from the plan" in seams
    for row, sheet in ((260, "HC-94"), (261, "HC-20"), (264, "HC-117"), (265, "HC-45"),
                       (273, "HC-110"), (278, "HC-80")):  # fmt: skip
        assert f"| {row} |" in rows and sheet in rows, row
    assert "Clinical body photographs require heightened access restrictions." in rows
