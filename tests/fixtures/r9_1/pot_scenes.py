# tests/fixtures/r9_1/pot_scenes.py -- R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6 and 8; row 249): made-up pots for the boil-over warning, beside I0's `scenes.py` (whose
# generators this file uses and never edits). Loaded by path (`load()`), NumPy only, seeded: the
# same seed and frame number always give the same bytes. Never a real kitchen, person or picture.
#
#   foaming(...)   milk foaming up to the rim and over (I0's `pot("foam")`), at a chosen speed,
#                  optionally with steam already rising over it
#   meal(...)      a 30-minute synthetic meal with NO boil-over: hot water, steam rising, a rolling
#                  boil, stirring with a ladle, the lid on and off, a hand passing over the pot, a
#                  tube light's flicker and a light switched down and up again
#   RECALL_POTS    the pots the recall bar is measured on (speeds x I0's `VARIATIONS`)
from __future__ import annotations

import importlib.util
import math
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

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
RIM, POT, FPS = S.RIM, S.POT, S.FPS
WATER = (190, 196, 200)
LID = (140, 144, 150)
SPEEDS = (10.0, 15.0, 30.0, 60.0)  # seconds the foam takes from the rim band's bottom to the rim
FOAM_FROM = 35.0  # the foam starts rising after the 20 s baseline and a quiet while


@dataclass(frozen=True)
class Pot:
    """A made-up pot: its frames, the rim and pot boxes, and when the foam reaches the rim (None:
    it never does). `name` is for the reports."""

    name: str
    frame: Callable[[int], Any]
    regions: dict[str, tuple[float, float, float, float]]
    over_rim_at: float | None
    seconds: float


def foaming(seed: int = 4, *, rise_s: float = 30.0, start_s: float = FOAM_FROM,
            look: Any = None, steam: bool = False) -> Pot:  # fmt: skip
    """Milk foaming from the bottom of the rim band at `start_s` to the rim `rise_s` later, then
    over (I0's `pot("foam")`); `steam`: a soft haze over it from the first frame."""
    look = look or S.Look()
    scene = S.pot(seed, kind="foam", foam_from=start_s, foam_to=start_s + rise_s, look=look)
    frame = scene.frame
    if steam:
        raw = S.pot(seed, kind="foam", foam_from=start_s, foam_to=start_s + rise_s,
                    look=replace(look, noise=0.0, shake=0, blur=0, grey=False))  # fmt: skip
        haze = _haze()

        def frame(i: int) -> Any:  # noqa: F811 - the steamy version of the same pot
            img = raw.frame(i).astype(np.float32) * 0.8 + haze * 0.2
            return S.finish(img, replace(look, light=1.0, tint="neutral"), i, seed)

    name = f"foam {rise_s:g}s{' steam' if steam else ''} {_name(look)}"
    return Pot(name, frame, dict(scene.regions), start_s + rise_s, start_s + rise_s + 12.0)


_HAZE: dict[str, Any] = {}


def _haze() -> Any:
    """A soft white haze over the pot (blurred once, kept for every frame)."""
    if "haze" not in _HAZE:
        img = np.zeros((S.H, S.W, 3), np.float32)
        S.ellipse(img, 0.5, 0.27, 0.22, 0.14, (255, 255, 255))
        _HAZE["haze"] = S._blur(img, 12)  # noqa: SLF001 - I0's own blur
    return _HAZE["haze"]


def _name(look: Any) -> str:
    bits = [f"light {look.light:g}"] if look.light != 1.0 else []
    bits += [look.tint] if look.tint != "neutral" else []
    bits += [f"blur {look.blur}"] if look.blur else []
    bits += [f"shake {look.shake}"] if look.shake else []
    bits += ["grey"] if look.grey else []
    return ", ".join(bits) or "plain"


