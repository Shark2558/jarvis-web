# tests/test_r91_kitchen.py -- R9.1 I0 seams S8 to S11 (docs/plans/r9-1-kitchen-camera.md v9.1.1
# 4.3, 4.7, 4.8, D6, D7, D12): the kitchen camera's cloud half. S8 the models (his lists, plans,
# step tags, sessions; `part_of`: numbers and fixed labels only, never his words), the sealed
# store (`kitchen`), the ports and Privacy's two rows; S9 the routes (the owner only; 404 until
# wired; 501 where a builder's port is not wired); S10 the wiring's coach part (the kitchen's
# sessions on a kitchen camera with its own coach switch; the kitchen camera from the heartbeat)
# and the setting; S11 the boil-over alert kind in every table.
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, get_args

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr, ValidationError

from jarvis.camera import spots as SP
from jarvis.coach.kitchen import models as M
from jarvis.coach.kitchen import ports as KP
from jarvis.coach.kitchen.privacy import ROW_IDS, kitchen_camera_privacy
from jarvis.coach.kitchen.store import (
    KitchenCameraOff,
    KitchenCameraStore,
    KitchenCameraUnavailable,
)
from jarvis.coach.target import TrackTarget
from jarvis.config import Settings
from jarvis.home.ports import CoachState, HeartbeatParts, HomeVisionPart, SetupCount
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

UID = "u_r91_owner"
KEY = bytes(range(41, 73))  # a made-up token key: never a real one
NOW = 1_764_570_600.0  # 1 Dec 2026, 12:00 IST
TOKEN = "r91-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
RECIPE = "rcp0000aa11"


def _now() -> datetime:
    return datetime.fromtimestamp(NOW, UTC)


def _store(ring: Keyring | None = Keyring(KEY), docs: MemoryDocs | None = None) -> Any:  # noqa: B008
    return KitchenCameraStore(docs or MemoryDocs(), ring, now=_now)


def _doc() -> M.KitchenCamera:
    return M.KitchenCamera(
        lists=(
            M.TiffinList(
                n=1,
                box=2,
                label="Arjun's school tiffin",
                items=(
                    M.Item(name="rice", compartment=1),
                    M.Item(name="Grandma's mango pickle", compartment=3),
                    M.Item(name="spoon", beside=1),
                    M.Item(name="fruit", beside=2),
                    M.Item(name="napkin", beside=3),
                ),
            ),
        ),
        plans=(
            M.PrepPlan(recipe=RECIPE, spots=(1, 2, 0, 3), things=({"spot": 2, "label": "carrot"},)),
        ),
        tags=(M.StepTag(recipe=RECIPE, events=("added", "stirring", "boiling", "none")),),
    )


def _session(use: str, **kw: Any) -> M.Session:
    return M.Session(use=use, slot=kw.pop("slot", 2), started=NOW, until=NOW + 3600, **kw)  # type: ignore[arg-type]


# ---- S8 · the models and part_of ---------------------------------------------------------------
def test_the_laptop_gets_numbers_and_fixed_labels_never_his_words() -> None:
    doc = _doc()
    tiffin = M.part_of(_session("tiffin", list_no=1), doc)
    assert (tiffin.use, tiffin.slot, tiffin.once) == ("tiffin", 2, True)
    assert tiffin.compartments == (1, 3) and tiffin.beside == (1, 2, 3)
    assert {(t.spot, t.label) for t in tiffin.things} == {
        (1, "spoon"), (2, "banana"), (2, "apple"), (2, "orange")
    }  # fmt: skip
    prep = M.part_of(_session("prep", slot=1, recipe=RECIPE), doc)
    assert prep.spots == (1, 2, 3) and prep.things[0].label == "carrot"
    steps = M.part_of(_session("cook-steps", recipe=RECIPE), doc)
    assert steps.steps == ("added", "stirring", "boiling", "none")
    batter = M.part_of(_session("batter", slot=1, target=150), doc)
    assert (batter.every_s, batter.target, batter.once) == (300, 150, False)
    assert M.part_of(_session("latch"), doc).once is True
    wire = "".join(
        M.part_of(s, doc).model_dump_json()
        for s in (_session("tiffin", list_no=1), _session("prep", recipe=RECIPE))
    )
    for words in ("Arjun", "pickle", "Grandma", "rice", "napkin", RECIPE):
        assert words not in wire  # D10: the laptop checks "holds something", not what it is


