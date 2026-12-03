# tests/test_r10_b_incline.py -- R10 builder B, row 273 (docs/plans/r10-care.md v10.0.1 sections 2,
# 4.6, 4.8, D9, 6.2; ROWS.md): the head-of-bed incline. The SENSOR way (console-coach-tilt.js,
# pure): the phone's gravity, 2 s still (a wobble over 0.3 m/s2 is "Hold still", never a reading),
# flat on the mattress (Zero) then flat along the backrest (Measure); the angle is the one between
# the two, so the mattress's own tilt is taken out whichever way it leans. The PHOTO way
# (console-coach-incline.js, through the REAL port core): his four taps, x scaled by the photo's
# aspect, the phone within 5 degrees of upright or refused. The target only as HIS CLINICIAN set it:
# inside, below or above; with none, "JARVIS never suggests one". The server twin
# (jarvis.coach.care.setups): the same words and rule, and a kept reading's verdict must agree with
# the person's range. Made-up streams and photos only (tests/fixtures/r10/tilt.mjs).
from __future__ import annotations

import math
from typing import Any

import pytest
from r7_fakes_b import pure_problems, use_case_problems
from r10_fakes import FIXTURES, STATIC, run_node

from jarvis.coach.care import setups
from jarvis.coach.care import words as W
from jarvis.coach.care.models import Clinician
from jarvis.coach.usecases import BY_ID, parse_tally

TILT = "console-coach-tilt.js"
USE = "console-coach-incline.js"
G = 9.80665
RANGE = {"bed_from": 30, "bed_to": 45}


def _flat(deg: float, n: int = 120, wobble: float = 0.0) -> list[dict[str, float]]:
    """A phone lying still, its screen tilted `deg` from level about its width; `wobble` m/s2 on
    every other sample."""
    a = math.radians(deg)
    return [
        {"x": 0.0, "y": G * math.sin(a) + (wobble if i % 2 else -wobble), "z": G * math.cos(a)}
        for i in range(n)
    ]


def _tilt(call: str, *args: Any) -> Any:
    return run_node(TILT, f"mod.{call}", *args)


# ---- the sensor way ------------------------------------------------------------------------------
def test_a_still_phone_gives_its_tilt_from_level_and_a_wobble_or_too_few_samples_give_none() -> (
    None
):
    assert _tilt("angleOf", _flat(0)) == 0
    assert _tilt("angleOf", _flat(32)) == 320
    assert _tilt("angleOf", _flat(32, wobble=0.2)) == 320  # sensor noise under the spread
    assert _tilt("angleOf", _flat(32, wobble=0.5)) is None  # "Hold still": never a reading
    assert _tilt("angleOf", _flat(32, n=20)) is None  # too few samples
    assert (
        _tilt("angleOf", [{"x": 0, "y": 0, "z": 3.0}] * 120) is None
    )  # not gravity alone (falling, carried)
    assert (
        _tilt("angleOf", [*_flat(10), {"x": "9", "y": 0, "z": 0}]) is None
    )  # a bad sample: no reading


def test_the_zero_takes_the_mattresss_own_tilt_out_whichever_way_it_leans() -> None:
    got = run_node(FIXTURES / "tilt.mjs", "tilt.sensorRun", {"split": "tuning", "n": 40})
    errors = [abs(c["got"] - c["truth"]) for c in got if c["got"] is not None and not c["turned"]]
    assert (
        len(errors) >= 36 and max(errors) <= 15
    )  # within 1.5 degrees, sideways leans and face down included
    assert any(c["side"] for c in got) and any(c["faceDown"] for c in got)
    assert all(
        c["refused"] == c["bumped"] for c in got
    )  # every knock refused, no still stream refused
    blind = run_node(
        FIXTURES / "tilt.mjs", "tilt.sensorRun", {"split": "tuning", "n": 40, "noZero": True}
    )
    assert (
        sum(abs(c["got"] - c["truth"]) for c in blind) / 40 > 15
    )  # without the zero the floor's tilt stays in


