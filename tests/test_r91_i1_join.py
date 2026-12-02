# tests/test_r91_i1_join.py -- R9.1 I1 join (docs/plans/r9-1-integration/I1-NOTES.md): the app joins
# builders E, F, G and H. On a real app's startup (mock brain, a made-up token key, a fake home
# heartbeat with a kitchen camera that passed the no-cloud check):
#   - every port on `app.state.kitchen_camera` (G's lists and prep plans over R11's recipes, H's
#     sessions and step tags), the camera and live readers, the join's hooks on R8's switches and
#     reports, the brief's batter line, Privacy's two rows, the registry's six coaches offered;
#   - every route of S9 answering for real (none 501) with the settings on;
#   - the camera in the shape E's screen reads; Camera -> Cameras offering the kit's kitchen
#     camera; Vitals' kitchen line; `/live` as `{views: [{use, at, view}]}`;
#   - a session started in the cloud reaching the laptop's coach part (and "cameras off" ending it),
#     the laptop's boil-over report amended (his "Not boiling over") before it is kept and pushed as
#     one urgent alert; the six R9.1 evals gated in the mock run (G80's lesson).
# Made-up data only.
from __future__ import annotations

import base64
import importlib.util
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from jarvis.api import create_app
from jarvis.api import r91_join as J
from jarvis.api.identity import primary_user_id
from jarvis.api.kitchen_camera import KitchenCameraApp
from jarvis.camera.spots import Camera, Room, Spots
from jarvis.coach import usecases as u
from jarvis.coach.home.kitchen_words import BOIL_OVER, EXTRA_WARNING
from jarvis.coach.kitchen.lists import ListService
from jarvis.coach.kitchen.prep_plan import PrepPlanService
from jarvis.coach.kitchen.sessions import Sessions
from jarvis.coach.kitchen.steps import StepTagsService
from jarvis.config import Settings
from jarvis.helpers.kitchen.brief import BatterLine, KitchenBrief
from jarvis.helpers.kitchen.models import Recipe
from jarvis.home.models import HomeStatus
from jarvis.home.ports import CoachReport
from jarvis.llm.mock_provider import MockProvider
from jarvis.memory.inmemory import InMemorySessionStore

ROOT = Path(__file__).resolve().parents[1]
KEY = SecretStr(base64.b64encode(bytes(range(97, 129))).decode())  # a made-up token key
CAM = "kitchen_cam"
RECIPE = "dalrice01"
SETUPS = [
    {"kind": "box", "slot": 1, "parts": 3, "beside": 1, "clips": 4},
    {"kind": "prep", "slot": 1, "parts": 6},
    {"kind": "pot", "slot": 1, "lid": True},
    {"kind": "jar", "slot": 1},
]
R91_EVALS = ("kitchen_camera", "packing", "prep", "boil_over", "batter", "cook_steps")


class FakeHome:
    """The home kit's last heartbeat: a kitchen camera that passed its no-cloud check."""

    def __init__(self) -> None:
        self.parts: list[dict[str, Any]] = [
            {"running": False, "camera": CAM, "setups": SETUPS, "uses": []}
        ]
        self.seen = time.time() - 60

    async def status(self, uid: str) -> HomeStatus:
        return HomeStatus(home_id="h_1", state="online", linked_at=self.seen - 86400,
                          last_seen_at=self.seen, parts={"homevisions": self.parts})  # fmt: skip


@asynccontextmanager
async def running(s: Settings) -> AsyncIterator[tuple[FastAPI, AsyncClient, FakeHome]]:
    app = create_app(s, provider=MockProvider(), store=InMemorySessionStore())
    async with app.router.lifespan_context(app):
        home = FakeHome()
        app.state.home_store = home
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield app, c, home


def sealed(settings: Settings) -> Settings:
    return settings.model_copy(update={"token_key": KEY})


async def _kitchen_camera(app: FastAPI, uid: str, *, coach: bool = True) -> None:
    store = app.state.camera_setup.spots
    cam = Camera(id=CAM, kind="home", source="home", label="Kitchen camera", spot="kitchen",
                 room="kitchen", coach=coach)  # fmt: skip
    first = Spots(cameras=(cam,), rooms=(Room(id="kitchen", label="Kitchen"),))
    saved = await store.put(uid, first, base_rev=0)
    assert saved.cameras[0].coach is False  # new in the kitchen: waits for his tap (G75)
    if coach:
        await store.put(uid, saved.model_copy(update={"cameras": (cam,)}), base_rev=saved.rev)


