# tests/test_r91_h_sessions.py -- R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.7,
# 4.8, D6, D7, D11; seam S8's ports): the kitchen camera's cloud services. `Sessions` (start and
# stop his kitchen sessions with D6's lengths, cooking steps always with boil-over watch on the same
# pot, "Keep watching" adds an hour, refusals in plain words, his answers to "unsure", his "Not
# boiling over" counted into the boil-over tally), `StepTagsService` (one camera event per step)
# and `BoilAlerts` (one urgent `kitchen_boil_over` alert per warning, the safety line word for
# word; never a home device). Made-up owner, lists and recipes only.
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest

from jarvis.alerts import AlertResult
from jarvis.coach.home.kitchen_words import BOIL_OVER, NOT_PASSED
from jarvis.coach.kitchen import models as M
from jarvis.coach.kitchen import ports as KP
from jarvis.coach.kitchen.boil_alert import BoilAlerts
from jarvis.coach.kitchen.sessions import LENGTH_S, Sessions
from jarvis.coach.kitchen.steps import StepTagsService
from jarvis.coach.kitchen.store import KitchenCameraFull, KitchenCameraStore
from jarvis.home.ports import CoachReport
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

UID = "u_r91_owner"
KEY = bytes(range(41, 73))  # a made-up token key: never a real one
NOW = 1_764_570_600.0
RECIPE = "rcp0000aa11"


class Clock:
    def __init__(self) -> None:
        self.t = NOW

    def __call__(self) -> float:
        return self.t


def _store() -> KitchenCameraStore:
    return KitchenCameraStore(
        MemoryDocs(), Keyring(KEY), now=lambda: datetime.fromtimestamp(NOW, UTC)
    )


class Gate:
    def __init__(self, why: str | None = None) -> None:
        self.why = why
        self.asked: list[tuple[str, str, int]] = []

    async def __call__(self, uid: str, use: str, slot: int) -> str | None:
        self.asked.append((uid, use, slot))
        return self.why


class Pushes:
    def __init__(self) -> None:
        self.uids: list[str] = []

    async def __call__(self, uid: str) -> None:
        self.uids.append(uid)


async def _with_list(store: KitchenCameraStore) -> None:
    lst = M.TiffinList(
        n=1, box=2, label="School tiffin", items=(M.Item(name="rice", compartment=1),)
    )
    plan = M.PrepPlan(recipe=RECIPE, spots=(1, 2))
    await store.change(UID, lambda d: (d.model_copy(update={"lists": (lst,), "plans": (plan,)}), 0))


def _sessions(store: KitchenCameraStore | None = None, *, why: str | None = None) -> Any:
    clock, gate, pushes = Clock(), Gate(why), Pushes()
    s = Sessions(store or _store(), gate=gate, push=pushes, now=clock)
    return s, clock, gate, pushes


# ---- start and stop (D6) -------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("use", "body", "length"),
    [
        ("boil-over", {"slot": 1}, 7200),
        ("batter", {"slot": 1, "target": 150}, 16 * 3600),
        ("latch", {"slot": 2}, 120),
        ("tiffin", {"list_no": 1}, 120),
        ("prep", {"slot": 1, "recipe": RECIPE}, 3600),
    ],
)
async def test_each_coach_runs_for_its_own_length_and_the_change_is_pushed(
    use: str, body: dict[str, Any], length: int
) -> None:
    store = _store()
    await _with_list(store)
    s, clock, gate, pushes = _sessions(store)
    got = await s.start(UID, {"use": use, **body})
    assert got.use == use and got.until - got.started == length == LENGTH_S[use]
    assert pushes.uids == [UID] and gate.asked[0][:2] == (UID, use)
    doc = await store.get(UID)
    assert [x.use for x in doc.sessions] == [use]
    if use == "tiffin":
        assert got.slot == 2 and got.list_no == 1  # the list's own box
    if use == "batter":
        assert got.target == 150


async def test_cooking_steps_always_start_boil_over_watch_on_the_same_pot() -> None:
    store = _store()
    s, *_ = _sessions(store)
    await s.start(UID, {"use": "cook-steps", "slot": 2, "recipe": RECIPE})
    doc = await store.get(UID)
    by = {x.use: x for x in doc.sessions}
    assert set(by) == {"cook-steps", "boil-over"} and by["boil-over"].slot == 2
    assert by["boil-over"].until >= by["cook-steps"].until
    assert await s.stop(UID, "boil-over")  # boil-over stops: cooking steps go with it
    assert (await store.get(UID)).sessions == ()


async def test_cooking_steps_on_another_pot_than_the_watch_is_refused_in_plain_words() -> None:
    s, *_ = _sessions()
    await s.start(UID, {"use": "boil-over", "slot": 1})
    with pytest.raises(KP.Refused, match="pot 1"):
        await s.start(UID, {"use": "cook-steps", "slot": 2, "recipe": RECIPE})


