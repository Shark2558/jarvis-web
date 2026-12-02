# tests/test_r91_runtime.py -- R9.1 I0 seam S3 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.3): the
# home runtime, grown for the kitchen camera. Engines by need (a pose-free kitchen camera looks),
# `measure_asks`, checks (`once`: 3 looks then its tally and the end; `every_s`: the stream closed
# between), `tally_every_s`, `view_every_s`, urgent views (outside the pacing, at most one in
# 10 s), `who` "me" without pose, `setup` on each Result, and the six stub rules. Made-up frames on
# a fake clock through the real runtime (tests/r91_fakes.py); R8's own runtime tests stay green.
from __future__ import annotations

import json
import math
from typing import Any

import pytest
import r91_fakes as K

from jarvis.coach import usecases as u
from jarvis.coach.home import (
    HOME_USE_CASES,
    KITCHEN_HOME_USES,
    NOT_BUILT,
    REGISTRY,
    MeasureAsk,
)
from jarvis.coach.home import runtime as R
from jarvis.coach.home.kitchen_words import BOIL_OVER
from jarvis.home.ports import CoachState


def _wire(world: Any) -> str:
    return "\n".join(e.model_dump_json(exclude_none=True) for e in world.sink.events)


# ---- engines by need --------------------------------------------------------------------------
async def test_a_pose_free_kitchen_camera_looks_with_measure_alone() -> None:
    rule = K.KitchenRule("boil-over")
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 4)
    assert w.src.reads == 4 and w.rt.why == ""
    assert [r["task"] for r in rule.results] == ["measure"] * 4
    assert w.rt.part().running and w.rt.part().camera == K.CAM and w.rt.part().model is None


async def test_a_kitchen_camera_whose_measure_is_not_installed_says_so_and_never_reads() -> None:
    w = K.kitchen(K.plain(), K.KitchenRule("boil-over"), measure=K.FakeMeasure("not installed"))
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 3)
    assert w.src.reads == 0 and w.rt.why == "not installed" and not w.rt.part().running


async def test_without_a_measure_engine_a_measure_coach_does_not_look() -> None:
    w = K.kitchen(K.plain(), K.KitchenRule("prep"))
    w.rt._measure = None  # noqa: SLF001 - a kit built without the laptop's measure
    w.rt.apply(K.coach(1, K.part("prep")))
    await K.steps(w, 2)
    assert w.src.reads == 0 and w.rt.why == R.NO_MEASURE


async def test_a_kitchen_coach_without_his_session_never_looks() -> None:
    w = K.kitchen(K.plain(), K.KitchenRule("boil-over"))
    w.rt.apply(CoachState(rev=1, uses={K.CAM: ("boil-over",)}))  # no kitchen session: D6
    await K.steps(w, 3)
    assert w.src.reads == 0 and w.src.opened == 0 and w.rt.wanted() == ()


async def test_a_session_past_its_end_stops_and_keeps_its_tally() -> None:
    rule = K.KitchenRule("boil-over")
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("boil-over", until=K.WALL0 + 3.0)))
    await K.steps(w, 40)
    assert w.src.reads <= 31 and w.rt.wanted() == ()
    assert [e.tally is not None for e in w.sink.events][-1] is True


# ---- measure_asks, setup, who "me", region-only objects ----------------------------------------
async def test_each_result_carries_its_session_and_the_laptops_setup_and_is_his() -> None:
    rule = K.KitchenRule("tiffin", tasks=("objects", "measure"), hooks={"once": 1.0})
    inside = {"label": "spoon", "score": 0.9, "box": {"x": 0.30, "y": 0.35, "w": 0.05, "h": 0.05}}
    outside = {"label": "bottle", "score": 0.9, "box": {"x": 0.80, "y": 0.10, "w": 0.1, "h": 0.2}}
    w = K.kitchen(K.plain(), rule, objects=K.FakeKitchenObjects([inside, outside]))
    p = K.part("tiffin", slot=2, compartments=(1, 2), once=True)
    w.rt.apply(K.coach(1, p))
    await K.steps(w, 3)
    setup = {"session": p.model_dump(mode="json"), "slot": K.setup_for(p)}
    assert rule.setups and all(s == setup for s in rule.setups)  # measure_asks(state, setup)
    assert {r["task"] for r in rule.results} == {"objects", "measure"}
    assert all(r["setup"] == setup and r["who"] == "me" for r in rule.results)
    things = [t for r in rule.results if r["task"] == "objects" for t in r["data"]["objects"]]
    assert things and {t["label"] for t in things} == {"spoon"}  # outside his spots: dropped
    regions = [r["data"]["regions"] for r in rule.results if r["task"] == "measure"]
    assert regions and all(set(g) == {"rim"} and "light" in g["rim"] for g in regions)
    assert [a for _, asks in w.measure.asked for a in asks] == [rule.asks[0]] * 3
    tallies = w.sink.tallies()
    assert len(tallies) == 1 and tallies[0].who == "me" and tallies[0].use == "tiffin"