def test_the_sensor_card_says_the_clinicians_range_or_that_none_is_set_and_keeps_numbers() -> None:
    zero = _tilt("gravityOf", _flat(1.5))
    for deg, word, inside in (
        (33.5, W.INSIDE, "yes"),
        (25.5, W.BELOW, "below"),
        (49.5, W.ABOVE, "above"),
    ):
        back = _tilt("gravityOf", _flat(deg))
        got = _tilt(
            "reading",
            {
                "zero": zero,
                "back": back,
                "clinician": RANGE,
                "started_at": 1_764_570_600,
                "ended_at": 1_764_570_660,
            },
        )
        texts = [w.get("text") for w in got["view"]]
        assert word.format(lo=30, hi=45) in texts and W.ANGLE_ONLY in texts
        assert setups.BACKREST.format(n=round(deg - 1.5)) in texts
        assert got["tally"]["inside"] == inside and got["tally"]["way"] == "sensor"
        assert (
            got["tally"]["zeroed"] is True
            and abs(got["tally"]["angle_d10"] - (deg - 1.5) * 10) <= 1
        )
        assert parse_tally("bed-incline", got["tally"]) is not None
    none = _tilt(
        "reading",
        {
            "zero": zero,
            "back": _tilt("gravityOf", _flat(33.5)),
            "clinician": None,
            "started_at": 1_764_570_600,
            "ended_at": 1_764_570_660,
        },
    )
    texts = [w.get("text") for w in none["view"]]
    assert W.NO_ANGLE in texts and none["tally"]["inside"] == "none"
    assert not any("–" in str(t) for t in texts)  # no range of its own, ever
    unzeroed = _tilt(
        "reading",
        {
            "zero": None,
            "back": _tilt("gravityOf", _flat(32)),
            "clinician": RANGE,
            "started_at": 1_764_570_600,
            "ended_at": 1_764_570_660,
        },
    )
    assert unzeroed["tally"]["zeroed"] is False and setups.NO_ZERO in [
        w.get("text") for w in unzeroed["view"]
    ]
    assert _tilt("reading", {"zero": zero, "back": None}) is None


def test_the_tilt_rules_words_are_the_plans_fixed_lines_word_for_word() -> None:
    got = run_node(FIXTURES / "tilt.mjs", "tilt.tiltWords")
    assert (got["angleOnly"], got["noAngle"]) == (W.ANGLE_ONLY, W.NO_ANGLE)
    assert (got["inside"], got["below"], got["above"]) == (W.INSIDE, W.BELOW, W.ABOVE)
    assert (got["backrest"], got["zeroed"], got["noZero"], got["hold"], got["place"]) == (
        setups.BACKREST,
        setups.ZEROED,
        setups.NO_ZERO,
        setups.HOLD,
        setups.PLACE,
    )


# ---- the photo way, through the real port core ---------------------------------------------------
def _photo(
    taps: list[dict[str, float]],
    level: float,
    *,
    aspect: float = 4 / 3,
    light: float = 0.6,
    clinician: dict[str, int] | None = None,
) -> Any:
    photo = {
        "width": 640,
        "height": round(640 / aspect),
        "aspect": aspect,
        "quality": {"light": light, "sharp": 0.3},
    }
    setup = {"way": "photo", "taps": taps, "level": level, "clinician": clinician}
    steps = [{"tasks": ["quality"], "photo": photo, "setup": setup}]
    return run_node(
        FIXTURES / "rooms.mjs", "rooms.drive", {"file": USE, "id": "bed-incline", "steps": steps}
    )


def _taps(deg: float, aspect: float) -> list[dict[str, float]]:
    """Two taps on a backrest raised `deg` from the bed's flat part, then two on the flat part
    (true geometry)."""
    a = math.radians(deg)
    hinge = (0.55, 0.7)
    top = (hinge[0] - 0.35 * math.cos(a), hinge[1] - 0.35 * math.sin(a))
    pts = [top, hinge, hinge, (hinge[0] + 0.3, hinge[1])]
    return [{"x": x / aspect + (0.5 - 0.5 / aspect), "y": y} for x, y in pts]


def test_the_photo_way_measures_the_angle_between_his_two_lines_x_scaled_by_the_aspect() -> None:
    for aspect in (4 / 3, 3 / 4):
        got = _photo(_taps(32, aspect), 1.2, aspect=aspect, clinician=RANGE)
        assert got["tally"] is not None and abs(got["tally"]["angle_d10"] - 320) <= 2, (aspect, got)
        assert got["tally"]["way"] == "photo" and got["tally"]["zeroed"] is False
        assert (
            got["tally"]["inside"] == "yes" and parse_tally("bed-incline", got["tally"]) is not None
        )
        texts = [w.get("text") for w in got["view"]]
        assert setups.BACKREST.format(n=32) in texts and W.INSIDE.format(lo=30, hi=45) in texts
        assert setups.LEVEL.format(n=1.2) in texts
    unset = _photo(_taps(48, 4 / 3), 0.5)
    assert unset["tally"]["inside"] == "none" and W.NO_ANGLE in [
        w.get("text") for w in unset["view"]
    ]


