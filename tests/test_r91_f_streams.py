# tests/test_r91_f_streams.py -- R9.1 builder F (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.3, D1,
# D4, D6; G41, G75; ADR-74): the second stream on the home laptop. The home vision plugin runs the
# home camera's runtime and the kitchen camera's (no pose, no faces), each with its own stop:
# "cameras off" stops both within one frame; a camera with no session never opens its stream and
# closes it when the session ends; the kitchen camera is read only after "Check a camera" passed
# both stages for its address (the pass kept on the laptop); the set-up still is refused unless
# the camera may look; Privacy's Forget deletes the set-ups; the heartbeat says each runtime's
# camera, counts and why. Also the kit's settings for it. Made-up footage and fake streams only.
from __future__ import annotations

import json
import logging
import stat
import threading
from pathlib import Path
from typing import Any

import pytest
import r8_j_fakes as F
import r91_fakes as K

from jarvis.coach.home import runtime as R
from jarvis.coach.home.engines import SourceDown
from jarvis.coach.home.kitchen_words import NOT_PASSED
from jarvis.coach.home.setups import SetupStore
from jarvis.home.ports import BridgeState, CoachState, HeartbeatParts
from jarvis.homebridge import camcheck as C
from jarvis.homebridge import homevision as HV
from jarvis.homebridge.kitchen_page import StillRefused
from jarvis.homebridge.plugins import PLUGIN_ENV_KEYS, BridgeContext

SC = K.scenes()
IP = "192.168.1.61"
KITCHEN_URL = f"rtsp://cook:Kitch3nPass@{IP}:554/stream2"
HOME_CAM = "desk_cam"


def _ctx(tmp: Path, **env: str) -> BridgeContext:
    return BridgeContext(env=env, data_dir=tmp, events=F.Sink())  # type: ignore[arg-type]


def _both() -> dict[str, str]:
    return {"HOMEVISION_RTSP_URL": F.SECRET_URL, "HOMEVISION_CAMERA": HOME_CAM,
            "KITCHEN_RTSP_URL": KITCHEN_URL, "KITCHEN_CAMERA": K.CAM}  # fmt: skip


