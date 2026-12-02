# tests/fixtures/r9_1/tiffin_scenes.py -- R9.1 builder G (docs/plans/r9-1-kitchen-camera.md
# v9.1.2 sections 4.6 and 8): made-up tiffin boxes and lid clips for rows 243 and 259, built on I0's
# generators (scenes.py, loaded by path and never edited), plus what the tests and the evals need
# around them until builder F's real `measure` is merged:
#   LabMeasure      a stand-in for the laptop's `measure` (`jarvis.coach.home.measure`): the
#                   browser's Lab maths (console-vision-r9.js) in NumPy for `mean` (l a b spread),
#                   `edges` (strength, an 8-bin direction histogram) and `fill`; numbers only
#   ref_of          a region's reference numbers on a still, as the laptop's set-up page keeps them
#   box_setups      the tiffin box he marks once (its outline, compartments and beside spots,
#                   taken empty and open) and clip_setups (each clip shut, then open)
#   SceneObjects    `objects` on the laptop for a scene: the spoon, bottle or fruit beside the box,
#                   seeded misses, and one thing outside every spot (dropped by the runtime)
#   box_case / clip_case / packing_cases   the eval's fixtures: complete and incomplete boxes, a
#                   box off its spot, clips shut, open and half-shut, under every `VARIATIONS`
# Never a real kitchen, person or picture; NumPy only (plus the app's own models).
from __future__ import annotations

import importlib.util
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from jarvis.coach.home import MeasureAsk
from jarvis.coach.home.engines import READY
from jarvis.coach.home.setups import Setups
from jarvis.home.ports import KitchenPart

HERE = Path(__file__).resolve().parent
Box = tuple[float, float, float, float]


def _scenes() -> Any:
    """I0's scenes.py, by path, under the same module name as tests/r91_fakes.py uses."""
    name = "r91_scenes"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / "scenes.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _scenes()
WALL0 = 1_764_300_000.0  # tests/r8_j_fakes.WALL0: the fake clock's epoch

# ---- a stand-in for the laptop's measure ---------------------------------------------------------
_LIN = np.array(
    [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in np.arange(256) / 255.0],
    np.float64,
)
_GREY = np.array([0.299, 0.587, 0.114])
EDGE_BINS = 8


def _f(t: Any) -> Any:
    return np.where(t > 216 / 24389, np.cbrt(t), (t * 24389 / 27 + 16) / 116)


def lab_pixels(rgb: Any) -> tuple[Any, Any, Any]:
    """Per-pixel CIE Lab (D65) of an RGB uint8 array, as console-vision-r9.js `labOfLin`."""
    lin = _LIN[rgb[..., :3]]
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]
    x = _f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047)
    y = _f(0.2126 * r + 0.7152 * g + 0.0722 * b)
    z = _f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def crop(image: Any, box: Sequence[float]) -> Any:
    """The box in whole pixels, at least one (console-vision-r9.js `rectOf`)."""
    h, w = image.shape[:2]
    x, y, bw, bh = box
    x0 = min(max(math.floor(x * w), 0), w - 1)
    y0 = min(max(math.floor(y * h), 0), h - 1)
    x1 = min(max(math.ceil((x + bw) * w), x0 + 1), w)
    y1 = min(max(math.ceil((y + bh) * h), y0 + 1), h)
    return image[y0:y1, x0:x1]


def mean_of(px: Any) -> dict[str, float]:
    """`mean`: the region's mean Lab and its grey spread (the grey's standard deviation, 0..255)."""
    lit, a, b = lab_pixels(px)
    grey = px[..., :3].astype(np.float64) @ _GREY
    return {"l": round(float(lit.mean()), 2), "a": round(float(a.mean()), 2),
            "b": round(float(b.mean()), 2), "spread": round(float(grey.std()), 2)}  # fmt: skip


def edges_of(px: Any) -> dict[str, Any]:
    """`edges`: the mean gradient strength of the grey, and the share of it in each of 8
    directions over half a turn (an edge has no front or back)."""
    grey = px[..., :3].astype(np.float64) @ _GREY
    if min(grey.shape) < 3:
        return {"strength": 0.0, "hist": [0.0] * EDGE_BINS}
    gy, gx = np.gradient(grey)
    mag = np.hypot(gx, gy)
    ang = np.mod(np.arctan2(gy, gx), math.pi)
    bins = np.minimum((ang / math.pi * EDGE_BINS).astype(int), EDGE_BINS - 1)
    hist = np.bincount(bins.ravel(), weights=mag.ravel(), minlength=EDGE_BINS)
    total = float(hist.sum())
    shares = [round(float(v) / total, 4) for v in hist] if total > 0 else [0.0] * EDGE_BINS
    return {"strength": round(float(mag.mean()), 2), "hist": shares}