def test_the_photo_way_refuses_a_tilted_phone_a_dark_photo_and_taps_that_make_no_lines() -> None:
    tilted = _photo(_taps(32, 4 / 3), 6.5)
    assert tilted["tally"] is None and setups.TILTED.format(n=6.5) in [
        w.get("text") for w in tilted["view"]
    ]
    assert _photo(_taps(32, 4 / 3), -6.0)["tally"] is None  # either way
    dark = _photo(_taps(32, 4 / 3), 1.0, light=0.1)
    assert dark["tally"] is None and setups.DARK in [w.get("text") for w in dark["view"]]
    same = [{"x": 0.5, "y": 0.5}] * 4
    assert _photo(same, 1.0)["tally"] is None and _photo(_taps(32, 4 / 3)[:3], 1.0)["tally"] is None
    nothing = run_node(
        FIXTURES / "rooms.mjs", "rooms.drive", {"file": USE, "id": "bed-incline", "steps": []}
    )
    assert nothing["tally"] is None and [w["kind"] for w in nothing["view"]] == ["tip"]


def test_the_use_case_registers_its_registry_id_and_tasks_and_holds_to_its_guards() -> None:
    use = BY_ID["bed-incline"]
    assert use.tasks == ("quality",) and use.module == USE
    assert use_case_problems((STATIC / USE).read_text("utf-8")) == []
    assert pure_problems((STATIC / TILT).read_text("utf-8")) == []
    for name in (USE, TILT):
        text = (STATIC / name).read_text("utf-8")
        assert text.isascii() and len(text.splitlines()) < 800
        assert "taps" not in str(
            parse_tally(
                "bed-incline",
                {
                    "started_at": 1,
                    "ended_at": 2,
                    "angle_d10": 1,
                    "way": "photo",
                    "zeroed": False,
                    "inside": "none",
                },
            )
        )


# ---- the server twin -----------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("angle", "clinician", "inside"),
    [
        (320, RANGE, "yes"),
        (300, RANGE, "yes"),
        (450, RANGE, "yes"),
        (299, RANGE, "below"),
        (451, RANGE, "above"),
        (320, None, "none"),
    ],
)
def test_the_server_says_inside_below_or_above_only_his_clinicians_range(
    angle: int, clinician: dict[str, int] | None, inside: str
) -> None:
    c = Clinician.model_validate(clinician) if clinician else None
    assert setups.inside_of(angle, c) == inside


def test_the_server_refuses_a_kept_verdict_that_disagrees_with_the_persons_range() -> None:
    c = Clinician(bed_from=30, bed_to=45)
    ok = {
        "started_at": 1,
        "ended_at": 60,
        "angle_d10": 321,
        "way": "sensor",
        "zeroed": True,
        "inside": "yes",
    }
    assert setups.incline_refusal(ok, c) is None
    assert setups.incline_refusal({**ok, "inside": "none"}, c) == setups.RANGE_CHANGED
    assert setups.incline_refusal({**ok, "inside": "yes"}, None) == setups.RANGE_CHANGED
    assert setups.incline_refusal({**ok, "way": "photo"}, c) == setups.PHOTO_NO_ZERO
    assert setups.incline_lines(ok, c) == (
        setups.BACKREST.format(n=32),
        W.INSIDE.format(lo=30, hi=45),
    )
    assert setups.incline_lines({**ok, "inside": "none"}, None)[1] == W.NO_ANGLE
    assert (
        W.scan(
            [
                setups.RANGE_CHANGED,
                setups.PHOTO_NO_ZERO,
                setups.TILTED,
                setups.DARK,
                setups.TAPS,
                setups.LEVEL,
                setups.HOW,
                setups.ZEROED,
                setups.NO_ZERO,
                setups.HOLD,
                setups.PLACE,
            ]
        )
        == []
    )