RECALL_POTS: tuple[tuple[float, Any, bool], ...] = (
    *((s, look, False) for s in SPEEDS for look in S.VARIATIONS),
    (20.0, S.Look(), True),
    (12.0, S.Look(light=0.8, tint="warm"), True),
)


def recall_pots() -> list[Pot]:
    return [foaming(4 + n, rise_s=s, look=look, steam=steam)
            for n, (s, look, steam) in enumerate(RECALL_POTS)]  # fmt: skip


# ---- a 30-minute meal with no boil-over ---------------------------------------------------------
MEAL_S = 1800.0
STEAM_FROM, STEAM_FULL = 40.0, 100.0
ROLLING = ((160.0, 700.0), (1000.0, 1700.0))
STIRRING = ((300.0, 315.0), (520.0, 540.0), (1100.0, 1120.0), (1500.0, 1512.0))
LID_ON = (760.0, 880.0)
HANDS = (980.0, 1250.0)
DIM = (1350.0, 1550.0)  # a light switched off, then on again


def _within(s: float, spans: tuple[tuple[float, float], ...]) -> bool:
    return any(a <= s < b for a, b in spans)


def meal(seed: int = 9, *, look: Any = None, seconds: float = MEAL_S) -> Pot:
    """30 minutes at the stove, never a boil-over (the false-alert bar: at most 1 a meal)."""
    look = look or S.Look()
    shell = S.counter(seed)
    S.ellipse(shell, 0.5, 0.43, 0.18, 0.25, (60, 60, 64))
    S.ellipse(shell, 0.5, 0.43, 0.15, 0.21, WATER)
    haze = _haze()

    def frame(i: int) -> Any:
        s = i / FPS
        img = shell.copy()
        g = S.rng(seed * 17 + i)
        if _within(s, ROLLING):
            for _ in range(30):
                S.ellipse(img, 0.38 + g.random() * 0.24, 0.30 + g.random() * 0.26, 0.006, 0.01,
                          (245, 245, 245))  # fmt: skip
        if _within(s, STIRRING):
            a = s * 2.0 * math.pi / 2.5
            S.ellipse(img, 0.5 + 0.08 * math.cos(a), 0.43 + 0.12 * math.sin(a), 0.02, 0.05,
                      (90, 70, 50))  # fmt: skip
        if LID_ON[0] <= s < LID_ON[1]:
            S.ellipse(img, 0.5, 0.43, 0.17, 0.24, LID)
        for at in HANDS:
            if at <= s < at + 2.0:
                S.ellipse(img, 0.2 + (s - at) * 0.3, 0.3, 0.08, 0.12, (196, 150, 120))
        steam = min(1.0, max(0.0, (s - STEAM_FROM) / (STEAM_FULL - STEAM_FROM)))
        if steam > 0:
            wobble = int(round(4 * math.sin(s * 0.7)))
            img = img * (1 - 0.25 * steam) + np.roll(haze, wobble, axis=0) * 0.25 * steam
        light = 1.0 + 0.05 * math.sin(2 * math.pi * 0.37 * s)  # a tube light's slow beat
        light *= 0.85 if DIM[0] <= s < DIM[1] else 1.0
        return S.finish(img, replace(look, light=look.light * light, flicker=0.0), i, seed)

    return Pot(f"meal {_name(look)}", frame, {"rim": RIM, "pot": POT}, None, seconds)


def lid_frame(seed: int = 9) -> Any:
    """The rim band with the lid on (his optional lid-on still at set-up)."""
    img = S.counter(seed)
    S.ellipse(img, 0.5, 0.43, 0.18, 0.25, (60, 60, 64))
    S.ellipse(img, 0.5, 0.43, 0.17, 0.24, LID)
    return S.finish(img, S.Look(), 0, seed)


__all__ = ["FOAM_FROM", "MEAL_S", "POT", "RECALL_POTS", "RIM", "SPEEDS", "Pot", "foaming",
           "lid_frame", "meal", "recall_pots"]  # fmt: skip