@pytest.mark.parametrize(
    "bad",
    [
        lambda: M.Item(name="rice"),  # nowhere
        lambda: M.Item(name="rice", compartment=1, beside=1),  # two places
        lambda: M.Item(name="x" * 41, compartment=1),
        lambda: M.Item(name="<script>", compartment=1),
        lambda: M.TiffinList(n=6, box=1),
        lambda: M.TiffinList(
            n=1, box=1, items=tuple(M.Item(name="rice", compartment=1) for _ in range(13))
        ),  # fmt: skip
        lambda: M.StepTag(recipe=RECIPE, events=("simmer",)),
        lambda: M.StepTag(recipe="Not-an-id", events=("none",)),
        lambda: _session("tiffin"),  # a tiffin check names his list
        lambda: _session("prep"),  # prep names a saved recipe
        lambda: M.Session(use="boil-over", slot=1, started=NOW, until=NOW),
        lambda: M.KitchenCamera(sessions=(_session("latch"), _session("latch"))),
    ],
)
def test_what_doesnt_fit_the_kitchen_camera_models_is_refused(bad: Any) -> None:
    with pytest.raises(ValidationError):
        bad()


# ---- S8 · the sealed store ----------------------------------------------------------------------
async def test_the_store_seals_his_lists_under_kitchen_and_keeps_each_change_as_a_new_rev() -> None:
    docs = MemoryDocs()
    store = _store(docs=docs)
    assert (await store.get(UID)) == M.KitchenCamera() and await store.count(UID) == (0, 0, 0)

    def add(cur: M.KitchenCamera) -> tuple[M.KitchenCamera, str]:
        return _doc(), "ok"

    assert await store.change(UID, add) == "ok"
    got = await store.get(UID)
    assert got.rev == 1 and got.lists[0].label == "Arjun's school tiffin"
    raw = await docs.get(f"jarvis_kitchen_camera/{UID}")
    assert raw is not None and "Arjun" not in str(raw) and raw["n"] == 3 and raw["rev"] == 1
    assert await store.count(UID) == (1, 1, 1)
    assert set(await store.export(UID)) == {"lists", "plans", "tags", "sessions"}
    assert await store.change(UID, lambda cur: (None, "same")) == "same"
    assert (await store.get(UID)).rev == 1  # unchanged: not written
    other = KitchenCameraStore(docs, Keyring(bytes(range(9, 41))), now=_now)
    with pytest.raises(KitchenCameraUnavailable):
        await other.get(UID)  # another key: it won't open, and is never overwritten
    with pytest.raises(KitchenCameraUnavailable):
        await other.change(UID, add)
    assert (await store.get(UID)).rev == 1
    assert await store.delete_all(UID) == 3 and await store.count(UID) == (0, 0, 0)


async def test_without_a_token_key_nothing_is_kept() -> None:
    store = _store(ring=None)
    assert not store.sealed and await store.count(UID) == (0, 0, 0)
    with pytest.raises(KitchenCameraOff):
        await store.get(UID)
    with pytest.raises(KitchenCameraOff):
        await store.change(UID, lambda cur: (_doc(), None))
    assert (await store.export(UID))["lists"] == []


async def test_privacy_has_two_rows_his_lists_and_the_laptops_set_up_counts() -> None:
    store = _store()
    await store.change(UID, lambda cur: (_doc(), None))
    forgot: list[str] = []

    async def counts(uid: str) -> tuple[SetupCount, ...]:
        return (SetupCount(kind="box", slot=2, parts=3, beside=2, clips=2),)

    async def forget(uid: str) -> int:
        forgot.append(uid)
        return 1

    lists, setups = kitchen_camera_privacy(store, counts, forget)
    assert (lists.id, setups.id) == ROW_IDS == ("kitchen_camera", "kitchen_setups")
    assert lists.spec.delete == setups.spec.delete == "passkey" and lists.spec.encrypted_by_jarvis
    assert (await lists.look(UID)).count == 3 and (await setups.look(UID)).count == 1
    assert (await setups.export_fn(UID))["setups"][0]["parts"] == 3  # type: ignore[misc]
    assert await setups.delete_fn(UID) == 1 and forgot == [UID]  # type: ignore[misc]
    assert "picture" in lists.spec.note and "never" in lists.spec.note.lower()
    bare = kitchen_camera_privacy(_store(ring=None))
    assert (await bare[0].look(UID)).note.startswith("Off") and bare[1].delete_fn is None


