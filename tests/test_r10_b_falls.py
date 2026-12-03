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
    rows = port.sources()  # R10 I1: one row a CDC question, the source named on each
    assert [r["id"] for r in rows] == [c.id for c in falls.CHECKLIST]
    for src in rows:
        assert src["use"] == "fall-survey"
        assert src["name"] == "Check for Safety: A Home Fall Prevention Checklist for Older Adults"
        assert src["publisher"].startswith("CDC") and src["reviewed"] == "2017"
        assert src["address"].startswith("https://www.cdc.gov/steadi/")
        c = falls.BY_ID[src["id"]]
        assert (src["question"], src["tip"]) == (c.question.text, c.tip.text)
        rooms = src["rooms"].split()
        assert rooms and all(src["id"] in falls.ROOM_CHECKS[r] for r in rooms)
    stairs = {r["id"] for r in rows if "stairs" in r["rooms"].split()}
    assert stairs == set(falls.ROOM_CHECKS["stairs"])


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


# ---- the phone half: console-coach-fallsurvey.js through the REAL port core ----------------------
SURVEY = "console-coach-fallsurvey.js"
SHOT = {"room": "bedroom", "shot": 1}


def _obj(label: str, x: float, y: float, w: float, h: float, score: float = 0.8) -> dict[str, Any]:
    return {"label": label, "score": score, "box": {"x": x, "y": y, "w": w, "h": h}}


def _photo(objects: list[dict[str, Any]], light: float = 0.6) -> dict[str, Any]:
    return {
        "width": 640,
        "height": 480,
        "aspect": 4 / 3,
        "objects": objects,
        "quality": {"light": light, "sharp": 0.3},
    }


def _drive(steps: list[tuple[list[str], dict[str, Any], dict[str, Any]]]) -> Any:
    from r10_fakes import FIXTURES, run_node

    plan = [{"tasks": t, "photo": p, "setup": s} for t, p, s in steps]
    return run_node(
        FIXTURES / "rooms.mjs", "rooms.drive", {"file": SURVEY, "id": "fall-survey", "steps": plan}
    )


def _look(objects: list[dict[str, Any]], light: float = 0.6, **setup: Any) -> Any:
    return _drive([(["objects", "quality"], _photo(objects, light), {**SHOT, **setup})])


def _items(got: Any) -> list[str]:
    return [i["text"] for w in got["view"] if w["kind"] == "checklist" for i in w["items"]]


def test_the_camera_points_out_only_what_it_can_see_in_the_way_by_the_plans_rules() -> None:
    cases = [
        (
            _obj("chair", 0.36, 0.6, 0.25, 0.3),
            ["Furniture in the way: a chair covers part of the path."],
        ),
        (_obj("chair", 0.0, 0.6, 0.15, 0.3), []),  # against the side wall: not across the path
        (_obj("chair", 0.25, 0.6, 0.15, 0.3), []),  # across 7 % of the path's width: under 30 %
        (_obj("backpack", 0.1, 0.8, 0.1, 0.1), ["Something on the floor: a bag on the floor."]),
        (_obj("backpack", 0.1, 0.2, 0.1, 0.1), []),  # on a shelf: above the floor line
        (_obj("suitcase", 0.05, 0.5, 0.12, 0.4), []),  # upright, a third of the photo high
        (_obj("cat", 0.45, 0.8, 0.1, 0.1), ["A pet in the way: a cat on the path."]),
        (_obj("dog", 0.8, 0.8, 0.1, 0.1), []),  # beside the path
        (_obj("cup", 0.4, 0.8, 0.05, 0.05, score=0.39), []),  # too doubtful to say
        (_obj("tv", 0.4, 0.8, 0.1, 0.1), []),  # not a thing it trips on
    ]
    for obj, said in cases:
        got = _look([obj])
        assert _items(got) == said, obj
        dots = [w["dots"] for w in got["view"] if w["kind"] == "targets"]
        assert dots == (
            [
                [
                    {
                        "x": round(obj["box"]["x"] + obj["box"]["w"] / 2, 3),
                        "y": round(obj["box"]["y"] + obj["box"]["h"] / 2, 3),
                    }
                ]
            ]
            if said
            else []
        )


