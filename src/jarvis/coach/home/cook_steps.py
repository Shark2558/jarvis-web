# src/jarvis/coach/home/cook_steps.py
"""R9.1 row 246 (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.6, D11; builder H, built last):
visual cooking-step guidance (research-grade), on the kitchen camera, read on the home laptop.
Always beside boil-over watch on the same pot (the cloud starts both: `coach.kitchen.sessions`).

A saved recipe's steps, each tagged once with one event from the fixed list (`KitchenPart.steps`;
his step words stay in the cloud, the laptop gets the events only). Two looks a second, inside his
pot's boxes only (`PotSetup`: the pot box and the rim box):

- `added`: the pot's mean colour moved Delta E `ADDED_DE` or more from the step's start and held
  (the food landed; a hand passing doesn't hold).
- `stirring`: motion in the pot box for `STIR_S` seconds (short dips between strokes allowed).
- `boiling`: motion in the rim band for `BOIL_S` seconds, with the pot box quieter than stirring,
  and **never while foam rises** (a boil-over is never read as a step, and never as "boiling").
- `lid_on` / `lid_off`: his lid-on look of the rim box matched, then not (needs his lid-on still).
- `none`: said by voice only; the laptop watches for the step after it, and moves on past both.

**The foam guard:** while the rim band brightens over the step's start (foam climbing: lightness
up `FOAM_L` or the white share up `FOAM_WHITE`), no step is ever taken. When step k's event is
seen, step k + 1 is shown (and said with Voice on); "Jarvis, next", "back" and "repeat the step"
always work on the screen (local phrases, E). The words never say food is done or safe, and never
tell him to leave the stove (`kitchen_words.VERDICTS`).

**The D11 gate:** visual step-watching ships only if `evals/r9_1/cook_steps.py` passes (step
event F1 >= 0.8 on held-out scenes the thresholds were never tuned on, every prompt within 5 s of
its event on the screen, 0 safety misclassifications); `VISUAL` holds the recorded answer (held
equal to the eval's record by a test).
When `VISUAL` is False, or he picks it, or the recipe has no visual step, the steps are
voice-guided: the view says "Watching the pot isn't reliable enough yet, so I go step by step when
you say 'Jarvis, next'." and nothing is measured for steps. Tally {steps, done, prompts,
voice_only}.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from jarvis.coach.home import MeasureAsk, Summary
from jarvis.coach.home.kitchen_words import VOICE_GUIDED

ID = "cook-steps"
TASKS: tuple[str, ...] = ("measure",)
# D11: visual step-watching ships only if the eval (`evals/r9_1/cook_steps.py`) passes its gate;
# the recorded answer, held equal to the eval's `RECORDED` by tests/test_r91_h_steps.py. Off since
# the R9.1 review (2 Dec 2026): F1 0.815 was measured on the scenes the thresholds were tuned on;
# on held-out scenes it is 0.775 (below 0.8; worst prompt 4.1 s on the screen, 0 safety
# misclassifications), so the steps are voice-guided ("Jarvis, next") and the screen says so. His
# first week's footage may tune and gate it again (a fixed-number change with its eval).
VISUAL = False
VISUAL_EVENTS = frozenset({"added", "stirring", "boiling", "lid_on", "lid_off"})
ADDED_DE = 4.0  # Delta E of the pot's mean colour from the step's start: food added
ADDED_HOLD_S = 1  # ... held this long, settled (a hand passing keeps changing it)
SETTLED_DE = 1.5  # ... within this from one look to the next
STIR_S = 5  # stirring: motion in the pot box this long (plan 4.6)
BOIL_S = 10  # boiling: motion in the rim band this long (plan 4.6)
DIP_S = 2  # a dip in the motion shorter than this doesn't end it
CALM_LOOKS = 4  # the pot's own calm motion: the median of the first looks
STIR_X, STIR_MIN = 3.0, 1.0  # stirring: the pot box's motion over this many times its calm ...
STIR_PARTS = 2  # ... in at most this many of its quarters at once (a ladle is in one place)
BOIL_X, BOIL_MIN = 1.8, 1.2  # boiling: the rim band's motion over this many times its calm ...
BOIL_PARTS = 3  # ... and the pot moving in at least this many of its quarters (bubbles everywhere)
PART_X = 2.5  # a quarter moves: its motion over this many times its own calm
FOAM_L = 3.0  # the rim band's lightness up this much: foam (never a step)
FOAM_WHITE = 0.10  # ... or its white share up this much
LID_SPREAD, LID_AB, LID_L = 1.5, 15.0, 25.0  # his lid-on look: spread within 1.5 times, ...
WHITE_BANDS = (10, 11)
STEP = "Step {k} of {n}"
SAY_NEXT = "Say 'Jarvis, next' when you're ready."
LAST = "That was the last step."
LOOKING: dict[str, str] = {
    "added": "Watching for the next thing added to the pot.",
    "stirring": "Watching for stirring.",
    "boiling": "Watching for the pot to boil.",
    "lid_on": "Watching for the lid going on.",
    "lid_off": "Watching for the lid coming off.",
}
NOT_SET_UP = "This pot isn't marked on the home laptop yet."


@dataclass(frozen=True)
class StepsState:
    """One cooking session: the step it is at and the runs it watches (numbers only)."""

    first: int = 0
    last: int = 0
    steps: tuple[str, ...] = ()
    k: int = 0  # the step shown (0-based)
    done: int = 0  # steps the camera saw done
    prompts: int = 0  # steps shown because the camera saw the last one done
    calm: tuple[tuple[float, ...], ...] = ()  # the first looks' motion: pot, rim, quarters
    colour: tuple[float, float, float] | None = None  # the pot's colour at the last look
    ref: tuple[float, float, float] | None = None  # the pot's colour at the step's start
    rim_ref: tuple[float, float] | None = None  # the rim band's lightness, white share then
    held: int | None = None  # since when the colour moved
    stir: tuple[int, int] | None = None  # (since, last moving look) of the pot box's motion
    boil: tuple[int, int] | None = None  # ... of the rim band's
    lid: bool = False
    lid_seen: bool = False
    foam: bool = False
    set_up: bool = True


def _num(regions: Mapping[str, Any], region: str, key: str) -> float | None:
    got = regions.get(region)
    v = got.get(key) if isinstance(got, Mapping) else None
    if not isinstance(v, int | float) or isinstance(v, bool) or not math.isfinite(v):
        return None
    return float(v)


def _box(raw: object) -> tuple[float, float, float, float] | None:
    if not isinstance(raw, Mapping):
        return None
    try:
        out = (float(raw["x"]), float(raw["y"]), float(raw["w"]), float(raw["h"]))
    except (KeyError, TypeError, ValueError):
        return None
    return out if all(math.isfinite(v) for v in out) and out[2] > 0 and out[3] > 0 else None


def _slot(setup: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    slot = setup.get("slot") if isinstance(setup, Mapping) else None
    return slot if isinstance(slot, Mapping) else None


def _steps(setup: Mapping[str, Any] | None) -> tuple[str, ...]:
    session = setup.get("session") if isinstance(setup, Mapping) else None
    raw = session.get("steps") if isinstance(session, Mapping) else None
    return tuple(str(s) for s in raw) if isinstance(raw, list | tuple) else ()


def _lid(slot: Mapping[str, Any] | None) -> tuple[float, float, float, float] | None:
    lid = slot.get("lid") if slot is not None else None
    lab = lid.get("lab") if isinstance(lid, Mapping) else None
    spread = lid.get("spread", 0.0) if isinstance(lid, Mapping) else None
    if not isinstance(lab, list | tuple) or len(lab) != 3 or not isinstance(spread, int | float):
        return None
    return (float(lab[0]), float(lab[1]), float(lab[2]), float(spread))


def _white(regions: Mapping[str, Any]) -> float:
    got = regions.get("rim")
    shares = got.get("shares") if isinstance(got, Mapping) else None
    if not isinstance(shares, list | tuple) or len(shares) <= max(WHITE_BANDS):
        return 0.0
    return float(sum(float(shares[i]) for i in WHITE_BANDS))


def _run(run: tuple[int, int] | None, moving: bool, at: int) -> tuple[int, int] | None:
    """A run of motion: (since, its last moving look); short dips don't end it."""
    if moving:
        return (run[0] if run is not None and at - run[1] <= DIP_S else at, at)
    return run if run is not None and at - run[1] <= DIP_S else None