def fill_of(px: Any, ref: Sequence[float]) -> dict[str, float]:
    m = mean_of(px)
    if len(ref) < 4:
        return {"de": 0.0, "spread": 0.0, "score": 0.0}
    de = math.dist((m["l"], m["a"], m["b"]), tuple(ref[:3]))
    sp = abs(m["spread"] - ref[3])
    return {"de": round(de, 2), "spread": round(sp, 2), "score": round(de + 0.5 * sp, 2)}


class LabMeasure:
    """A stand-in `MeasureEngine` for builder G's tests and evals (until F's is merged): numbers
    per asked region only, never pixels; no signature is kept (none of G's modes needs one)."""

    def __init__(self, status: str = READY) -> None:
        self.word = status
        self.asked: list[tuple[str, tuple[MeasureAsk, ...]]] = []
        self.forgot: list[str] = []
        self.closed = 0

    def status(self) -> str:
        return self.word

    def measure(self, frame: Any, asks: Sequence[MeasureAsk], key: str) -> dict[str, Any]:
        image = getattr(frame, "image", frame)
        self.asked.append((key, tuple(asks)))
        out: dict[str, Any] = {}
        for ask in asks:
            px = crop(image, ask.box)
            if ask.mode == "mean":
                out[ask.region] = mean_of(px)
            elif ask.mode == "edges":
                out[ask.region] = edges_of(px)
            elif ask.mode == "fill":
                out[ask.region] = fill_of(px, ask.ref)
        return out

    def forget(self, key: str) -> None:
        self.forgot.append(key)

    def close(self) -> None:
        self.closed += 1


def ref_of(engine: Any, image: Any, box: Box, *, edges: bool = False) -> dict[str, Any]:
    """A region's reference numbers on his still, as the set-up page keeps them (`setups.Ref`)."""
    asks = [MeasureAsk("m", "mean", box)] + ([MeasureAsk("e", "edges", box)] if edges else [])
    got = engine.measure(image, asks, "setup")
    m = got["m"]
    ref: dict[str, Any] = {
        "lab": (min(100.0, max(0.0, m["l"])), max(-128.0, min(127.0, m["a"])),
                max(-128.0, min(127.0, m["b"]))),
        "spread": min(128.0, m["spread"]),
    }  # fmt: skip
    if edges:
        ref["strength"] = min(1000.0, got["e"]["strength"])
        hist = [min(1.0, max(0.0, v)) for v in got["e"]["hist"]]
        ref["hist"] = tuple(hist) if sum(hist) > 0 else ()
    return ref


def _box(b: Sequence[float]) -> dict[str, float]:
    return {"x": b[0], "y": b[1], "w": b[2], "h": b[3]}


def _names(regions: Mapping[str, Box], letter: str) -> list[str]:
    return sorted(
        (k for k in regions if k[:1] == letter and k[1:].isdigit()), key=lambda k: int(k[1:])
    )


def box_setups(still: Any, regions: Mapping[str, Box], engine: Any, *, slot: int = 1) -> Setups:
    """The tiffin box he marks on the still of it empty and open on its spot: the outline, each
    compartment and each beside spot, with its empty look (reference numbers, never pixels)."""

    def part(box: Box) -> dict[str, Any]:
        return {"box": _box(box), "empty": ref_of(engine, still, box)}

    box = {"slot": slot, "outline": part(regions["box"]),
           "compartments": [part(regions[k]) for k in _names(regions, "c")],
           "beside": [part(regions[k]) for k in _names(regions, "b")]}  # fmt: skip
    return Setups.model_validate({"boxes": [box]})