def test_his_floor_line_and_path_move_the_rules() -> None:
    chair = _obj("chair", 0.7, 0.6, 0.2, 0.3)
    assert _items(_look([chair])) == []  # outside the default path, the middle third
    moved = _look([chair], path=[0.6, 0.95])
    assert _items(moved) == ["Furniture in the way: a chair covers part of the path."]
    bag = _obj("handbag", 0.1, 0.42, 0.08, 0.1)  # its bottom at 0.52: above the default floor line
    assert _items(_look([bag])) == [] and _items(_look([bag], floor=0.45)) != []


def test_every_finding_and_a_dim_question_are_answered_before_a_tally() -> None:
    objects = [_obj("chair", 0.36, 0.6, 0.25, 0.3), _obj("cat", 0.45, 0.8, 0.1, 0.1)]
    first = _look(objects, light=0.1)
    texts = [w.get("text") for w in first["view"]]
    assert W.DIM in texts and first["tally"] is None  # dim is a question, never a finding alone
    photo = _photo(objects, light=0.1)
    look = (["objects", "quality"], photo, SHOT)
    half = _drive([look, (["quality"], photo, {**SHOT, "answers": ["yes", None]})])
    assert half["tally"] is None
    done = _drive(
        [
            look,
            (
                ["quality"],
                photo,
                {
                    **SHOT,
                    "answers": ["yes", "no"],
                    "dark": "no",
                    "ticks": ["rugs", "rugs", "night_path", "Rugs!"],
                },
            ),
        ]
    )
    t = done["tally"]
    assert t is not None and parse_tally("fall-survey", t) is not None
    assert t["seen"] == {"furniture": 1, "floor": 0, "pet": 1, "dim": True}
    assert t["said_not"] == 2 and t["ticks"] == ["rugs", "night_path"] and t["photos"] == 1
    assert set(t) == {"started_at", "ended_at", "room", "seen", "said_not", "ticks", "photos"}
    assert falls.refusal(t) is None
    items = [i for w in done["view"] if w["kind"] == "checklist" for i in w["items"]]
    assert [i["ok"] for i in items] == [True, False]


def test_three_photos_a_room_and_a_retake_replaces_its_own_findings() -> None:
    a, b = (
        _photo([_obj("chair", 0.36, 0.6, 0.25, 0.3)]),
        _photo([_obj("book", 0.5, 0.85, 0.06, 0.05)]),
    )
    again = _photo([])
    got = _drive(
        [
            (["objects", "quality"], a, {**SHOT, "shot": 1}),
            (["quality"], a, {**SHOT, "shot": 1, "answers": ["yes"]}),
            (["objects", "quality"], b, {**SHOT, "shot": 2}),
            (
                ["objects", "quality"],
                again,
                {**SHOT, "shot": 2},
            ),  # photo 2 retaken: nothing on the floor now
        ]
    )
    t = got["tally"]
    assert (
        t is not None
        and t["photos"] == 2
        and t["seen"]["floor"] == 0
        and t["seen"]["furniture"] == 1
    )
    assert W.CANT_SEE in [w.get("text") for w in got["view"]]
    no_room = _drive([(["objects", "quality"], a, {"shot": 1, "answers": ["yes"]})])
    assert no_room["tally"] is None


def test_every_survey_view_says_it_is_not_a_safety_inspection_and_holds_its_guard() -> None:
    from r7_fakes_b import use_case_problems
    from r10_fakes import FIXTURES, STATIC, run_node

    empty = run_node(
        FIXTURES / "rooms.mjs", "rooms.drive", {"file": SURVEY, "id": "fall-survey", "steps": []}
    )
    assert empty["view"] == [{"kind": "tip", "text": W.NOT_INSPECTION}] and empty["tally"] is None
    for got in (_look([]), _look([_obj("chair", 0.36, 0.6, 0.25, 0.3)], light=0.1)):
        texts = [w.get("text") for w in got["view"]]
        assert texts[-1] == W.NOT_INSPECTION and W.CANT_SEE in texts
        assert W.scan([str(t) for t in texts if t] + _items(got)) == []
    text = (STATIC / SURVEY).read_text("utf-8")
    assert use_case_problems(text) == [] and text.isascii() and len(text.splitlines()) < 800
    assert not any(q.text in text for c in falls.CHECKLIST for q in (c.question, c.tip))  # no copy
