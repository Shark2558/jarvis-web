# tests/fixtures/r9_1/scenes.py -- R9.1 I0 seam S17 (docs/plans/r9-1-kitchen-camera.md v9.1.1
# section 8): made-up kitchen footage for CI. Frames are RGB uint8 NumPy arrays at the
# sub-stream's size (640 x 360), drawn from a seed, so the same seed and frame number always give
# the same bytes.
# Never a real kitchen, person or picture. Loaded by path (tests/r91_fakes.py `scenes()`), so it
# needs no package; NumPy only.
#
# Each family returns a `Scene`: `frame(i)` (frame i at `FPS` frames a second), `regions` (the
# boxes a set-up would mark, 0..1 of the frame: x, y, w, h) and `truth` (what is really there, for
# the evals; a callable of seconds where it changes). The families are small working generators
# that builders G and H extend in their own files beside this one (tiffin_scenes.py, pot_scenes.py,
# jar_scenes.py, cook_scenes.py, prep_scenes.py):
#   tiffin(...)   a steel box with compartments, empty or filled (grainy white rice, yellow dal,
#                 green-brown sabzi, smooth white curd), things beside it (spoon, bottle, banana),
#                 the box nudged off its spot
#   clips(...)    lid clips: a flat lever flush when shut, raised with a shadow when open, half-shut
#   jar(...)      a batter jar: a pale level rising over synthetic hours, bubbles that come and go,
#                 the camera's grey night picture
#   pot(...)      a pot's rim: rolling water, milk foaming up to and over the rim, steam haze, a
#                 ladle stirring, the lid on, a hand passing
#   cook(...)     cooking steps: a prep bowl emptying into the pot (its colour moves), stirring,
#                 boiling
# Changes on every scene (`Look`): sensor noise, blur, light 0.6 to 1.4 with warm or cool tints, a
# tube light's flicker and a 1-2 px camera shake, each seeded by the frame number.
from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import numpy as np

W, H = 640, 360
FPS = 10.0
Box = tuple[float, float, float, float]  # x, y, w, h in 0..1 of the frame
Image = Any  # np.ndarray (H, W, 3) uint8
FOODS: dict[str, tuple[tuple[int, int, int], float]] = {  # colour and grain (texture strength)
    "rice": ((236, 232, 220), 34.0),
    "dal": ((222, 176, 46), 10.0),
    "sabzi": ((104, 120, 52), 26.0),
    "curd": ((244, 242, 236), 3.0),
    "chapati": ((206, 160, 96), 14.0),
}
STEEL = (178, 182, 186)
COUNTER = (122, 112, 100)


@dataclass(frozen=True)
class Look:
    """The changes every scene can carry (all seeded by the frame number)."""

    light: float = 1.0  # 0.6 .. 1.4
    tint: str = "neutral"  # "warm" | "cool" | "neutral"
    noise: float = 3.0  # sensor noise, grey levels (sigma)
    blur: int = 0  # a box blur's half width in pixels (0: sharp)
    flicker: float = 0.0  # a tube light's flicker, share of the light (0.05: 5 %)
    shake: int = 0  # camera shake, up to this many pixels each way
    grey: bool = False  # the camera's night picture: no colour


@dataclass(frozen=True)
class Scene:
    frame: Callable[[int], Image]
    regions: Mapping[str, Box]
    truth: Mapping[str, Any] = field(default_factory=dict)


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed & 0xFFFFFFFF)


def px(box: Box) -> tuple[int, int, int, int]:
    """A box's pixel rectangle (x0, y0, x1, y1)."""
    x, y, w, h = box
    return int(round(x * W)), int(round(y * H)), int(round((x + w) * W)), int(round((y + h) * H))


def counter(seed: int) -> Image:
    """A granite-like counter top, the same for one seed."""
    g = rng(seed)
    base = np.empty((H, W, 3), np.float32)
    base[:] = COUNTER
    speck = g.normal(0.0, 9.0, (H, W, 1)).astype(np.float32)
    return np.clip(base + speck, 0, 255)


def paint(img: Image, box: Box, colour: tuple[int, int, int], *, grain: float = 0.0,
          seed: int = 0) -> None:  # fmt: skip
    x0, y0, x1, y1 = px(box)
    patch = np.empty((max(1, y1 - y0), max(1, x1 - x0), 3), np.float32)
    patch[:] = colour
    if grain:
        patch += rng(seed).normal(0.0, grain, patch.shape[:2] + (1,)).astype(np.float32)
    img[y0:y1, x0:x1] = patch


