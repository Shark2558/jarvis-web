# tests/test_r8_review_me_face.py
"""R8 review, must-fix 1 (G36; the owner's D6, ADR-48): on the home camera "me" is HIS ENROLLED
FACE. The lone-unrecognised-body rule ("a body that came into view alone and is nobody else") is
only the fallback while he has not said which enrolled face is his.

Before: the laptop named his enrolled face by its fp_ id, so once he enrolled himself his results
went to "people you enrolled", "track me" followed a stranger who walked in alone, and his posture
nudge (for "me" only) never came again. Now the coach's target document holds `me` (the fp_ id of
his own enrolled, consented face; set by name through Faces, `PUT /v1/coach/me`), the state push
carries it (`CoachState.me`), the laptop reports that face as "me", and the cloud does the same for
a report that crossed the change. Nothing about a face but its id leaves Faces.
"""

from __future__ import annotations

import base64
import types
from datetime import UTC, datetime
from typing import Any

import pytest
import r8_j_fakes as F
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

import jarvis.api.r8_wiring as W
from jarvis.api.auth import require_auth
from jarvis.api.camera_spots import build_camera_setup
from jarvis.api.coach import CoachApp, router
from jarvis.api.identity import current_user
from jarvis.camera.spots import Camera, Room, Spots
from jarvis.coach.home import runtime as R
from jarvis.coach.live import HomeLive, Wanted
from jarvis.coach.people import PeopleStore
from jarvis.coach.store import CoachStore, RoutineStore
from jarvis.coach.target import TargetStore, TrackTarget
from jarvis.coach.words import POSTURE_NUDGE
from jarvis.home.ports import CoachReport, CoachState
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

OWNER = "fp_0123456789ab"  # his own enrolled face
ANA = "fp_aaaaaaaaaaaa"
CAM = "desk_cam"
UID = "u1"
NOW = 1764300000.0
ROOT_KEY = bytes(range(91, 123))
KEY = SecretStr(base64.b64encode(ROOT_KEY).decode())


def _now() -> datetime:
    return datetime.fromtimestamp(NOW, UTC)


# ---- on the laptop: the runtime names his face "me" ------------------------------------------
def world(scenes: Any, *, faces: Any, me: str | None, target: str = "all",
          person: str | None = None) -> Any:  # fmt: skip
    clock = F.FakeClock()
    src = F.FakeSource(scenes, clock, fps=1.0, loop=False)
    rec = F.Recorder("posture", ("pose",))
    rt = R.HomeRuntime(CAM, src, F.FakePose(src), F.Sink(), identifier=faces,
                       registry={"posture": lambda: rec}, wall=clock.wall, mono=clock.mono,
                       idle_s=0.01, retry_s=0.01)  # fmt: skip
    rt.apply(CoachState(rev=1, uses={CAM: ("posture",)}, target=target, person=person, me=me))  # type: ignore[arg-type]
    return types.SimpleNamespace(rt=rt, rec=rec)


async def run(w: Any, n: int) -> set[str]:
    for _ in range(n):
        await w.rt.step()
    return {s.who for s in w.rec.seen}


async def test_review_his_enrolled_face_is_me_on_the_home_camera() -> None:
    scenes = [[F.body(0.5, seed=i), F.body(0.85, seed=40 + i)] for i in range(4)]
    w = world(scenes, faces=F.FakeFaces({0.5: OWNER, 0.85: ANA}), me=OWNER)
    assert await run(w, 4) == {"me", ANA}  # his face is "me", never his fp_ id


async def test_review_with_his_face_set_a_stranger_alone_is_a_guest_not_me() -> None:
    w = world([[F.body(0.5, seed=i)] for i in range(4)], faces=F.FakeFaces({}), me=OWNER)
    assert await run(w, 4) == {""}  # the lone-body rule is only the fallback


async def test_review_before_he_marks_his_face_the_lone_body_rule_still_holds() -> None:
    w = world([[F.body(0.5, seed=i)] for i in range(4)], faces=F.FakeFaces({}), me=None)
    assert await run(w, 4) == {"me"}


async def test_review_track_me_follows_his_face_not_whoever_came_in_alone() -> None:
    alone = [[F.body(0.2, seed=i)] for i in range(2)]  # a stranger, alone at first
    then = [[F.body(0.2, seed=9 + i), F.body(0.6, seed=20 + i)] for i in range(4)]
    w = world(alone + then, faces=F.FakeFaces({0.6: OWNER}), me=OWNER, target="me")
    assert await run(w, 6) == {"me"}
    assert {s.track for s in w.rec.seen} == {next(s.track for s in w.rec.seen)}  # one body


