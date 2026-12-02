# tests/test_r91_g_prep.py -- R9.1 builder G, row 244 (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6, 4.8): the visual ingredient preparation checklist on the kitchen camera, read on the home
# laptop, and a saved recipe's prep plan in the cloud (`jarvis.coach.kitchen.prep_plan`). Live at
# 1 look a second: a prep spot seen filled on 3 looks in a row ticks (a tick stays; a hand passing
# never ticks); a whole carrot, banana or apple found by `objects` in its spot on 2 of 3 looks
# ticks; the light since he marked the spots is taken out. His ticks win (the cloud's), and are
# counted as corrections (`fold_answers`). Made-up bowls (tests/fixtures/r9_1/prep_scenes.py)
# through the REAL runtime.
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import UTC, datetime
from typing import Any

import pytest
import r91_fakes as K

from jarvis.coach import usecases as u
from jarvis.coach.home import REGISTRY
from jarvis.coach.home import prep as P
from jarvis.coach.home.kitchen_words import verdict_hits
from jarvis.coach.home.report import clean_tally, clean_view
from jarvis.coach.kitchen import models as M
from jarvis.coach.kitchen.ports import PrepPlans, Refused
from jarvis.coach.kitchen.prep_plan import (
    PrepPlanService,
    object_of,
    recipe_names,
    things_of,
)
from jarvis.coach.kitchen.store import KitchenCameraFull, KitchenCameraStore
from jarvis.coach.words import medical_hits
from jarvis.helpers.kitchen.models import Ingredient, Recipe
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs


def _fixtures() -> Any:
    """G's prep fixtures beside I0's (tests/fixtures/r9_1/prep_scenes.py), loaded by path."""
    name = "r91_prep_scenes"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, K.FIXTURES / "prep_scenes.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


F = _fixtures()
S = F.S
Bowl = F.Bowl


async def _session(case: Any, *, objects: Any = None, stop_after: float | None = None) -> Any:
    """His session: the coach looks once a second until `stop_after` seconds, then he taps Done
    (the cloud drops the session) and its tally is kept."""
    w = K.kitchen(case.scene.frame, P.make(), objects=objects, measure=F.TS.LabMeasure(),
                  setups=case.setups.for_part)  # fmt: skip
    w.rt.apply(K.coach(1, case.part))
    seconds = case.seconds if stop_after is None else stop_after
    while w.clock.t < seconds:
        await w.rt.step()
    w.rt.apply(K.coach(2))  # Done: no session
    await w.rt.step()
    return w


def _ticks(w: Any) -> dict[str, float]:
    """When each spot first showed "seen" in the views that went up (fake-clock seconds)."""
    out: dict[str, float] = {}
    for e in w.sink.events:
        for widget in e.view:
            item = widget.get("item")
            if widget.get("kind") == "checklist" and widget.get("state") == "ok":
                out.setdefault(str(item), e.at - K.WALL0)
    return out


