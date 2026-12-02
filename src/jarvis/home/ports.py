# src/jarvis/home/ports.py
"""The home wire and the cloud's home ports (R3 D1, D5, D6, D8; Layer 6 IoT).

Shared by the cloud and the home bridge (it ships in the home kit), so it imports only the
standard library and pydantic.

- The vocabulary (D1): camera and zone ids `[a-z0-9_]{1,24}`, labels from a fixed list, person ids
  `fp_<12 hex>` (never a name), times as UTC epoch seconds, scores 0..1 rounded to 2 places. Never
  coordinates, thumbnails, crops, clips, audio or Home Assistant attributes.
- `HomeEvent`: what the bridge may send up (heartbeat | detection | face_seen | package | hazard |
  ack), one per signed webhook, every model `extra="forbid"` with strict scalars. `parse_event`
  is the only parser, called AFTER the signature check (`jarvis.home.signing`): over 128 KB, or
  over 16 KB without an opted-in snapshot (D12), is `too_large`; anything else wrong is
  `invalid`. Neither error carries the input.
- `BridgeState`: what the cloud tells the bridge (D8): the arm state, the consented people, the
  exposed devices and the camera settings, each part with its own `rev`; a missing part means
  "unchanged".
- Cloud ports: `HomeEventHandler` (webhook dispatch by event type; several handlers may take one
  type), `HomeCaller` (cloud -> bridge calls, `HomeOffline` / `HomeRefused`), `ArmReader` and
  `StateSource` (parts of the bridge state other workstreams own).

R9.1 I0 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.3, 4.5, seam S2; frozen): the coach part gains
`allowed` (the home cameras that may look now: the set-up still), `kitchen` (his running kitchen
sessions, `KitchenPart`: a use, a slot, compartment and spot numbers, COCO labels from a fixed
list, step events, `once`, `every_s`, `until`; numbers and fixed labels only, never his words or a
region) and `forget_rev` (Privacy's "Forget" of the laptop's set-ups). The heartbeat's home vision
part gains `camera` and `setups` (`SetupCount`: kind, slot and counts, never a box), and
`HeartbeatParts.homevisions` holds up to two runtimes (the home camera's and the kitchen camera's)
beside the old `homevision` (an older kit still reports that one).
"""

from __future__ import annotations

import base64
import binascii
import re
from collections.abc import Mapping
from typing import Annotated, Any, Literal, Protocol, get_args, runtime_checkable

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictFloat,
    StrictInt,
    StrictStr,
    StringConstraints,
    TypeAdapter,
    ValidationError,
    model_validator,
)

HOME_ID = r"^h_[0-9a-f]{8}$"
LABEL_ID = r"^[a-z0-9_]{1,24}$"  # camera and zone ids the owner types
PERSON_ID = r"^fp_[0-9a-f]{12}$"
EVENT_ID = r"^[A-Za-z0-9._:-]{1,64}$"
ENTITY_ID = r"^[a-z_]{1,32}\.[a-z0-9_]{1,64}$"
VERSION_RE = r"^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$"
B64_STD = r"^[A-Za-z0-9+/]+={0,2}$"