async def _recipe(app: FastAPI, uid: str) -> None:
    kitchen = app.state.r11_parts["kitchen"].services["kitchen"].store
    recipe = Recipe.model_validate({
        "id": RECIPE, "title": "Dal and rice", "diet": "veg", "minutes": 30,
        "ingredients": [{"name": "rice", "grams": 150}, {"name": "toor dal", "grams": 60},
                        {"name": "carrot", "grams": 50}],
        "steps": ["Wash the rice.", "Add the dal.", "Stir."],
    })  # fmt: skip
    await kitchen.change(uid, lambda old: old.model_copy(update={"recipes": (recipe,)}))


# ---- the whole app -------------------------------------------------------------------------------
async def test_the_app_joins_every_r91_part(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, _, _home):
        st = app.state
        k = st.kitchen_camera
        assert isinstance(k, KitchenCameraApp)
        assert isinstance(k.lists, ListService) and isinstance(k.plans, PrepPlanService)
        assert isinstance(k.steps, StepTagsService) and isinstance(k.sessions, Sessions)
        assert callable(k.camera) and callable(k.live)
        join = st.kitchen_join
        assert isinstance(join, J.KitchenJoin)
        assert st.coach_switches.kitchen is not None  # the coach part carries his sessions
        assert st.coach_reports.amend is not None and st.coach_reports.after is not None
        ids = set(st.privacy.registry.ids())
        assert {"kitchen_camera", "kitchen_setups"} <= ids
        brief = st.r11_parts["kitchen"].brief[0]
        assert isinstance(brief, KitchenBrief) and isinstance(brief._batter, BatterLine)  # noqa: SLF001
        offered = {x.id for x in u.USE_CASES if x.release == "R9.1" and not x.waits}
        assert offered == set(u.KITCHEN_HOME_USES)  # every built coach is offered


async def test_without_the_setting_the_routes_say_off(settings: Settings) -> None:
    s = sealed(settings).model_copy(update={"kitchen_camera_enabled": False})
    async with running(s) as (app, c, _home):
        assert app.state.kitchen_camera is None and app.state.kitchen_join is None
        r = await c.get("/v1/kitchen/camera")
        assert r.status_code == 404 and r.json()["error"] == "kitchen_camera_off"


async def test_every_kitchen_route_answers_for_real_and_none_says_not_built(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c, _home):
        uid = primary_user_id(app.state.settings)
        await _kitchen_camera(app, uid)
        await _recipe(app, uid)
        got: dict[str, int] = {}

        async def call(method: str, path: str, **kw: Any) -> Any:
            r = await c.request(method, f"/v1/kitchen/camera{path}", **kw)
            got[f"{method} {path}"] = r.status_code
            return r

        cam = (await call("GET", "")).json()["camera"]
        assert {"id", "on", "passed", "coach", "looking", "seen_at", "fps", "visual",
                "setups"} <= set(cam)  # fmt: skip
        assert cam["id"] == CAM and cam["passed"] is True and cam["visual"] is False  # D11 (review)
        items = [{"name": "rice", "compartment": 1}, {"name": "dal", "compartment": 2},
                 {"name": "spoon", "beside": 1}]  # fmt: skip
        await call("PUT", "/lists/1", json={"box": 1, "label": "School tiffin", "items": items})
        await call("PUT", f"/plans/{RECIPE}", json={"spots": [1, 2, 3]})
        await call("PUT", f"/steps/{RECIPE}", json={"events": ["none", "added", "stirring"]})
        await call("POST", "/sessions", json={"use": "boil-over", "slot": 1})
        await call("POST", "/sessions", json={"use": "tiffin", "list_no": 1})
        await call("POST", "/answer", json={"use": "tiffin", "part": "c2", "answer": "there"})
        await call("POST", "/dismiss", json={"use": "boil-over"})
        live = (await call("GET", "/live")).json()
        assert live == {"views": []}  # nothing from the laptop yet
        await call("DELETE", "/sessions/boil-over")
        await call("DELETE", "/lists/1")
        assert 501 not in got.values(), got
        assert all(code < 300 for code in got.values()), got


async def test_a_camera_not_allowed_yet_refuses_a_session_in_its_own_words(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c, home):
        uid = primary_user_id(app.state.settings)
        await _kitchen_camera(app, uid, coach=False)
        r = await c.post("/v1/kitchen/camera/sessions", json={"use": "boil-over", "slot": 1})
        assert r.status_code == 422 and "Allow the kitchen coaches" in r.json()["detail"]
        await _kitchen_camera_allowed(app, uid)
        home.parts[0]["why"] = "not_passed"
        r = await c.post("/v1/kitchen/camera/sessions", json={"use": "boil-over", "slot": 1})
        assert r.status_code == 422 and "no-cloud check" in r.json()["detail"]