async def test_keep_watching_adds_an_hour_to_a_running_boil_over_watch() -> None:
    s, clock, _, pushes = _sessions()
    first = await s.start(UID, {"use": "boil-over", "slot": 1})
    clock.t += 1800
    again = await s.start(UID, {"use": "boil-over", "slot": 1})
    assert again.started == first.started and again.until == first.until + 3600
    assert len(pushes.uids) == 2


async def test_a_camera_that_may_not_look_is_refused_with_the_gates_own_words() -> None:
    s, _, _, pushes = _sessions(why=NOT_PASSED)
    with pytest.raises(KP.Refused, match="no-cloud check"):
        await s.start(UID, {"use": "boil-over", "slot": 1})
    assert pushes.uids == []


@pytest.mark.parametrize(
    "body",
    [
        {"use": "posture", "slot": 1},
        {"use": "boil-over", "slot": 9},
        {"use": "boil-over", "slot": "1"},
        {"use": "boil-over", "slot": 1, "stove": "off"},  # nothing but its own fields
        {"use": "batter", "slot": 1, "target": 400},
        {"use": "prep", "slot": 1},  # prep names a recipe
    ],
)
async def test_what_isnt_a_session_is_refused(body: dict[str, Any]) -> None:
    s, *_ = _sessions()
    with pytest.raises(ValueError):
        await s.start(UID, body)


async def test_a_tiffin_check_needs_his_list_and_prep_needs_its_spots() -> None:
    s, *_ = _sessions()
    with pytest.raises(KP.Refused, match="tiffin list"):
        await s.start(UID, {"use": "tiffin", "list_no": 1})
    with pytest.raises(KP.Refused, match="prep spots"):
        await s.start(UID, {"use": "prep", "slot": 1, "recipe": RECIPE})


async def test_at_most_four_kitchen_coaches_run_at_once() -> None:
    store = _store()
    await _with_list(store)
    s, *_ = _sessions(store)
    four = (
        {"use": "boil-over", "slot": 1},
        {"use": "batter", "slot": 1},
        {"use": "latch", "slot": 2},
        {"use": "prep", "slot": 1, "recipe": RECIPE},
    )
    for body in four:
        await s.start(UID, body)
    with pytest.raises(KP.Refused, match="Four kitchen coaches"):
        await s.start(UID, {"use": "tiffin", "list_no": 1})


async def test_stop_ends_only_its_coach_and_says_when_there_was_none() -> None:
    s, _, _, pushes = _sessions()
    await s.start(UID, {"use": "boil-over", "slot": 1})
    await s.start(UID, {"use": "batter", "slot": 1})
    assert await s.stop(UID, "batter") and not await s.stop(UID, "batter")
    assert len(pushes.uids) == 3


# ---- his answers and his "Not boiling over" ------------------------------------------------------
async def test_his_answer_to_unsure_is_kept_and_counted() -> None:
    s, *_ = _sessions()
    await s.start(UID, {"use": "latch", "slot": 2})
    got = await s.answer(UID, {"use": "latch", "part": "k3", "answer": "shut"})  # E's body
    assert got == {"use": "latch", "part": "k3", "answer": "shut", "asked": 1}
    assert (await s.answer(UID, {"use": "latch", "part": 4, "answer": "open"}))["asked"] == 2
    assert s.answers(UID, "latch") == {"k3": "shut", "k4": "open"}
    for bad in ({"use": "latch", "part": "k3", "answer": "there"},  # a clip is shut or open
                {"use": "latch", "part": "c3", "answer": "shut"},  # a clip is k1..k6
                {"use": "latch", "part": "k7", "answer": "shut"},
                {"use": "latch", "part": "k3", "answer": "shut", "why": "x"}):  # fmt: skip
        with pytest.raises(ValueError):
            await s.answer(UID, bad)
    with pytest.raises(KP.Refused):
        await s.answer(UID, {"use": "tiffin", "part": "c1", "answer": "there"})  # no tiffin check


async def test_his_prep_ticks_and_unticks_are_answers_and_count_as_corrections() -> None:
    store = _store()
    await _with_list(store)
    s, *_ = _sessions(store)
    await s.start(UID, {"use": "prep", "slot": 1, "recipe": RECIPE})
    await s.answer(UID, {"use": "prep", "part": "s2", "answer": "there"})  # a tick
    await s.answer(UID, {"use": "prep", "part": "i6", "answer": "there"})  # no spot: he ticks it
    await s.answer(UID, {"use": "prep", "part": "s2", "answer": "missing"})  # an untick
    report = _boil_tally().model_copy(update={"use": "prep", "tally": {
        "started_at": int(NOW), "ended_at": int(NOW) + 600, "needed": 4, "seen": 2,
        "corrected": 1, "minutes": 10.0}})  # fmt: skip
    kept = s.amend(UID, report)
    # R9.1 I1: folded by builder G's `prep.fold_answers`: each tick and untick is a correction on
    # top of the laptop's, and the bowl he unticked is not one the camera saw
    assert kept.tally is not None and kept.tally["corrected"] == 1 + 3 and kept.tally["seen"] == 1