def _visual(steps: Sequence[str]) -> bool:
    return any(s in VISUAL_EVENTS for s in steps)


class CookSteps:
    """The `cook-steps` use case (row 246); `visual` is the D11 gate's answer (`VISUAL`)."""

    id = ID
    tasks = TASKS

    def __init__(self, visual: bool = VISUAL) -> None:
        self.visual = visual

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        slot = _slot(setup)
        rim = _box(slot.get("rim", {}).get("box")) if slot is not None and isinstance(
            slot.get("rim"), Mapping) else None  # fmt: skip
        pot = _box(slot.get("pot")) if slot is not None else None
        if not self.visual or not _visual(_steps(setup)) or rim is None or pot is None:
            return ()  # voice-guided: nothing is measured for the steps
        x, y, w, h = pot
        quarters = [
            MeasureAsk(
                f"q{i + 1}", "motion", (x + w / 2 * (i % 2), y + h / 2 * (i // 2), w / 2, h / 2)
            )
            for i in range(4)
        ]
        return (
            MeasureAsk("pot", "mean", pot),
            MeasureAsk("potm", "motion", pot),
            *quarters,
            MeasureAsk("rimm", "motion", rim),
            MeasureAsk("rimc", "mean", rim),
            MeasureAsk("rim", "bands", rim),
        )

    def on_result(self, result: Mapping[str, Any], state: StepsState | None) -> StepsState:
        if result.get("task") != "measure":
            return state if isinstance(state, StepsState) else StepsState()
        at = int(result.get("at") or 0)
        setup = result.get("setup")
        setup = setup if isinstance(setup, Mapping) else None
        s = state if isinstance(state, StepsState) else StepsState(first=at, last=at)
        s = replace(s, last=at, steps=_steps(setup) or s.steps, set_up=_slot(setup) is not None)
        data = result.get("data")
        regions = data.get("regions") if isinstance(data, Mapping) else None
        if not self.visual or not isinstance(regions, Mapping) or not regions:
            return s
        return self._look(s, at, regions, _lid(_slot(setup)))

    def _look(self, s: StepsState, at: int, regions: Mapping[str, Any],
              lid: tuple[float, float, float, float] | None) -> StepsState:  # fmt: skip
        lab = tuple(_num(regions, "pot", k) for k in ("l", "a", "b"))
        rim = tuple(_num(regions, "rimc", k) for k in ("l", "a", "b", "spread"))
        motion = [_num(regions, r, "change") for r in ("potm", "rimm", "q1", "q2", "q3", "q4")]
        if None in lab or None in rim or None in motion:
            return s
        moves = [float(v) for v in motion if v is not None]
        pot_lab = (float(lab[0]), float(lab[1]), float(lab[2]))  # type: ignore[arg-type]
        rim_look = tuple(float(v) for v in rim if v is not None)
        white = _white(regions)
        if len(s.calm) < CALM_LOOKS + 1:  # the pot's own calm (the first look has no last look)
            s = replace(s, calm=(*s.calm, tuple(moves)))
        if s.ref is None or s.rim_ref is None:
            return replace(s, ref=pot_lab, rim_ref=(rim_look[0], white), colour=pot_lab)
        ref = s.ref
        foam = rim_look[0] - s.rim_ref[0] >= FOAM_L or white - s.rim_ref[1] >= FOAM_WHITE
        lid_on = lid is not None and self._lid_on(rim_look, lid)
        s = replace(s, foam=foam, lid=lid_on, lid_seen=s.lid_seen or lid_on)
        if foam:  # a boil-over is never a step: every run starts again after it
            return replace(s, held=None, stir=None, boil=None, colour=pot_lab)
        calm = (
            [statistics.median(c) for c in zip(*s.calm[1:], strict=True)]
            if len(s.calm) > 1
            else [0.0] * 6
        )
        parts = sum(m >= PART_X * c for m, c in zip(moves[2:], calm[2:], strict=True))
        stirring = moves[0] >= max(STIR_MIN, STIR_X * calm[0]) and parts <= STIR_PARTS
        boiling = moves[1] >= max(BOIL_MIN, BOIL_X * calm[1]) and parts >= BOIL_PARTS
        settled = s.colour is not None and math.dist(pot_lab, s.colour) <= SETTLED_DE
        moved = math.dist(pot_lab, ref) >= ADDED_DE and settled
        held = (s.held if s.held is not None else at) if moved else None
        s = replace(
            s,
            held=held,
            colour=pot_lab,
            stir=_run(s.stir, stirring, at),
            boil=_run(s.boil, boiling, at),
        )
        seen = {
            "added": held is not None and at - held >= ADDED_HOLD_S,
            "stirring": s.stir is not None and at - s.stir[0] >= STIR_S,
            "boiling": s.boil is not None and at - s.boil[0] >= BOIL_S,
            "lid_on": lid_on,
            "lid_off": s.lid_seen and not lid_on and lid is not None,
        }
        return self._advance(s, seen, pot_lab, rim_look[0], white)

    @staticmethod
    def _lid_on(rim: tuple[float, ...], lid: tuple[float, ...]) -> bool:
        ratio = (rim[3] + 1.0) / (lid[3] + 1.0)  # the light changes the spread by a factor
        return (
            1 / LID_SPREAD <= ratio <= LID_SPREAD
            and math.dist(rim[1:3], lid[1:3]) <= LID_AB
            and abs(rim[0] - lid[0]) <= LID_L
        )

    @staticmethod
    def _advance(s: StepsState, seen: Mapping[str, bool], pot_lab: tuple[float, float, float],
                 rim_l: float, white: float) -> StepsState:  # fmt: skip
        if s.k >= len(s.steps):
            return s
        step = s.steps[s.k]
        jump = 1
        if step == "none":  # voice only: watch for the step after it
            if s.k + 1 >= len(s.steps):
                return s
            step, jump = s.steps[s.k + 1], 2
        if not seen.get(step, False):
            return s
        lid_seen = s.lid_seen and step != "lid_off"
        return replace(s, k=s.k + jump, done=s.done + jump, prompts=s.prompts + 1, ref=pot_lab,
                       rim_ref=(rim_l, white), held=None, stir=None, boil=None,
                       lid_seen=lid_seen)  # fmt: skip

    def summary(self, state: StepsState | None) -> Summary:
        s = state if isinstance(state, StepsState) else StepsState()
        n = len(s.steps)
        voice = not self.visual or not _visual(s.steps)
        tally = None
        if state is not None:
            tally = {"started_at": s.first, "ended_at": s.last, "steps": n, "done": s.done,
                     "prompts": s.prompts, "voice_only": voice}  # fmt: skip
        if not s.set_up:
            return {"view": [{"kind": "paused", "why": NOT_SET_UP}], "tally": tally}
        view: list[dict[str, Any]]
        if voice:
            return {"view": [{"kind": "line", "text": VOICE_GUIDED}], "tally": tally}
        if s.k >= n:  # the screen stays on the last step
            view = [{"kind": "big", "n": n, "word": f"step of {n}"}, {"kind": "line", "text": LAST}]
            return {"view": view, "tally": tally}
        step = s.steps[s.k]
        view = [
            {"kind": "big", "n": s.k + 1, "word": f"step of {n}"},  # E's screen reads "step"
            {"kind": "line", "text": STEP.format(k=s.k + 1, n=n)},
            {"kind": "tip", "text": LOOKING.get(step, SAY_NEXT)},
        ]
        return {"view": view, "tally": tally}


def make() -> CookSteps:
    """The registry's factory (`jarvis.coach.home.REGISTRY["cook-steps"]`)."""
    return CookSteps(VISUAL)


__all__ = ["ID", "LOOKING", "TASKS", "VISUAL", "CookSteps", "StepsState", "make"]