def _last(w: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    [last] = w.sink.tallies()
    return [dict(v) for v in last.view], dict(last.tally)


WORD = {"ok": "seen", "wait": "waiting"}


def _marks(view: list[dict[str, Any]]) -> dict[str, Any]:
    """The spots as builder E reads them: one checklist widget each, {item, state}."""
    spots = [v for v in view if v["kind"] == "checklist"]
    assert all(set(v) == {"kind", "item", "state"} for v in spots), spots
    return {v["item"]: WORD[v["state"]] for v in spots}


# ---- the rule's shape ----------------------------------------------------------------------------
def test_the_registry_makes_the_built_prep_rule() -> None:
    rule = REGISTRY["prep"]()
    assert rule.id == "prep" and rule.tasks == ("objects", "measure")
    assert not getattr(rule, "once", False) and u.BY_ID["prep"].rate == 1.0
    assert u.BY_ID["prep"].tasks == rule.tasks


def test_it_asks_for_each_spot_on_his_plan_until_it_ticks() -> None:
    case = F.prep_case(F.TS.LabMeasure(), seed=1, bowls={1: Bowl("onion", 5), 3: Bowl("rava", 5)})
    setup = {"session": case.part.model_dump(mode="json"), "slot": case.setups.for_part(case.part)}
    asks = P.make().measure_asks(None, setup)
    assert [(a.region, a.mode) for a in asks] == [("s1", "mean"), ("s3", "mean")]
    assert asks[0].box == pytest.approx(F.spot_box(1)) and asks[0].ok()  # as he marked it
    ticked = P.State(0, 0, True, spots=(1, 3), ticked=((1, 9),))
    assert [a.region for a in P.make().measure_asks(ticked, setup)] == ["s3"]
    assert P.make().measure_asks(None, None) == ()


def test_without_his_prep_spots_it_says_so_and_keeps_nothing() -> None:
    rule = P.make()
    setup = {"session": K.part("prep").model_dump(), "slot": None}
    st = rule.on_result({"task": "measure", "at": 5, "data": {"regions": {}}, "setup": setup}, None)
    assert rule.summary(st) == {"view": [{"kind": "paused", "why": P.NOT_SET_UP}], "tally": None}
    assert rule.summary(None)["view"] == [{"kind": "line", "text": P.WATCHING}]


# ---- through the real runtime on made-up bowls ---------------------------------------------------
async def test_each_bowl_ticks_three_looks_after_it_fills_and_the_time_is_kept() -> None:
    bowls = {1: Bowl("onion", 5.0), 2: Bowl("chillies", 12.0), 3: Bowl("rava", 20.0),
             4: Bowl("grated carrot", 26.0)}  # fmt: skip
    w = await _session(F.prep_case(F.TS.LabMeasure(), seed=2, bowls=bowls, seconds=40.0))
    ticks = _ticks(w)
    for n, b in bowls.items():
        assert b.at + 2.0 <= ticks[f"s{n}"] <= b.at + 6.0, (n, ticks)  # 3 looks a second apart
    view, tally = _last(w)
    assert _marks(view) == {"s1": "seen", "s2": "seen", "s3": "seen", "s4": "seen"}
    assert P.ALL_SEEN in [v.get("text") for v in view]
    assert tally["needed"] == 4 and tally["seen"] == 4 and tally["corrected"] == 0
    assert 0.4 <= tally["minutes"] <= 0.55  # to the last tick (about 29 s), not to Done at 40 s
    assert w.sink.tallies()[0].who == "me" and clean_tally("prep", tally) is not None
    assert clean_view(view) is not None


async def test_a_hand_passing_never_ticks_and_an_empty_bowl_waits() -> None:
    bowls = {1: Bowl("onion", 5.0), 2: Bowl(), 3: Bowl()}
    case = F.prep_case(F.TS.LabMeasure(), seed=3, bowls=bowls, hands=((2, 10.0, 11.5),),
                       seconds=25.0)  # fmt: skip
    view, tally = _last(await _session(case))
    assert _marks(view) == {"s1": "seen", "s2": "waiting", "s3": "waiting"}
    assert tally["seen"] == 1 and tally["needed"] == 3
    assert tally["minutes"] == pytest.approx(24.0 / 60, abs=0.05)  # not all seen: to the end


async def test_a_tick_stays_when_the_bowl_goes_into_the_pot() -> None:
    case = F.prep_case(F.TS.LabMeasure(), seed=4, bowls={1: Bowl("tomato", 4.0, gone_at=10.0)},
                       seconds=20.0)  # fmt: skip
    view, tally = _last(await _session(case))
    assert _marks(view) == {"s1": "seen"} and tally["seen"] == 1


async def test_a_whole_carrot_found_by_objects_in_its_spot_ticks() -> None:
    bowls = {1: Bowl(whole="carrot", at=5.0), 2: Bowl("onion", 30.0)}
    case = F.prep_case(F.TS.LabMeasure(), seed=5, bowls=bowls, seconds=12.0)
    w = await _session(case, objects=F.PrepObjects(bowls, seed=5, miss=0.0))
    assert _ticks(w)["s1"] <= 8.0 and "s2" not in _ticks(w)


async def test_objects_outside_its_spot_or_another_label_never_tick() -> None:
    bowls = {1: Bowl(whole="banana", at=5.0)}
    case = F.prep_case(F.TS.LabMeasure(), seed=6, bowls=bowls, seconds=12.0, things=False)
    w = await _session(case, objects=F.PrepObjects(bowls, seed=6, miss=0.0))
    early = {k: t for k, t in _ticks(w).items() if t < 7.0}
    assert early == {}  # no label in his plan: only its fill can tick it (3 looks)


@pytest.mark.parametrize("look", S.VARIATIONS, ids=lambda v: f"{v.tint}-{v.light}-{v.grey}")
async def test_no_bowl_ticks_before_it_fills_whatever_the_light_since_he_marked_them(
    look: Any,
) -> None:
    bowls = {1: Bowl("onion", 6.0), 2: Bowl("curry leaves", 14.0), 3: Bowl(), 4: Bowl(),
             5: Bowl("peas", 22.0)}  # fmt: skip
    case = F.prep_case(F.TS.LabMeasure(), seed=7, bowls=bowls, look=look, setup_look=S.Look(),
                       seconds=30.0)  # fmt: skip
    ticks = _ticks(await _session(case))
    for n, b in bowls.items():
        if f"s{n}" in ticks:
            assert b.food and ticks[f"s{n}"] >= b.at + 2.0, (n, ticks)
    assert "s3" not in ticks and "s4" not in ticks


@pytest.mark.parametrize("look", S.VARIATIONS, ids=lambda v: f"{v.tint}-{v.light}-{v.grey}")
async def test_steel_and_white_bowls_never_tick_early_when_the_light_changed(look: Any) -> None:
    bowls = {1: Bowl("onion", 8.0, dish="white"), 2: Bowl("peas", 12.0), 3: Bowl(dish="white"),
             4: Bowl(), 5: Bowl(whole="banana", at=16.0, dish="white")}  # fmt: skip
    case = F.prep_case(F.TS.LabMeasure(), seed=12, bowls=bowls, look=look, setup_look=S.Look(),
                       seconds=24.0)  # fmt: skip
    ticks = _ticks(await _session(case))
    for n, b in bowls.items():
        if f"s{n}" in ticks:
            assert (b.food or b.whole) and ticks[f"s{n}"] >= b.at + 1.0, (n, ticks)


async def test_a_bowl_already_filled_when_he_starts_waits_for_his_tick() -> None:
    bowls = {1: Bowl("chillies", 0.0), 2: Bowl("tomato", 6.0)}
    ticks = _ticks(await _session(F.prep_case(F.TS.LabMeasure(), seed=13, bowls=bowls,
                                              seconds=14.0)))  # fmt: skip
    assert "s1" not in ticks and "s2" in ticks  # it never changed while he watched: his tick


async def test_the_view_changes_only_when_a_spot_ticks() -> None:
    bowls = {1: Bowl("onion", 5.0), 2: Bowl()}
    w = await _session(F.prep_case(F.TS.LabMeasure(), seed=8, bowls=bowls, seconds=60.0))
    views = [e.view for e in w.sink.views()]
    assert len(views) <= 4  # the first, the tick, and the 30 s refreshes: never once a second
    assert len({json.dumps(v, sort_keys=True) for v in views}) == 2


async def test_nothing_of_the_frame_or_his_regions_leaves_in_a_report() -> None:
    bowls = {1: Bowl("onion", 4.0), 2: Bowl(whole="apple", at=6.0)}
    case = F.prep_case(F.TS.LabMeasure(), seed=9, bowls=bowls, seconds=15.0)
    w = await _session(case, objects=F.PrepObjects(bowls, seed=9))
    wire = "\n".join(e.model_dump_json() for e in w.sink.events)
    assert '"box"' not in wire and "apple" not in wire and "onion" not in wire
    for box in case.scene.regions.values():
        assert not any(json.dumps(v) in wire for v in box if round(v, 3) != v)
    for e in w.sink.events:
        for widget in e.view:
            for v in widget.values():
                if isinstance(v, str):
                    assert medical_hits(v) == [] and verdict_hits(v) == [], v


def test_his_ticks_and_unticks_are_corrections() -> None:
    kept = {"started_at": 1, "ended_at": 61, "needed": 6, "seen": 5, "corrected": 0,
            "minutes": 1.0}  # fmt: skip
    got = P.fold_answers(kept, ticks=1, unticks=2)
    assert got["corrected"] == 3 and got["seen"] == 3 and clean_tally("prep", got) is not None
    assert P.fold_answers(kept, ticks=0, unticks=0) == kept
    assert P.fold_answers(kept, ticks=-4, unticks=9)["seen"] == 0


def test_every_word_the_rule_says_may_be_said() -> None:
    for word in (P.WATCHING, P.NOT_SET_UP, P.ALL_SEEN):
        assert medical_hits(word) == [] and verdict_hits(word) == [], word


# ---- a saved recipe's prep plan in the cloud -----------------------------------------------------
UID = "u_r91_owner"
NOW = 1_764_570_600.0
KEY = Keyring(bytes(range(41, 73)))
RECIPE = "rcp0000aa11"
NAMES = ["rava", "onion", "2 carrots, chopped", "green chillies", "Kela (raw)", "carrot juice",
         "ginger", "curry leaves", "mustard seeds", "salt"]  # fmt: skip


def _now() -> datetime:
    return datetime.fromtimestamp(NOW, UTC)


def _service(names: list[str] | None = NAMES) -> tuple[PrepPlanService, KitchenCameraStore]:
    store = KitchenCameraStore(MemoryDocs(), KEY, now=_now)

    async def recipes(uid: str, recipe: str) -> list[str] | None:
        return list(names) if names is not None and recipe == RECIPE else None

    return PrepPlanService(store, recipes), store


@pytest.mark.parametrize(
    ("name", "label"),
    [("carrot", "carrot"), ("2 Carrots, chopped", "carrot"), ("bananas", "banana"),
     ("Apple", "apple"), ("oranges (peeled)", "orange"), ("broccoli florets", "broccoli"),
     ("gajar", "carrot"), ("kela", "banana"), ("carrot juice", None), ("apple cider vinegar", None),
     ("orange zest", None), ("ginger", None), ("pineapple", None), ("carrotcake", None)],
)  # fmt: skip
def test_a_whole_fruit_or_vegetable_is_named_for_objects(name: str, label: str | None) -> None:
    assert object_of(name) == label


async def test_a_plan_gives_the_first_eight_ingredients_their_spots_in_order() -> None:
    plans, store = _service()
    got = await plans.put(UID, RECIPE, {})
    assert got.spots == (1, 2, 3, 4, 5, 6, 7, 8)
    assert [(t.spot, t.label) for t in got.things] == [(3, "carrot"), (5, "banana")]
    doc = await store.get(UID)
    assert doc.plan(RECIPE) == got and doc.rev == 1
    part = M.part_of(M.Session(use="prep", slot=1, started=NOW, until=NOW + 60, recipe=RECIPE), doc)
    assert part.spots == (1, 2, 3, 4, 5, 6, 7, 8) and len(part.things) == 2
    assert "rava" not in part.model_dump_json()  # his recipe's words never go to the laptop


async def test_his_own_spots_win_and_a_spot_of_0_is_one_he_ticks() -> None:
    plans, _ = _service()
    got = await plans.put(UID, RECIPE, {"spots": [2, 1, 0, 3]})
    assert got.spots == (2, 1, 0, 3) and got.things == ()  # the carrots have no bowl: he ticks
    again = await plans.put(UID, RECIPE, {"spots": [0, 0, 5]})
    assert again.spots == (0, 0, 5) and [(t.spot, t.label) for t in again.things] == [(5, "carrot")]


async def test_a_recipe_that_is_not_saved_or_two_on_one_spot_is_refused_in_plain_words() -> None:
    plans, store = _service()
    with pytest.raises(Refused) as err:
        await plans.put(UID, "rcp0000zz99", {})
    assert str(err.value) == PrepPlanService.NOT_SAVED
    with pytest.raises(Refused) as err:
        await plans.put(UID, RECIPE, {"spots": [1, 1]})
    assert str(err.value) == PrepPlanService.ONE_SPOT and (await store.get(UID)).rev == 0


@pytest.mark.parametrize(
    "raw",
    [{"spots": [1, 2, 3, 4, 5, 6, 7, 8, 0]}, {"spots": [9]}, {"spots": [-1]}, {"spots": "1,2"},
     {"spots": [True]}, {"spots": [1.0]}, {"spots": [1], "names": ["x"]}],
)  # fmt: skip
async def test_a_plan_that_is_not_one_is_a_bad_request(raw: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        await _service()[0].put(UID, RECIPE, raw)


async def test_a_short_recipe_has_no_more_spots_than_ingredients() -> None:
    plans, _ = _service(["onion", "tomato"])
    assert (await plans.put(UID, RECIPE, {})).spots == (1, 2)
    with pytest.raises(ValueError):
        await plans.put(UID, RECIPE, {"spots": [1, 2, 3]})


async def test_more_plans_than_the_camera_keeps_is_full() -> None:
    plans, store = _service()

    def many(doc: M.KitchenCamera) -> tuple[M.KitchenCamera, None]:
        filled = tuple(M.PrepPlan(recipe=f"rcp{i:08d}", spots=(1,)) for i in range(M.PLANS_MAX))
        return doc.model_copy(update={"plans": filled}), None

    await store.change(UID, many)
    with pytest.raises(KitchenCameraFull):
        await plans.put(UID, RECIPE, {})


def test_things_follow_the_spots() -> None:
    assert things_of(["carrot", "apple"], [0, 2]) == (M.KitchenThing(spot=2, label="apple"),)


async def test_recipe_names_reads_his_saved_recipe_from_the_sealed_kitchen() -> None:
    kitchen = KitchenStore(MemoryDocs(), KEY, now=_now)
    used = (Ingredient(name="rava", grams=200), Ingredient(name="carrot", grams=50))
    recipe = Recipe(id=RECIPE, title="Upma", diet="veg", minutes=20, ingredients=used,
                    steps=("Roast the rava.",))  # fmt: skip
    await kitchen.change(UID, lambda k: k.model_copy(update={"recipes": (recipe,)}))
    names = recipe_names(kitchen)
    assert await names(UID, RECIPE) == ["rava", "carrot"]
    assert await names(UID, "rcp0000zz99") is None
    service: PrepPlans = PrepPlanService(KitchenCameraStore(MemoryDocs(), KEY, now=_now), names)
    got = await service.put(UID, RECIPE, {})
    assert got.spots == (1, 2) and [(t.spot, t.label) for t in got.things] == [(2, "carrot")]
