# tests/test_r91_f_seen.py -- R9.1 builder F (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.3, 4.9, D4;
# G41, G75): the kitchen camera as the cloud sees it from the home kit's heartbeat
# (`jarvis.camera.kitchen_seen`): its state in plain words (off and why, waiting for "Allow the
# kitchen coaches", the no-cloud check not passed, the laptop offline, ready, watching), its
# set-ups' counts, its frames a second and Vitals' health line. Numbers and fixed words only.
from __future__ import annotations

from typing import Any

import pytest

from jarvis.camera import kitchen_seen as KS
from jarvis.camera.spots import Spots
from jarvis.coach.home.kitchen_words import NOT_PASSED, WATCHING
from jarvis.home.models import HomeStatus
from jarvis.home.ports import HeartbeatParts, HomeVisionPart, SetupCount

NOW = 1_764_570_600.0
OFF_WORDS = "Kitchen camera is switched off. Tap Allow in Camera, Cameras, to switch it on."
CAM = "kitchen_cam"


def _spots(**cam: Any) -> Spots:
    camera = {"id": CAM, "kind": "home", "source": "home", "label": "Kitchen camera",
              "spot": "kitchen", "room": "kitchen", "on": True, "coach": True, **cam}  # fmt: skip
    room = {"id": "kitchen", "label": "Kitchen", "on": True}
    return Spots.model_validate({"rev": 1, "cameras": [camera], "rooms": [room]})


def _status(
    part: HomeVisionPart | None, *, state: str = "online", seen: float = NOW - 90
) -> HomeStatus:
    parts = HeartbeatParts(homevisions=(part,) if part else None).model_dump(mode="json")
    return HomeStatus("h_0123abcd", state, NOW - 86_400, seen, parts)  # type: ignore[arg-type]


def _part(**kw: Any) -> HomeVisionPart:
    setups = (SetupCount(kind="box", slot=1, parts=4, beside=1, clips=4),
              SetupCount(kind="pot", slot=1, parts=1, lid=True))  # fmt: skip
    base: dict[str, Any] = {"running": False, "camera": CAM, "setups": setups}
    return HomeVisionPart(**{**base, **kw})


@pytest.mark.parametrize(
    ("spots", "status", "state", "words"),
    [
        (None, None, "none", KS.NONE),
        (_spots(on=False), _status(_part()), "off", OFF_WORDS),
        (_spots(coach=False), _status(_part()), "waits_allow", KS.WAITS_ALLOW),
        (_spots(), _status(_part(why="not_passed")), "not_passed", NOT_PASSED),
        (_spots(), _status(_part(), state="offline"), "offline", KS.OFFLINE),
        (_spots(), None, "offline", KS.OFFLINE),
        (_spots(), _status(None), "not_seen", KS.NOT_SEEN),
        (_spots(), _status(_part(why="no_stream", uses=("boil-over",))), "no_stream", KS.NO_STREAM),
        (_spots(), _status(_part()), "ready", KS.READY),
        (_spots(), _status(_part(running=True, fps=2.0, uses=("batter",))), "watching", WATCHING),
    ],
)  # fmt: skip
def test_the_cameras_state_in_plain_words(spots: Any, status: Any, state: str, words: str) -> None:
    view = KS.kitchen_view(spots, status, NOW)
    assert (view["state"], view["words"]) == (state, words)


def test_the_view_carries_numbers_and_fixed_words_only() -> None:
    view = KS.kitchen_view(
        _spots(), _status(_part(running=True, fps=2.0, uses=("boil-over",))), NOW
    )
    assert view["camera"] == {"id": CAM, "label": "Kitchen camera", "on": True, "coach": True}
    assert view["fps"] == 2.0 and view["uses"] == ["boil-over"] and view["seen_at"] == NOW - 90
    assert view["setups"] == [
        {"kind": "box", "slot": 1, "parts": 4, "beside": 1, "clips": 4, "small": 0, "lid": False},
        {"kind": "pot", "slot": 1, "parts": 1, "beside": 0, "clips": 0, "small": 0, "lid": True},
    ]
    assert view["health"] == "Kitchen camera: seen 1 min ago, 2 frames a second"
    text = repr(view)
    assert "rtsp" not in text and "192.168" not in text


def test_a_kitchen_runtime_the_owner_has_not_added_yet_is_offered() -> None:
    other = Spots.model_validate({"rev": 1, "cameras": [], "rooms": []})
    view = KS.kitchen_view(other, _status(_part()), NOW)
    assert view["state"] == "not_added" and view["words"] == KS.NOT_ADDED
    assert view["camera"] == {"id": CAM, "label": "Kitchen camera", "on": False, "coach": False}


@pytest.mark.parametrize(
    ("seen", "fps", "line"),
    [
        (NOW - 20, 2.0, "Kitchen camera: seen now, 2 frames a second"),
        (NOW - 600, None, "Kitchen camera: seen 10 min ago"),
        (NOW - 3 * 3600, 1.0, "Kitchen camera: seen 3 hours ago, 1 frame a second"),
        (None, None, "Kitchen camera: not seen yet"),
    ],
)
def test_the_health_line_for_vitals(seen: float | None, fps: float | None, line: str) -> None:
    part = _part(running=fps is not None, fps=fps)
    assert KS.health_line(KS.kitchen_view(_spots(), _status(part, seen=seen), NOW), NOW) == line  # type: ignore[arg-type]


async def test_the_camera_reader_the_join_hands_the_route() -> None:
    async def spots_of(uid: str) -> Spots:
        return _spots()

    async def status_of(uid: str) -> HomeStatus | None:
        return _status(_part(running=True, fps=2.0))

    view = await KS.camera_view(spots_of, status_of, now=lambda: NOW)("u1")
    assert view["state"] == "watching" and view["health"].startswith("Kitchen camera: seen")

    async def broken(uid: str) -> Any:
        raise RuntimeError("store down")

    off = await KS.camera_view(broken, broken, now=lambda: NOW)("u1")
    assert off["state"] == "offline"  # a reader that fails is "can't reach", never a crash