MAX_EPOCH = 4_102_444_800.0  # 2100-01-01
MAX_REV = 10**12
MAX_CAMERAS = 8
MAX_ZONES = 8
MAX_PEOPLE = 30  # D13
MAX_EXPOSED = 50  # D6
MAX_PICTURES = 200
# R8 I0 (docs/plans/r8-vision.md v8.0.3 4.5a, seam S24): the home camera's coach reports
USE_ID = r"^[a-z][a-z-]{1,20}$"
WHO = r"^(?:|me|fp_[0-9a-f]{12})$"  # unknown, the owner, or a consented person: never a name
SESSION_ID = r"^cs_[0-9a-f]{12}$"
VIEW_KINDS: tuple[str, ...] = (
    *("big", "line", "tip", "timer", "pacer", "targets", "checklist", "bar", "paused"),
)
MAX_VIEW = 8
MAX_TALLY_KEYS = 24
MAX_HOME_USES = 4
# R9.1 I0 (S2): the kitchen camera's sessions and set-ups (numbers and fixed labels only)
MAX_RUNTIMES = 2  # one per home camera: the home camera's and the kitchen camera's
KitchenUse = Literal["tiffin", "prep", "cook-steps", "boil-over", "batter", "latch"]
KitchenObject = Literal[  # COCO labels the laptop's `objects` may look for (fruit: three)
    "spoon", "fork", "bottle", "banana", "apple", "orange", "broccoli", "carrot"
]  # fmt: skip
StepEvent = Literal["added", "stirring", "boiling", "lid_on", "lid_off", "none"]
SetupKind = Literal["box", "prep", "pot", "jar"]
# R9.1 builder F (a contract line in docs/plans/r9-1-integration/I0-SEAMS.md): why a runtime is not
# looking, as a fixed code (never words, never an address): the no-cloud check has not passed for
# its camera (D4), or its stream doesn't answer
VisionWhy = Literal["not_passed", "no_stream"]
KITCHEN_SESSION_USES: tuple[str, ...] = get_args(KitchenUse)
KITCHEN_OBJECTS: tuple[str, ...] = get_args(KitchenObject)
STEP_EVENTS: tuple[str, ...] = get_args(StepEvent)
SETUP_KINDS: tuple[str, ...] = get_args(SetupKind)
MAX_SLOT = 5  # up to 5 boxes, 3 pots, 3 jars, one prep set (plan 4.5)
MAX_COMPARTMENTS = 8
MAX_BESIDE = 4
MAX_CLIPS = 6
MAX_PREP_SPOTS = 8
MAX_STEPS = 10
MAX_SETUPS = 12
MAX_SMALL = MAX_COMPARTMENTS + MAX_BESIDE + MAX_CLIPS
MAX_EVENT_BYTES = 16 * 1024  # D5: any event without an opted-in snapshot
MAX_WEBHOOK_BYTES = 128 * 1024  # D5: the route's cap
MAX_SNAPSHOT_BYTES = 80 * 1024  # D12: one JPEG, <= 640 px on the long side
SNAPSHOT_B64_CHARS = 4 * -(-MAX_SNAPSHOT_BYTES // 3)
JPEG_MAGIC = b"\xff\xd8\xff"

WEBHOOK_PATH = "/home/webhook"
LINK_PATH = "/home/link"
BridgeMethod = Literal["GET", "POST"]
# D6: the bridge's signed API. Everything else is 404 at home and refused by the cloud's client.
BRIDGE_ROUTES: frozenset[tuple[str, str]] = frozenset(
    {
        ("GET", "/bridge/v1/health"),
        ("POST", "/bridge/v1/state"),
        ("GET", "/bridge/v1/devices"),
        ("POST", "/bridge/v1/devices/action"),
        ("GET", "/bridge/v1/events"),
        ("GET", "/bridge/v1/packages"),
        ("GET", "/bridge/v1/faces/summary"),
        # R4 C (D-C3): one picked photo for recognition; enrol a cluster to a consented person.
        # Served by the kit from bridge version 0.2.0 (R11.1); an older kit answers 404.
        ("POST", "/bridge/v1/faces/photos"),
        ("POST", "/bridge/v1/faces/enrol"),
        # R11.1 O7 (D15, D21-C): the laptop's unnamed face groups, as ids and counts; forgetting
        # one, or all of them (the answer is the laptop's own confirmation).
        ("GET", "/bridge/v1/faces/groups"),
        ("POST", "/bridge/v1/faces/groups/forget"),
        # R8 I0 (docs/plans/r8-vision.md 4.6, 4.7, seam S14): screen time from ActivityWatch on the
        # laptop (C: per-program minutes, never a window title) and the no-cloud camera check (B:
        # a private-range address only; the camera's password stays on the laptop)
        ("GET", "/bridge/v1/screentime"),
        ("POST", "/bridge/v1/camera-check"),
    }
)
SCREENTIME_ROUTE = ("GET", "/bridge/v1/screentime")
CAMERA_CHECK_ROUTE = ("POST", "/bridge/v1/camera-check")

Label = Literal["person", "car", "motorcycle", "bicycle", "dog", "cat"]
LABELS: tuple[str, ...] = get_args(Label)
HazardClass = Literal["smoke", "carbon_monoxide", "gas", "moisture", "safety"]
ArmMode = Literal["away", "night"]
DeviceTier = Literal["read", "everyday", "passkey", "always_passkey"]
# D6 "Never exposed": no tier makes these reachable, at either end.
NEVER_EXPOSED_DOMAINS = frozenset(
    {
        "script",
        "automation",
        "shell_command",
        "rest_command",
        "homeassistant",
        "hassio",
        "notify",
        "camera",
    }
)
# R8: + coach
EVENT_TYPES = ("heartbeat", "detection", "face_seen", "package", "hazard", "ack", "coach")


def _round2(v: float) -> float:
    return round(v, 2)


HomeId = Annotated[StrictStr, StringConstraints(pattern=HOME_ID)]
CameraId = Annotated[StrictStr, StringConstraints(pattern=LABEL_ID)]
ZoneId = Annotated[StrictStr, StringConstraints(pattern=LABEL_ID)]
PersonId = Annotated[StrictStr, StringConstraints(pattern=PERSON_ID)]
EventId = Annotated[StrictStr, StringConstraints(pattern=EVENT_ID)]
EntityId = Annotated[StrictStr, StringConstraints(pattern=ENTITY_ID)]
Version = Annotated[StrictStr, StringConstraints(pattern=VERSION_RE)]
Epoch = Annotated[StrictFloat, Field(ge=0, le=MAX_EPOCH, allow_inf_nan=False)]
Score = Annotated[StrictFloat, Field(ge=0, le=1, allow_inf_nan=False), AfterValidator(_round2)]
Rev = Annotated[StrictInt, Field(ge=0, le=MAX_REV)]
PictureCount = Annotated[StrictInt, Field(ge=0, le=MAX_PICTURES)]


def is_home_id(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(HOME_ID, value) is not None


def route_allowed(method: str, path: str) -> bool:
    return (method, path) in BRIDGE_ROUTES


class _Wire(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


# ---- home -> cloud events ----------------------------------------------------------------------


class FaceMatch(_Wire):
    """Frigate's recognition of an enrolled face: the person's id, never a name (D13)."""

    person: PersonId
    score: Score


class CameraPart(_Wire):
    id: CameraId
    online: StrictBool


KitchenSlot = Annotated[StrictInt, Field(ge=1, le=MAX_SLOT)]
Compartment = Annotated[StrictInt, Field(ge=1, le=MAX_COMPARTMENTS)]
BesideSpot = Annotated[StrictInt, Field(ge=1, le=MAX_BESIDE)]
PrepSpot = Annotated[StrictInt, Field(ge=1, le=MAX_PREP_SPOTS)]


class SetupCount(_Wire):
    """R9.1 (S2): one set-up kept on the laptop, as the cloud may see it: its kind, slot and
    counts (D5's too-small parts among them), never a region, a reference or a picture."""

    kind: SetupKind
    slot: KitchenSlot
    parts: Annotated[StrictInt, Field(ge=0, le=MAX_PREP_SPOTS)] = 0  # compartments, prep spots
    beside: Annotated[StrictInt, Field(ge=0, le=MAX_BESIDE)] = 0  # a box's spots beside it
    clips: Annotated[StrictInt, Field(ge=0, le=MAX_CLIPS)] = 0  # a box's lid clips
    small: Annotated[StrictInt, Field(ge=0, le=MAX_SMALL)] = 0  # parts under 24 x 24 px (D5)
    lid: StrictBool = False  # a pot's lid-on reference was taken


class HomeVisionPart(_Wire):
    """R8 (D3, D4): the home vision plugin's health: which model, how fast, what it runs. R9.1
    (S2): which home camera's runtime it is, and (the kitchen camera) its set-ups' counts."""

    running: StrictBool
    model: Literal["lite", "full"] | None = None
    fps: Annotated[StrictFloat, Field(ge=0, le=60, allow_inf_nan=False)] | None = None
    uses: tuple[Annotated[StrictStr, StringConstraints(pattern=USE_ID)], ...] = Field(
        default=(), max_length=MAX_HOME_USES
    )
    camera: CameraId | None = None  # R9.1
    setups: tuple[SetupCount, ...] = Field(default=(), max_length=MAX_SETUPS)  # R9.1
    why: VisionWhy | None = None  # R9.1 builder F (contract line): why it isn't looking


class HeartbeatParts(_Wire):
    """What each part of the bridge reports in a heartbeat; None = that part didn't say."""

    ha: StrictBool | None = None  # A: Home Assistant answers with the token
    frigate: StrictBool | None = None  # A / B: Frigate answers
    cameras: tuple[CameraPart, ...] | None = Field(default=None, max_length=MAX_CAMERAS)
    doorstep_model: StrictBool | None = None  # B (D16): the doorstep state model exists
    faces: dict[PersonId, PictureCount] | None = Field(default=None, max_length=MAX_PEOPLE)  # C
    # B (integrated review C1/S1): the bridge is receiving Frigate's events over MQTT. False
    # while the link is down or the camera part could not start: burglar alerts can't arrive.
    mqtt: StrictBool | None = None
    homevision: HomeVisionPart | None = None  # R8 J: the home camera's coach runtime
    # R9.1 (S2, G41): every runtime, one per home camera (the home camera's, the kitchen's)
    homevisions: tuple[HomeVisionPart, ...] | None = Field(default=None, max_length=MAX_RUNTIMES)

    def merged(self, other: HeartbeatParts) -> HeartbeatParts:
        """These parts with every part `other` reported laid over them."""
        said = {k: getattr(other, k) for k in type(other).model_fields}
        return self.model_copy(update={k: v for k, v in said.items() if v is not None})


class _Event(_Wire):
    id: EventId


class Heartbeat(_Event):
    type: Literal["heartbeat"]
    at: Epoch
    bridge_version: Version
    state_rev: Rev  # the newest BridgeState rev the bridge applied (arm acks ride on it too)
    parts: HeartbeatParts = HeartbeatParts()


def _jpeg(text: str) -> bytes:
    try:
        raw = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("snapshot is not base64") from None
    if len(raw) > MAX_SNAPSHOT_BYTES or not raw.startswith(JPEG_MAGIC):
        raise ValueError("snapshot must be one small JPEG")
    return raw


class Detection(_Event):
    """A tracked object Frigate confirmed in a camera's zones (D7). While disarmed the bridge
    sends no person detections at all (D1, D8)."""

    type: Literal["detection"]
    camera: CameraId
    zones: tuple[ZoneId, ...] = Field(default=(), max_length=MAX_ZONES)
    label: Label
    start: Epoch
    end: Epoch | None = None
    score: Score
    face: FaceMatch | None = None
    # D12: base64 of one JPEG <= 80 KB, only for a person while armed and only after the owner
    # opted in. Passed through in memory; never stored, logged or audited.
    snapshot: str | None = Field(
        default=None, min_length=4, max_length=SNAPSHOT_B64_CHARS, pattern=B64_STD
    )

    @model_validator(mode="after")
    def _check(self) -> Detection:
        if self.end is not None and self.end < self.start:
            raise ValueError("an event can't end before it starts")
        if self.snapshot is not None:
            if self.label != "person":
                raise ValueError("a snapshot only comes with a person")
            _jpeg(self.snapshot)
        return self

    def snapshot_bytes(self) -> bytes | None:
        return None if self.snapshot is None else _jpeg(self.snapshot)


class FaceSeen(_Event):
    """A consented, enrolled person recognised (D13): greetings while disarmed, the face line
    while armed. Only for ids the cloud synced as consented, scored at Frigate's threshold."""

    type: Literal["face_seen"]
    event: EventId  # the Frigate event it belongs to
    camera: CameraId
    zones: tuple[ZoneId, ...] = Field(default=(), max_length=MAX_ZONES)
    at: Epoch
    face: FaceMatch


class Package(_Event):
    """A doorstep state change (D16)."""

    type: Literal["package"]
    camera: CameraId
    zone: ZoneId
    state: Literal["package", "empty"]
    at: Epoch
    delivered: StrictBool = False  # a person was in the zone in the 2 minutes before


class Hazard(_Event):
    """An exposed hazard sensor changed (D6)."""

    type: Literal["hazard"]
    entity: EntityId
    device_class: HazardClass
    state: Literal["on", "off"]
    at: Epoch


class Ack(_Event):
    """The bridge applied a state rev, or deleted a person's pictures (D13)."""

    type: Literal["ack"]
    at: Epoch
    what: Literal["state", "face_deleted"]
    rev: Rev | None = None
    person: PersonId | None = None

    @model_validator(mode="after")
    def _check(self) -> Ack:
        if self.what == "state" and (self.rev is None or self.person is not None):
            raise ValueError("a state ack names a rev")
        if self.what == "face_deleted" and self.person is None:
            raise ValueError("a delete ack names the person")
        return self


Words = Annotated[StrictStr, StringConstraints(max_length=120)]
Scalar = StrictInt | StrictFloat | StrictBool | Words


def _widget(w: dict[str, Any]) -> dict[str, Any]:
    if w.get("kind") not in VIEW_KINDS or len(w) > MAX_TALLY_KEYS:
        raise ValueError("a view holds the fixed widget kinds only")
    return w


class CoachReport(_Event):
    """R8 (D3): what the home laptop's coach saw for one body of one use case: its view (the fixed
    widgets) and, at a session's end or every 15 minutes, its tally. Never a frame, a point or a
    box (nothing here can hold one: scalars only, a few keys); the cloud checks the tally against
    its use case's model (`jarvis.coach.usecases.parse_tally`) and drops what doesn't fit."""

    type: Literal["coach"]
    at: Epoch
    camera: CameraId
    use: Annotated[StrictStr, StringConstraints(pattern=USE_ID)]
    session: Annotated[StrictStr, StringConstraints(pattern=SESSION_ID)]
    track: Annotated[StrictInt, Field(ge=0, le=63)]
    who: Annotated[StrictStr, StringConstraints(pattern=WHO)] = ""
    view: tuple[Annotated[dict[StrictStr, Scalar], AfterValidator(_widget)], ...] = Field(
        default=(), max_length=MAX_VIEW
    )
    tally: dict[StrictStr, Scalar | tuple[dict[StrictStr, Scalar], ...]] | None = Field(
        default=None, max_length=MAX_TALLY_KEYS
    )


HomeEvent = Annotated[
    Heartbeat | Detection | FaceSeen | Package | Hazard | Ack | CoachReport,
    Field(discriminator="type"),
]
_EVENTS: TypeAdapter[Any] = TypeAdapter(HomeEvent)


class EventRejected(ValueError):
    """`code` is "too_large" (413) or "invalid" (422); the message is the code, never the input."""

    def __init__(self, code: Literal["too_large", "invalid"]) -> None:
        super().__init__(code)
        self.code = code


def parse_event(raw: bytes) -> Heartbeat | Detection | FaceSeen | Package | Hazard | Ack:
    """The one parser for a webhook body, called only after its signature verified."""
    if len(raw) > MAX_WEBHOOK_BYTES:
        raise EventRejected("too_large")
    try:
        event = _EVENTS.validate_json(raw)
    except ValidationError:
        raise EventRejected("invalid") from None
    snap = len(event.snapshot) if isinstance(event, Detection) and event.snapshot else 0
    if len(raw) - snap > MAX_EVENT_BYTES:
        raise EventRejected("too_large")
    return event  # type: ignore[no-any-return]


# ---- cloud -> home state -----------------------------------------------------------------------


class ArmState(_Wire):
    armed: StrictBool
    mode: ArmMode = "away"
    rev: Rev


class FacesState(_Wire):
    rev: Rev
    people: tuple[PersonId, ...] = Field(default=(), max_length=MAX_PEOPLE)  # consented ids
    deleting: tuple[PersonId, ...] = Field(default=(), max_length=MAX_PEOPLE)


class ExposedDevice(_Wire):
    entity_id: EntityId
    tier: DeviceTier

    @model_validator(mode="after")
    def _check(self) -> ExposedDevice:
        if self.entity_id.split(".", 1)[0] in NEVER_EXPOSED_DOMAINS:
            raise ValueError("that kind of entity is never exposed")
        return self


class DevicesState(_Wire):
    rev: Rev
    exposed: tuple[ExposedDevice, ...] = Field(default=(), max_length=MAX_EXPOSED)


class CameraSetting(_Wire):
    alarm_zones: tuple[ZoneId, ...] = Field(default=(), max_length=MAX_ZONES)
    package_zone: ZoneId | None = None


class SettingsState(_Wire):
    rev: Rev
    cameras: dict[CameraId, CameraSetting] = Field(default_factory=dict, max_length=MAX_CAMERAS)
    retention_days: Annotated[StrictInt, Field(ge=1, le=30)] = 7  # D7
    greetings: StrictBool = False  # face_seen while disarmed (the cloud sends its setting)
    packages: StrictBool = False  # package events (D16)
    snapshot: StrictBool = False  # D12: off unless the owner opted in
    heartbeat_s: Annotated[StrictInt, Field(ge=60, le=600)] = 120


UseId = Annotated[StrictStr, StringConstraints(pattern=USE_ID)]


class KitchenThing(_Wire):
    """A thing `objects` may find inside one spot: a beside spot (tiffin) or a prep spot (prep)."""

    spot: PrepSpot
    label: KitchenObject


class KitchenPart(_Wire):
    """R9.1 (S2): one running kitchen session, for the kitchen camera's runtime: which coach, on
    which set-up slot, what to look for (numbers and fixed labels) and until when. His list's and
    his recipe's words stay in the cloud; the laptop's own set-up has the regions."""

    use: KitchenUse
    slot: KitchenSlot
    compartments: tuple[Compartment, ...] = Field(default=(), max_length=MAX_COMPARTMENTS)
    beside: tuple[BesideSpot, ...] = Field(default=(), max_length=MAX_BESIDE)  # tiffin
    spots: tuple[PrepSpot, ...] = Field(default=(), max_length=MAX_PREP_SPOTS)  # prep's spots
    things: tuple[KitchenThing, ...] = Field(default=(), max_length=MAX_PREP_SPOTS)
    steps: tuple[StepEvent, ...] = Field(default=(), max_length=MAX_STEPS)  # cook-steps
    target: Annotated[StrictInt, Field(ge=50, le=200)] = 100  # batter: his rise target, %
    once: StrictBool = False  # a check: 3 looks, its tally, the end (tiffin, latch)
    every_s: Annotated[StrictInt, Field(ge=0, le=3600)] = 0  # batter: a check this often
    until: Epoch  # the session's end (D6), the laptop stops looking then


class CoachState(_Wire):
    """R8 (D3, D6, D11): the coach part of the state push. Which use cases run on which home camera,
    the tracking target, and "cameras off". It never carries or changes the alarm's arm state, and
    the bridge never switches Frigate for it. R8 review (G36): `me` is the consented fp_ id of HIS
    own enrolled face (an id, never a name): the laptop reports that face as "me"; while it is None
    a body that came into view alone and is nobody else is "me" (the fallback)."""

    rev: Rev
    uses: dict[CameraId, tuple[UseId, ...]] = Field(default_factory=dict, max_length=MAX_CAMERAS)
    target: Literal["all", "me", "person"] = "all"
    person: PersonId | None = None
    all_off: StrictBool = False
    me: PersonId | None = None
    # R9.1 (S2): the home cameras that may look now (the set-up still), his kitchen sessions, and
    # Privacy's "Forget" of the laptop's set-ups (a newer rev: the laptop deletes its file)
    allowed: tuple[CameraId, ...] = Field(default=(), max_length=MAX_CAMERAS)
    kitchen: tuple[KitchenPart, ...] = Field(default=(), max_length=len(KITCHEN_SESSION_USES))
    forget_rev: Rev = 0

    @model_validator(mode="after")
    def _check(self) -> CoachState:
        if (self.target == "person") != (self.person is not None):
            raise ValueError("a person target names one consented id")
        if any(len(u) > MAX_HOME_USES for u in self.uses.values()):
            raise ValueError("too many coaches on one camera")
        if len({k.use for k in self.kitchen}) != len(self.kitchen):
            raise ValueError("one session per kitchen coach")
        return self


class BridgeState(_Wire):
    arm: ArmState | None = None
    faces: FacesState | None = None
    devices: DevicesState | None = None
    settings: SettingsState | None = None
    coach: CoachState | None = None  # R8 S24

    def merged(self, other: BridgeState) -> BridgeState:
        """This state with every part `other` carries laid over it."""
        return BridgeState(
            arm=other.arm if other.arm is not None else self.arm,
            faces=other.faces if other.faces is not None else self.faces,
            devices=other.devices if other.devices is not None else self.devices,
            settings=other.settings if other.settings is not None else self.settings,
            coach=other.coach if other.coach is not None else self.coach,
        )


# ---- cloud ports -------------------------------------------------------------------------------

HOME_OFFLINE = "Your home laptop is off, asleep or offline, so I can't reach your home right now."
HOME_NOT_LINKED = "Your home laptop isn't linked yet: link it in Integrations -> Home."


class HomeUnavailable(Exception):
    """The home can't be used right now. `code` is a short word; the message is plain words for
    the owner and the model (never vendor text)."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class HomeOffline(HomeUnavailable):
    """The laptop didn't answer (off, asleep, offline, Funnel down, timed out)."""

    def __init__(self, message: str = HOME_OFFLINE) -> None:
        super().__init__("offline", message)


class HomeRefused(HomeUnavailable):
    """The bridge, or the cloud's own allow-list, said no (`not_linked`, `not_allowed`,
    `bad_reply`, ...)."""


class ArmView(BaseModel):
    """The cloud's arm state as the owner sees it (D8): `confirmed` once the bridge acked `rev`."""

    model_config = ConfigDict(frozen=True)

    armed: bool
    mode: ArmMode
    rev: int = Field(ge=0)
    confirmed: bool
    pending_since: float | None = None


@runtime_checkable
class HomeEventHandler(Protocol):
    handles: frozenset[str]  # the event types it takes (EVENT_TYPES)

    async def handle(
        self, uid: str, event: Heartbeat | Detection | FaceSeen | Package | Hazard | Ack
    ) -> None: ...


@runtime_checkable
class HomeCaller(Protocol):
    async def call(
        self,
        uid: str,
        method: BridgeMethod,
        path: str,
        body: Mapping[str, Any] | None = None,
        *,
        query: Mapping[str, str] | None = None,
    ) -> dict[str, Any]: ...


@runtime_checkable
class ArmReader(Protocol):
    async def view(self, uid: str) -> ArmView: ...


@runtime_checkable
class StateSource(Protocol):
    """A workstream's part of the bridge state (B: arm and settings, C: faces, A: devices)."""

    async def state_part(self, uid: str) -> BridgeState: ...


__all__ = [
    "BRIDGE_ROUTES",
    "ENTITY_ID",
    "EVENT_ID",
    "EVENT_TYPES",
    "HOME_ID",
    "HOME_NOT_LINKED",
    "HOME_OFFLINE",
    "LABELS",
    "LABEL_ID",
    "LINK_PATH",
    "MAX_EVENT_BYTES",
    "MAX_SNAPSHOT_BYTES",
    "MAX_WEBHOOK_BYTES",
    "NEVER_EXPOSED_DOMAINS",
    "PERSON_ID",
    "WEBHOOK_PATH",
    "Ack",
    "CAMERA_CHECK_ROUTE",
    "CoachReport",
    "CoachState",
    "HomeVisionPart",
    "KITCHEN_OBJECTS",
    "KITCHEN_SESSION_USES",
    "MAX_RUNTIMES",
    "SETUP_KINDS",
    "STEP_EVENTS",
    "KitchenPart",
    "KitchenThing",
    "SetupCount",
    "VisionWhy",
    "SCREENTIME_ROUTE",
    "ArmMode",
    "ArmReader",
    "ArmState",
    "ArmView",
    "BridgeMethod",
    "BridgeState",
    "CameraPart",
    "CameraSetting",
    "Detection",
    "DeviceTier",
    "DevicesState",
    "EventRejected",
    "ExposedDevice",
    "FaceMatch",
    "FaceSeen",
    "FacesState",
    "Hazard",
    "Heartbeat",
    "HeartbeatParts",
    "HomeCaller",
    "HomeEvent",
    "HomeEventHandler",
    "HomeOffline",
    "HomeRefused",
    "HomeUnavailable",
    "Label",
    "Package",
    "SettingsState",
    "StateSource",
    "is_home_id",
    "parse_event",
    "route_allowed",
]
