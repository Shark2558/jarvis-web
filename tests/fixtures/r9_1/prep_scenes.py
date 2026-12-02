# tests/fixtures/r9_1/prep_scenes.py -- R9.1 builder G (docs/plans/r9-1-kitchen-camera.md v9.1.2
# sections 4.6 and 8): made-up prep bowls for row 244, beside I0's generators (scenes.py, never
# edited) and G's tiffin fixtures (tiffin_scenes.py: the stand-in `measure`, the reference maker).
#   prep(...)        up to 8 empty bowls on his marked prep spots (two rows of four on the counter;
#                    steel katoris, some white ceramic bowls);
#                    each bowl fills with a prepped ingredient at its own second (chopped onion,
#                    green chillies, rava, grated carrot ...); a whole carrot, banana or apple put
#                    in a bowl; a hand passing over a bowl for a moment; a bowl tipped into the pot
#                    (emptied again) after it filled
#   prep_setups      the prep spots he marks on the still of the empty bowls
#   PrepObjects      `objects` on the laptop: the whole fruit or vegetable in its bowl once it is
#                    there (seeded misses), and a cup outside every spot
#   prep_case / prep_cases   the eval's fixtures under every `VARIATIONS`, marked under the same
#                    light or under the plain one
# Never a real kitchen, person or picture; NumPy only (plus the app's own models).
from __future__ import annotations

import importlib.util
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from jarvis.coach.home.engines import READY
from jarvis.coach.home.setups import Setups
from jarvis.home.ports import KitchenPart

HERE = Path(__file__).resolve().parent


def _tiffin_scenes() -> Any:
    name = "r91_tiffin_scenes"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / "tiffin_scenes.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


TS = _tiffin_scenes()
S = TS.S
WALL0 = TS.WALL0
Box = tuple[float, float, float, float]
PREP_FOODS: dict[str, tuple[tuple[int, int, int], float]] = {  # colour and grain
    "onion": ((214, 176, 196), 22.0),
    "chillies": ((70, 140, 50), 26.0),
    "rava": ((232, 220, 180), 12.0),
    "ginger": ((214, 190, 140), 14.0),
    "grated carrot": ((236, 120, 40), 16.0),
    "beans": ((90, 150, 60), 20.0),
    "tomato": ((206, 54, 40), 18.0),
    "curry leaves": ((40, 100, 40), 24.0),
    "mustard seeds": ((48, 36, 32), 10.0),
    "peas": ((110, 170, 70), 14.0),
    "coconut": ((246, 242, 232), 10.0),
}
WHOLE = {  # a whole one in a bowl: its colour and size (of the bowl), and the label objects gives
    "carrot": ((240, 118, 30), (0.42, 0.14)),
    "banana": ((236, 206, 60), (0.40, 0.18)),
    "apple": ((190, 30, 40), (0.22, 0.30)),
}
BOWL = (226, 224, 218)  # an empty white ceramic bowl
DISHES = {"steel": (176, 180, 184), "white": BOWL}  # a steel katori (most), a white bowl
WHITE_SHARE = 0.3  # of the eval's bowls are white ceramic; the rest steel katoris
BOWL_R, FOOD_R = 0.48, 0.40  # he marks the bowl: it fills most of its spot, the food most of it
HAND = (196, 150, 120)


def spot_box(n: int) -> Box:
    """Prep spot n (1..8): two rows of four bowls on the counter."""
    row, col = divmod(n - 1, 4)
    return (round(0.05 + col * 0.235, 4), round(0.14 + row * 0.44, 4), 0.17, 0.28)


@dataclass(frozen=True)
class Bowl:
    food: str = ""  # what he puts in it ("" : stays empty)
    at: float = 0.0  # the second it fills
    gone_at: float | None = None  # the second it is tipped into the pot (empty again)
    whole: str = ""  # a whole carrot, banana or apple put in at `at`
    dish: str = "steel"  # a steel katori, or a white ceramic bowl (pale food on it is faint)