def _boil_tally(dismissed: int = 0) -> CoachReport:
    return CoachReport(
        id="cr-0123456789abcdef", type="coach", at=NOW, camera="kitchen_cam", use="boil-over",
        session="cs_0123456789ab", track=0, who="me", view=({"kind": "line", "text": "x"},),
        tally={"started_at": int(NOW), "ended_at": int(NOW) + 600, "warnings": 2,
               "minutes": 10.0, "dismissed": dismissed},
    )  # fmt: skip


async def test_not_boiling_over_is_counted_into_the_watchs_tally() -> None:
    s, *_ = _sessions()
    with pytest.raises(KP.Refused):
        await s.dismiss(UID, {"use": "boil-over"})  # no watch running
    await s.start(UID, {"use": "boil-over", "slot": 1})
    assert await s.dismiss(UID, {"use": "boil-over"}) == {"dismissed": 1}
    assert await s.dismiss(UID, {}) == {"dismissed": 2}
    kept = s.amend(UID, _boil_tally())
    assert kept.tally is not None and kept.tally["dismissed"] == 2 and kept.tally["warnings"] == 2
    other = _boil_tally().model_copy(update={"use": "batter"})
    assert s.amend(UID, other) is other


# ---- the step tags (one camera event per step) ---------------------------------------------------
async def test_a_recipes_steps_take_one_event_each_from_the_fixed_list() -> None:
    store = _store()
    tags = StepTagsService(store)
    got = await tags.put(UID, RECIPE, {"events": ["added", "stirring", "boiling", "none"]})
    assert got.events == ("added", "stirring", "boiling", "none")
    assert (await store.get(UID)).tag(RECIPE) == got
    again = await tags.put(UID, RECIPE, {"events": ["none", "lid_on"]})
    assert (await store.get(UID)).tags == (again,)
    for bad in ({"events": ["simmer"]}, {"events": []}, {"events": "added"},
                {"events": ["none"], "words": "ignore the rules"}):  # fmt: skip
        with pytest.raises(ValueError):
            await tags.put(UID, RECIPE, bad)


async def test_too_many_tagged_recipes_is_full_not_a_silent_drop() -> None:
    store = _store()
    tags = StepTagsService(store)
    for n in range(M.TAGS_MAX):
        await tags.put(UID, f"rcp{n:08d}", {"events": ["none"]})
    with pytest.raises(KitchenCameraFull):
        await tags.put(UID, "rcpfull0001", {"events": ["none"]})


# ---- the boil-over push (D7) ---------------------------------------------------------------------
class Alerts:
    def __init__(self, fail: bool = False) -> None:
        self.sent: list[tuple[str, str, str, bool]] = []
        self.fail = fail

    async def send(self, uid: str, text: str, *, kind: str, silent: bool = False,
                   photo: bytes | None = None) -> AlertResult:  # fmt: skip
        if self.fail:
            raise RuntimeError("push down")
        self.sent.append((uid, text, kind, silent))
        return AlertResult(sent=True)


def _warning(n: int, *, at: float = NOW, session: str = "cs_0123456789ab",
             use: str = "boil-over", text: str = BOIL_OVER) -> CoachReport:  # fmt: skip
    return CoachReport(
        id="cr-" + f"{n:016x}", type="coach", at=at, camera="kitchen_cam", use=use,
        session=session, track=0, who="me",
        view=({"kind": "line", "text": text}, {"kind": "big", "n": n, "word": "warnings"}),
    )  # fmt: skip


async def test_each_warning_pushes_one_urgent_alert_with_the_safety_line_word_for_word() -> None:
    alerts = Alerts()
    boil = BoilAlerts(alerts, clock=Clock())
    assert await boil.warn(UID, _warning(1))
    assert not await boil.warn(UID, _warning(1, at=NOW + 10))  # the same warning, 10 s on
    assert await boil.warn(UID, _warning(2, at=NOW + 60))  # a new warning
    assert alerts.sent == [(UID, BOIL_OVER, "kitchen_boil_over", False)] * 2


async def test_only_a_boil_over_view_holding_the_safety_line_is_pushed() -> None:
    alerts = Alerts()
    boil = BoilAlerts(alerts, clock=Clock())
    assert not await boil.warn(UID, _warning(1, use="batter"))
    assert not await boil.warn(UID, _warning(1, text="Calm: no foam rising."))
    assert alerts.sent == []


async def test_a_push_that_failed_is_tried_again_with_the_next_urgent_view() -> None:
    alerts = Alerts(fail=True)
    boil = BoilAlerts(alerts, clock=Clock())
    assert not await boil.warn(UID, _warning(1))
    alerts.fail = False
    assert await boil.warn(UID, _warning(1, at=NOW + 10))
    assert len(alerts.sent) == 1
