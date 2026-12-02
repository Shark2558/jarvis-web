# src/jarvis/homebridge/homevision.py
"""R8 row 216's home leg (docs/plans/r8-vision.md v8.0.4 4.5a, the owner's D3 and D4, ADR-49;
builder J): vision on the home laptop for the home camera. Ships in the home kit.

It reads the home camera's RTSP sub-stream (`HOMEVISION_RTSP_URL` in bridge.env: the address and
the camera's password stay on the laptop and are never logged; `HOMEVISION_CAMERA` is its id in
the camera setup), looks at about 1 frame a second (2 while a slouch is suspected, up to 15
during a seated session), runs MediaPipe's pose landmarker there (`HOMEVISION_MODELS_DIR`, default
/models: the pinned files, SHA-256 checked; full if the laptop keeps 15 frames a second, else
lite), names enrolled people through the face groups' named faces and the faces plugin's consent
(`BridgeContext.peers["faces"]`, read when a body appears, the owner's D6), and runs the home use
cases' rules (`jarvis.coach.home.REGISTRY`) one body at a time (`jarvis.coach.home.runtime`).

Up go only `CoachReport` events (views and tallies; never a frame, a point or a box) and its
heartbeat part (`HomeVisionPart`: running, which model, frames a second, which coaches). It obeys
the coach part of the state push (`CoachState`: which use cases on which camera, the target,
"cameras off"), from the push, every heartbeat's reply and, after a restart, the state the bridge
saved; it never touches Frigate or the alarm. No signed route: nothing can ask it for anything.

Not set up (no address or camera id; the owner's step when the camera arrives), or set up wrong (an
address that is not `rtsp://` to a home-network IP, a camera id that is not one): no task runs and
the heartbeat says `running: false`; the bridge itself is never stopped by it.

R9.1 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.3 to 4.5, D1 to D5, G41; ADR-74; builder F):
**a second runtime, the kitchen camera's** (`KITCHEN_RTSP_URL`, `KITCHEN_CAMERA`; one runtime per
camera, at most two). It has no pose engine and no face matching (no one in the kitchen is
followed or named: its Results are his, "me"), the laptop's `measure` (`jarvis.coach.home.
measure`) and `objects` (`objects_onnx`: R13's SSD-MobileNet v1, which the home camera's rules get
too, twice a second at most), his set-ups (`SetupStore`, `/data/kitchen_setups.json`) and the six
kitchen rules; it looks only in a session he started (`CoachState.kitchen`). It is never in Frigate
(it is coach-only: no alarm, no recording, no detection; this bridge is its only reader).
- **The no-cloud gate (D4).** Its frames are read only while "Check a camera" has passed both stages
  for its address (`camcheck.PassBook`, kept on the laptop): until then its measure says
  `NOT_PASSED` (so the runtime never opens the stream) and its source refuses to open, and the
  heartbeat says `why: "not_passed"`.
- **Each camera its own stop.** "Cameras off" (`all_off`) reaches both runtimes, and each stops its
  own read within one frame; a camera with no session closes its stream.
- **The set-up still (D3).** `KitchenCamera.still()` is the laptop page's one frame
  (`kitchen_page.py`): refused unless the cloud allows the camera to look now (`CoachState.
  allowed`, so never "cameras off", a camera or room off or "never") and the gate is open; read from
  a short connection of its own, closed at once, never kept here.
- **Privacy's Forget.** A newer `CoachState.forget_rev` deletes the set-ups (`apply_forget`).
- **Heartbeat.** `homevisions` holds each runtime's part (`camera`, `setups`' counts, `why`);
  `homevision` stays the home camera's (an older cloud still reads it).
"""

from __future__ import annotations

import logging
import re
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from pydantic import ValidationError

from jarvis.coach.home import MeasureAsk, MeasureEngine
from jarvis.coach.home.engines import (
    READY,
    Frame,
    FrameSource,
    MediaPipePose,
    OpenCvSource,
    SourceDown,
    rtsp_url_ok,
)
from jarvis.coach.home.identify import LaptopFaces
from jarvis.coach.home.kitchen_words import NOT_PASSED
from jarvis.coach.home.measure import LaptopMeasure
from jarvis.coach.home.objects_onnx import OnnxObjects
from jarvis.coach.home.runtime import HomeRuntime
from jarvis.coach.home.setups import SetupStore
from jarvis.home.ports import (
    KITCHEN_OBJECTS,
    LABEL_ID,
    BridgeState,
    CoachState,
    HeartbeatParts,
    HomeVisionPart,
)
from jarvis.homebridge.camcheck import PassBook
from jarvis.homebridge.face_store import DEFAULT_MATCH
from jarvis.homebridge.face_types import setting_float
from jarvis.homebridge.kitchen_page import StillRefused
from jarvis.homebridge.plugins import BridgeContext, BridgeRoute, TaskFactory
from jarvis.homebridge.state import STATE