async def test_a_bad_measure_ask_is_dropped_before_the_frame_is_looked_at() -> None:
    bad = (
        MeasureAsk("rim", "sharpen", K.BOX),  # not a mode
        MeasureAsk("Rim!", "mean", K.BOX),  # not a region name
        MeasureAsk("big", "mean", (0.5, 0.5, 0.6, 0.6)),  # past the frame
        MeasureAsk("nan", "mean", (math.nan, 0.1, 0.1, 0.1)),
    )
    good = MeasureAsk("c1", "fill", K.BOX, (52.0, 1.0, 2.0, 4.0))
    rule = K.KitchenRule("prep", asks=(*bad, good))
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("prep")))
    await K.steps(w, 2)
    assert all(asks == (good,) for _, asks in w.measure.asked)
    assert all(set(r["data"]["regions"]) == {"c1"} for r in rule.results)


# ---- checks: once, every_s ---------------------------------------------------------------------
async def test_a_once_check_takes_three_looks_then_its_tally_and_closes_the_stream() -> None:
    rule = K.KitchenRule("latch", hooks={})
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("latch", once=True)))
    await K.steps(w, 10)
    assert w.src.reads == R.CHECK_LOOKS == 3
    gaps = [b - a for a, b in zip(w.src.read_at, w.src.read_at[1:], strict=False)]
    assert all(abs(g - R.CHECK_GAP_S) < 0.11 for g in gaps), gaps
    assert len(w.sink.tallies()) == 1 and w.src.closed >= 1 and not w.rt.part().running
    assert "latch" in w.measure.forgot  # its signatures dropped at the session's end
    # a new check (a new session part) looks again
    w.rt.apply(K.coach(2, K.part("latch", once=True, until=K.WALL0 + 9000.0)))
    await K.steps(w, 10)
    assert w.src.reads == 6 and len(w.sink.tallies()) == 2


async def test_an_interval_check_closes_the_stream_between_and_keeps_a_tally_hourly() -> None:
    rule = K.KitchenRule("batter", asks=(MeasureAsk("jar", "level", K.BOX),),
                         hooks={"check_gap_s": 1.0, "tally_every_s": 3600.0})  # fmt: skip
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("batter", every_s=300, until=K.WALL0 + 4 * 3600.0)))
    await K.steps(w, 6)
    assert w.src.reads == 3 and w.src.closed >= 1  # one check, then the stream closes
    first = list(w.src.read_at)
    assert [round(b - a, 1) for a, b in zip(first, first[1:], strict=False)] == [1.0, 1.0]
    for _ in range(13):  # 13 more checks, 5 minutes apart: over an hour
        w.clock.t += 300.0
        await K.steps(w, 5)
    assert w.src.reads == 3 * 14
    starts = w.src.read_at[::3]
    assert all(abs((b - a) - 300.0) < 3.0 for a, b in zip(starts, starts[1:], strict=False))
    assert len(w.sink.tallies()) == 1  # the hourly one (the end's comes at `until`)
    w.rt.apply(K.coach(2, all_off=True))
    await K.steps(w, 1)
    assert len(w.sink.tallies()) == 2 and w.measure.closed >= 1  # "cameras off": the end's


async def test_a_live_coach_keeps_the_stream_open_while_a_check_waits_its_turn() -> None:
    boil = K.KitchenRule("boil-over")
    batter = K.KitchenRule("batter", asks=(MeasureAsk("jar", "level", K.BOX),))
    w = K.kitchen(K.plain(), boil, batter)
    w.rt.apply(K.coach(1, K.part("boil-over"), K.part("batter", slot=2, every_s=300)))
    await K.steps(w, 40)
    looks = [r for r in batter.results if r["task"] == "measure"]
    assert len(looks) == 3 and len(boil.results) >= 30  # the batter only at its check
    assert all(k == "batter" for k, a in w.measure.asked if a and a[0].region == "jar")