async def _kitchen_camera_allowed(app: FastAPI, uid: str) -> None:
    store = app.state.camera_setup.spots
    cur = await store.get(uid)
    cams = tuple(c.model_copy(update={"coach": True}) for c in cur.cameras)
    await store.put(uid, cur.model_copy(update={"cameras": cams}), base_rev=cur.rev)


# ---- F: Camera -> Cameras and Vitals -------------------------------------------------------------
async def test_camera_setup_offers_the_kits_kitchen_camera_and_vitals_says_its_line(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c, home):
        uid = primary_user_id(app.state.settings)
        r = await c.get("/v1/camera/spots")
        assert {"id": CAM, "label": "Kitchen camera"} in r.json()["home"]
        await _kitchen_camera(app, uid)
        home.parts[0] |= {"running": True, "fps": 2.0, "uses": ["boil-over"]}
        home.seen = time.time() - 125
        lines = await J.KitchenCameras(app).lines(uid)
        [line] = [x for x in lines if x.camera == CAM]
        assert line.label == "Kitchen camera" and line.fps == 2.0
        from jarvis.vitals.own import camera_item

        item = camera_item(line, time.time())
        assert item is not None and item.provider.note == "Seen 2 min ago, 2 frames a second."


# ---- the coach part, the reports and the push ----------------------------------------------------
async def test_a_started_watch_reaches_the_laptop_and_its_report_is_amended_kept_and_pushed(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c, _home):
        st, uid = app.state, primary_user_id(app.state.settings)
        await _kitchen_camera(app, uid)
        r = await c.post("/v1/kitchen/camera/sessions", json={"use": "boil-over", "slot": 1})
        assert r.status_code == 201
        state = (await st.coach.home.state_part(uid)).coach
        assert state is not None and state.uses[CAM] == ("boil-over",)
        assert [k.use for k in state.kitchen] == ["boil-over"] and CAM in state.allowed
        await c.post("/v1/kitchen/camera/dismiss", json={"use": "boil-over"})
        sent: list[tuple[str, str]] = []

        class Sink:
            async def send(self, uid: str, text: str, *, kind: str = "") -> Any:
                sent.append((text, kind))
                from jarvis.alerts import AlertResult

                return AlertResult(sent=True)

        st.kitchen_join.alerts._alerts = Sink()  # noqa: SLF001 - the policy's sink, faked
        now = int(time.time())
        view = ({"kind": "line", "text": BOIL_OVER}, {"kind": "big", "n": 1, "word": "warnings"},
                {"kind": "tip", "text": EXTRA_WARNING})  # fmt: skip
        report = CoachReport(id="cr_1", type="coach", at=time.time(), camera=CAM, use="boil-over",
                             session="cs_00000000000a", track=0, who="me", view=view,
                             tally={"started_at": now - 240, "ended_at": now, "warnings": 1,
                                    "minutes": 4, "dismissed": 0})  # fmt: skip
        await st.coach_reports.handle(uid, report)
        assert sent == [(BOIL_OVER, "kitchen_boil_over")]
        kept = await st.coach.store.list(uid, days=1)
        assert [(x["use"], x["tally"]["dismissed"]) for x in kept] == [("boil-over", 1)]
        live = (await c.get("/v1/kitchen/camera/live")).json()["views"]
        assert [(v["use"], v["view"][0]["text"]) for v in live] == [("boil-over", BOIL_OVER)]
        await c.post("/v1/camera/off", json={"by": "button"})
        state = (await st.coach.home.state_part(uid)).coach
        assert state is not None and state.all_off and state.kitchen == () and state.allowed == ()


