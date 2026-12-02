# tests/test_r91_i1_parts.py -- R9.1 I1 join (docs/plans/r9-1-integration/I1-NOTES.md): the join's
# own parts, each on made-up data, without the app:
#   - the camera the screen reads (E's shape) from F's `kitchen_view`, in every state;
#   - the coach part: his running sessions, `allowed` and Privacy's `forget_rev` (kept only until
#     the laptop's heartbeat shows its set-ups gone), a stopped or ended session's last tally still
#     taken for a short grace (prep's Done, the batter's end), never sent to the laptop as running;
#   - the session gate: the camera's own words (no-cloud, off, waiting for his tap, offline), then
#     "not set up" by the heartbeat's counts;
#   - his tiffin answer kept WITH its check (`confirmed`), prep's ticks folded by G's
#     `fold_answers`, and a held check never lost (kept as it was after a while, or at shutdown);
#   - the boil-over warning through the REAL notify path: Telegram's urgent bucket and Web Push,
#     loud, even in quiet hours.
from __future__ import annotations

import time
from typing import Any

import pytest

from jarvis.api import r91_join as J
from jarvis.api import r91_wiring as W
from jarvis.camera.kitchen_seen import kitchen_view
from jarvis.camera.spots import Camera, Room, Spots
from jarvis.coach.home import cook_steps
from jarvis.coach.home.kitchen_words import BOIL_OVER, NOT_PASSED
from jarvis.coach.kitchen.held import HOLD_S, HeldChecks, fold
from jarvis.coach.kitchen.models import KitchenCamera, Session, TiffinList
from jarvis.coach.kitchen.sessions import Sessions
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.coach.live import Wanted
from jarvis.coach.target import TrackTarget
from jarvis.home.models import HomeStatus
from jarvis.home.ports import CoachReport
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

NOW = 1_764_650_000.0  # 2 Dec 2026, made up
CAM, DESK = "kitchen_cam", "desk_cam"
UID = "owner1"
SETUPS = [
    {"kind": "box", "slot": 1, "parts": 3, "beside": 1, "clips": 4},
    {"kind": "pot", "slot": 1, "lid": True},
    {"kind": "jar", "slot": 2},
    {"kind": "prep", "slot": 1, "parts": 6},
]


def spots(
    *, coach: bool = True, on: bool = True, never: bool = False, all_off: bool = False
) -> Spots:
    cams = (
        Camera(id=CAM, kind="home", source="home", label="Kitchen camera", spot="kitchen",
               room="kitchen", on=on, coach=coach),
        Camera(id=DESK, kind="home", source="home", label="Desk camera", spot="desk"),
    )  # fmt: skip
    rooms = (Room(id="kitchen", label="Kitchen", never=never),)
    return Spots(rev=3, cameras=cams, rooms=rooms, all_off=all_off)


def part(*, why: str | None = None, running: bool = False, setups: Any = SETUPS) -> dict[str, Any]:
    out: dict[str, Any] = {"running": running, "camera": CAM, "setups": setups,
                           "uses": ["boil-over"] if running else []}  # fmt: skip
    if running:
        out["fps"] = 2.0
    if why:
        out["why"] = why
    return out


def status(*parts: dict[str, Any], seen: float = NOW - 120, state: str = "online") -> HomeStatus:
    return HomeStatus(home_id="h_1", state=state, linked_at=NOW - 86400, last_seen_at=seen,
                      parts={"homevisions": list(parts)})  # type: ignore[arg-type]  # fmt: skip


def view(sp: Spots | None = None, st: HomeStatus | None = None) -> dict[str, Any]:
    return kitchen_view(
        sp if sp is not None else spots(), st if st is not None else status(part()), NOW
    )


def session(
    use: str, *, started: float = NOW - 60, until: float = NOW + 3600, **kw: Any
) -> Session:
    return Session(use=use, slot=kw.pop("slot", 1), started=started, until=until, **kw)  # type: ignore[arg-type]


