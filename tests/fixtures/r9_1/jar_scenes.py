# tests/fixtures/r9_1/jar_scenes.py -- R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6 and 8; row 257): made-up batter jars for the fermentation check, beside I0's `scenes.py`
# (whose helpers this file uses and never edits). Loaded by path, NumPy only, seeded: the same
# seed and frame number always give the same bytes. Never a real kitchen or picture.
#
#   batter(...)   I0's jar (a pale batter rising over synthetic hours, 1.0 = doubled) with bubbles
#                 that come and go on a known clock: in each 1-second epoch (from half a second)
#                 the bubbles under the top line are drawn afresh, or kept, by a seeded coin; so the
#                 truth of "did the bubbles change between two looks" is known (`changed`)
#   JARS          the jars the bars are measured on (I0's `VARIATIONS`, the grey night picture too)
from __future__ import annotations

import importlib.util
import math
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def _scenes() -> Any:
    name = "r91_scenes"  # the same module tests/r91_fakes.py `scenes()` loads
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / "scenes.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _scenes()
JAR, FPS = S.JAR, S.FPS
BATTER = (236, 228, 204)
GLASS = (170, 180, 186)
BUBBLE = (150, 146, 130)
HOURS = 14.0  # a night's batter
CHANGE_P = 0.5  # the chance the bubbles change in one epoch


@dataclass(frozen=True)
class Jar:
    name: str
    frame: Callable[[int], Any]
    regions: dict[str, tuple[float, float, float, float]]
    level: Callable[[float], float]  # image y of the batter's top after s seconds
    rise: Callable[[float], float]  # the true rise after s seconds (1.0: doubled)
    changed: Callable[[float, float], bool]  # did the bubbles change between two looks
    bottom: float
    top: float
    start: float  # image y of the batter's top at the start (his mark)
    seconds: float


def _epoch(s: float) -> int:
    return math.floor(s + 0.5)


def batter(seed: int = 3, *, start: float = 0.35, peak: float = 1.5, hours: float = HOURS,
           look: Any = None, change_p: float = CHANGE_P) -> Jar:  # fmt: skip
    """A glass jar of batter rising `peak` (1.5: up 150 %) over `hours`; `look` (I0's `Look`;
    `grey`: the night picture)."""
    look = look or S.Look()
    jx, jy, jw, jh = JAR
    bottom = jy + jh * 0.97

    def level(seconds: float) -> float:
        filled = start * (1.0 + S.rise_curve(seconds / 3600.0, peak=peak, over=hours))
        return bottom - (bottom - jy) * min(filled, 0.98)

    def flips(e: int) -> bool:  # the bubbles are drawn afresh in epoch e
        return bool(S.rng(seed * 7_919 + e * 31).random() < change_p)

    def drawn(e: int) -> int:  # the epoch whose bubbles show in epoch e
        while e > 0 and not flips(e):
            e -= 1
        return e

    def changed(a: float, b: float) -> bool:
        lo, hi = sorted((_epoch(a), _epoch(b)))
        return any(flips(e) for e in range(lo + 1, hi + 1))

    shell = S.counter(seed)
    S.paint(shell, JAR, GLASS, grain=2.0, seed=seed + 1)

    def frame(i: int) -> Any:
        s = i / FPS
        img = shell.copy()
        top = level(s)
        S.paint(img, (jx + 0.01, top, jw - 0.02, bottom - top), BATTER, grain=5.0, seed=seed + 2)
        g = S.rng(seed * 131 + drawn(_epoch(s)))
        for _ in range(int(g.integers(2, 7))):
            cx = jx + 0.02 + g.random() * (jw - 0.04)
            cy = top + 0.012 + g.random() * 0.05
            S.ellipse(img, cx, cy, 0.004, 0.007, BUBBLE)
        return S.finish(img, look, i, seed)

    rise = lambda s: S.rise_curve(s / 3600.0, peak=peak, over=hours)  # noqa: E731
    name = f"batter {seed} {'grey' if look.grey else 'colour'} light {look.light:g}"
    return Jar(name, frame, {"jar": JAR}, level, rise, changed, bottom, jy, level(0.0),
               hours * 3600.0)  # fmt: skip


JARS: tuple[Any, ...] = (*S.VARIATIONS, S.Look(grey=True, light=0.6, noise=4.0))


def jars() -> list[Jar]:
    return [batter(3 + n, look=look) for n, look in enumerate(JARS)]


def night(jar: Jar) -> Jar:
    """The same jar in the camera's grey night picture."""
    raw = jar.frame
    return replace(jar, name=jar.name + " (night)", frame=lambda i: raw(i).mean(axis=2,
                   keepdims=True).repeat(3, axis=2).astype("uint8"))  # fmt: skip


__all__ = ["HOURS", "JAR", "JARS", "Jar", "batter", "jars", "night"]