def ellipse(img: Image, cx: float, cy: float, rx: float, ry: float,
            colour: tuple[int, int, int], alpha: float = 1.0) -> None:  # fmt: skip
    """A filled ellipse (centre and radii in 0..1 of the frame's width and height)."""
    x0, x1 = max(0, int((cx - rx) * W) - 1), min(W, int((cx + rx) * W) + 2)
    y0, y1 = max(0, int((cy - ry) * H) - 1), min(H, int((cy + ry) * H) + 2)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    inside = ((xx / W - cx) / max(rx, 1e-6)) ** 2 + ((yy / H - cy) / max(ry, 1e-6)) ** 2 <= 1.0
    view = img[y0:y1, x0:x1]
    view[inside] = view[inside] * (1 - alpha) + np.array(colour, np.float32) * alpha


def _blur(img: Image, k: int) -> Image:
    if k <= 0:
        return img
    out = img.copy()
    for axis in (0, 1):
        acc = np.zeros_like(out)
        for d in range(-k, k + 1):
            acc += np.roll(out, d, axis=axis)
        out = acc / (2 * k + 1)
    return out


TINTS = {"neutral": (1.0, 1.0, 1.0), "warm": (1.08, 1.0, 0.86), "cool": (0.9, 0.98, 1.1)}