log = logging.getLogger(__name__)

NAME = "homevision"
DEFAULT_MODELS_DIR = "/models"
# what the home rules look for (row 182: a phone, a cup or bowl; row 262: a chair and a table),
# from the vision contract's COCO labels (jarvis.vision.results.OBJECT_LABELS)
HOME_OBJECTS = (
    *("person", "cell_phone", "cup", "bowl", "bottle", "wine_glass", "fork", "spoon"),
    *("dining_table", "chair", "couch", "laptop", "keyboard", "book"),
)
HOME_OBJECTS_EVERY_S = 0.5  # R9.1: the home camera's object model looks twice a second at most
NOT_SET = "the home camera isn't set up for the coaches yet"
BAD_ADDRESS = "HOMEVISION_RTSP_URL is not an rtsp:// address on the home network"
BAD_CAMERA = "HOMEVISION_CAMERA is not a camera id (a-z, 0-9 and _, up to 24)"
# R9.1: the kitchen camera's settings
KITCHEN_NOT_SET = "the kitchen camera isn't set up for the kitchen coaches yet"
BAD_KITCHEN_ADDRESS = "KITCHEN_RTSP_URL is not an rtsp:// address on the home network"
BAD_KITCHEN_CAMERA = "KITCHEN_CAMERA is not a camera id (a-z, 0-9 and _, up to 24)"
SAME_CAMERA = "KITCHEN_CAMERA is the home camera's id: each camera needs its own"
STILL_SETTLE_S = 1.0  # a still waits this long on its own connection for a whole picture
NO_STATE = "JARVIS hasn't told this laptop yet which cameras may look. Check the link in JARVIS."
ALL_OFF = "Every camera is off. Allow them again in JARVIS, Camera, Cameras."
NOT_ALLOWED = (
    "The kitchen camera may not look now: allow it in JARVIS, Camera, Cameras (its own switch and "
    "its room's, and not a room marked never)."
)


def settings_problem(env: dict[str, str] | Any) -> str:
    """ "" when the plugin can run, else why not (plain words, never the address)."""
    url = str(env.get("HOMEVISION_RTSP_URL", "") or "").strip()
    camera = str(env.get("HOMEVISION_CAMERA", "") or "").strip()
    if not url and not camera:
        return NOT_SET
    if not rtsp_url_ok(url):
        return BAD_ADDRESS
    if re.fullmatch(LABEL_ID, camera) is None:
        return BAD_CAMERA
    return ""


def kitchen_problem(env: dict[str, str] | Any) -> str:
    """R9.1: "" when the kitchen camera's runtime can run, else why not (never the address)."""
    url = str(env.get("KITCHEN_RTSP_URL", "") or "").strip()
    camera = str(env.get("KITCHEN_CAMERA", "") or "").strip()
    if not url and not camera:
        return KITCHEN_NOT_SET
    if not rtsp_url_ok(url):
        return BAD_KITCHEN_ADDRESS
    if re.fullmatch(LABEL_ID, camera) is None:
        return BAD_KITCHEN_CAMERA
    if camera == str(env.get("HOMEVISION_CAMERA", "") or "").strip():
        return SAME_CAMERA
    return ""


# ---- R9.1: the no-cloud gate (D4) ----------------------------------------------------------------
class PassGate:
    """Open only while the camera's address passed both stages of "Check a camera"."""

    def __init__(self, passes: PassBook, url: str) -> None:
        self._passes = passes
        try:
            self._ip = urlsplit(url.strip()).hostname or ""
        except ValueError:
            self._ip = ""

    def __repr__(self) -> str:  # never the address
        return "PassGate(<camera>)"

    def open(self) -> bool:
        return bool(self._ip) and self._passes.passed(self._ip)


