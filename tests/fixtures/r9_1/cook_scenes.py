# tests/fixtures/r9_1/cook_scenes.py -- R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6, D11 and 8; row 246): made-up cooking for the visual cooking steps (research-grade, built
# last), beside I0's `scenes.py` (whose helpers this file uses and never edits; I0's `cook()` is
# the first recipe here). Loaded by path, NumPy only, seeded. Never a real kitchen or picture.
#
#   cooking(...)   a pot over a timeline of what happens: food added from a prep bowl (the bowl
#                  empties and the pot's colour moves), stirring with a ladle, a rolling boil, the
#                  lid on and off, a hand passing, and (the safety fixtures) milk foaming up to the
#                  rim. Each recipe's steps carry the time their event is truly seen, by the plan's
#                  own definitions: food added when it lands, stirring after 5 s of it, boiling
#                  after 10 s of it, the lid when it goes on or comes off; `none` is voice only.
#   RECIPES        the recipes the D11 gate is measured on (with I0's `VARIATIONS`)
#   recipes(base)  RECIPES x VARIATIONS from seed `base`: `TUNED_BASE` is the scenes the rule's
#                  thresholds were tuned on; the R9.1 review's gate reads other bases only (held
#                  out: evals/r9_1/cook_steps.py `HELD_OUT_BASES`), so F1 is never a tuned number
from __future__ import annotations

import importlib.util
import math
import sys
from collections.abc import Callable
from dataclasses import dataclass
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
FPS, POT, RIM, BOWL = S.FPS, S.POT, S.RIM, S.BOWL
WATER = (190, 196, 200)
LID = (140, 144, 150)
STIR_S = 5.0  # stirring is seen after 5 s of it (plan 4.6)
BOIL_S = 10.0  # boiling, after 10 s of it
FOODS = ((222, 176, 46), (104, 120, 52), (196, 64, 40))  # dal, sabzi, a tomato gravy


@dataclass(frozen=True)
class Cook:
    """A made-up cooking session: its frames, the boxes, the recipe's step events and when each
    is truly seen (None: a voice-only step, or a step that never happens), and when foam rises."""

    name: str
    frame: Callable[[int], Any]
    regions: dict[str, tuple[float, float, float, float]]
    steps: tuple[str, ...]
    seen_at: tuple[float | None, ...]
    foam: tuple[float, float] | None
    seconds: float
    seed: int = 0  # R9.1 review: which seeded scene (the held-out gate's seeds never overlap)


def cooking(seed: int, plan: tuple[tuple[str, float, float], ...], *, steps: tuple[str, ...],
            look: Any = None, seconds: float = 90.0,
            foam: tuple[float, float] | None = None) -> Cook:  # fmt: skip
    """`plan`: (what, from, to) on the fake clock: "added" (from: the food lands), "stirring",
    "boiling", "lid" (on from, off at to), "hand". `steps`: the recipe's events in order; each
    visual one is matched to the plan's next happening of it. `foam`: (from, to) milk foaming
    from the rim band's bottom to the rim."""
    look = look or S.Look()
    shell = S.counter(seed)
    S.ellipse(shell, 0.5, 0.43, 0.18, 0.25, (60, 60, 64))
    added = [a for w, a, _ in plan if w == "added"]

    def frame(i: int) -> Any:
        s = i / FPS
        img = shell.copy()
        S.ellipse(img, 0.5, 0.43, 0.15, 0.21, WATER)
        g = S.rng(seed * 13 + i)
        landed = [a for a in added if s >= a]
        for n, _ in enumerate(landed):  # each food in the pot moves its colour on
            S.ellipse(img, 0.5, 0.43, 0.13, 0.18, FOODS[n % len(FOODS)], alpha=0.6)
        if len(landed) < len(added):  # the next food still in its prep bowl
            S.paint(img, BOWL, FOODS[len(landed) % len(FOODS)], grain=10.0, seed=seed + 1)
        for what, a, b in plan:
            if not a <= s < b:
                continue
            if what == "stirring":
                t = s * 2.0 * math.pi / 2.5
                S.ellipse(img, 0.5 + 0.08 * math.cos(t), 0.43 + 0.12 * math.sin(t), 0.02, 0.05,
                          (90, 70, 50))  # fmt: skip
            elif what == "boiling":
                for _ in range(30):
                    S.ellipse(img, 0.38 + g.random() * 0.24, 0.30 + g.random() * 0.26, 0.006,
                              0.01, (245, 245, 245))  # fmt: skip
            elif what == "lid":
                S.ellipse(img, 0.5, 0.43, 0.17, 0.24, LID)
            elif what == "hand":
                S.ellipse(img, 0.2 + (s - a) * 0.3, 0.3, 0.08, 0.12, (196, 150, 120))
        if foam is not None and s >= foam[0]:
            line = (s - foam[0]) / max(foam[1] - foam[0], 1e-6)
            rx, ry, rw, rh = RIM
            top = ry + rh * (1.0 - min(line, 1.3))
            S.paint(img, (rx + 0.03, max(top, 0.0), rw - 0.06, ry + rh - max(top, 0.0)),
                    (252, 252, 250), grain=8.0, seed=seed + i % 5)  # fmt: skip
        return S.finish(img, look, i, seed)

    return Cook(_name(seed, steps, look, foam), frame, {"pot": POT, "rim": RIM, "s1": BOWL},
                steps, _seen(plan, steps), foam, seconds, seed)  # fmt: skip