def test_the_ports_say_not_built_and_refuse_in_plain_words() -> None:
    assert str(KP.NotBuilt()) == KP.NOT_BUILT == "That isn't built yet."
    assert issubclass(KP.Refused, ValueError)
    assert set(get_args(KP.Answer)) == {"there", "missing", "shut", "open"}


# ---- S9 · the routes ----------------------------------------------------------------------------
ROUTES = [
    ("GET", "/v1/kitchen/camera"),
    ("GET", "/v1/kitchen/camera/live"),
    ("POST", "/v1/kitchen/camera/sessions"),
    ("DELETE", "/v1/kitchen/camera/sessions/boil-over"),
    ("PUT", "/v1/kitchen/camera/lists/1"),
    ("DELETE", "/v1/kitchen/camera/lists/1"),
    ("PUT", f"/v1/kitchen/camera/plans/{RECIPE}"),
    ("PUT", f"/v1/kitchen/camera/steps/{RECIPE}"),
    ("POST", "/v1/kitchen/camera/answer"),
    ("POST", "/v1/kitchen/camera/dismiss"),
]


def _client(settings: Settings, *, wired: bool = True, ring: Keyring | None = None,
            **ports: Any) -> TestClient:  # fmt: skip
    from jarvis.api.kitchen_camera import KitchenCameraApp
    from jarvis.api.r91_wiring import install_r91_routes

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r91_routes(app)
    if wired:
        app.state.kitchen_camera = KitchenCameraApp(_store(ring or Keyring(KEY)), **ports)
    return TestClient(app)


@pytest.mark.parametrize(("method", "path"), ROUTES)
def test_every_kitchen_camera_route_needs_the_owner_and_answers_501_until_built(
    settings: Settings, method: str, path: str
) -> None:
    with _client(settings) as c:
        assert c.request(method, path, json={}).status_code == 401
        got = c.request(method, path, json={}, headers=AUTH)
    if path == "/v1/kitchen/camera":
        assert got.status_code == 200 and got.json()["sealed"] is True
        assert got.json()["lists"] == [] and got.json()["camera"] is None
        return
    assert got.status_code == 501, got.text
    assert got.json() == {"error": "not_built", "detail": "That isn't built yet."}
    assert got.headers["cache-control"] == "no-store"


def test_unwired_the_kitchen_camera_is_off_and_without_a_key_nothing_is_sealed(
    settings: Settings,
) -> None:
    with _client(settings, wired=False) as c:
        got = c.get("/v1/kitchen/camera", headers=AUTH)
        assert (got.status_code, got.json()["error"]) == (404, "kitchen_camera_off")
    from jarvis.api.kitchen_camera import KitchenCameraApp

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    from jarvis.api.r91_wiring import install_r91_routes

    install_r91_routes(app)
    app.state.kitchen_camera = KitchenCameraApp(_store(ring=None))
    with TestClient(app) as c:
        got = c.get("/v1/kitchen/camera", headers=AUTH)
        assert (got.status_code, got.json()["error"]) == (409, "not_sealed")


