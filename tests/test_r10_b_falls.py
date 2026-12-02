# tests/test_r10_b_falls.py -- R10 builder B, row 261 (docs/plans/r10-care.md v10.0.1 sections 2,
# 4.6, D7, 6.2; ROWS.md): the home fall-hazard photo survey. The server half
# (`jarvis.coach.care.falls`): the CDC's STEADI checklist "Check for Safety" (2017), its questions
# and tips WORD FOR WORD as `Quote`s in the module's own table, by id, for each room (the questions
# the camera can't answer); the `Checklist` port; GET /v1/care hands them to the console (S5's
# contract line); a kept survey's ticks are the room's own. The phone half
# (console-coach-fallsurvey.js) through the REAL port core: furniture in the way (>= 30 % of the
# path's width), things on the floor (a listed thing scoring >= 0.4, its box's bottom on the floor
# and under a quarter of the photo high), a pet on the path, a dim photo asked as a question; every
# finding answered before a tally; never a box, a point or a picture kept; "This is not a safety
# inspection." on every view. Made-up rooms only (tests/fixtures/r10/rooms.mjs).
from __future__ import annotations

import re
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r10_fakes import care_store

from jarvis.api.care import CareApp
from jarvis.api.r10_wiring import install_r10_routes
from jarvis.coach.care import falls
from jarvis.coach.care import words as W
from jarvis.coach.care.ports import Checklist
from jarvis.coach.usecases import CHECK_ID, ROOMS, TICKS_MAX, parse_tally
from jarvis.config import Settings

TOKEN = "r10-b-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
ROOM_IDS = ROOMS.__args__  # type: ignore[attr-defined]
# the brochure's own words (CDC, STEADI, 2017; a US government work), checked against the brochure
CDC = {
    "rugs": (
        "Do you have throw rugs on the floor?",
        "Remove the rugs, or use double-sided tape or a non-slip backing so the rugs won't slip.",
    ),
    "floor_things": (
        "Are there papers, shoes, books, or other objects on the floor?",
        "Pick up things that are on the floor. Always keep objects off the floor.",
    ),
    "cords": (
        "Do you have to walk over or around wires or cords (like lamp, telephone, or extension "
        "cords)?",
        "Coil or tape cords and wires next to the wall so you can't trip over them. If needed, "
        "have an "
        "electrician put in another outlet.",
    ),
    "stair_things": (
        "Are there papers, shoes, books, or other objects on the stairs?",
        "Always keep objects off the stairs.",
    ),
    "broken_steps": ("Are some steps broken or uneven?", "Fix loose or uneven steps."),
    "stair_light": (
        "Is there a light and light switch at the top and bottom of the stairs?",
        "Have an electrician put in an overhead light and light switch at the top and bottom of "
        "the stairs. You can get light switches that glow.",
    ),
    "stair_bulb": (
        "Has a stairway light bulb burned out?",
        "Have a friend or family member change the light bulb.",
    ),
    "stair_carpet": (
        "Is the carpet on the steps loose or torn?",
        "Make sure the carpet is firmly attached to every step, or remove the carpet and attach "
        "non-slip rubber treads to the stairs.",
    ),
    "handrails": (
        "Are the handrails loose or broken? Is there a handrail on only one side of the stairs?",
        "Fix loose handrails, or put in new ones. Make sure handrails are on both sides of the "
        "stairs, and are as long as the stairs.",
    ),
    "high_shelves": (
        "Are the things you use often on high shelves?",
        "Keep things you use often on the lower shelves (about waist high).",
    ),
    "step_stool": (
        "Is your step stool sturdy?",
        "If you must use a step stool, get one with a bar to hold on to. Never use a chair as a "
        "step stool.",
    ),
    "bed_light": (
        "Is the light near the bed hard to reach?",
        "Place a lamp close to the bed where it's easy to reach.",
    ),
    "night_path": (
        "Is the path from your bed to the bathroom dark?",
        "Put in a nightlight so you can see where you're walking. Some nightlights go on by "
        "themselves after dark.",
    ),
    "slippery_tub": (
        "Is the tub or shower floor slippery?",
        "Put a non-slip rubber mat or self-stick strips on the floor of the tub or shower.",
    ),
    "tub_support": (
        "Do you need some support when you get in and out of the tub, or up from the toilet?",
        "Have grab bars put in next to and inside the tub, and next to the toilet.",
    ),
}
FLOORS = ("rugs", "floor_things", "cords")
STAIRS = ("stair_things", "broken_steps", "stair_light", "stair_bulb", "stair_carpet", "handrails")