def doc(*sessions: Session, **kw: Any) -> KitchenCamera:
    items = [{"name": "rice", "compartment": 1}, {"name": "dal", "compartment": 2},
             {"name": "spoon", "beside": 1}]  # fmt: skip
    lists = (TiffinList.model_validate({"n": 1, "box": 1, "items": items}),)
    return KitchenCamera(lists=lists, sessions=sessions, **kw)


DESK_WANTED = Wanted.of({DESK: ("posture",)}, TrackTarget(), False, None)


# ---- E's camera, from F's view -------------------------------------------------------------------
def test_the_screen_reads_the_camera_as_e_asked_in_every_state() -> None:
    assert W.screen_camera(view(Spots(), status())) is None  # no kitchen camera: null
    kit = W.screen_camera(view(Spots()))  # the kit reports one he hasn't added yet
    assert kit is not None and kit["on"] is True and kit["coach"] is False
    assert "add it in Camera, Cameras" in kit["why"]
    ready = W.screen_camera(view())
    assert ready is not None
    keys = {"id", "on", "passed", "coach", "looking", "seen_at", "fps", "visual", "setups"}
    assert keys <= set(ready)
    assert ready["id"] == CAM and ready["on"] is True and ready["passed"] is True
    assert ready["coach"] is True and ready["looking"] is False and ready["fps"] is None
    assert ready["seen_at"] == NOW - 120
    assert ready["visual"] is cook_steps.VISUAL is False  # D11, the R9.1 review
    assert [s["kind"] for s in ready["setups"]] == ["box", "pot", "jar", "prep"]
    assert "why" not in ready
    watching = W.screen_camera(view(st=status(part(running=True))))
    assert watching is not None and watching["looking"] is True and watching["fps"] == 2.0
    not_passed = W.screen_camera(view(st=status(part(why="not_passed"))))
    assert (
        not_passed is not None and not_passed["passed"] is False and not_passed["why"] == NOT_PASSED
    )
    waits = W.screen_camera(view(spots(coach=False)))
    assert waits is not None and waits["coach"] is False
    never = W.screen_camera(view(spots(never=True)))
    assert never is not None and never["on"] is False and "never" in never["why"].lower()
    off = W.screen_camera(view(spots(on=False)))
    assert off is not None and off["on"] is False
    offline = W.screen_camera(view(st=status(part(), seen=NOW - 3600)))
    assert offline is not None and offline["looking"] is False and "offline" in offline["why"]
    unknown = W.screen_camera(view(st=status()))  # an older kit: no runtime reported
    assert unknown is not None and unknown["passed"] is None and "update" in unknown["why"]


def test_a_new_kitchen_camera_with_nothing_marked_yet_is_the_kitchens_everywhere() -> None:
    """The kit of R9.1 always says which runtime is the home camera's (`homevision`): every other
    one is the kitchen's, before he marks a spot on it (Camera -> Cameras and the screen agree)."""
    bare = {"running": False, "camera": CAM, "setups": [], "uses": []}
    parts = {"homevision": {"running": False}, "homevisions": [bare]}
    st = HomeStatus(home_id="h_1", state="online", linked_at=NOW - 86400, last_seen_at=NOW - 60,
                    parts=parts)  # fmt: skip
    assert W.vision_cameras(parts) == {CAM: "Kitchen camera"}
    assert kitchen_view(Spots(), st, NOW)["state"] == "not_added"  # offered on the screen too
    home = {"running": True, "camera": DESK, "uses": ["posture"], "fps": 1.0}
    both = {"homevision": home, "homevisions": [home, bare]}
    assert W.vision_cameras(both) == {DESK: "Home camera", CAM: "Kitchen camera"}


# ---- the coach part ------------------------------------------------------------------------------
def test_his_running_sessions_reach_the_kitchen_camera_with_allowed_and_no_forget() -> None:
    d = doc(session("boil-over"), session("batter", slot=2, until=NOW + 9 * 3600))
    w = W.kitchen_wanted(DESK_WANTED, spots(), d, status(part()), NOW)
    uses = dict(w.uses)
    assert uses[DESK] == ("posture",) and uses[CAM] == ("boil-over", "batter")
    assert [k.use for k in w.kitchen] == ["boil-over", "batter"] and w.forget_rev == 0
    assert set(w.allowed) == {CAM, DESK}


