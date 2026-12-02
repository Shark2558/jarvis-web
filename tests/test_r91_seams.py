# tests/test_r91_seams.py -- R9.1 I0 seams (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 7.1):
# S1 the registry's six kitchen-camera entries and their tallies, S2 the home ports (the coach
# part's kitchen sessions, the set-up counts in the heartbeat, a second home vision part) and S7
# the camera's `kitchen` spot with its own coach switch. Numbers and fixed labels only: never a
# word of his, a box or a picture on the wire.
from __future__ import annotations

import re
from typing import Any

import pytest
from pydantic import ValidationError

from jarvis.camera import spots as S
from jarvis.coach import usecases as u
from jarvis.home import ports as P

NOON = 1764570600  # 1 Dec 2026, 12:00 IST
SIX = ("tiffin", "prep", "cook-steps", "boil-over", "batter", "latch")


def _tally(**fields: Any) -> dict[str, Any]:
    return {"started_at": NOON, "ended_at": NOON + 120, **fields}


# ---- S1 · the registry ---------------------------------------------------------------------------
def test_the_six_kitchen_camera_entries_are_final_and_offered_since_i1() -> None:
    assert u.KITCHEN_HOME_USES == SIX == tuple(u.BY_ID[r].id for r in SIX)
    assert {u.BY_ID[i].row for i in SIX} == set(u.R91_ROWS) == {243, 244, 246, 249, 257, 259}
    want = {
        "tiffin": ("objects measure", "still", 0.0),
        "prep": ("objects measure", "live", 1.0),
        "cook-steps": ("measure", "live", 2.0),
        "boil-over": ("measure", "live", 2.0),
        "batter": ("measure", "still", 0.0),
        "latch": ("measure", "still", 0.0),
    }
    for uid, (tasks, mode, rate) in want.items():
        c = u.BY_ID[uid]
        assert (c.tasks, c.mode, c.rate) == (tuple(tasks.split()), mode, rate), uid
        assert c.source == "home" and c.spot == "kitchen" and c.release == "R9.1"
        assert c.module == "jarvis.coach.home." + uid.replace("-", "_")
        assert c.waits == "" and c.offered  # I1 turned `waits` off: all six are built
        assert "text" not in c.tasks  # D2: `text` is not ported to the laptop


@pytest.mark.parametrize(
    ("use", "good"),
    [
        ("tiffin", _tally(items=4, missing=1, unsure=1, confirmed=True)),
        ("latch", _tally(clips=4, open=1, unsure=1, asked=True)),
        ("boil-over", _tally(warnings=2, minutes=22.0, dismissed=1)),
        ("batter", _tally(rise=250, bubbles=120, hours=9.5, per_hour=11.5)),
        ("batter", _tally(rise=0, bubbles=0, hours=0.1, per_hour=-4.0)),  # it fell back
        ("prep", _tally(needed=6, seen=5, corrected=1, minutes=14.0)),
        ("cook-steps", _tally(steps=6, done=6, prompts=5, voice_only=True)),
    ],
)
def test_each_kitchen_camera_tally_fits_its_model(use: str, good: dict[str, Any]) -> None:
    assert u.parse_tally(use, good) is not None


@pytest.mark.parametrize(
    ("use", "bad"),
    [
        ("tiffin", _tally(items=4, missing=1, confirmed=True)),  # `unsure` is kept now
        ("tiffin", _tally(items=4, missing=1, unsure=1, confirmed=True, dal="missing")),
        ("latch", _tally(clips=4, open=1, asked=True)),
        ("latch", _tally(clips=13, open=1, unsure=0, asked=True)),
        ("boil-over", _tally(warnings=2, minutes=22.0)),  # `dismissed` is kept now
        ("batter", _tally(rise=301, bubbles=1, hours=9.0, per_hour=1.0)),  # 0..300 %
        ("batter", _tally(rise=80, bubbles=1, hours=9.0)),  # `per_hour` is kept now
        ("batter", _tally(rise=80.5, bubbles=1, hours=9.0, per_hour=1.0)),  # a whole per cent
        ("boil-over", _tally(warnings=1, minutes=2.0, dismissed=0, box={"x": 0.1})),
    ],
)
def test_a_kitchen_camera_tally_that_doesnt_fit_is_dropped(use: str, bad: dict[str, Any]) -> None:
    assert u.parse_tally(use, bad) is None


# ---- S2 · the home ports -------------------------------------------------------------------------
def _session(**kw: Any) -> dict[str, Any]:
    return {"use": "tiffin", "slot": 1, "until": float(NOON + 60), **kw}