def prep(seed: int = 7, *, bowls: Mapping[int, Bowl],
         hands: Sequence[tuple[int, float, float]] = (), look: Any = None) -> Any:  # fmt: skip
    """The prep counter: a bowl on each of `bowls`' spots, empty until its `at`; `hands`: (spot,
    from, to) a hand over that bowl for a moment."""
    look = look or S.Look()
    shell = S.counter(seed)
    for n, b in bowls.items():
        x, y, w, h = spot_box(n)
        S.ellipse(shell, x + w / 2, y + h / 2, w * BOWL_R, h * BOWL_R, DISHES[b.dish])

    def frame(i: int) -> Any:
        s = i / S.FPS
        img = shell.copy()
        for n, b in bowls.items():
            x, y, w, h = spot_box(n)
            cx, cy = x + w / 2, y + h / 2
            if (b.food or b.whole) and s >= b.at and (b.gone_at is None or s < b.gone_at):
                if b.food:
                    colour, grain = PREP_FOODS[b.food]
                    food = np.zeros_like(img)
                    S.ellipse(food, cx, cy, w * FOOD_R, h * FOOD_R, colour)
                    speck = S.rng(seed * 13 + n).normal(0.0, grain, img.shape[:2] + (1,))
                    mask = food.any(axis=2)
                    img[mask] = np.clip(food[mask] + speck[mask], 0, 255)
                if b.whole:
                    colour, (rx, ry) = WHOLE[b.whole]
                    S.ellipse(img, cx, cy, w * rx, h * ry, colour)
        for n, a, z in hands:
            if a <= s < z:
                x, y, w, h = spot_box(n)
                S.ellipse(img, x + w / 2, y + h / 2, w * 0.5, h * 0.4, HAND)
        return S.finish(img, look, i, seed)

    regions = {f"s{n}": spot_box(n) for n in sorted(bowls)}
    truth = {"bowls": dict(bowls), "hands": tuple(hands)}
    return S.Scene(frame, regions, truth)


def prep_setups(still: Any, regions: Mapping[str, Box], engine: Any) -> Setups:
    """His prep spots, marked on the still of the empty bowls (each spot's empty look)."""
    names = sorted(regions, key=lambda k: int(k[1:]))
    top = int(names[-1][1:]) if names else 0
    spots = []
    for n in range(1, top + 1):  # spots are numbered: one he left unmarked still has a place
        box = regions.get(f"s{n}", spot_box(n))
        spots.append({"box": TS._box(box), "empty": TS.ref_of(engine, still, box)})
    return Setups.model_validate({"prep": [{"slot": 1, "spots": spots}]})


class PrepObjects:
    """`objects` for a prep scene: each whole carrot, banana or apple in its bowl from its second
    on (missed on some looks), and a cup outside every spot."""

    def __init__(self, bowls: Mapping[int, Bowl], *, seed: int = 0, miss: float = 0.25) -> None:
        self.bowls = {n: b for n, b in bowls.items() if b.whole}
        self.seed, self.miss, self.closed = seed, miss, 0

    def status(self) -> str:
        return READY

    def objects(self, frame: Any) -> list[dict[str, Any]]:
        s = int(getattr(frame, "mono_ms", 0)) / 1000.0
        g = np.random.default_rng((self.seed * 7919 + int(s * 10)) & 0xFFFF)
        found = [dict(TS.OUTSIDE, box=dict(TS.OUTSIDE["box"]))]
        for n, b in self.bowls.items():
            if s >= b.at and (b.gone_at is None or s < b.gone_at) and g.random() >= self.miss:
                x, y, w, h = spot_box(n)
                box = {"x": x + w * 0.25, "y": y + h * 0.3, "w": w * 0.5, "h": h * 0.4}
                found.append({"label": b.whole, "score": round(0.55 + 0.4 * g.random(), 2),
                              "box": box})  # fmt: skip
        return found

    def close(self) -> None:
        self.closed += 1