def finish(img: Image, look: Look, i: int, seed: int) -> Image:
    """The scene's changes for frame i, then uint8."""
    g = rng(seed * 7919 + i)
    light = look.light * (1.0 + look.flicker * math.sin(i * 2.0 * math.pi * 100.0 / FPS + 0.3))
    out = img * np.array(TINTS[look.tint], np.float32) * light
    if look.shake:
        out = np.roll(out, (int(g.integers(-look.shake, look.shake + 1)),
                            int(g.integers(-look.shake, look.shake + 1))), axis=(0, 1))  # fmt: skip
    out = _blur(out, look.blur)
    if look.noise:
        out = out + g.normal(0.0, look.noise, out.shape).astype(np.float32)
    if look.grey:
        out = np.repeat(out.mean(axis=2, keepdims=True), 3, axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


# ---- tiffin boxes --------------------------------------------------------------------------------
TIFFIN_BOX: Box = (0.30, 0.35, 0.36, 0.30)


def tiffin(seed: int = 1, *, filled: Mapping[int, str] | None = None, compartments: int = 3,
           beside: Mapping[int, str] | None = None, off_spot: bool = False,
           look: Look = Look()) -> Scene:  # fmt: skip  # noqa: B008
    """A steel box with `compartments` in a row (1-based), each empty or holding a food; things
    beside it on spots 1..4 (below the box). `off_spot` nudges the box out of its marked spot."""
    filled = dict(filled or {})
    beside = dict(beside or {})
    bx, by, bw, bh = TIFFIN_BOX
    shift = 0.07 if off_spot else 0.0
    cw = (bw - 0.02) / compartments
    comps = {f"c{n}": (bx + 0.01 + (n - 1) * cw + 0.006, by + 0.03, cw - 0.012, bh - 0.06)
             for n in range(1, compartments + 1)}  # fmt: skip
    spots = {f"b{n}": (0.18 + (n - 1) * 0.17, 0.72, 0.12, 0.16) for n in range(1, 5)}
    base = counter(seed)
    paint(base, (bx + shift, by, bw, bh), STEEL, grain=4.0, seed=seed + 1)
    for n in range(1, compartments + 1):
        x, y, w, h = comps[f"c{n}"]
        food = filled.get(n)
        colour, grain = FOODS[food] if food else ((198, 202, 206), 2.0)
        paint(base, (x + shift, y, w, h), colour, grain=grain, seed=seed + 10 + n)
    for n, thing in beside.items():
        x, y, w, h = spots[f"b{n}"]
        if thing == "spoon":
            ellipse(base, x + w * 0.3, y + h * 0.5, w * 0.18, h * 0.3, (205, 208, 212))
            paint(base, (x + w * 0.45, y + h * 0.45, w * 0.5, h * 0.1), (200, 204, 208))
        elif thing == "bottle":
            paint(base, (x + w * 0.25, y + h * 0.05, w * 0.5, h * 0.9), (40, 110, 190))
        elif thing == "banana":
            ellipse(base, x + w * 0.5, y + h * 0.5, w * 0.45, h * 0.22, (236, 206, 60))
        else:
            paint(base, (x + 0.01, y + 0.01, w - 0.02, h - 0.02), (150, 60, 60), grain=12.0)
    regions = {"box": TIFFIN_BOX, **comps, **spots}
    truth = {"compartments": {n: filled.get(n) for n in range(1, compartments + 1)},
             "beside": dict(beside), "on_spot": not off_spot}  # fmt: skip
    return Scene(lambda i: finish(base, look, i, seed), regions, truth)


# ---- lid clips -----------------------------------------------------------------------------------
LID: Box = (0.28, 0.30, 0.44, 0.30)


def clips(seed: int = 2, *, states: tuple[str, ...] = ("shut", "shut", "open", "shut"),
          look: Look = Look()) -> Scene:  # fmt: skip  # noqa: B008
    """A closed box's lid with a clip on each side: "shut" is a flat lever flush with the lid
    (horizontal edges), "open" is raised with a shadow (vertical edges), "half" between."""
    base = counter(seed)
    paint(base, LID, STEEL, grain=3.0, seed=seed + 1)
    lx, ly, lw, lh = LID
    places = [(lx - 0.035, ly + 0.08), (lx + lw + 0.005, ly + 0.08),
              (lx + 0.12, ly - 0.06), (lx + lw - 0.15, ly - 0.06)]  # fmt: skip
    regions: dict[str, Box] = {"lid": LID}
    for n, ((x, y), state) in enumerate(zip(places, states, strict=False), start=1):
        regions[f"k{n}"] = (x, y, 0.045, 0.08)
        if state == "shut":
            paint(base, (x + 0.005, y + 0.02, 0.035, 0.04), (150, 154, 158))
        elif state == "open":
            paint(base, (x + 0.02, y + 0.0, 0.02, 0.08), (40, 40, 44))  # its shadow
            paint(base, (x + 0.008, y + 0.0, 0.014, 0.075), (210, 212, 216))
        else:  # half-shut
            paint(base, (x + 0.01, y + 0.01, 0.03, 0.06), (120, 122, 126))
    truth = {"clips": {n: s for n, s in enumerate(states, start=1)}}
    return Scene(lambda i: finish(base, look, i, seed), regions, truth)


# ---- the batter jar ------------------------------------------------------------------------------
JAR: Box = (0.42, 0.18, 0.16, 0.66)


def rise_curve(hours: float, *, peak: float = 1.5, over: float = 14.0) -> float:
    """A batter's rise (0..peak, 1.0 = doubled) after `hours`: slow, then fast, then flat."""
    t = min(max(hours / over, 0.0), 1.0)
    return peak * (3 * t * t - 2 * t * t * t)


def jar(seed: int = 3, *, start: float = 0.35, peak: float = 1.5, over_h: float = 14.0,
        night: bool = False, look: Look = Look()) -> Scene:  # fmt: skip  # noqa: B008
    """A glass jar: batter from its bottom to `start` of the jar's height, rising by
    `rise_curve` (seconds of the fake clock are the jar's seconds); bubbles (small dark rings) in
    the band under the top line come and go every few seconds. `night`: the grey night picture."""
    jx, jy, jw, jh = JAR
    bottom = jy + jh * 0.97
    look = Look(**{**look.__dict__, "grey": look.grey or night})

    def level(seconds: float) -> float:  # image y of the batter's top
        filled = start * (1.0 + rise_curve(seconds / 3600.0, peak=peak, over=over_h))
        return bottom - (bottom - jy) * min(filled, 0.98)

    shell = counter(seed)
    paint(shell, JAR, (170, 180, 186), grain=2.0, seed=seed + 1)

    def frame(i: int) -> Image:
        img = shell.copy()
        top = level(i / FPS)
        paint(
            img,
            (jx + 0.01, top, jw - 0.02, bottom - top),
            (236, 228, 204),
            grain=5.0,
            seed=seed + 2,
        )
        g = rng(seed * 31 + int(i / FPS / 3))  # the bubbles change every 3 seconds
        for _ in range(int(g.integers(2, 7))):
            cx = jx + 0.02 + g.random() * (jw - 0.04)
            cy = top + 0.01 + g.random() * 0.06
            ellipse(img, cx, cy, 0.004, 0.007, (150, 146, 130))
        return finish(img, look, i, seed)

    regions = {"jar": JAR, "bottom": (jx, bottom, jw, 0.0), "start": (jx, level(0.0), jw, 0.0)}
    truth = {"level": level, "rise": lambda s: rise_curve(s / 3600.0, peak=peak, over=over_h),
             "bottom": bottom, "top": jy}  # fmt: skip
    return Scene(frame, regions, truth)


# ---- pots ----------------------------------------------------------------------------------------
RIM: Box = (0.34, 0.20, 0.32, 0.12)  # the rim band, his "rim box"
POT: Box = (0.32, 0.18, 0.36, 0.50)


def pot(seed: int = 4, *, kind: str = "foam", foam_from: float = 20.0, foam_to: float = 80.0,
        look: Look = Look()) -> Scene:  # fmt: skip  # noqa: B008
    """A pot seen from above the counter. `kind`: "foam" (milk: a sharp white foam line rising
    from the bottom of the rim band at `foam_from` seconds to the rim at `foam_to`, then over),
    "rolling" (water at a rolling boil: moving bright specks, no rise), "steam" (a soft haze, no
    sharp edges), "stir" (a ladle going round), "lid" (the lid on from 10 s to 40 s), "hand" (a
    hand passing over the pot at 15 s)."""
    rx, ry, rw, rh = RIM
    shell = counter(seed)
    ellipse(shell, 0.5, 0.43, 0.18, 0.25, (60, 60, 64))  # the pot's body, dark
    ellipse(shell, 0.5, 0.43, 0.15, 0.21, (190, 196, 200) if kind != "foam" else (230, 228, 220))

    def foam_line(seconds: float) -> float:  # 0 (bottom of the rim band) .. 1 (the rim) and over
        if kind != "foam" or seconds < foam_from:
            return 0.0
        return (seconds - foam_from) / max(foam_to - foam_from, 1e-6)

    def frame(i: int) -> Image:
        img = shell.copy()
        s = i / FPS
        g = rng(seed * 13 + i)
        if kind == "foam" and foam_line(s) > 0:
            top = ry + rh * (1.0 - min(foam_line(s), 1.3))
            foam = (rx + 0.03, max(top, 0.0), rw - 0.06, ry + rh - max(top, 0.0))
            paint(img, foam, (252, 252, 250), grain=8.0, seed=seed + i % 5)
        elif kind == "rolling":
            for _ in range(30):
                ellipse(img, 0.38 + g.random() * 0.24, 0.30 + g.random() * 0.26, 0.006, 0.01,
                        (245, 245, 245))  # fmt: skip
        elif kind == "steam":
            haze = np.zeros_like(img)
            ellipse(haze, 0.5, 0.25 + 0.02 * math.sin(s), 0.2, 0.12, (255, 255, 255))
            img = img * 0.75 + _blur(haze, 12) * 0.25
        elif kind == "stir":
            a = s * 2.0 * math.pi / 2.5
            ellipse(
                img, 0.5 + 0.08 * math.cos(a), 0.43 + 0.12 * math.sin(a), 0.02, 0.05, (90, 70, 50)
            )
        elif kind == "lid" and 10.0 <= s < 40.0:
            ellipse(img, 0.5, 0.43, 0.17, 0.24, (140, 144, 150))
        elif kind == "hand" and 15.0 <= s < 17.0:
            ellipse(img, 0.2 + (s - 15.0) * 0.3, 0.3, 0.08, 0.12, (196, 150, 120))
        return finish(img, look, i, seed)

    over = foam_to if kind == "foam" else None
    truth = {"foam": foam_line, "over_rim_at": over, "kind": kind}
    return Scene(frame, {"rim": RIM, "pot": POT}, truth)


# ---- cooking steps -------------------------------------------------------------------------------
BOWL: Box = (0.08, 0.64, 0.14, 0.22)


def cook(seed: int = 5, *, added_at: float = 10.0, stir_from: float = 20.0, stir_to: float = 30.0,
         boil_from: float = 40.0, look: Look = Look()) -> Scene:  # fmt: skip  # noqa: B008
    """A prep bowl (spot 1) that empties into the pot at `added_at` (the pot's mean colour moves
    to the bowl's), then stirring, then a rolling boil (rim-band motion with no foam rise)."""
    shell = counter(seed)
    ellipse(shell, 0.5, 0.43, 0.18, 0.25, (60, 60, 64))
    stir = pot(seed, kind="stir")
    boil = pot(seed, kind="rolling")

    def frame(i: int) -> Image:
        s = i / FPS
        if stir_from <= s < stir_to:
            img = stir.frame(i).astype(np.float32)
        elif s >= boil_from:
            img = boil.frame(i).astype(np.float32)
        else:
            img = shell.copy()
            ellipse(img, 0.5, 0.43, 0.15, 0.21, (190, 196, 200))
        if s >= added_at:
            ellipse(img, 0.5, 0.43, 0.13, 0.18, (222, 176, 46), alpha=0.6)  # dal in the pot
        else:
            paint(img, BOWL, FOODS["dal"][0], grain=10.0, seed=seed + 1)
        return finish(img, look, i, seed)

    truth = {"events": (("added", added_at), ("stirring", stir_from), ("boiling", boil_from))}
    return Scene(frame, {"s1": BOWL, "pot": POT, "rim": RIM}, truth)


VARIATIONS: tuple[Look, ...] = (
    Look(),
    Look(light=0.6, tint="warm", noise=6.0),
    Look(light=1.4, tint="cool", noise=2.0),
    Look(blur=2, flicker=0.08),
    Look(shake=2, noise=4.0),
    Look(grey=True, light=0.8),
)

__all__ = [
    "FOODS", "FPS", "H", "JAR", "LID", "POT", "RIM", "TIFFIN_BOX", "VARIATIONS", "W", "Look",
    "Scene", "clips", "cook", "counter", "ellipse", "finish", "jar", "paint", "pot", "px",
    "rise_curve", "rng", "tiffin",
]  # fmt: skip