def test_the_coach_part_carries_kitchen_sessions_as_numbers_and_fixed_labels() -> None:
    state = P.CoachState(
        rev=3,
        uses={"kitchen_cam": ("tiffin", "boil-over")},
        allowed=("kitchen_cam", "desk_cam"),
        kitchen=(
            P.KitchenPart(
                **_session(
                    compartments=(1, 2, 3),
                    beside=(1,),
                    things=({"spot": 1, "label": "spoon"},),
                    once=True,
                )
            ),
            P.KitchenPart(use="boil-over", slot=2, until=float(NOON + 7200)),
            P.KitchenPart(
                use="cook-steps", slot=2, steps=("added", "stirring", "boiling"), until=NOON + 1.0
            ),
            P.KitchenPart(use="batter", slot=1, target=150, every_s=300, until=NOON + 9.0),
        ),
        forget_rev=2,
    )
    again = P.CoachState.model_validate_json(state.model_dump_json())
    assert again == state and again.kitchen[0].things[0].label == "spoon"
    assert P.CoachState(rev=1).kitchen == () and P.CoachState(rev=1).allowed == ()
    assert P.CoachState(rev=1).forget_rev == 0
    assert set(P.KITCHEN_SESSION_USES) == set(SIX) and "added" in P.STEP_EVENTS
    assert set(P.KITCHEN_OBJECTS) >= {"spoon", "fork", "bottle", "banana", "apple", "orange"}


@pytest.mark.parametrize(
    "bad",
    [
        _session(use="posture"),  # a desk coach is no kitchen session
        _session(slot=6),
        _session(compartments=(9,)),
        _session(beside=(5,)),
        _session(things=({"spot": 1, "label": "knife"},)),  # not on the fixed list
        _session(things=({"spot": 1, "label": "spoon", "name": "Dad's spoon"},)),
        _session(steps=("simmer",)),
        _session(name="Monday's tiffin"),  # his words never go to the laptop
        _session(box={"x": 0.1, "y": 0.2}),  # nor a region: the laptop keeps its own set-ups
        _session(target=40),
        _session(until=-1.0),
    ],
)
def test_a_kitchen_session_with_words_a_region_or_a_wrong_number_is_refused(
    bad: dict[str, Any],
) -> None:
    with pytest.raises(ValidationError):
        P.KitchenPart(**bad)


def test_one_session_per_kitchen_coach() -> None:
    with pytest.raises(ValidationError):
        P.CoachState(rev=1, kitchen=(P.KitchenPart(**_session()), P.KitchenPart(**_session())))


def test_the_heartbeat_carries_two_home_vision_parts_and_set_up_counts_only() -> None:
    kitchen = P.HomeVisionPart(
        running=True,
        camera="kitchen_cam",
        fps=2.0,
        uses=("boil-over",),
        setups=(
            P.SetupCount(kind="box", slot=1, parts=3, beside=1, clips=2),
            P.SetupCount(kind="pot", slot=1, parts=1, lid=True),
            P.SetupCount(kind="jar", slot=1, parts=1, small=0),
            P.SetupCount(kind="prep", slot=1, parts=6, small=1),
        ),
    )
    home = P.HomeVisionPart(running=False, camera="desk_cam")
    parts = P.HeartbeatParts(homevision=home, homevisions=(home, kitchen))
    again = P.HeartbeatParts.model_validate_json(parts.model_dump_json())
    assert again == parts and again.homevisions is not None and len(again.homevisions) == 2
    assert P.HeartbeatParts().homevisions is None  # an older kit says nothing
    assert (
        P.HomeVisionPart(running=False).camera is None
        and P.HomeVisionPart(running=False).setups == ()
    )
    merged = P.HeartbeatParts(homevision=home).merged(P.HeartbeatParts(homevisions=(kitchen,)))
    assert merged.homevision == home and merged.homevisions == (kitchen,)
    with pytest.raises(ValidationError):
        P.HeartbeatParts(homevisions=(home, kitchen, home))  # at most two runtimes
    with pytest.raises(ValidationError):
        P.SetupCount(kind="box", slot=1, parts=3, box={"x": 0.1})  # never a region
    with pytest.raises(ValidationError):
        P.SetupCount(kind="bowl", slot=1, parts=1)


# ---- S7 · the kitchen spot and its own coach switch ----------------------------------------------
def _spots(*cams: S.Camera, rooms: tuple[S.Room, ...] = ()) -> S.Spots:
    return S.Spots(cameras=cams, rooms=rooms)