def test_a_wired_port_answers_and_a_refusal_keeps_its_own_plain_words(settings: Settings) -> None:
    class Sessions:
        async def start(self, uid: str, raw: Any) -> M.Session:
            if raw.get("use") == "tiffin":
                raise KP.Refused("The kitchen camera hasn't passed the no-cloud check yet.")
            if raw.get("use") == "latch":
                raise ValueError("Traceback: library words never shown")
            return _session(str(raw["use"]), slot=int(raw["slot"]))

        async def stop(self, uid: str, use: str) -> bool:
            return use == "boil-over"

        async def answer(self, uid: str, raw: Any) -> dict[str, Any]:
            raise KP.NotBuilt

        async def dismiss(self, uid: str, raw: Any) -> dict[str, Any]:
            return {"dismissed": 1}

    with _client(settings, sessions=Sessions()) as c:
        ok = c.post(
            "/v1/kitchen/camera/sessions", headers=AUTH, json={"use": "boil-over", "slot": 1}
        )
        assert ok.status_code == 201 and ok.json()["session"]["use"] == "boil-over"
        no = c.post("/v1/kitchen/camera/sessions", headers=AUTH, json={"use": "tiffin", "slot": 1})
        assert no.status_code == 422 and "no-cloud check" in no.json()["detail"]
        odd = c.post("/v1/kitchen/camera/sessions", headers=AUTH, json={"use": "latch", "slot": 1})
        assert odd.status_code == 422 and "Traceback" not in odd.text
        assert c.delete("/v1/kitchen/camera/sessions/boil-over", headers=AUTH).status_code == 200
        assert c.delete("/v1/kitchen/camera/sessions/posture", headers=AUTH).status_code == 422
        assert c.post("/v1/kitchen/camera/answer", headers=AUTH, json={}).status_code == 501
        assert c.post("/v1/kitchen/camera/dismiss", headers=AUTH, json={}).json() == {
            "dismissed": 1
        }
        big = c.post(
            "/v1/kitchen/camera/dismiss", headers=AUTH, content=b"{" + b" " * 20_000 + b"}"
        )
        assert big.status_code == 413
        assert c.put("/v1/kitchen/camera/lists/6", headers=AUTH, json={}).status_code == 422


# ---- S10 · the coach part and the kitchen camera from the heartbeat -----------------------------
def _spots(*, coach: bool = True, never: bool = False, off: bool = False) -> SP.Spots:
    room = SP.Room(id="kitchen", label="Kitchen", never=never)
    cams = (
        SP.Camera(id="desk_cam", kind="home", source="home", label="Desk", spot="desk"),
        SP.Camera(
            id="kitchen_cam",
            kind="home",
            source="home",
            label="Kitchen camera",
            spot="kitchen",
            room="kitchen",
            coach=coach,
        ),  # fmt: skip
    )
    return SP.Spots(cameras=cams, rooms=(room,), all_off=off)


def _running() -> M.KitchenCamera:
    sessions = tuple(
        _session(u, **kw)
        for u, kw in (
            ("tiffin", {"list_no": 1}),
            ("latch", {}),
            ("prep", {"recipe": RECIPE}),
            ("batter", {"slot": 1}),
            ("boil-over", {"slot": 1}),
        )  # fmt: skip
    )
    return _doc().model_copy(update={"sessions": sessions})


def test_a_kitchen_camera_runs_his_sessions_only_with_its_coaches_allowed() -> None:
    from jarvis.api import r91_wiring as W

    doc = _running()
    uses = W.kitchen_uses(_spots(), doc, NOW)
    assert uses == {"kitchen_cam": ("boil-over", "batter", "prep", "tiffin")}  # 4, safety first
    assert W.kitchen_uses(_spots(coach=False), doc, NOW) == {}  # "Allow the kitchen coaches"
    assert W.kitchen_uses(_spots(never=True), doc, NOW) == {}
    assert W.kitchen_uses(_spots(off=True), doc, NOW) == {}
    assert W.kitchen_uses(_spots(), doc, NOW + 7200) == {}  # every session ended
    wanted = W.wanted_of(_spots(), TrackTarget(kind="all"), None, doc, NOW)
    assert dict(wanted.uses)["kitchen_cam"] == uses["kitchen_cam"]
    assert set(dict(wanted.uses)["desk_cam"]) == {"posture", "activity", "seated", "bp-posture"}
    assert W.allowed_cameras(_spots()) == ("desk_cam", "kitchen_cam")
    assert W.allowed_cameras(_spots(never=True)) == ("desk_cam",)


