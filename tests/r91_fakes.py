# tests/r91_fakes.py -- R9.1 I0 seam S17 (docs/plans/r9-1-kitchen-camera.md v9.1.1 sections 4.3 and
# 8): fakes for the kitchen camera on the home laptop. A fake RTSP source that plays made-up
# footage (NumPy frames from tests/fixtures/r9_1/scenes.py, 640 x 360) on a fake clock through the
# REAL runtime (`jarvis.coach.home.runtime.HomeRuntime`, no pose engine, no face matching), a
# stand-in `measure` engine (honest NumPy numbers per region, the signature rule kept: one small
# grey copy per session and region until the next look, never reported), scripted kitchen rules
# (honest, leaky or urgent), the coach part with kitchen sessions, and the recording sink of R8's
# fakes. Builders G and H use these until builder F's real `measure` lands. Never a real kitchen.
from __future__ import annotations

import importlib.util
import re
import sys
import types
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from r8_j_fakes import WALL0, FakeClock, Sink

from jarvis.coach.home import MeasureAsk
from jarvis.coach.home.engines import READY, Frame, SourceDown
from jarvis.coach.home.kitchen_words import BOIL_OVER, EXTRA_WARNING
from jarvis.coach.home.runtime import HomeRuntime
from jarvis.coach.home.setups import Setups
from jarvis.home.ports import CoachState, KitchenPart

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "r9_1"
CAM = "kitchen_cam"
WIDTH, HEIGHT = 640, 360  # the sub-stream (D5)
FPS = 10.0  # the sub-stream's frames a second (D5)
SIGNATURE = 32  # the measure engine keeps at most 32 x 32 grey numbers per region (plan 4.4)
FrameMaker = Callable[[int], "np.ndarray[Any, Any]"]


class SceneSource:
    """A fake RTSP sub-stream: frame `i` is `scene(i)` (an RGB uint8 array, H x W x 3), at `fps`
    on the fake clock. Between two looks it "grabs" up to `until`, as `OpenCvSource` does."""

    def __init__(self, scene: FrameMaker, clock: FakeClock, *, fps: float = FPS,
                 frames: int | None = None) -> None:  # fmt: skip
        self.scene = scene
        self.clock = clock
        self.fps = fps
        self.frames = frames  # None: endless
        self.index = 0
        self.opened = self.closed = self.reads = 0
        self.down: str | None = None
        self.read_at: list[float] = []  # the fake clock's time of each look

    def open(self) -> None:
        if self.down:
            raise SourceDown(self.down)
        self.opened += 1

    def read(self, until: float, stop: Any) -> Frame | None:
        if stop.is_set():
            return None
        if self.down:
            raise SourceDown(self.down)
        self.clock.t = max(self.clock.t + 1.0 / self.fps, until)
        self.index = int(self.clock.t * self.fps)
        if self.frames is not None and self.index >= self.frames:
            raise SourceDown("ended")
        image = self.scene(self.index)
        self.reads += 1
        self.read_at.append(self.clock.t)
        h, w = image.shape[:2]
        return Frame(image, self.clock.wall(), int(self.clock.t * 1000), w, h)

    def close(self) -> None:
        self.closed += 1


def _crop(image: Any, box: tuple[float, float, float, float]) -> Any:
    h, w = image.shape[:2]
    x, y, bw, bh = box
    x0, y0 = int(x * w), int(y * h)
    x1, y1 = max(x0 + 1, int((x + bw) * w)), max(y0 + 1, int((y + bh) * h))
    return image[y0:y1, x0:x1]