@dataclass(frozen=True)
class PrepCase:
    """One prep session: the set-up, the scene, the session the laptop gets, and the truth."""

    id: str
    setups: Setups
    scene: Any
    part: KitchenPart
    bowls: Mapping[int, Bowl]
    seconds: float  # how long the session runs on the fake clock
    look: Any = None
    extra: Mapping[str, Any] = field(default_factory=dict)


def prep_case(engine: Any, *, seed: int, bowls: Mapping[int, Bowl],
              hands: Sequence[tuple[int, float, float]] = (), look: Any = None,
              setup_look: Any = None, seconds: float = 60.0, until: float | None = None,
              things: bool = True) -> PrepCase:  # fmt: skip
    """His session on these bowls: every bowl's spot is on his plan; a whole fruit or vegetable's
    label rides with its spot (`things`) as the cloud's prep plan gives it."""
    look = look or S.Look()
    scene = prep(seed, bowls=bowls, hands=hands, look=look)
    empty = prep(seed, bowls={n: Bowl(dish=b.dish) for n, b in bowls.items()},
                 look=setup_look or look)  # fmt: skip
    setups = prep_setups(empty.frame(0), empty.regions, engine)
    labels = tuple({"spot": n, "label": b.whole} for n, b in sorted(bowls.items()) if b.whole)
    part = KitchenPart.model_validate({
        "use": "prep", "slot": 1, "spots": tuple(sorted(bowls)),
        "things": labels if things else (), "until": until or WALL0 + seconds + 3600.0,
    })  # fmt: skip
    name = f"prep-{seed}-{len(bowls)}-{look.tint}-{look.light}"
    return PrepCase(name, setups, scene, part, dict(bowls), seconds, look)


def prep_cases(engine: Any, *, seeds: Sequence[int], looks: Sequence[Any] = (),
               changed_light: bool = False, seconds: float = 60.0) -> list[PrepCase]:  # fmt: skip
    """For each seed and look: 4 to 8 bowls, most filled at their own second (one left empty, one
    with a whole fruit or vegetable, one tipped into the pot after it filled) and a hand passing
    over an empty bowl for 1.5 s."""
    out: list[PrepCase] = []
    foods = list(PREP_FOODS)
    for look in looks or (S.Look(),):
        for seed in seeds:
            g = np.random.default_rng(seed + 211)
            n = int(g.integers(4, 9))
            bowls: dict[int, Bowl] = {}
            for spot in range(1, n + 1):
                at = float(g.integers(4, int(seconds * 0.6)))
                dish = "white" if g.random() < WHITE_SHARE else "steel"
                bowls[spot] = Bowl(food=foods[int(g.integers(0, len(foods)))], at=at, dish=dish)
            empty_spot = int(g.integers(1, n + 1))
            bowls[empty_spot] = Bowl(dish=bowls[empty_spot].dish)
            whole = 1 + (empty_spot % n)
            b = bowls[whole]
            bowls[whole] = Bowl(whole=list(WHOLE)[seed % len(WHOLE)], at=b.at, dish=b.dish)
            tipped = 1 + (whole % n)
            if tipped not in (empty_spot, whole):
                b = bowls[tipped]
                bowls[tipped] = Bowl(food=b.food, at=b.at, gone_at=b.at + 8.0, dish=b.dish)
            hands = ((empty_spot, seconds * 0.5, seconds * 0.5 + 1.5),)
            out.append(prep_case(engine, seed=seed, bowls=bowls, hands=hands, look=look,
                                 setup_look=S.Look() if changed_light else look,
                                 seconds=seconds))  # fmt: skip
    return out


__all__ = [
    "BOWL", "DISHES", "HAND", "PREP_FOODS", "WALL0", "WHOLE", "Bowl", "PrepCase", "PrepObjects",
    "S", "TS", "prep", "prep_case", "prep_cases", "prep_setups", "spot_box",
]  # fmt: skip