def test_the_coach_part_carries_the_sessions_and_cameras_off_carries_none() -> None:
    from jarvis.api import r91_wiring as W

    doc = _running()
    base = CoachState(rev=4, uses={"kitchen_cam": ("boil-over",)})
    part = W.coach_part(base, _spots(), doc, NOW, forget_rev=2)
    assert [k.use for k in part.kitchen][:2] == ["boil-over", "batter"] and part.forget_rev == 2
    assert part.allowed == ("desk_cam", "kitchen_cam") and part.rev == 4
    off = W.coach_part(base.model_copy(update={"all_off": True}), _spots(off=True), doc, NOW)
    assert off.kitchen == () and off.allowed == ()
    assert "Arjun" not in part.model_dump_json()


def test_the_kitchen_camera_appears_from_the_heartbeat_not_from_frigate() -> None:
    from jarvis.api import r91_wiring as W

    kitchen = HomeVisionPart(running=True, camera="kitchen_cam", uses=("boil-over",), fps=2.0,
                             setups=(SetupCount(kind="pot", slot=1, parts=1),))  # fmt: skip
    home = HomeVisionPart(running=False, camera="desk_cam", uses=("posture",))
    parts = HeartbeatParts(homevisions=(home, kitchen)).model_dump(mode="json")
    assert W.vision_cameras(parts) == {"desk_cam": "Home camera", "kitchen_cam": "Kitchen camera"}
    assert W.vision_seen(parts, NOW) == {"kitchen_cam": NOW} and W.vision_seen(parts, None) == {}
    assert W.vision_cameras({"homevisions": [{"running": "yes"}]}) == {}  # an odd part: ignored
    assert W.vision_cameras(None) == {} and W.vision_cameras({}) == {}


def test_the_setting_and_the_wiring_skeleton(settings: Settings) -> None:
    from jarvis.api import r91_wiring as W
    from jarvis.api.kitchen_camera import KitchenCameraApp

    assert Settings(_env_file=None).kitchen_camera_enabled is True  # type: ignore[call-arg]
    app = FastAPI()
    found = W.wire_r91(app, settings, MemoryDocs(), Keyring(KEY), _now)
    assert isinstance(found, KitchenCameraApp) and app.state.kitchen_camera is found
    assert [r.id for r in W.r91_privacy_sources(app)] == list(ROW_IDS)
    off = settings.model_copy(update={"kitchen_camera_enabled": False})
    assert W.wire_r91(app, off, MemoryDocs(), None, _now) is None
    assert app.state.kitchen_camera is None and W.r91_privacy_sources(app) == ()


def test_the_app_mounts_the_kitchen_camera_routes() -> None:
    from r63_fakes_a import app_routes

    mounted = app_routes()
    for method, path in ROUTES:
        path = path.replace(RECIPE, "{recipe}").replace("/1", "/{n}")
        path = path.replace("/boil-over", "/{use}")
        assert (method, path) in mounted, (method, path)


# ---- S11 · the boil-over alert kind ------------------------------------------------------------
def test_the_boil_over_warning_is_one_urgent_kind_in_every_table_with_no_off_switch() -> None:
    from pathlib import Path

    from jarvis.alerts import R91_ALERT_KINDS, AlertKind
    from jarvis.buildbook.plain import ALERT_WORDS
    from jarvis.notify.models import NO_SWITCH
    from jarvis.notify.policy import DAYTIME_RING_KINDS, EPHEMERAL_KINDS
    from jarvis.notify.ports import DEFAULT_URGENCY
    from jarvis.notify.storm import NUDGE_KINDS
    from jarvis.webpush.service import TARGETS

    k = "kitchen_boil_over"
    assert R91_ALERT_KINDS == (k,) and k in get_args(AlertKind)
    assert DEFAULT_URGENCY[k] == "urgent" and k in NO_SWITCH and TARGETS[k] == "camera"
    assert k not in DAYTIME_RING_KINDS | EPHEMERAL_KINDS | NUDGE_KINDS  # rings, even at night
    assert "extra warning only" in ALERT_WORDS[k]
    js = (Path(__file__).resolve().parents[1] / "src" / "jarvis" / "api" / "static" /
          "console-alerts.js").read_text("utf-8")  # fmt: skip
    assert "['kitchen_boil_over', " in js
