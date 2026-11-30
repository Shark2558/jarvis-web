# tests/test_r8_review_vitals_cameras.py
"""R8 review, must-fix 3 (decided): a camera turning amber in Vitals (a switched-on camera unseen
for 24 hours, or never seen) is a QUIET line on the board, never an alert. B's row-217 check is
"amber in Vitals"; a camera nobody used today is normal, so a warning for it is noise (own.py's
own words: "shown, never alerted"). The camera items' ids are made per camera (`camera_<id>`),
so the quiet rule matches them by their prefix; every other item still alerts as before."""

from __future__ import annotations

from dataclasses import dataclass

from vitals_fakes import Clock, FakeNotifier, key

from jarvis.config import Settings
from jarvis.storage.docs import MemoryDocs
from jarvis.vitals.own import Own, OwnSources
from jarvis.vitals.service import VitalsService
from jarvis.vitals.store import VitalsStore

UID = "owner"


@dataclass(frozen=True)
class Line:
    camera: str
    label: str
    on: bool
    last_seen: float | None
    fps: float | None = None


class Cameras:
    def __init__(self, *lines: Line) -> None:
        self.lines_now = list(lines)

    async def lines(self, uid: str) -> list[Line]:
        return list(self.lines_now)


def _service(cameras: Cameras, clock: Clock) -> tuple[VitalsService, VitalsStore]:
    store = VitalsStore(MemoryDocs())
    svc = VitalsService(store, Settings(), clock=clock, own=OwnSources(cameras=cameras))
    return svc, store


async def test_review_an_amber_camera_is_on_the_board_but_never_alerts() -> None:
    clock = Clock()
    now = clock().timestamp()
    cams = Cameras(
        Line("desk", "Desk camera", True, now - 25 * 3600, 1.0),  # unseen for a day
        Line("phone", "Workout phone", True, None),  # never seen
    )
    svc, _ = _service(cams, clock)
    board = await svc.board(UID, clock())
    shown = {v.provider.id: v.status for v in board.items if v.provider.id.startswith("camera_")}
    assert shown == {"camera_desk": "amber", "camera_phone": "amber"}
    notifier = FakeNotifier()
    assert await svc.check_and_alert(UID, notifier) == 0
    assert notifier.sent == []


async def test_review_a_manual_key_still_alerts_beside_a_quiet_camera() -> None:
    clock = Clock()
    cams = Cameras(Line("desk", "Desk camera", True, None))
    svc, _ = _service(cams, clock)
    await svc.set_key(UID, key("brave", limit=100, used=99))  # red: 99 % used
    notifier = FakeNotifier()
    assert await svc.check_and_alert(UID, notifier) == 1
    assert len(notifier.sent) == 1


def test_review_the_quiet_rule_holds_every_camera_id_and_nothing_else() -> None:
    own = Own(OwnSources(), Settings())
    assert own.is_quiet("camera_desk") and own.is_quiet("camera_imou_1")
    assert own.is_quiet("screen_time") and own.is_quiet("home_link")
    assert not own.is_quiet("brave") and not own.is_quiet("cameras")