def clip_setups(shut: Any, opened: Any, regions: Mapping[str, Box], engine: Any, *,
                slot: int = 1, with_open: bool = True) -> Setups:  # fmt: skip
    """The closed box's clips, marked on a still with every clip shut, then one with them open."""
    clips = []
    for k in _names(regions, "k"):
        clip: dict[str, Any] = {"box": _box(regions[k]),
                                "shut": ref_of(engine, shut, regions[k], edges=True)}  # fmt: skip
        if with_open:
            clip["open"] = ref_of(engine, opened, regions[k], edges=True)
        clips.append(clip)
    box = {"slot": slot, "outline": {"box": _box(regions["lid"])}, "clips": clips}
    return Setups.model_validate({"boxes": [box]})


# ---- objects on the laptop -----------------------------------------------------------------------
LABEL_OF = {"spoon": "spoon", "bottle": "bottle", "banana": "banana", "fork": "fork"}
OUTSIDE = {"label": "cup", "score": 0.9, "box": {"x": 0.05, "y": 0.05, "w": 0.08, "h": 0.1}}


class SceneObjects:
    """`objects` for a tiffin scene: each spoon, bottle or banana beside the box, inside its spot,
    found with a seeded score (missed on some looks: `miss`), and a cup outside every spot."""

    def __init__(self, regions: Mapping[str, Box], beside: Mapping[int, str], *, seed: int = 0,
                 miss: float = 0.2) -> None:  # fmt: skip
        self.things = []
        for n, thing in beside.items():
            if thing in LABEL_OF:
                x, y, w, h = regions[f"b{n}"]
                inner = {"x": x + w * 0.2, "y": y + h * 0.2, "w": w * 0.6, "h": h * 0.6}
                self.things.append({"label": LABEL_OF[thing], "box": inner})
        self.seed, self.miss, self.calls, self.closed = seed, miss, 0, 0

    def status(self) -> str:
        return READY

    def objects(self, frame: Any) -> list[dict[str, Any]]:
        self.calls += 1
        g = np.random.default_rng((self.seed * 7907 + int(getattr(frame, "mono_ms", 0))) & 0xFFFF)
        found = [dict(OUTSIDE, box=dict(OUTSIDE["box"]))]
        for t in self.things:
            if g.random() >= self.miss:
                found.append(
                    {**t, "box": dict(t["box"]), "score": round(0.55 + 0.4 * g.random(), 2)}
                )
        return found

    def close(self) -> None:
        self.closed += 1


# ---- the eval's fixtures -------------------------------------------------------------------------
FOODS = tuple(S.FOODS)  # rice, dal, sabzi, curd, chapati
BESIDE = ("spoon", "bottle", "banana", "napkin")
THING = {"spoon": "spoon", "bottle": "bottle", "banana": "banana"}  # what objects may find


@dataclass(frozen=True)
class BoxCase:
    """One tiffin check: the set-up (marked on the empty open box under `setup_look`), the check's
    scene (under `look`), the session the laptop gets, and the truth per place."""

    id: str
    setups: Setups
    scene: Any
    part: KitchenPart
    beside: Mapping[int, str]
    truth: Mapping[str, bool]  # "c2": True (holds something) / False (left out)
    on_spot: bool = True
    complete: bool = True
    look: Any = None
    extra: Mapping[str, Any] = field(default_factory=dict)


def box_case(engine: Any, *, seed: int, compartments: int = 3,
             beside: Mapping[int, str] | None = None, left_out: str = "", off_spot: bool = False,
             look: Any = None, setup_look: Any = None,
             foods: Sequence[str] | None = None, until: float = WALL0 + 600.0,
             slot: int = 1) -> BoxCase:  # fmt: skip
    """A box whose list holds every compartment and each beside thing; `left_out` ("c2", "b1")
    names the item he forgot to pack."""
    look = look or S.Look()
    beside = dict(beside or {})
    g = np.random.default_rng(seed)
    foods = (
        list(foods) if foods else [FOODS[int(i)] for i in g.integers(0, len(FOODS), compartments)]
    )
    filled = {n: foods[n - 1] for n in range(1, compartments + 1) if left_out != f"c{n}"}
    placed = {n: t for n, t in beside.items() if left_out != f"b{n}"}
    empty = S.tiffin(seed, compartments=compartments, look=setup_look or look)
    scene = S.tiffin(seed, filled=filled, compartments=compartments, beside=placed,
                     off_spot=off_spot, look=look)  # fmt: skip
    setups = box_setups(empty.frame(0), empty.regions, engine, slot=slot)
    things = tuple({"spot": n, "label": THING[t]} for n, t in sorted(beside.items()) if t in THING)
    part = KitchenPart.model_validate({
        "use": "tiffin", "slot": slot, "compartments": tuple(range(1, compartments + 1)),
        "beside": tuple(sorted(beside)), "things": things, "once": True, "until": until,
    })  # fmt: skip
    truth = {f"c{n}": n in filled for n in range(1, compartments + 1)}
    truth |= {f"b{n}": n in placed for n in beside}
    name = f"box-{seed}-{compartments}-{left_out or 'all'}{'-off' if off_spot else ''}"
    return BoxCase(name, setups, scene, part, placed, truth, not off_spot, not left_out, look)