async def test_review_track_his_own_name_is_track_me() -> None:
    scenes = [[F.body(0.5, seed=i), F.body(0.85, seed=40 + i)] for i in range(3)]
    w = world(scenes, faces=F.FakeFaces({0.5: OWNER, 0.85: ANA}), me=OWNER,
              target="person", person=OWNER)  # fmt: skip
    assert await run(w, 3) == {"me"}


async def test_review_marking_his_face_later_renames_a_lone_track_at_once() -> None:
    w = world([[F.body(0.5, seed=i)] for i in range(6)], faces=F.FakeFaces({}), me=None)
    assert await run(w, 2) == {"me"}  # the fallback
    w.rt.apply(CoachState(rev=2, uses={CAM: ("posture",)}, me=OWNER))
    w.rec.seen.clear()
    assert await run(w, 2) == {""}  # not his face: a guest from now on


def test_review_the_state_push_carries_his_face_id_only() -> None:
    s = CoachState(rev=3, uses={CAM: ("posture",)}, me=OWNER)
    assert s.model_dump(mode="json")["me"] == OWNER
    with pytest.raises(ValueError):
        CoachState(rev=3, me="Arun")  # an id, never a name
    assert CoachState(rev=3).me is None


# ---- in the cloud: the store, the route, the push, the nudge ----------------------------------
async def test_review_the_target_store_keeps_his_face_beside_the_target() -> None:
    store = TargetStore(MemoryDocs(), now=_now)
    assert await store.me(UID) is None
    await store.set_me(UID, OWNER)
    await store.set(UID, TrackTarget(kind="me"))  # a new target keeps his face
    assert await store.me(UID) == OWNER and (await store.get(UID)).kind == "me"
    await store.set_me(UID, None)
    assert await store.me(UID) is None and (await store.get(UID)).kind == "me"
    with pytest.raises(ValueError):
        await store.set_me(UID, "not-an-id")


class Caller:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, Any]] = []

    async def call(self, uid: str, method: str, path: str, body: Any = None, *,
                   query: Any = None) -> dict[str, Any]:  # fmt: skip
        self.calls.append((method, path, body))
        return {}


def _spots() -> Spots:
    return Spots(rev=0, cameras=(Camera(id=CAM, kind="home", source="home", label="Desk",
                                        spot="desk", room="study"),),  # type: ignore[arg-type]
                 rooms=(Room(id="study", label="Study"),))  # fmt: skip


def _rig(caller: Caller | None = None) -> tuple[Any, ...]:
    docs, ring = MemoryDocs(), Keyring(ROOT_KEY)
    setup = build_camera_setup(docs, ring, caller=caller)
    assert setup is not None
    store, people = CoachStore(docs, ring, now=_now), PeopleStore(docs, ring, now=_now)
    target = W.PushedTarget(docs, now=_now)
    sw = W.CoachSwitches(setup, target)
    live = HomeLive(store, people, caller=caller, reader=sw.read, clock=lambda: NOW)
    sw.live, target.on_change = live, sw.push
    return setup, store, people, target, sw, live


async def test_review_marking_his_face_is_pushed_to_the_laptop() -> None:
    caller = Caller()
    setup, _, _, target, _, _ = _rig(caller)
    await setup.spots.put(UID, _spots(), base_rev=0)
    await target.set_me(UID, OWNER)
    assert caller.calls[-1][2]["coach"]["me"] == OWNER
    assert W.wanted_of(_spots(), TrackTarget(), OWNER).me == OWNER
    assert Wanted.of({}, TrackTarget(), False).me is None


class Nudger:
    def __init__(self) -> None:
        self.asked: list[float] = []

    async def slouched(self, uid: str, *, held_s: float, at: float) -> bool:
        self.asked.append(held_s)
        return True


def _report(who: str, track: int = 1) -> CoachReport:
    tip = {"kind": "tip", "text": POSTURE_NUDGE, "since": int(NOW) - 70, "held": 70}
    return CoachReport(type="coach", id="e" + who[:8].replace("_", "x"), at=NOW, camera=CAM,
                       use="posture", session="cs_0123456789ab", track=track, who=who,
                       view=({"kind": "line", "text": "Slouching"}, tip))  # fmt: skip