# ---- views: view_every_s, urgent ---------------------------------------------------------------
async def test_a_coachs_own_view_refresh_is_kept() -> None:
    rule = K.KitchenRule("boil-over", hooks={"view_every_s": 3.0})
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 2)
    rule.summary = lambda state: {"view": [{"kind": "big", "value": 1}], "tally": None}  # type: ignore[method-assign]
    await K.steps(w, 40)  # 20 s at 2 looks a second, the view unchanged
    at = [e.at for e in w.sink.views()][1:]
    gaps = [b - a for a, b in zip(at, at[1:], strict=False)]
    assert gaps and all(2.9 <= g <= 3.6 for g in gaps), gaps


async def test_an_urgent_view_goes_up_at_once_and_at_most_once_in_ten_seconds() -> None:
    rule = K.KitchenRule("boil-over", urgent_at=6)
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("boil-over")))
    for _ in range(R.VIEWS_PER_MIN):  # the minute's view budget spent
        w.rt._views.take(w.clock.mono())  # noqa: SLF001
    await K.steps(w, 6)
    urgent = [e for e in w.sink.views() if any(v.get("text") == BOIL_OVER for v in e.view)]
    assert len(urgent) == 1 and abs(urgent[0].at - w.clock.wall()) < 0.01  # the look it was seen
    await K.steps(w, 40)  # 20 s more, still urgent
    urgent = [e for e in w.sink.views() if any(v.get("text") == BOIL_OVER for v in e.view)]
    gaps = [b.at - a.at for a, b in zip(urgent, urgent[1:], strict=False)]
    assert len(urgent) in (2, 3) and all(g >= R.URGENT_EVERY_S for g in gaps)


# ---- what leaves: never a region, a box or a signature -----------------------------------------
@pytest.mark.parametrize("leak", ["region", "box", "copy"])
async def test_a_kitchen_report_with_a_region_a_box_or_a_copied_number_is_refused(
    leak: str,
) -> None:
    rule = K.KitchenRule("boil-over", leak=leak)
    w = K.kitchen(K.plain(77), rule)
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 6)
    w.rt.apply(K.coach(2, all_off=True))
    await K.steps(w, 1)
    wire = _wire(w)
    assert w.rt.refused >= 1 and '"box"' not in wire
    assert not any(json.dumps(v) in wire for v in K.BOX)  # no region's number, in any report


async def test_cameras_off_ends_every_kitchen_session_within_one_frame() -> None:
    rule = K.KitchenRule("boil-over")
    w = K.kitchen(K.plain(), rule)
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 3)
    reads = w.src.reads
    w.rt.apply(K.coach(2, K.part("boil-over"), all_off=True))
    await K.steps(w, 2)
    assert w.src.reads == reads and w.sink.tallies()[-1].use == "boil-over"
    assert w.measure.closed >= 1 and not w.measure.signatures  # the grey copies are gone


# ---- the registry's six stub rules -------------------------------------------------------------
def test_the_six_kitchen_rules_are_registered_stubs_that_say_not_built_yet() -> None:
    assert KITCHEN_HOME_USES == u.KITCHEN_HOME_USES and set(KITCHEN_HOME_USES) <= set(
        HOME_USE_CASES
    )
    for uid in KITCHEN_HOME_USES:
        rule = REGISTRY[uid]()
        assert rule.id == uid and tuple(rule.tasks) == u.BY_ID[uid].tasks, uid
        out = rule.summary(None)
        assert out["tally"] is None, uid  # nothing is kept before a look, stub or built
        assert tuple(rule.measure_asks(None, None)) == (), uid  # type: ignore[attr-defined]
        if out["view"] != [{"kind": "paused", "why": NOT_BUILT}]:
            continue  # R9.1 builders G and H: a built rule (its own tests hold it)
        assert rule.on_result({"task": "measure", "data": {"regions": {}}}, None) is None
    from jarvis.coach.home import batter, boil_over, cook_steps, latch, tiffin

    assert tiffin.Tiffin.once and latch.Latch.once and batter.Batter.every_s == 300.0
    assert batter.Batter.tally_every_s == 3600.0 and boil_over.BoilOver.view_every_s == 3.0
    assert cook_steps.VISUAL is False  # D11: voice-guided until the join's gate passes


def test_the_runtime_stays_under_800_lines() -> None:
    from pathlib import Path

    for mod in (R, __import__("jarvis.coach.home.report", fromlist=["x"])):
        assert len(Path(mod.__file__).read_text("utf-8").splitlines()) <= 800, mod.__name__