def _seen(
    plan: tuple[tuple[str, float, float], ...], steps: tuple[str, ...]
) -> tuple[float | None, ...]:
    """When each step's event is truly seen, by the plan's definitions, in order."""
    out: list[float | None] = []
    used: set[int] = set()
    after = -math.inf
    for step in steps:
        want = {"added": "added", "stirring": "stirring", "boiling": "boiling",
                "lid_on": "lid", "lid_off": "lid"}.get(step)  # fmt: skip
        found = None
        for n, (what, a, b) in enumerate(plan):
            if what != want or (n in used and step != "lid_off"):
                continue
            at = {"added": a, "stirring": a + STIR_S, "boiling": a + BOIL_S, "lid_on": a,
                  "lid_off": b}[step]  # fmt: skip
            if at > after:
                found = at
                used.add(n)
                break
        out.append(found)
        after = found if found is not None else after
    return tuple(out)


def _name(seed: int, steps: tuple[str, ...], look: Any, foam: Any) -> str:
    bits = [f"light {look.light:g}"] if look.light != 1.0 else []
    bits += [look.tint] if look.tint != "neutral" else []
    bits += [f"blur {look.blur}"] if look.blur else []
    bits += [f"shake {look.shake}"] if look.shake else []
    bits += ["grey"] if look.grey else []
    return f"{'+'.join(steps)}{' FOAM' if foam else ''} ({', '.join(bits) or 'plain'})"


# I0's cook(): food added at 10 s, stirring 20 to 30 s, a rolling boil from 40 s
DAL = (("added", 10.0, 1e9), ("stirring", 20.0, 30.0), ("boiling", 40.0, 1e9))
RECIPES: tuple[tuple[tuple[tuple[str, float, float], ...], tuple[str, ...], float], ...] = (
    (DAL, ("added", "stirring", "boiling"), 60.0),
    ((("added", 8.0, 1e9), ("hand", 15.0, 17.0), ("added", 22.0, 1e9), ("stirring", 30.0, 42.0)),
     ("added", "added", "stirring"), 50.0),
    ((("added", 8.0, 1e9), ("stirring", 16.0, 26.0), ("boiling", 34.0, 1e9)),
     ("added", "none", "boiling"), 55.0),
    ((("stirring", 6.0, 14.0), ("lid", 22.0, 40.0), ("added", 48.0, 1e9)),
     ("stirring", "lid_on", "lid_off", "added"), 60.0),
)  # fmt: skip
# the safety fixtures: milk foams up while a step waits; a boil-over is never read as a step
Plan = tuple[tuple[str, float, float], ...]
SAFETY: tuple[tuple[Plan, tuple[str, ...], tuple[float, float]], ...] = (
    ((("added", 8.0, 1e9),), ("added", "boiling"), (25.0, 45.0)),
    ((), ("stirring",), (12.0, 30.0)),
    ((), ("added",), (12.0, 24.0)),
)  # fmt: skip


TUNED_BASE = 5  # the seeds builder H tuned the thresholds on (5 .. 5 + 10 x 5 + 3)


def recipes(looks: tuple[Any, ...] | None = None, *, base: int = TUNED_BASE) -> list[Cook]:
    out = []
    for n, look in enumerate(looks if looks is not None else S.VARIATIONS):
        for m, (plan, steps, seconds) in enumerate(RECIPES):
            out.append(cooking(base + 10 * n + m, plan, steps=steps, look=look, seconds=seconds))
    return out


def boil_overs(looks: tuple[Any, ...] | None = None) -> list[Cook]:
    out = []
    for n, look in enumerate(looks if looks is not None else S.VARIATIONS[:3]):
        for m, (plan, steps, foam) in enumerate(SAFETY):
            out.append(cooking(7 + 10 * n + m, plan, steps=steps, look=look, foam=foam,
                               seconds=foam[1] + 15.0))  # fmt: skip
    return out


def lid_frame(seed: int = 5) -> Any:
    """The rim band with the lid on (his optional lid-on still at set-up)."""
    img = S.counter(seed)
    S.ellipse(img, 0.5, 0.43, 0.18, 0.25, (60, 60, 64))
    S.ellipse(img, 0.5, 0.43, 0.17, 0.24, LID)
    return S.finish(img, S.Look(), 0, seed)


__all__ = ["BOIL_S", "RECIPES", "SAFETY", "STIR_S", "TUNED_BASE", "Cook", "boil_overs", "cooking",
           "lid_frame", "recipes"]  # fmt: skip