def grey(rgb: Any) -> Any:
    return rgb[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


def small(g: Any, side: int = SIGNATURE) -> Any:
    """A grey copy of at most side x side numbers (block means)."""
    h, w = g.shape
    ys = np.linspace(0, h, min(side, h) + 1).astype(int)
    xs = np.linspace(0, w, min(side, w) + 1).astype(int)
    return np.array([[g[ys[i]:ys[i + 1], xs[j]:xs[j + 1]].mean() for j in range(len(xs) - 1)]
                     for i in range(len(ys) - 1)], np.float32)  # fmt: skip


class FakeMeasure:
    """A stand-in `MeasureEngine`: honest numbers from the frame's pixels inside each asked box
    (`light` 0..100, `spread`, and for `motion` the mean change against the region's signature from
    the last look). Signatures are kept per (key, region) until the next look, in memory only."""

    def __init__(self, status: str = READY) -> None:
        self.word = status
        self.asked: list[tuple[str, tuple[MeasureAsk, ...]]] = []
        self.signatures: dict[tuple[str, str], Any] = {}
        self.forgot: list[str] = []
        self.closed = 0

    def status(self) -> str:
        return self.word

    def measure(
        self, frame: Frame, asks: Sequence[MeasureAsk], key: str
    ) -> dict[str, dict[str, Any]]:
        self.asked.append((key, tuple(asks)))
        out: dict[str, dict[str, Any]] = {}
        for ask in asks:
            g = grey(_crop(frame.image, ask.box))
            sig = small(g)
            numbers: dict[str, Any] = {"light": round(float(g.mean()) / 2.55, 2),
                                       "spread": round(float(g.std()), 2)}  # fmt: skip
            last = self.signatures.get((key, ask.region))
            if ask.mode == "motion":
                change = (
                    0.0
                    if last is None or last.shape != sig.shape
                    else float(abs(sig - last).mean())
                )
                numbers["change"] = round(change, 2)
            self.signatures[(key, ask.region)] = sig
            out[ask.region] = numbers
        return out

    def forget(self, key: str) -> None:
        self.forgot.append(key)
        self.signatures = {k: v for k, v in self.signatures.items() if k[0] != key}

    def close(self) -> None:
        self.closed += 1
        self.signatures.clear()


class FakeKitchenObjects:
    """`objects` on the laptop: the scripted things, each with a box (some outside his spots)."""

    def __init__(self, things: Sequence[Mapping[str, Any]] = ()) -> None:
        self.things = [dict(t) for t in things]
        self.closed = 0

    def status(self) -> str:
        return READY

    def objects(self, frame: Frame) -> list[dict[str, Any]]:
        return [dict(t, box=dict(t["box"])) for t in self.things]

    def close(self) -> None:
        self.closed += 1


# ---- scripted kitchen rules --------------------------------------------------------------------

BOX = (0.251234567, 0.301234567, 0.201234567, 0.251234567)  # made up, 0..1 (never on the wire)
TALLY: dict[str, Callable[[int, int, int], dict[str, Any]]] = {
    "tiffin": lambda a, b, n: {
        "started_at": a,
        "ended_at": b,
        "items": 3,
        "missing": 0,
        "unsure": 0,
        "confirmed": False,
    },  # fmt: skip
    "latch": lambda a, b, n: {
        "started_at": a,
        "ended_at": b,
        "clips": 2,
        "open": 0,
        "unsure": 0,
        "asked": False,
    },  # fmt: skip
    "prep": lambda a, b, n: {
        "started_at": a,
        "ended_at": b,
        "needed": 4,
        "seen": min(4, n),
        "corrected": 0,
        "minutes": round((b - a) / 60, 2),
    },  # fmt: skip
    "boil-over": lambda a, b, n: {
        "started_at": a,
        "ended_at": b,
        "warnings": 0,
        "minutes": round((b - a) / 60, 2),
        "dismissed": 0,
    },  # fmt: skip
    "batter": lambda a, b, n: {
        "started_at": a,
        "ended_at": b,
        "rise": min(300, n),
        "bubbles": n,
        "hours": round((b - a) / 3600, 2),
        "per_hour": 1.5,
    },  # fmt: skip
    "cook-steps": lambda a, b, n: {
        "started_at": a,
        "ended_at": b,
        "steps": 3,
        "done": 0,
        "prompts": 0,
        "voice_only": True,
    },  # fmt: skip
}


@dataclass
class KitchenRule:
    """A scripted kitchen use case: asks for `asks`, counts its `measure` Results and shows the
    count; `urgent_at` (a look number) adds the boil-over safety line to its view from then on;
    `leak` tries to send what must never leave ("region", "box", "copy")."""

    id: str
    tasks: tuple[str, ...] = ("measure",)
    asks: tuple[MeasureAsk, ...] = (MeasureAsk("rim", "motion", BOX),)
    hooks: dict[str, float] = field(default_factory=dict)  # once, every_s, view_every_s, ...
    urgent_at: int | None = None
    leak: str = ""
    results: list[dict[str, Any]] = field(default_factory=list)
    setups: list[Any] = field(default_factory=list)

    def __getattr__(self, name: str) -> Any:  # the optional hooks, only when scripted
        hooks = self.__dict__.get("hooks", {})
        if name in hooks:
            return hooks[name]
        raise AttributeError(name)

    def measure_asks(self, state: Any, setup: Any) -> Sequence[MeasureAsk]:
        self.setups.append(setup)
        return self.asks

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        self.results.append(dict(result))
        st = dict(state or {"n": 0, "first": int(result["at"]), "light": 0.0})
        if result["task"] == "measure":
            st["n"] += 1
            regions = result["data"]["regions"]
            st["light"] = next(iter(regions.values()), {}).get("light", 0.0) if regions else 0.0
        st["last"] = int(result["at"])
        return st

    def summary(self, state: Any) -> dict[str, Any]:
        st = state or {"n": 0, "first": 0, "last": 0, "light": 0.0}
        view: list[dict[str, Any]] = [{"kind": "big", "value": st["n"], "word": "looks"}]
        if self.id == "boil-over" and st["n"] <= 1:
            view.append({"kind": "tip", "text": EXTRA_WARNING})
        if self.urgent_at is not None and st["n"] >= self.urgent_at:
            view.append({"kind": "line", "text": BOIL_OVER})
        tally = TALLY[self.id](st["first"], st.get("last", st["first"]), st["n"])
        if self.leak == "region":
            view.append({"kind": "line", "text": "rim", "box": list(BOX)})
        elif self.leak == "box":
            tally = {**tally, "box": {"x": BOX[0]}}
        elif self.leak == "copy":
            view.append({"kind": "big", "value": BOX[0], "word": "left"})  # a region's number
        return {"view": view, "tally": tally}


def part(use: str, *, slot: int = 1, until: float = WALL0 + 7200.0, **kw: Any) -> KitchenPart:
    return KitchenPart(use=use, slot=slot, until=float(until), **kw)  # type: ignore[arg-type]


def coach(rev: int, *parts: KitchenPart, camera: str = CAM, all_off: bool = False) -> CoachState:
    return CoachState(rev=rev, uses={camera: tuple(p.use for p in parts)}, kitchen=parts,
                      allowed=(camera,), all_off=all_off)  # fmt: skip


def setup_for(p: KitchenPart) -> dict[str, Any]:
    """What builder F's set-up store hands the runtime for a slot (made up)."""
    return {"kind": "box", "slot": p.slot, "regions": {"c1": list(BOX)}}


def kitchen(scene: FrameMaker, *rules: KitchenRule, objects: Any = None, measure: Any = None,
            setups: Callable[[KitchenPart], Any] | None = setup_for, fps: float = FPS,
            frames: int | None = None) -> Any:  # fmt: skip
    """A kitchen camera's runtime (no pose, no faces) over `scene`, on a fake clock."""
    clock = FakeClock()
    src = SceneSource(scene, clock, fps=fps, frames=frames)
    sink = Sink()
    m = FakeMeasure() if measure is None else measure
    registry = {r.id: (lambda r=r: r) for r in rules}
    rt = HomeRuntime(CAM, src, None, sink, objects=objects, measure=m, setup_of=setups,
                     registry=registry, wall=clock.wall, mono=clock.mono, idle_s=0.001,
                     retry_s=0.001)  # fmt: skip
    return types.SimpleNamespace(rt=rt, src=src, sink=sink, clock=clock, measure=m,
                                 rules={r.id: r for r in rules})  # fmt: skip


async def steps(world: Any, n: int) -> None:
    for _ in range(n):
        await world.rt.step()


def scenes() -> Any:
    """tests/fixtures/r9_1/scenes.py, loaded by path (it needs no package)."""
    name = "r91_scenes"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, FIXTURES / "scenes.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # its dataclasses look themselves up here
    spec.loader.exec_module(mod)
    return mod


def _box(b: Sequence[float]) -> dict[str, float]:
    return {"x": b[0], "y": b[1], "w": b[2], "h": b[3]}


def setups_of(scene: Any, *, slot: int = 1) -> Setups:
    """The set-up he would mark on a scene's still, from its regions (boxes only: the reference
    numbers are measured by builder F's page; here a clip's shut look is a made-up one)."""
    r = scene.regions

    def parts(letter: str) -> list[dict[str, Any]]:
        names = sorted(k for k in r if re.fullmatch(rf"{letter}[0-9]", k))
        return [{"box": _box(r[k])} for k in names]

    if "jar" in r:
        jar = {"slot": slot, "box": _box(r["jar"]), "bottom": scene.truth["bottom"],
               "level": r["start"][1], "top": scene.truth["top"]}  # fmt: skip
        return Setups.model_validate({"jars": [jar]})
    if "rim" in r:
        pot = {"slot": slot, "rim": {"box": _box(r["rim"])}, "pot": _box(r["pot"])}
        return Setups.model_validate({"pots": [pot]})
    clips = [{**c, "shut": {"lab": (60.0, 0.0, 0.0)}} for c in parts("k")]
    box = {"slot": slot, "outline": {"box": _box(r.get("box") or r["lid"])},
           "compartments": parts("c"), "beside": parts("b"), "clips": clips}  # fmt: skip
    return Setups.model_validate({"boxes": [box]})


def setup_store(setups: Setups) -> Callable[[KitchenPart], Any]:
    """The runtime's `setup_of` over one `Setups` (builder F's store reads its file instead)."""
    return setups.for_part


def plain(value: int = 128) -> FrameMaker:
    """A flat grey frame, the same every time."""
    image = np.full((HEIGHT, WIDTH, 3), value, np.uint8)
    return lambda i: image


__all__ = [
    "BOX",
    "CAM",
    "FIXTURES",
    "FPS",
    "HEIGHT",
    "SIGNATURE",
    "WALL0",
    "WIDTH",
    "FakeClock",
    "FakeKitchenObjects",
    "FakeMeasure",
    "KitchenRule",
    "SceneSource",
    "Sink",
    "coach",
    "grey",
    "kitchen",
    "part",
    "plain",
    "scenes",
    "setup_for",
    "setup_store",
    "setups_of",
    "small",
    "steps",
]
