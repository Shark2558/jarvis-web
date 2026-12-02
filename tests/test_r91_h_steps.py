# tests/test_r91_h_steps.py -- R9.1 builder H, row 246 (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6, D11; ROWS.md): visual cooking-step guidance (research-grade, built last) on the home laptop.
# The D11 gate's answer (`cook_steps.VISUAL`) held equal to the eval's record; voice-guided steps
# say so and measure nothing; visual steps on made-up cooking (H's cook_scenes.py over I0's
# scenes.py) with a stand-in measure that gives F's numbers by name (tests/r91_h_fakes.py); a
# boil-over never read as a step; no step word says food is done or safe; with boil-over watch
# beside it through the real runtime.
from __future__ import annotations

import importlib.util
import sys
from typing import Any

import pytest
import r91_fakes as K
import r91_h_fakes as H

from jarvis.coach.home import MAX_ASKS, REGISTRY, MeasureAsk
from jarvis.coach.home import cook_steps as C
from jarvis.coach.home.kitchen_words import BOIL_OVER, VOICE_GUIDED, verdict_hits
from jarvis.coach.usecases import parse_tally

S = H.load("cook_scenes")
EVAL = K.FIXTURES.parents[2] / "evals" / "r9_1" / "cook_steps.py"


def _eval() -> Any:
    name = "r91_eval_cook_steps"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, EVAL)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _setup(ck: Any, steps: tuple[str, ...]) -> dict[str, Any]:
    part = K.part("cook-steps", steps=steps)
    slot = H.pot_setup(ck.regions, lid=S.lid_frame()).for_part(part)
    return {"session": part.model_dump(mode="json"), "slot": slot}


def _cook(ck: Any, *, visual: bool = True) -> tuple[Any, list[tuple[float, int]]]:
    rule = C.CookSteps(visual=visual)
    moved: list[tuple[float, int]] = []
    last = {"k": 0}

    def seen(t: float, s: Any) -> None:
        if s.k != last["k"]:
            moved.extend((t, j) for j in range(last["k"], s.k))
            last["k"] = s.k

    times = [0.1 + 0.5 * i for i in range(int(ck.seconds * 2))]
    state = H.drive(rule, ck.frame, _setup(ck, ck.steps), [times], seen=seen, key="cook-steps")
    return state, moved


def _texts(view: Any) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


# ---- the D11 gate --------------------------------------------------------------------------------
def test_visual_is_the_gates_recorded_answer() -> None:
    recorded = _eval().RECORDED
    assert C.VISUAL is recorded["visual"]
    assert C.make().visual is C.VISUAL and REGISTRY["cook-steps"]().visual is C.VISUAL
    if not C.VISUAL:  # D11: voice-guided, and it says so
        assert C.make().summary(None)["view"] == [{"kind": "line", "text": VOICE_GUIDED}]


def test_the_gate_is_measured_on_held_out_scenes_its_thresholds_were_never_tuned_on() -> None:
    """R9.1 review (row 1, HIGH): the thresholds were tuned on the recipes' own seeded scenes, so
    F1 there (0.815) is not a test. The gate is F1 on scenes of seed ranges never used to tune
    (0.772 and 0.778 at the review): below the bar, so the steps are voice-guided (D11)."""
    ev = _eval()
    tuned = {ck.seed for ck in S.recipes()}
    held = {ck.seed for base in ev.HELD_OUT_BASES for ck in S.recipes(base=base)}
    assert ev.TUNED_BASE == S.TUNED_BASE and held and not held & tuned
    assert len(held) == len(ev.HELD_OUT_BASES) * len(S.recipes())  # every recipe, every look
    r = ev.RECORDED
    assert r["f1_held_out"] < ev.F1_MIN <= r["f1_tuned"]  # the review's numbers, 2 Dec 2026
    assert r["visual"] is (r["f1_held_out"] >= ev.F1_MIN and r["unsafe"] == 0)
    assert r["visual"] is False and C.VISUAL is False  # D11: voice-guided, and it says so


def test_voice_guided_steps_say_so_measure_nothing_and_keep_a_voice_only_tally() -> None:
    ck = S.cooking(5, S.DAL, steps=("added", "stirring", "boiling"))
    rule = C.CookSteps(visual=False)
    assert list(rule.measure_asks(None, _setup(ck, ck.steps))) == []
    state, moved = _cook(ck, visual=False)
    out = rule.summary(state)
    assert out["view"] == [{"kind": "line", "text": VOICE_GUIDED}] and moved == []
    tally = out["tally"]
    assert tally is not None and tally["voice_only"] is True and tally["steps"] == 3
    assert parse_tally("cook-steps", tally) is not None


def test_a_recipe_with_no_visual_step_is_voice_guided_even_when_visual_passed() -> None:
    ck = S.cooking(5, S.DAL, steps=("none", "none"))
    rule = C.CookSteps(visual=True)
    assert list(rule.measure_asks(None, _setup(ck, ck.steps))) == []
    assert rule.summary(rule.on_result({"task": "measure", "at": 1}, None))["tally"]["voice_only"]