class GatedSource:
    """A `FrameSource` that never opens or reads while the gate is shut."""

    def __init__(self, inner: FrameSource, gate: PassGate) -> None:
        self._inner = inner
        self._gate = gate

    def open(self) -> None:
        if not self._gate.open():
            raise SourceDown("not_passed")
        self._inner.open()

    def read(self, until: float, stop: threading.Event) -> Frame | None:
        if not self._gate.open():
            raise SourceDown("not_passed")
        return self._inner.read(until, stop)

    def close(self) -> None:
        self._inner.close()


class GatedMeasure:
    """The laptop's measure, which says `NOT_PASSED` while the gate is shut: the runtime then waits
    before it opens the stream at all (it asks the engines first)."""

    def __init__(self, inner: MeasureEngine, gate: PassGate) -> None:
        self._inner = inner
        self._gate = gate

    def status(self) -> str:
        return self._inner.status() if self._gate.open() else NOT_PASSED

    def measure(
        self, frame: Any, asks: Sequence[MeasureAsk], key: str
    ) -> dict[str, dict[str, Any]]:
        return self._inner.measure(frame, asks, key)

    def forget(self, key: str) -> None:
        self._inner.forget(key)

    def close(self) -> None:
        self._inner.close()


# ---- R9.1: the kitchen camera's part ------------------------------------------------------------
class KitchenCamera:
    """The kitchen camera on this laptop: its runtime, its set-ups, its gate and its still."""

    def __init__(
        self,
        camera: str,
        runtime: HomeRuntime,
        store: SetupStore,
        gate: PassGate,
        still_source: Callable[[], FrameSource],
        *,
        mono: Callable[[], float] = time.monotonic,
    ) -> None:
        self.camera = camera
        self.runtime = runtime
        self.store = store
        self.gate = gate
        self._still_source = still_source
        self._mono = mono
        self._coach: CoachState | None = None

    @classmethod
    def build(cls, ctx: BridgeContext) -> KitchenCamera:
        env = ctx.env
        camera, url = str(env["KITCHEN_CAMERA"]).strip(), str(env["KITCHEN_RTSP_URL"]).strip()
        models = Path(env.get("HOMEVISION_MODELS_DIR") or DEFAULT_MODELS_DIR)
        gate = PassGate(PassBook(ctx.data_dir), url)
        store = SetupStore(ctx.data_dir)
        runtime = HomeRuntime(
            camera,
            GatedSource(OpenCvSource(url), gate),
            None,  # no pose, no faces: the kitchen camera follows no one
            ctx.events.post_event,
            objects=OnnxObjects(models, KITCHEN_OBJECTS),
            measure=GatedMeasure(LaptopMeasure(), gate),
            setup_of=store.for_part,
            wall=ctx.now,
        )
        return cls(camera, runtime, store, gate, lambda: OpenCvSource(url))

    def apply(self, coach: CoachState) -> None:
        """A newer coach part: the runtime takes it; Privacy's Forget deletes the set-ups."""
        if self._coach is not None and coach.rev <= self._coach.rev:
            return
        self._coach = coach
        try:
            self.store.apply_forget(coach.forget_rev)
        except OSError as exc:
            log.warning(
                "the kitchen set-ups could not be forgotten", extra={"error": type(exc).__name__}
            )
        self.runtime.apply(coach)

    def still_refused(self) -> str:
        """ "" when a set-up still may be taken now, else why not (plain words)."""
        coach = self._coach
        if coach is None:
            return NO_STATE
        if coach.all_off:
            return ALL_OFF
        if self.camera not in coach.allowed:
            return NOT_ALLOWED
        if not self.gate.open():
            return NOT_PASSED
        return ""

    def still(self) -> Any:
        """One RGB frame for the laptop's own page, from a short connection of its own (blocking:
        the page calls it on a worker thread). Never kept here."""
        why = self.still_refused()
        if why:
            raise StillRefused(why)
        source = self._still_source()
        try:
            source.open()
            frame = source.read(self._mono() + STILL_SETTLE_S, threading.Event())
        finally:
            source.close()
        if frame is None:
            raise SourceDown("no_frames")
        return frame.image

    def part(self) -> HomeVisionPart:
        base = self.runtime.part()
        why = None
        if not self.gate.open():
            why = "not_passed"
        elif not base.running and self.runtime.why.startswith("the home camera's stream"):
            why = "no_stream"
        try:
            setups = self.store.counts()
        except OSError:
            setups = ()
        return base.model_copy(update={"setups": setups, "why": why})