async def test_review_a_report_of_his_face_id_is_his_kept_as_me_and_nudged() -> None:
    setup, store, _, target, sw, live = _rig()
    await setup.spots.put(UID, _spots(), base_rev=0)
    await target.set_me(UID, OWNER)
    nudger = Nudger()
    handler = W.CoachReports(live, nudger, sw)  # type: ignore[arg-type]
    await handler.handle(UID, _report(OWNER))  # an older look, sent before the laptop knew
    await handler.handle(UID, _report(ANA, track=2))
    assert nudger.asked == [70.0]  # him, and only him
    assert sorted(b["who"] for b in live.live(UID, "posture")) == [ANA, "me"]


class Person:
    def __init__(self, pid: str, name: str, naming: bool = True) -> None:
        self.id, self.name, self.naming = pid, name, naming


class Faces:
    def __init__(self, *people: Person) -> None:
        self.people = people

    async def state(self, uid: str) -> Any:
        return self


def _client(lookup: Any) -> tuple[TestClient, CoachApp]:
    docs, ring = MemoryDocs(), Keyring(ROOT_KEY)
    app = FastAPI()
    coach = CoachApp(
        store=CoachStore(docs, ring, now=_now),
        people=PeopleStore(docs, ring, now=_now),
        target=TargetStore(docs, now=_now),
        routines=RoutineStore(docs, ring, now=_now),
        lookup=lookup,
    )
    app.state.coach = coach
    app.include_router(router)
    app.dependency_overrides[require_auth] = lambda: None
    app.dependency_overrides[current_user] = lambda: UID
    return TestClient(app), coach


def test_review_the_route_marks_his_face_by_its_enrolled_name() -> None:
    faces = Faces(
        Person(OWNER, "Arun"), Person(ANA, "Ana"), Person("fp_bbbbbbbbbbbb", "Bob", False)
    )
    c, coach = _client(W.FacesLookup(faces))
    got = c.get("/v1/coach/me").json()
    assert got == {"me": None, "name": None, "choices": ["Ana", "Arun"]}  # consented only
    put = c.put("/v1/coach/me", json={"name": "arun"})
    assert put.status_code == 200 and put.json()["me"] == {"person": OWNER, "name": "Arun"}
    assert c.get("/v1/coach/me").json()["me"] == OWNER
    nobody = c.put("/v1/coach/me", json={"name": "Bob"})
    assert nobody.status_code == 404 and nobody.json()["error"] == "not_enrolled"
    assert c.put("/v1/coach/me", json={"person": OWNER}).status_code == 422  # by name only
    cleared = c.put("/v1/coach/me", json={"name": None})
    assert cleared.status_code == 200 and cleared.json()["me"] == {"person": None, "name": None}


def test_review_without_faces_the_route_says_it_is_not_built() -> None:
    c, _ = _client(None)
    assert c.get("/v1/coach/me").json() == {"me": None, "name": None, "choices": []}
    assert c.put("/v1/coach/me", json={"name": "Arun"}).status_code == 501


# ---- the cost: switch reads per report (R8 review, MEDIUM) -------------------------------------
class Counting:
    """Counts the reads of B's switches and the target document."""

    def __init__(self, sw: Any, setup: Any, target: Any) -> None:
        self.n = 0
        spots_get, target_read = setup.spots.get, target.read

        async def spots(uid: str) -> Any:
            self.n += 1
            return await spots_get(uid)

        async def both(uid: str) -> Any:
            self.n += 1
            return await target_read(uid)

        setup.spots.get, target.read = spots, both


async def test_review_reports_reuse_one_switch_read_and_a_change_is_seen_at_once() -> None:
    clock = [NOW]
    setup, _, _, target, sw, live = _rig()
    sw.clock = lambda: clock[0]
    await setup.spots.put(UID, _spots(), base_rev=0)
    count = Counting(sw, setup, target)
    nudger = Nudger()
    handler = W.CoachReports(live, nudger, sw)  # type: ignore[arg-type]
    for i in range(20):  # a minute of views (the laptop's cap: 20 a minute)
        clock[0] = NOW + i
        await handler.handle(UID, _report(ANA, track=2))
    assert count.n <= 2 * 2  # at most one read of each document per 10 seconds
    await target.set_me(UID, ANA)  # a change: pushed and read again at once
    await handler.handle(UID, _report(ANA, track=2))
    assert nudger.asked == [70.0]  # his face now: no stale "not him"