def _home(cid: str = "kitchen_cam", **kw: Any) -> S.Camera:
    return S.Camera(id=cid, kind="home", source="home", label="Kitchen camera", **kw)


def test_the_kitchen_is_a_coach_spot_with_its_own_switch() -> None:
    assert "kitchen" in S.COACH_SPOTS and {"desk", "workout", "table"} <= S.COACH_SPOTS
    old = S.Camera.model_validate(
        {"id": "desk_cam", "kind": "home", "source": "home", "label": "Desk", "spot": "desk"}
    )
    assert old.coach is True  # an R8 document reads unchanged: its desk coaches keep running
    waiting = _spots(_home(spot="kitchen", coach=False), old)
    assert S.looking_allowed(waiting, "kitchen_cam")  # the set-up still may be taken
    assert not S.coach_allowed(waiting, "kitchen_cam") and S.coach_allowed(waiting, "desk_cam")
    assert S.view_of(waiting)["coach"] == {"kitchen_cam": False, "desk_cam": True}
    allowed = _spots(_home(spot="kitchen", coach=True))
    assert S.coach_allowed(allowed, "kitchen_cam") and S.view_of(allowed)["coach"]["kitchen_cam"]
    uses = {"kitchen_cam": ("boil-over",)}
    assert S.home_uses(waiting, uses) == {} and S.home_uses(allowed, uses) == uses


def test_a_never_room_or_cameras_off_stops_a_kitchen_camera_whatever_its_switch() -> None:
    never = S.Room(id="kitchen", label="Kitchen", never=True)
    spots = _spots(_home(spot="kitchen", room="kitchen", coach=True), rooms=(never,))
    assert not S.looking_allowed(spots, "kitchen_cam") and not S.coach_allowed(spots, "kitchen_cam")
    off = _spots(_home(spot="kitchen", coach=True)).model_copy(update={"all_off": True})
    assert S.home_uses(off, {"kitchen_cam": ("tiffin",)}) == {}


async def test_a_camera_moved_to_the_kitchen_is_saved_with_its_coaches_off_until_he_allows() -> (
    None
):
    from jarvis.keyring import Keyring
    from jarvis.storage.docs import MemoryDocs

    store = S.SpotsStore(MemoryDocs(), Keyring(bytes(range(41, 73))))  # a made-up key
    first = await store.put("u1", _spots(_home(spot="desk")), base_rev=0)
    assert first.cameras[0].coach is True
    moved = await store.put("u1", _spots(_home(spot="kitchen", coach=True)), base_rev=first.rev)
    assert moved.cameras[0].spot == "kitchen" and moved.cameras[0].coach is False
    tapped = await store.put("u1", _spots(_home(spot="kitchen", coach=True)), base_rev=moved.rev)
    assert tapped.cameras[0].coach is True  # "Allow the kitchen coaches"
    new = await store.put(
        "u1",
        _spots(_home(spot="kitchen", coach=True), _home("pantry_cam", spot="kitchen")),
        base_rev=tapped.rev,
    )
    assert [c.coach for c in new.cameras] == [True, False]  # a new kitchen camera waits too


# ---- S17 · the seams notes and the rows' words ---------------------------------------------------
def test_the_seams_notes_and_the_rows_are_written() -> None:
    from pathlib import Path

    notes = Path(__file__).resolve().parents[1] / "docs" / "plans" / "r9-1-integration"
    seams = (notes / "I0-SEAMS.md").read_text(encoding="utf-8")
    rows = (notes / "ROWS.md").read_text(encoding="utf-8")
    for text in (seams, rows):
        assert re.match(r"Version v9\.1\.\d+ · 2 Dec 2026, ", text) and "· Release R9.1 ·" in text
        assert "## Change log" in text and "| v9.1.1 |" in text  # I1's contract lines: v9.1.2
    for s in range(1, 18):
        assert f"### S{s} ·" in seams, s
    assert "## Contract lines" in seams and "## Differences from the plan" in seams
    for row in u.R91_ROWS:
        assert f"| {row} |" in rows, row
    assert rows.count("Exit check:") == 6 and "Your one check" in rows


def test_the_new_python_files_stay_small() -> None:
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src" / "jarvis"
    files = [
        *sorted((src / "coach" / "kitchen").glob("*.py")),
        *sorted((src / "coach" / "home").glob("*.py")),
    ]
    files += [src / "api" / "kitchen_camera.py", src / "api" / "r91_wiring.py"]
    files += [src / "homebridge" / "kitchen_page.py", src / "homebridge" / "local_page.py"]
    for path in files:
        assert len(path.read_text(encoding="utf-8").splitlines()) <= 800, path.name