@pytest.mark.parametrize(
    "sp", [spots(coach=False), spots(never=True), spots(on=False), spots(all_off=True)]
)
def test_a_camera_that_may_not_coach_gets_no_session(sp: Spots) -> None:
    w = W.kitchen_wanted(DESK_WANTED, sp, doc(session("boil-over")), status(part()), NOW)
    assert CAM not in dict(w.uses) and w.kitchen == ()
    if sp.all_off or not sp.cameras[0].on or sp.rooms[0].never:
        assert CAM not in w.allowed  # the set-up still is refused too


def test_a_stopped_or_ended_session_is_never_sent_but_its_last_tally_is_taken_for_a_while() -> None:
    ended = session("prep", recipe="dalrice01", until=NOW - 5)
    w = W.kitchen_wanted(DESK_WANTED, spots(), doc(ended), status(part()), NOW)
    assert dict(w.uses)[CAM] == ("prep",) and w.kitchen == ()  # its last tally is his ...
    assert w.on(CAM, "prep")
    late = W.kitchen_wanted(DESK_WANTED, spots(), doc(ended), status(part()), NOW + W.END_GRACE_S)
    assert CAM not in dict(late.uses)  # ... for a short while only


def test_four_running_coaches_come_before_an_ended_one() -> None:
    d = doc(
        session("boil-over"), session("cook-steps", recipe="dalrice01"),
        session("batter", slot=2), session("prep", recipe="dalrice01"),
        session("tiffin", list_no=1, until=NOW - 1),
    )  # fmt: skip
    w = W.kitchen_wanted(DESK_WANTED, spots(), d, status(part()), NOW)
    assert dict(w.uses)[CAM] == ("boil-over", "cook-steps", "batter", "prep")


def test_forget_rev_is_sent_until_the_laptop_shows_its_set_ups_gone() -> None:
    rev = int((NOW - 30) * 100)
    d = doc(forget_rev=rev)
    assert W.forget_pending(d, status(part()), NOW) == rev  # still reports set-ups
    assert W.forget_pending(d, status(part(setups=[]), seen=NOW - 40), NOW) == rev  # seen before
    assert W.forget_pending(d, status(part(setups=[]), seen=NOW - 5), NOW) == 0  # gone: done
    assert W.forget_pending(d, None, NOW + W.FORGET_PENDING_S) == 0  # a week: no more
    assert W.forget_pending(doc(), status(part()), NOW) == 0


async def test_forget_bumps_a_rev_that_only_grows_even_after_his_lists_were_deleted() -> None:
    clock = [NOW]
    store = _store(lambda: clock[0])
    pushed: list[str] = []
    join = _join(store, pushed, clock)
    first = await join.forget(UID)
    got = (await store.get(UID)).forget_rev
    assert first == 4 and got >= int(NOW * 100) and pushed == [UID]  # 4 set-ups forgotten
    await store.delete_all(UID)  # Privacy's other row
    clock[0] += 1
    await join.forget(UID)
    assert (await store.get(UID)).forget_rev > got


# ---- the session gate ----------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("sp", "st", "words"),
    [
        (Spots(), status(), "No kitchen camera yet"),
        (Spots(), None, "isn't added yet"),
        (spots(on=False), None, "switched off"),
        (spots(coach=False), None, "Allow the kitchen coaches"),
        (spots(), status(part(), seen=NOW - 3600), "offline"),
        (spots(), status(part(why="not_passed")), NOT_PASSED),
    ],
)
def test_the_gate_says_the_cameras_own_words(sp: Spots, st: HomeStatus | None, words: str) -> None:
    got = W.gate_words(view(sp, st if st is not None else status(part())), "boil-over", 1)
    assert got is not None and words.lower() in got.lower()