class HomeVisionPlugin:
    name = NAME

    def __init__(
        self,
        ctx: BridgeContext,
        *,
        runtime: HomeRuntime | None = None,
        kitchen: KitchenCamera | None = None,
    ) -> None:
        self._ctx = ctx
        self.why = "" if runtime is not None else settings_problem(ctx.env)
        if self.why and self.why != NOT_SET:
            log.warning("the home camera's coaches are off", extra={"why": self.why})
        self.runtime = runtime if runtime is not None or self.why else self._build()
        # R9.1: the kitchen camera's runtime (G41), beside the home camera's
        self.kitchen_why = "" if kitchen is not None else kitchen_problem(ctx.env)
        if self.kitchen_why and self.kitchen_why != KITCHEN_NOT_SET:
            log.warning("the kitchen camera's coaches are off", extra={"why": self.kitchen_why})
        self.kitchen = (
            kitchen if kitchen is not None or self.kitchen_why else KitchenCamera.build(ctx)
        )
        saved = self._saved()
        if saved is not None and saved.coach is not None:
            self._apply(saved.coach)

    def _build(self) -> HomeRuntime:
        env = self._ctx.env
        models = Path(env.get("HOMEVISION_MODELS_DIR") or DEFAULT_MODELS_DIR)
        faces = LaptopFaces(
            Path(env.get("FACE_MODELS_DIR") or DEFAULT_MODELS_DIR),
            self._ctx.data_dir / "facegroups" / "groups.db",
            self._consented,
            match=setting_float(env.get("FACE_MATCH_SCORE"), DEFAULT_MATCH, 0.30, 0.80),
        )
        return HomeRuntime(
            str(env["HOMEVISION_CAMERA"]).strip(),
            OpenCvSource(str(env["HOMEVISION_RTSP_URL"]).strip()),
            MediaPipePose(models),
            self._ctx.events.post_event,
            # R9.1 (D2, ADR-72): R13's SSD through onnxruntime, MediaPipe's detector being unpinned
            objects=OnnxObjects(models, HOME_OBJECTS, every_s=HOME_OBJECTS_EVERY_S),
            identifier=faces,
            wall=self._ctx.now,
        )

    def _consented(self, person: str) -> bool:
        library = getattr(self._ctx.peers.get("faces"), "library", None)
        return bool(library is not None and library.consented(person))

    def _saved(self) -> BridgeState | None:
        """The state the bridge kept, so a restart without the internet keeps the switches."""
        try:
            raw = (self._ctx.data_dir / STATE).read_text("utf-8")
            return BridgeState.model_validate_json(raw)
        except (OSError, ValueError, ValidationError):
            return None

    def _apply(self, coach: CoachState) -> None:
        if self.runtime is not None:
            self.runtime.apply(coach)
        if self.kitchen is not None:
            self.kitchen.apply(coach)

    def routes(self) -> Sequence[BridgeRoute]:
        return ()

    def tasks(self) -> Sequence[TaskFactory]:
        found = [] if self.runtime is None else [self.runtime.run]
        if self.kitchen is not None:
            found.append(self.kitchen.runtime.run)
        return tuple(found)

    async def heartbeat_part(self) -> HeartbeatParts:
        home = self.runtime.part() if self.runtime is not None else None
        parts = tuple(p for p in (home, self.kitchen.part() if self.kitchen else None) if p)
        return HeartbeatParts(
            homevision=home if home is not None else HomeVisionPart(running=False),
            homevisions=parts or None,
        )

    async def apply_state(self, state: BridgeState) -> None:
        if state.coach is not None:
            self._apply(state.coach)

    async def on_reply(self, state: BridgeState) -> None:
        await self.apply_state(state)  # each runtime takes only a newer rev


def create_plugin(ctx: BridgeContext) -> HomeVisionPlugin:
    return HomeVisionPlugin(ctx)


__all__ = [
    "HOME_OBJECTS",
    "KITCHEN_NOT_SET",
    "NAME",
    "READY",
    "GatedMeasure",
    "GatedSource",
    "HomeVisionPlugin",
    "KitchenCamera",
    "PassGate",
    "create_plugin",
    "kitchen_problem",
    "settings_problem",
]
