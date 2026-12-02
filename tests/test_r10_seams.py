# tests/test_r10_seams.py -- R10 I0 seams (docs/plans/r10-care.md v10.0.1 section 7.1): S1 the
# registry's six care entries and their tallies, S3 the keyring purpose `care`, S4 the passkey
# purpose `care_open` bound to one person in Care, S10 the coach store and the AI's coach_results
# tool refuse every care use case. Numbers and fixed labels only: never a word of
# his, a box, a point or a picture kept.
from __future__ import annotations

from pathlib import Path
from typing import Any, get_args

import pytest

from jarvis import keyring
from jarvis.coach import usecases as u
from jarvis.permissions.groups import PermissionRejected
from jarvis.permissions.models import CARE_OPEN_TARGET, TARGETED_PURPOSES, Purpose
from jarvis.permissions.service import purpose_binding

ROOT = Path(__file__).resolve().parents[1]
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
        "sleep-setup": (264, ("objects", "pose", "quality", "measure"), "still", 0.0, "sleepcam"),
        "skin": (265, ("measure", "quality"), "still", 0.0, "skin"),
        "bed-incline": (273, ("quality",), "still", 0.0, "incline"),
        "nebuliser": (278, ("pose", "measure"), "live", 5.0, "nebuliser"),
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
    assert CARE_OPEN_TARGET == r"^cp_[0-9a-f]{12}$"
    assert purpose_binding("u", "care_open", PERSON)
    other = purpose_binding("u", "care_open", "cp_ba9876543210")
    assert other != purpose_binding("u", "care_open", PERSON)  # one person's proof only


@pytest.mark.parametrize(
    "target", [None, "", "me", "fp_0123456789ab", "cp_0123456789AB", "cp_0123", "pl_0123456789ab"]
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