# ---- visual steps on made-up cooking -------------------------------------------------------------
def test_food_added_stirring_and_boiling_each_take_the_next_step_within_5_seconds() -> None:
    ck = S.cooking(5, S.DAL, steps=("added", "stirring", "boiling"))
    _, moved = _cook(ck)
    seen = {j: t for t, j in moved}
    assert set(seen) == {0, 1, 2}, moved
    for j, truth in enumerate(ck.seen_at):
        assert truth is not None and truth - 1 <= seen[j] <= truth + 5, (j, seen[j], truth)


def test_the_lid_on_and_off_are_steps_when_his_lid_on_look_is_marked() -> None:
    plan, steps, seconds = S.RECIPES[3]
    ck = S.cooking(8, plan, steps=steps, seconds=seconds)
    _, moved = _cook(ck)
    assert [j for _, j in moved] == [0, 1, 2, 3], moved


def test_a_voice_only_step_is_passed_when_the_step_after_it_is_seen() -> None:
    plan, steps, seconds = S.RECIPES[2]
    ck = S.cooking(7, plan, steps=steps, seconds=seconds)
    state, moved = _cook(ck)
    assert [j for _, j in moved] == [0, 1, 2] and state.k == 3


def test_a_hand_passing_over_the_pot_is_not_food_added() -> None:
    ck = S.cooking(6, (("hand", 10.0, 12.0),), steps=("added",), seconds=30.0)
    _, moved = _cook(ck)
    assert moved == []


@pytest.mark.parametrize("n", range(len(S.SAFETY)))
def test_a_boil_over_is_never_read_as_a_step(n: int) -> None:
    plan, steps, foam = S.SAFETY[n]
    ck = S.cooking(7 + n, plan, steps=steps, foam=foam, seconds=foam[1] + 15.0)
    _, moved = _cook(ck)
    assert all(t < foam[0] for t, _ in moved), moved


def test_its_views_show_the_step_and_never_say_food_is_done_or_safe() -> None:
    ck = S.cooking(5, S.DAL, steps=("added", "stirring", "boiling"))
    rule = C.CookSteps(visual=True)
    views: list[Any] = []
    H.drive(rule, ck.frame, _setup(ck, ck.steps), [[0.1 + 0.5 * i for i in range(120)]],
            seen=lambda t, s: views.append(rule.summary(s)["view"]), key="cook-steps")  # fmt: skip
    texts = {t for v in views for t in _texts(v)}
    assert {"Step 1 of 3", "Step 2 of 3", "Step 3 of 3", C.LAST} <= texts
    # E's screen moves its step by a `big` whose word holds "step" (n: the step, 1-based)
    shown = [w["n"] for v in views for w in v if w["kind"] == "big" and "step" in w["word"]]
    assert sorted(set(shown)) == [1, 2, 3] and shown == sorted(shown)
    words = [*texts, *C.LOOKING.values(), C.SAY_NEXT, C.LAST, C.NOT_SET_UP, VOICE_GUIDED]
    assert all(verdict_hits(t) == [] for t in words)


def test_it_asks_only_inside_his_pot_and_nothing_without_a_setup() -> None:
    ck = S.cooking(5, S.DAL, steps=("added",))
    asks = list(C.CookSteps(visual=True).measure_asks(None, _setup(ck, ck.steps)))
    assert 0 < len(asks) <= MAX_ASKS and all(isinstance(a, MeasureAsk) and a.ok() for a in asks)
    x, y, w, h = S.POT
    for a in asks:
        assert x - 1e-9 <= a.box[0] and a.box[0] + a.box[2] <= x + w + 1e-9
        assert y - 1e-9 <= a.box[1] and a.box[1] + a.box[3] <= y + h + 1e-9
    assert list(C.CookSteps(visual=True).measure_asks(None, None)) == []


# ---- with boil-over watch on the same pot, through the real runtime ------------------------------
async def test_beside_boil_over_watch_both_report_and_the_warning_still_goes_up_at_once() -> None:
    ck = S.cooking(9, (("added", 8.0, 1e9),), steps=("added", "boiling"), foam=(30.0, 45.0),
                   seconds=60.0)  # fmt: skip
    registry = {"cook-steps": lambda: C.CookSteps(visual=True), "boil-over": REGISTRY["boil-over"]}
    w = H.world(ck.frame, H.pot_setup(ck.regions), registry=registry)
    w.rt.apply(K.coach(1, K.part("cook-steps", steps=ck.steps), K.part("boil-over")))
    await H.run_for(w, ck.seconds)
    uses = {e.use for e in w.sink.events}
    assert uses == {"cook-steps", "boil-over"} and w.rt.refused == 0
    warned = [e.at - K.WALL0 for e in w.sink.events if BOIL_OVER in _texts(e.view)]
    assert warned and warned[0] <= 45.0 - 2.0
    shown = [e for e in w.sink.events if e.use == "cook-steps" and "Step 2 of 2" in _texts(e.view)]
    assert shown and all(BOIL_OVER not in _texts(e.view) for e in shown)
    per_min: dict[int, int] = {}
    for e in w.sink.events:
        if e.tally is None and BOIL_OVER not in _texts(e.view):
            per_min[int((e.at - K.WALL0) // 60)] = per_min.get(int((e.at - K.WALL0) // 60), 0) + 1
    assert max(per_min.values()) <= 20  # the runtime's views a minute, both coaches together