# ---- the settings --------------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("env", "why"),
    [
        ({}, HV.KITCHEN_NOT_SET),
        ({"KITCHEN_RTSP_URL": "rtsp://8.8.8.8/x", "KITCHEN_CAMERA": K.CAM}, HV.BAD_KITCHEN_ADDRESS),
        ({"KITCHEN_RTSP_URL": KITCHEN_URL, "KITCHEN_CAMERA": "Kitchen Cam"}, HV.BAD_KITCHEN_CAMERA),
        ({"KITCHEN_RTSP_URL": KITCHEN_URL, "KITCHEN_CAMERA": K.CAM, "HOMEVISION_CAMERA": K.CAM},
         HV.SAME_CAMERA),
        ({"KITCHEN_RTSP_URL": KITCHEN_URL, "KITCHEN_CAMERA": K.CAM}, ""),
    ],
)  # fmt: skip
def test_the_kitchen_cameras_settings_are_checked_and_never_echoed(
    env: dict[str, str], why: str, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    assert HV.kitchen_problem(env) == why
    assert "Kitch3nPass" not in why and IP not in why
    assert {"KITCHEN_RTSP_URL", "KITCHEN_CAMERA"} <= PLUGIN_ENV_KEYS  # the bridge passes them on


async def test_the_plugin_runs_two_runtimes_and_reports_each_in_the_heartbeat(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    plugin = HV.create_plugin(_ctx(tmp_path, **_both()))
    assert plugin.runtime is not None and plugin.kitchen is not None
    assert len(plugin.tasks()) == 2 and plugin.routes() == ()
    assert plugin.kitchen.runtime.camera == K.CAM and plugin.kitchen.runtime._pose is None  # noqa: SLF001
    parts = await plugin.heartbeat_part()
    assert parts.homevision is not None and parts.homevision.camera == HOME_CAM
    assert parts.homevisions is not None and [p.camera for p in parts.homevisions] == [
        HOME_CAM,
        K.CAM,
    ]
    kitchen = parts.homevisions[1]
    assert kitchen.running is False and kitchen.why == "not_passed" and kitchen.setups == ()
    wire = parts.model_dump_json()
    HeartbeatParts.model_validate_json(wire)
    assert "Kitch3nPass" not in wire + caplog.text and IP not in wire + caplog.text
    assert "Kitch3nPass" not in repr(plugin.kitchen.gate) + repr(plugin.kitchen.runtime._source)  # noqa: SLF001
    only = HV.create_plugin(_ctx(tmp_path, KITCHEN_RTSP_URL=KITCHEN_URL, KITCHEN_CAMERA=K.CAM))
    assert only.runtime is None and only.why == HV.NOT_SET and len(only.tasks()) == 1
    alone = await only.heartbeat_part()
    assert alone.homevision is not None and alone.homevision.running is False
    assert alone.homevisions is not None and [p.camera for p in alone.homevisions] == [K.CAM]
    none = HV.create_plugin(_ctx(tmp_path))
    assert none.kitchen is None and none.tasks() == ()
    assert (await none.heartbeat_part()).homevisions is None


# ---- the kitchen camera's part, on fakes ---------------------------------------------------------
def _passes(tmp: Path) -> C.PassBook:
    return C.PassBook(tmp)


def _kitchen(tmp: Path, *, passed: bool = True, scene: Any = None) -> Any:
    clock = F.FakeClock()
    src = K.SceneSource(scene or SC.pot(4, kind="stir").frame, clock)
    still_src = K.SceneSource(SC.tiffin(1).frame, F.FakeClock())
    measure = K.FakeMeasure()
    book = _passes(tmp)
    if passed:
        book.record(IP, 1.0)
    gate = HV.PassGate(book, KITCHEN_URL)
    sink = F.Sink()
    store = SetupStore(tmp)
    rule = K.KitchenRule("boil-over")
    rt = R.HomeRuntime(K.CAM, HV.GatedSource(src, gate), None, sink,
                       measure=HV.GatedMeasure(measure, gate), setup_of=store.for_part,
                       registry={"boil-over": lambda: rule},
                       wall=clock.wall, mono=clock.mono, idle_s=0.001, retry_s=0.001)  # fmt: skip
    part = HV.KitchenCamera(K.CAM, rt, store, gate, lambda: still_src, mono=clock.mono)
    return type("World", (), {"part": part, "rt": rt, "src": src, "still": still_src,
                              "measure": measure, "sink": sink, "clock": clock, "book": book,
                              "rule": rule})()  # fmt: skip


async def _steps(rt: Any, n: int) -> None:
    for _ in range(n):
        await rt.step()


async def test_a_kitchen_camera_that_never_passed_the_no_cloud_check_is_never_read(
    tmp_path: Path,
) -> None:
    w = _kitchen(tmp_path, passed=False)
    w.part.apply(K.coach(1, K.part("boil-over")))
    await _steps(w.rt, 4)
    assert w.src.opened == 0 and w.src.reads == 0 and w.rt.why == NOT_PASSED
    assert w.part.part().why == "not_passed" and w.sink.events == []
    w.book.record(IP, 2.0)  # he ran Check a camera: both stages passed
    await _steps(w.rt, 4)
    assert w.src.reads >= 3 and w.part.part().why is None and w.part.part().running
    w.book.clear(IP)
    with pytest.raises(SourceDown, match="not_passed"):
        HV.GatedSource(w.src, w.part.gate).open()
    reads = w.src.reads
    await _steps(w.rt, 3)  # a pass taken back (an offline check failed later): no more reading
    assert w.src.reads == reads and w.rt.why == NOT_PASSED


async def test_no_session_no_stream_and_the_end_of_a_session_closes_it(tmp_path: Path) -> None:
    w = _kitchen(tmp_path)
    w.part.apply(CoachState(rev=1, uses={K.CAM: ()}, allowed=(K.CAM,)))
    await _steps(w.rt, 3)
    assert w.src.opened == 0 and w.src.reads == 0  # nothing started: the stream stays shut
    until = w.clock.wall() + 3.0
    w.part.apply(K.coach(2, K.part("boil-over", until=until)))
    await _steps(w.rt, 4)
    assert w.src.opened == 1 and w.src.reads >= 3
    w.clock.t += 10.0  # the session's end (D6)
    await _steps(w.rt, 2)
    assert w.src.closed >= 1 and not w.rt.part().running
    reads = w.src.reads
    await _steps(w.rt, 3)
    assert w.src.reads == reads


async def test_cameras_off_stops_both_runtimes_within_one_frame(tmp_path: Path) -> None:
    w = _kitchen(tmp_path)
    clock = F.FakeClock()
    home_src = F.FakeSource([[F.body(0.5)]], clock, fps=1.0, loop=True)
    home_rt = R.HomeRuntime(HOME_CAM, home_src, F.FakePose(home_src), F.Sink(),
                            registry={"posture": lambda: F.Recorder("posture", ("pose",))},
                            wall=clock.wall, mono=clock.mono, idle_s=0.001)  # fmt: skip
    plugin = HV.HomeVisionPlugin(_ctx(tmp_path), runtime=home_rt, kitchen=w.part)
    both = CoachState(rev=3, uses={HOME_CAM: ("posture",), K.CAM: ("boil-over",)},
                      kitchen=(K.part("boil-over"),), allowed=(HOME_CAM, K.CAM))  # fmt: skip
    await plugin.apply_state(BridgeState(coach=both))
    await _steps(home_rt, 3)
    await _steps(w.rt, 3)
    assert home_src.reads >= 2 and w.src.reads >= 2
    before = (home_src.reads, w.src.reads)
    await plugin.apply_state(BridgeState(coach=CoachState(rev=4, all_off=True)))
    assert home_rt._stop.is_set() and w.rt._stop.is_set()  # noqa: SLF001 - a waiting read ends now
    await _steps(home_rt, 1)
    await _steps(w.rt, 1)
    assert (home_src.reads, w.src.reads) == before  # not one more frame from either camera
    assert home_src.closed >= 1 and w.src.closed >= 1
    assert w.part.still_refused() == HV.ALL_OFF


async def test_the_kitchen_cameras_results_are_his_and_carry_its_set_up(tmp_path: Path) -> None:
    w = _kitchen(tmp_path)
    w.part.store.save(K.setups_of(SC.pot(4)))
    w.part.apply(K.coach(1, K.part("boil-over")))
    await _steps(w.rt, 4)
    got = [r for r in w.rule.results if r["task"] == "measure"]
    assert got and all(r["who"] == "me" for r in got)
    assert (
        got[0]["setup"]["slot"]["kind"] == "pot"
        and got[0]["setup"]["session"]["use"] == "boil-over"
    )
    assert all(e.who == "me" for e in w.sink.events)
    assert w.part.part().setups[0].kind == "pot"


# ---- the set-up still ----------------------------------------------------------------------------
def test_the_still_is_refused_unless_the_camera_may_look_and_passed(tmp_path: Path) -> None:
    w = _kitchen(tmp_path, passed=False)
    assert w.part.still_refused() == HV.NO_STATE
    w.part.apply(CoachState(rev=1, all_off=True, allowed=(K.CAM,)))
    assert w.part.still_refused() == HV.ALL_OFF
    w.part.apply(CoachState(rev=2, allowed=("other_cam",)))  # its switch, its room, or "never"
    assert w.part.still_refused() == HV.NOT_ALLOWED
    w.part.apply(CoachState(rev=3, allowed=(K.CAM,)))
    assert w.part.still_refused() == NOT_PASSED
    with pytest.raises(StillRefused, match="no-cloud"):
        w.part.still()
    assert w.still.opened == 0
    w.book.record(IP, 5.0)
    assert w.part.still_refused() == ""
    image = w.part.still()
    assert image.shape == (360, 640, 3) and w.still.reads == 1 and w.still.closed == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == [C.PASSES_FILE]  # nothing of the picture


def test_privacys_forget_reaches_the_laptop_once(tmp_path: Path) -> None:
    w = _kitchen(tmp_path)
    w.part.store.save(K.setups_of(SC.jar(3)))
    w.part.apply(CoachState(rev=1, allowed=(K.CAM,), forget_rev=0))
    assert w.part.store.load().jars
    w.part.apply(CoachState(rev=2, allowed=(K.CAM,), forget_rev=7))
    assert w.part.store.load().jars == () and not (tmp_path / "kitchen_setups.json").exists()
    w.part.store.save(K.setups_of(SC.jar(3)))
    w.part.apply(CoachState(rev=3, allowed=(K.CAM,), forget_rev=7))
    assert w.part.store.load().jars  # marked again after the Forget: kept


# ---- the no-cloud pass, kept on the laptop (camcheck) --------------------------------------------
def test_the_pass_book_is_0600_addresses_and_times_only(tmp_path: Path) -> None:
    book = C.PassBook(tmp_path)
    assert book.passed(IP) is False
    book.record(IP, 123.0)
    path = tmp_path / C.PASSES_FILE
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert json.loads(path.read_text()) == {IP: 123.0} and book.passed(IP)
    with pytest.raises(ValueError):
        book.record("8.8.8.8", 1.0)
    assert book.passed("8.8.8.8") is False
    book.clear(IP)
    assert not book.passed(IP)
    path.write_text("[1, 2]")
    assert C.PassBook(tmp_path).passed(IP) is False  # a damaged book passes nothing


def test_the_kitchen_cameras_login_comes_from_its_own_address_on_the_laptop(tmp_path: Path) -> None:
    book = C.LoginBook(
        tmp_path, {"KITCHEN_RTSP_URL": KITCHEN_URL, "HOMEVISION_RTSP_URL": F.SECRET_URL}
    )
    got = book.get(IP)
    assert got is not None and (got.user, got.password) == ("cook", "Kitch3nPass")
    assert "Kitch3nPass" not in repr(got)
    assert book.get("192.168.1.50") is not None and book.get("192.168.1.99") is None


async def test_an_offline_pass_is_recorded_and_a_later_offline_failure_takes_it_back(
    tmp_path: Path,
) -> None:
    from test_r8_b_camcheck import IP as CHECK_IP
    from test_r8_b_camcheck import _plugin, _until_done, camera

    async with camera() as cam:
        p = _plugin(cam, tmp_path)
        await p.handle({}, {"action": "start", "ip": CHECK_IP, "stage": "first"})
        assert not p.passes.passed(CHECK_IP)  # the first stage alone is not a pass
        cam.restart(internet=False)
        await p.handle({}, {"action": "start", "ip": CHECK_IP, "stage": "offline"})
        assert (await _until_done(p, "offline"))["verdict"] == "pass"
    assert C.PassBook(tmp_path).passed(CHECK_IP)
    async with camera(needs_cloud=True) as cam:
        p = _plugin(cam, tmp_path)
        await p.handle({}, {"action": "start", "ip": CHECK_IP, "stage": "first"})
        cam.restart(internet=False)
        await p.handle({}, {"action": "start", "ip": CHECK_IP, "stage": "offline"})
        assert (await _until_done(p, "offline"))["verdict"] == "fail"
    assert not C.PassBook(tmp_path).passed(CHECK_IP)


# ---- the kit's settings --------------------------------------------------------------------------
def test_the_kit_keeps_the_kitchen_cameras_address_on_the_laptop(tmp_path: Path) -> None:
    from test_deploy_home import HOME, run_script

    example = (HOME / "bridge.env.example").read_text()
    assert "KITCHEN_RTSP_URL=\n" in example and "KITCHEN_CAMERA=\n" in example
    run_script(tmp_path, "configure")
    env_file = tmp_path / "home" / "jarvis-home" / "bridge.env"
    done, calls = run_script(tmp_path, "kitchen-camera", KITCHEN_CAMERA_URL=KITCHEN_URL,
                             KITCHEN_CAMERA_ID=K.CAM)  # fmt: skip
    assert done.returncode == 0, done.stderr
    text = env_file.read_text()
    assert f"KITCHEN_RTSP_URL={KITCHEN_URL}\n" in text and f"KITCHEN_CAMERA={K.CAM}\n" in text
    assert "Kitch3nPass" not in done.stdout + done.stderr + calls
    assert oct(env_file.stat().st_mode & 0o777) == "0o600"
    bad, _ = run_script(
        tmp_path, "kitchen-camera", KITCHEN_CAMERA_URL="http://x", KITCHEN_CAMERA_ID=K.CAM
    )
    assert bad.returncode != 0
    off, _ = run_script(tmp_path, "kitchen-camera", KITCHEN_CAMERA_URL="off")
    assert off.returncode == 0 and "KITCHEN_RTSP_URL=\n" in env_file.read_text()
    models = (HOME / "models" / "MODELS.txt").read_text()
    assert "ssd_mobilenet_v1_12-int8.onnx" in models


def test_the_still_waits_for_a_whole_picture_on_its_own_connection(tmp_path: Path) -> None:
    w = _kitchen(tmp_path)
    w.part.apply(CoachState(rev=1, allowed=(K.CAM,)))
    seen: list[float] = []

    class Spy(K.SceneSource):
        def read(self, until: float, stop: threading.Event) -> Any:
            seen.append(until)
            return super().read(until, stop)

    spy = Spy(SC.tiffin(1).frame, w.clock)
    part = HV.KitchenCamera(K.CAM, w.rt, w.part.store, w.part.gate, lambda: spy, mono=w.clock.mono)
    part.apply(CoachState(rev=1, allowed=(K.CAM,)))
    part.still()
    assert len(seen) == 1 and spy.closed == 1 and spy.opened == 1
    assert seen[0] == pytest.approx(w.clock.mono())  # it waited STILL_SETTLE_S on the fake clock