@dataclass(frozen=True)
class ClipCase:
    id: str
    setups: Setups
    scene: Any
    part: KitchenPart
    truth: Mapping[str, str]  # "k3": "shut" | "open" | "half"
    look: Any = None


def clip_case(engine: Any, *, seed: int, states: Sequence[str], look: Any = None,
              setup_look: Any = None, with_open: bool = True, until: float = WALL0 + 600.0,
              slot: int = 1) -> ClipCase:  # fmt: skip
    look = look or S.Look()
    n = len(states)
    shut = S.clips(seed, states=("shut",) * n, look=setup_look or look)
    opened = S.clips(seed, states=("open",) * n, look=setup_look or look)
    scene = S.clips(seed, states=tuple(states), look=look)
    setups = clip_setups(shut.frame(0), opened.frame(1), scene.regions, engine, slot=slot,
                         with_open=with_open)  # fmt: skip
    part = KitchenPart.model_validate({"use": "latch", "slot": slot, "once": True, "until": until})
    truth = {f"k{i}": s for i, s in enumerate(states, start=1)}
    return ClipCase(f"clips-{seed}-{'-'.join(states)}", setups, scene, part, truth, look)


def packing_cases(engine: Any, *, seeds: Sequence[int], looks: Sequence[Any] = (),
                  changed_light: bool = False) -> list[BoxCase]:  # fmt: skip
    """For each seed and look: a complete box, the same box with one item left out (a compartment
    or a beside thing, by turns), and the box nudged off its spot. `changed_light`: marked under
    the plain look, checked under `look` (the light changed since he marked it)."""
    out: list[BoxCase] = []
    for look in looks or (S.Look(),):
        for seed in seeds:
            g = np.random.default_rng(seed + 101)
            comps = int(g.integers(2, 5))
            spots = sorted(g.choice([1, 2, 3, 4], size=int(g.integers(0, 3)), replace=False))
            beside = {int(n): BESIDE[int(g.integers(0, len(BESIDE)))] for n in spots}
            gone = (
                f"b{spots[0]}" if spots and seed % 3 == 0 else f"c{int(g.integers(1, comps + 1))}"
            )
            kw = {"seed": seed, "compartments": comps, "beside": beside, "look": look,
                  "setup_look": S.Look() if changed_light else look}  # fmt: skip
            out.append(box_case(engine, **kw))
            out.append(box_case(engine, left_out=gone, **kw))
            if seed % 4 == 0:
                out.append(box_case(engine, off_spot=True, **kw))
    return out


def clip_cases(engine: Any, *, seeds: Sequence[int], looks: Sequence[Any] = (),
               changed_light: bool = False) -> list[ClipCase]:  # fmt: skip
    """For each seed and look: four clips, every one shut, one open (by turns), two open, and one
    half-shut."""
    out: list[ClipCase] = []
    for look in looks or (S.Look(),):
        for seed in seeds:
            k = seed % 4
            sets = [("shut",) * 4, tuple("open" if i == k else "shut" for i in range(4)),
                    tuple("open" if i in (k, (k + 2) % 4) else "shut" for i in range(4)),
                    tuple("half" if i == (k + 1) % 4 else "shut" for i in range(4))]  # fmt: skip
            for states in sets:
                out.append(clip_case(engine, seed=seed, states=states, look=look,
                                     setup_look=S.Look() if changed_light else look))  # fmt: skip
    return out


__all__ = [
    "BESIDE", "EDGE_BINS", "FOODS", "OUTSIDE", "WALL0", "BoxCase", "ClipCase", "LabMeasure", "S",
    "SceneObjects", "box_case", "box_setups", "clip_case", "clip_cases", "clip_setups", "crop",
    "edges_of", "fill_of", "lab_pixels", "mean_of", "packing_cases", "ref_of",
]  # fmt: skip