def test_the_gate_wants_the_slot_marked_on_the_laptop() -> None:
    v = view()
    assert W.gate_words(v, "boil-over", 1) is None and W.gate_words(v, "cook-steps", 1) is None
    assert W.gate_words(v, "latch", 1) is None and W.gate_words(v, "batter", 2) is None
    assert W.gate_words(v, "prep", 1) is None and W.gate_words(v, "tiffin", 1) is None
    assert W.gate_words(v, "boil-over", 2) == W.NOT_SET_UP["pot"]
    no_clips = view(st=status(part(setups=[{"kind": "box", "slot": 1, "parts": 3}])))
    assert W.gate_words(no_clips, "latch", 1) == W.NOT_SET_UP["clips"]
    assert W.gate_words(view(st=status(part(why="no_stream"))), "boil-over", 1) is None  # it tries


# ---- his answers kept with their check -----------------------------------------------------------
def _tiffin(missing: int, unsure: int, *, session_id: str = "cs_000000000001") -> CoachReport:
    states = ["warn"] * missing + ["wait"] * unsure
    widgets = [{"kind": "checklist", "item": f"c{i + 1}", "state": s} for i, s in enumerate(states)]
    widgets.append({"kind": "checklist", "item": "b1", "state": "ok"})
    return CoachReport(id="cr_" + session_id[-6:], type="coach", at=NOW, camera=CAM, use="tiffin",
                       session=session_id, track=0, who="me", view=tuple(widgets),
                       tally={"items": 3, "missing": missing, "unsure": unsure,
                              "confirmed": False})  # fmt: skip


def test_his_one_answer_folds_into_the_check() -> None:
    t = _tiffin(1, 1)
    assert fold(t, "c1", "missing")["missing"] == 1  # Confirm keeps "1 missing"
    assert fold(t, "c1", "there") == {"items": 3, "missing": 0, "unsure": 1, "confirmed": True}
    assert fold(t, "c2", "missing") == {"items": 3, "missing": 2, "unsure": 0, "confirmed": True}
    assert fold(t, "c2", "there") == {"items": 3, "missing": 1, "unsure": 0, "confirmed": True}


async def test_a_check_that_asks_him_is_kept_with_his_answer_once() -> None:
    kept: list[dict[str, Any]] = []
    clock = [NOW]

    async def keep(uid: str, report: CoachReport) -> None:
        kept.append(dict(report.tally or {}))

    held = HeldChecks(keep, clock=lambda: clock[0])
    complete = await held.take(UID, _tiffin(0, 0))
    assert complete.tally is not None  # nothing to ask: kept at once, by HomeLive
    asked = await held.take(UID, _tiffin(1, 0))
    assert asked.tally is None and asked.view  # the screen still sees it; the tally waits
    assert await held.answer(UID, "c1", "missing") is True
    assert kept == [{"items": 3, "missing": 1, "unsure": 0, "confirmed": True}]
    assert await held.answer(UID, "c1", "there") is False  # one answer per check
    assert len(kept) == 1


async def test_a_held_check_is_never_lost() -> None:
    kept: list[dict[str, Any]] = []
    clock = [NOW]

    async def keep(uid: str, report: CoachReport) -> None:
        kept.append(dict(report.tally or {}))

    held = HeldChecks(keep, clock=lambda: clock[0])
    await held.take(UID, _tiffin(1, 0, session_id="cs_000000000001"))
    await held.take(UID, _tiffin(0, 1, session_id="cs_000000000002"))  # the next check
    assert kept == [{"items": 3, "missing": 1, "unsure": 0, "confirmed": False}]
    await held.flush_due(UID)
    assert len(kept) == 1  # not yet
    clock[0] += HOLD_S
    await held.flush_due(UID)
    assert kept[-1] == {"items": 3, "missing": 0, "unsure": 1, "confirmed": False}
    await held.take(UID, _tiffin(2, 0, session_id="cs_000000000003"))
    await held.aclose()  # the server stops: kept as it was
    assert kept[-1]["missing"] == 2 and len(kept) == 3