# ---- the CDC's checklist, word for word ----------------------------------------------------------
def test_the_checklist_is_the_cdcs_own_words_each_with_its_source_and_an_id() -> None:
    got = {c.id: (c.question.text, c.tip.text) for c in falls.CHECKLIST}
    assert got == CDC
    for c in falls.CHECKLIST:
        assert re.fullmatch(CHECK_ID, c.id) and c.question.source == c.tip.source == W.SOURCES[2]
    assert len(falls.CHECKLIST) <= TICKS_MAX and len(got) == len(falls.CHECKLIST)
    quoted = {q.text for q in W.quotes_in(falls)}
    assert {
        t for pair in CDC.values() for t in pair
    } <= quoted  # let through only from its own table


def test_each_room_gets_the_questions_the_camera_cant_answer() -> None:
    rooms = {r: tuple(c["id"] for c in falls.FallChecklist().room(r)) for r in ROOM_IDS}
    assert rooms == {
        "bedroom": (*FLOORS, "bed_light", "night_path"),
        "bathroom": (*FLOORS, "slippery_tub", "tub_support"),
        "kitchen": (*FLOORS, "high_shelves", "step_stool"),
        "hall": FLOORS,
        "stairs": STAIRS,
        "living_room": FLOORS,
        "other": FLOORS,
    }
    one = falls.FallChecklist().room("bedroom")[0]
    assert one == {"id": "rugs", "question": CDC["rugs"][0], "tip": CDC["rugs"][1]}
    # the camera's own part is never a tick: furniture in the way is its finding (plan 4.6)
    assert not any("furniture" in c.question.text for c in falls.CHECKLIST)
    with pytest.raises(ValueError):
        falls.FallChecklist().room("garage")


def test_the_port_names_its_source() -> None:
    port: Checklist = falls.FallChecklist()
    [src] = port.sources()
    assert src["name"] == "Check for Safety: A Home Fall Prevention Checklist for Older Adults"
    assert src["publisher"].startswith("CDC") and src["reviewed"] == "2017"
    assert src["address"].startswith("https://www.cdc.gov/steadi/")


def test_a_kept_survey_ticks_only_its_rooms_own_questions() -> None:
    def survey(**kw: Any) -> dict[str, Any]:
        raw = {
            "started_at": 1_764_570_600,
            "ended_at": 1_764_570_700,
            "room": "bedroom",
            "seen": {"furniture": 1, "floor": 1, "pet": 0, "dim": True},
            "said_not": 1,
            "ticks": ["rugs", "night_path"],
            "photos": 2,
            **kw,
        }
        assert parse_tally("fall-survey", raw) is not None
        return raw

    assert falls.refusal(survey()) is None
    assert falls.refusal(survey(ticks=["slippery_tub"])) == falls.NOT_THIS_ROOM
    assert falls.refusal(survey(ticks=["made_up"])) == falls.NOT_THIS_ROOM
    assert falls.refusal(survey(said_not=4)) == falls.TOO_MANY_NOT  # more "Not a hazard" than found
    assert falls.refusal(survey(photos=0)) == falls.NO_PHOTO
    assert W.scan([falls.NOT_THIS_ROOM, falls.TOO_MANY_NOT, falls.NO_PHOTO]) == []


# ---- S5's contract line: GET /v1/care hands the console the room questions -----------------------
def _client(settings: Settings, **ports: Any) -> TestClient:
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "dev", "api_token": SecretStr(TOKEN)})
    install_r10_routes(app)
    app.state.care = CareApp(care_store(), **ports)
    return TestClient(app)


def test_get_care_hands_the_console_each_rooms_cdc_questions_with_the_source(
    settings: Settings,
) -> None:
    with _client(settings, checklist=falls.FallChecklist()) as c:
        body = c.get("/v1/care", headers=AUTH).json()
    sheet = body["checklist"]
    assert sorted(i["id"] for i in sheet["items"]) == sorted(c.id for c in falls.CHECKLIST)
    assert sheet["items"][0] == {"id": "rugs", "question": CDC["rugs"][0], "tip": CDC["rugs"][1]}
    assert sheet["rooms"]["bedroom"] == [*FLOORS, "bed_light", "night_path"]
    assert set(sheet["rooms"]) == set(ROOM_IDS)
    assert any(s["name"].startswith("Check for Safety") for s in body["sources"])
    with _client(settings) as c:  # the port not wired yet: no checklist, never a made-up one
        assert c.get("/v1/care", headers=AUTH).json()["checklist"] is None