# ---- the evals (G80's lesson: every suite of the release in the mock run) ------------------------
def test_the_six_r91_evals_are_gated_in_the_mock_run() -> None:
    spec = importlib.util.spec_from_file_location(
        "run_all_mock_r91", ROOT / "evals" / "run_all_mock.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    gated: dict[str, Any] = {str(cmd[-1]): g for _, cmd, g in mod.SUITES}
    for part in R91_EVALS:
        path = str(ROOT / "evals" / "r9_1" / f"{part}.py")
        assert gated.get(path) is True, part


# ---- F: the owner's step 3 (plan section 10): the kit asks for the kitchen camera ----------------
def test_the_windows_setup_asks_for_the_kitchen_camera_and_keeps_it_on_the_laptop() -> None:
    from jarvis.homebridge.plugins import PLUGIN_ENV_KEYS

    ps = (ROOT / "deploy" / "home" / "setup-windows.ps1").read_text()
    assert "[switch]$KitchenCamera" in ps
    block = ps[ps.index("function KitchenCameraStep") :]
    block = block[: block.index("\n}\n")]
    assert "AskSecret 'The kitchen camera''s password" in block  # typed without echo
    assert "$env:WSLENV = 'KITCHEN_CAMERA_URL:KITCHEN_CAMERA_ID'" in block
    assert "setup-wsl.sh kitchen-camera" in block and "Remove-Item Env:KITCHEN_CAMERA_URL" in block
    assert "kitchen_camera" in block  # the id offered when he presses Enter
    update = ps[ps.index("\nif ($Update) {") :]
    assert "KitchenCameraStep" in update[: update.index("exit 0")]  # -Update asks (plan step 3)
    assert "setup-windows.ps1 -KitchenCamera -Off" in ps
    assert {"KITCHEN_RTSP_URL", "KITCHEN_CAMERA"} <= PLUGIN_ENV_KEYS  # the bridge hands them on
    readme = (ROOT / "deploy" / "home" / "README.txt").read_text()
    assert "setup-windows.ps1 -KitchenCamera" in readme and "localhost:8098/kitchen" in readme


# ---- Privacy's two rows answer (I0's leftover) ---------------------------------------------------
async def test_privacys_two_kitchen_rows_count_export_and_delete(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c, home):
        st, uid = app.state, primary_user_id(app.state.settings)
        await _kitchen_camera(app, uid)
        items = [{"name": "rice", "compartment": 1}, {"name": "my own words", "beside": 1}]
        r = await c.put("/v1/kitchen/camera/lists/1", json={"box": 1, "items": items})
        assert r.status_code == 200
        lists, setups = (
            st.privacy.registry.get("kitchen_camera"),
            st.privacy.registry.get("kitchen_setups"),
        )
        assert lists is not None and setups is not None
        seen = await lists.describe(uid)
        assert seen.count == 1 and seen.delete == "passkey" and seen.export
        laptop = await setups.describe(uid)
        assert laptop.count == 4 and laptop.delete == "passkey"  # the heartbeat's four set-ups
        assert (await setups.export_fn(uid))["setups"][0]["kind"] == "box"  # type: ignore[misc]
        assert await setups.delete_fn(uid) == 4  # type: ignore[misc]  # Forget: told to the laptop
        state = (await st.coach.home.state_part(uid)).coach
        assert state is not None and state.forget_rev > 0
        home.parts[0]["setups"] = []
        home.seen = time.time() + 1  # the next heartbeat: the laptop deleted its file
        st.coach_switches._last.clear()  # noqa: SLF001 - past the switches' 10 s read
        state = (await st.coach.home.state_part(uid)).coach
        assert state is not None and state.forget_rev == 0  # never sent again
        assert await lists.delete_fn(uid) == 1  # type: ignore[misc]
        assert (await lists.describe(uid)).count == 0


# ---- a mismatch the smoke run found: E's screens read his recipe's ingredient names and steps ----
async def test_helpers_kitchen_gives_each_recipes_ingredient_names_and_steps(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c, _home):
        await _recipe(app, primary_user_id(app.state.settings))
        [row] = (await c.get("/v1/helpers/kitchen")).json()["recipes"]
        assert row["ingredients"] == 3  # R11's count, as its Kitchen tab reads it
        assert row["names"] == ["rice", "toor dal", "carrot"]  # prep's checklist, Bowl n's name
        assert row["steps"] == ["Wash the rice.", "Add the dal.", "Stir."]  # cooking steps, tags


# ---- a mismatch the smoke run found: a camera just added said "Not seen by the home kit yet" -----
async def test_saving_the_cameras_answers_with_their_health_too(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c, home):
        app.state.home_store = home
        home.parts[0]["why"] = None
        orig = home.status

        async def r91_kit(uid: str) -> HomeStatus:  # a kit of R9.1 names the home camera's runtime
            st = await orig(uid)
            st.parts["homevision"] = {"running": False}
            return st

        home.status = r91_kit  # type: ignore[method-assign]
        cam = {"id": CAM, "kind": "home", "source": "home", "label": "Kitchen camera",
               "spot": "kitchen", "room": "kitchen"}  # fmt: skip
        body = {"rev": 0, "cameras": [cam], "rooms": [{"id": "kitchen", "label": "Kitchen"}],
                "all_off": False}  # fmt: skip
        r = await c.put("/v1/camera/spots", json=body)
        assert r.status_code == 200
        assert r.json()["health"][CAM]["last_seen"] == pytest.approx(home.seen)  # seen at once