async def test_prep_ticks_and_unticks_fold_with_gs_fold_answers() -> None:
    store = _store(lambda: NOW)
    s = Sessions(store, gate=_open_gate, now=lambda: NOW)
    await store.change(
        UID,
        lambda d: (d.model_copy(update={"sessions": (session("prep", recipe="dalrice01"),)}), None),
    )
    for word in ("there", "there", "missing"):
        await s.answer(UID, {"use": "prep", "part": "s2", "answer": word})
    rep = CoachReport(id="cr_p", type="coach", at=NOW, camera=CAM, use="prep",
                      session="cs_000000000001", track=0, who="me",
                      tally={"needed": 6, "seen": 4, "corrected": 0, "minutes": 12})  # fmt: skip
    out = s.amend(UID, rep)
    assert out.tally == {"needed": 6, "seen": 3, "corrected": 3, "minutes": 12}


async def test_stop_ends_a_session_so_its_last_tally_is_still_his() -> None:
    clock = [NOW]
    store = _store(lambda: clock[0])
    s = Sessions(store, gate=_open_gate, now=lambda: clock[0])
    await s.start(UID, {"use": "boil-over", "slot": 1})
    clock[0] += 30
    assert await s.stop(UID, "boil-over") is True
    d = await store.get(UID)
    [ended] = d.sessions
    assert ended.until == clock[0]  # ended now, not forgotten
    w = W.kitchen_wanted(DESK_WANTED, spots(), d, status(part()), clock[0] + 1)
    assert w.kitchen == () and w.on(CAM, "boil-over")
    assert await s.stop(UID, "boil-over") is False  # already stopped


# ---- the boil-over warning through the real notify path ------------------------------------------
@pytest.mark.parametrize("quiet", [False, True])
async def test_the_boil_over_warning_rings_on_telegrams_urgent_bucket_and_web_push(
    quiet: bool,
) -> None:
    from notify_fakes import MIDNIGHT, NOON, build
    from telegram_fakes import UID as TG_UID

    from jarvis.coach.kitchen.boil_alert import BoilAlerts
    from jarvis.notify.sink import PolicyAlerts

    w = await build(MIDNIGHT if quiet else NOON)
    urgent: list[str] = []
    take = w.alerts._notify.take_urgent  # noqa: SLF001

    async def counted(*a: Any, **k: Any) -> bool:
        urgent.append("taken")
        return bool(await take(*a, **k))

    w.alerts._notify.take_urgent = counted  # type: ignore[method-assign]  # noqa: SLF001
    report = CoachReport(id="cr_b", type="coach", at=time.time(), camera=CAM, use="boil-over",
                         session="cs_000000000009", track=0, who="me",
                         view=({"kind": "line", "text": BOIL_OVER},
                               {"kind": "big", "n": 1, "word": "warnings"}))  # fmt: skip
    assert await BoilAlerts(PolicyAlerts(w.service)).warn(TG_UID, report) is True
    [(_, sent)] = [c for c in w.tg.bot.calls if c[0] == "sendMessage"]
    assert sent["text"] == BOIL_OVER and sent["disable_notification"] is False
    assert urgent == ["taken"]  # Telegram's urgent bucket, never the normal one
    assert w.push.requests and w.push.requests[0].headers["urgency"] == "high"


# ---- helpers -------------------------------------------------------------------------------------
def _store(now: Any) -> KitchenCameraStore:
    from datetime import UTC, datetime

    ring = Keyring(bytes(range(32)))
    return KitchenCameraStore(MemoryDocs(), ring, now=lambda: datetime.fromtimestamp(now(), UTC))


async def _open_gate(uid: str, use: str, slot: int) -> str | None:
    return None


def _join(store: KitchenCameraStore, pushed: list[str], clock: list[float]) -> Any:
    async def push(uid: str) -> None:
        pushed.append(uid)

    async def counts(uid: str) -> Any:
        from jarvis.home.ports import SetupCount

        return tuple(SetupCount.model_validate(s) for s in SETUPS)

    return J.KitchenForget(store, counts, push, clock=lambda: clock[0])
