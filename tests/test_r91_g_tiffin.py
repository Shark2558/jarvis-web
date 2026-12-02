# tests/test_r91_g_tiffin.py -- R9.1 builder G, row 243 (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6, D10): the tiffin packing check on the kitchen camera, read on the home laptop, and his tiffin
# lists in the cloud (`jarvis.coach.kitchen.lists`). A check on his tap: is the box on its spot,
# then each place on his list filled, empty or unsure (the fill score against the place's empty
# look, with the light's change since he marked it taken out), majority of 3 looks; a spoon, a
# bottle or a fruit beside the box by `objects` in 2 of 3 looks; "Please look at compartment 2."
# when unsure. Made-up boxes (tests/fixtures/r9_1/tiffin_scenes.py) through the REAL runtime.
from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

import pytest
import r91_fakes as K

from jarvis.coach import usecases as u
from jarvis.coach.home import REGISTRY, MeasureAsk
from jarvis.coach.home import tiffin as T
from jarvis.coach.home.kitchen_words import (
    LOOK_AT_COMPARTMENT,
    LOOK_AT_SPOT,
    LOOKS_EMPTY,
    PUT_THE_BOX,
    verdict_hits,
)
from jarvis.coach.home.report import clean_tally, clean_view
from jarvis.coach.kitchen import models as M
from jarvis.coach.kitchen.lists import ListService
from jarvis.coach.kitchen.ports import Refused
from jarvis.coach.kitchen.store import KitchenCameraOff, KitchenCameraStore
from jarvis.coach.words import medical_hits
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs


def _fixtures() -> Any:
    """G's fixtures beside I0's (tests/fixtures/r9_1/tiffin_scenes.py), loaded by path."""
    import importlib.util
    import sys

    name = "r91_tiffin_scenes"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, K.FIXTURES / "tiffin_scenes.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G = _fixtures()
S = G.S


async def _check(case: Any, *, objects: Any = None, steps: int = 8) -> Any:
    rule = T.make()
    w = K.kitchen(case.scene.frame, rule, objects=objects, measure=G.LabMeasure(),
                  setups=case.setups.for_part)  # fmt: skip
    w.rt.apply(K.coach(1, case.part))
    await K.steps(w, steps)
    return w


def _final(w: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    [last] = w.sink.tallies()
    return [dict(v) for v in last.view], dict(last.tally)


WORD = {"ok": "seen", "warn": "empty", "wait": "unsure"}


def _checklist(view: list[dict[str, Any]]) -> dict[str, Any]:
    """The places as builder E reads them: one checklist widget each, {item, state}."""
    places = [v for v in view if v["kind"] == "checklist"]
    assert all(set(v) == {"kind", "item", "state"} for v in places), places
    return {v["item"]: WORD[v["state"]] for v in places}


def _lines(view: list[dict[str, Any]]) -> list[str]:
    return [str(v.get("text") or v.get("why")) for v in view if v["kind"] in ("line", "paused")]


# ---- the rule's shape ----------------------------------------------------------------------------
def test_the_registry_makes_the_built_tiffin_rule() -> None:
    rule = REGISTRY["tiffin"]()
    assert rule.id == "tiffin" and rule.tasks == ("objects", "measure") and rule.once is True
    assert u.BY_ID["tiffin"].tasks == rule.tasks


def test_without_his_set_up_nothing_is_asked_and_it_says_so() -> None:
    rule = T.make()
    assert rule.measure_asks(None, None) == ()
    assert rule.measure_asks(None, {"session": K.part("tiffin").model_dump(), "slot": None}) == ()
    st = rule.on_result(_measure({}, slot=None), None)
    out = rule.summary(st)
    assert out["view"] == [{"kind": "paused", "why": T.NOT_SET_UP}]
    assert out["tally"] is not None and out["tally"]["missing"] == 0  # no verdict: all unsure
    assert out["tally"]["unsure"] == out["tally"]["items"] == 3


def test_it_asks_for_the_box_ring_and_each_listed_place_in_his_regions_only() -> None:
    case = G.box_case(G.LabMeasure(), seed=3, compartments=4, beside={2: "spoon"})
    setup = case.setups.for_part(case.part)
    asks = T.make().measure_asks(
        None, {"session": case.part.model_dump(mode="json"), "slot": setup}
    )
    names = [a.region for a in asks]
    assert {"c1", "c2", "c3", "c4", "b2"} <= set(names) and "b1" not in names
    assert [n for n in names if n.startswith("r")] == ["r1", "r2", "r3", "r4"]  # the box's ring
    assert all(isinstance(a, MeasureAsk) and a.ok() and a.mode == "mean" for a in asks)
    x, y, w, h = S.TIFFIN_BOX
    for a in asks:
        if a.region.startswith(("c", "r")):  # inside the box's outline
            bx, by, bw, bh = a.box
            assert x - 1e-9 <= bx and bx + bw <= x + w + 1e-9 and y - 1e-9 <= by
            assert by + bh <= y + h + 1e-9


def test_only_the_places_on_his_list_are_asked() -> None:
    case = G.box_case(G.LabMeasure(), seed=3, compartments=4)
    part = case.part.model_copy(update={"compartments": (2, 4), "beside": ()})
    setup = case.setups.for_part(part)
    asks = T.make().measure_asks(None, {"session": part.model_dump(mode="json"), "slot": setup})
    assert sorted(a.region for a in asks if not a.region.startswith("r")) == ["c2", "c4"]


# ---- through the real runtime on made-up boxes ---------------------------------------------------
async def test_a_complete_box_is_seen_in_one_check_of_three_looks_and_kept_as_his() -> None:
    case = G.box_case(G.LabMeasure(), seed=11, compartments=3, beside={1: "spoon"})
    w = await _check(case, objects=G.SceneObjects(case.scene.regions, case.beside, seed=11))
    assert w.src.reads == 3 and len(w.sink.tallies()) == 1
    view, tally = _final(w)
    assert _checklist(view) == {"c1": "seen", "c2": "seen", "c3": "seen", "b1": "seen"}
    assert tally["items"] == 4 and tally["missing"] == 0 and tally["unsure"] == 0
    assert tally["confirmed"] is False  # his Confirm is the cloud's, never the laptop's
    assert w.sink.tallies()[0].who == "me"
    assert clean_tally("tiffin", tally) is not None and clean_view(view) is not None


async def test_a_left_out_compartment_looks_empty_and_is_counted_missing() -> None:
    case = G.box_case(G.LabMeasure(), seed=12, compartments=3, left_out="c2")
    view, tally = _final(await _check(case))
    assert _checklist(view) == {"c1": "seen", "c2": "empty", "c3": "seen"}
    assert tally["missing"] == 1 and tally["items"] == 3
    assert LOOKS_EMPTY.format(n=2) in _lines(view)


async def test_a_left_out_spoon_beside_the_box_is_missing_by_its_spot() -> None:
    case = G.box_case(G.LabMeasure(), seed=13, compartments=2, beside={1: "spoon", 3: "napkin"},
                      left_out="b1")  # fmt: skip
    w = await _check(case, objects=G.SceneObjects(case.scene.regions, case.beside, seed=13))
    view, tally = _final(w)
    assert _checklist(view)["b1"] == "empty" and _checklist(view)["b3"] == "seen"
    assert tally["missing"] == 1 and T.SPOT_EMPTY.format(n=1) in _lines(view)


async def test_a_box_off_its_spot_gives_no_verdict() -> None:
    case = G.box_case(G.LabMeasure(), seed=16, compartments=3, left_out="c1", off_spot=True)
    w = await _check(case)
    view, tally = _final(w)
    assert view == [{"kind": "paused", "why": PUT_THE_BOX}]
    assert tally["missing"] == 0 and tally["unsure"] == tally["items"] == 3  # never "complete"
    assert [v.view for v in w.sink.views()][:1] == [({"kind": "paused", "why": PUT_THE_BOX},)]


@pytest.mark.parametrize("look", S.VARIATIONS, ids=lambda v: f"{v.tint}-{v.light}-{v.grey}")
async def test_the_light_changed_since_he_marked_it_is_taken_out(look: Any) -> None:
    case = G.box_case(G.LabMeasure(), seed=21, compartments=3, left_out="c3", look=look,
                      setup_look=S.Look(), foods=["rice", "dal", "sabzi"])  # fmt: skip
    view, tally = _final(await _check(case))
    marks = _checklist(view)
    assert marks["c3"] in ("empty", "unsure")  # never "seen" for a left-out compartment
    assert marks["c2"] in ("seen", "unsure") and marks["c1"] in ("seen", "unsure")
    assert tally["missing"] + tally["unsure"] >= 1


async def test_nothing_of_the_frame_or_his_regions_leaves_in_a_report() -> None:
    case = G.box_case(G.LabMeasure(), seed=17, compartments=4, beside={2: "banana"}, left_out="c4")
    w = await _check(case, objects=G.SceneObjects(case.scene.regions, case.beside, seed=17))
    wire = "\n".join(e.model_dump_json() for e in w.sink.events)
    assert '"box"' not in wire and "banana" not in wire and "rice" not in wire
    for box in case.scene.regions.values():
        assert not any(json.dumps(v) in wire for v in box if round(v, 3) != v)
    for e in w.sink.events:
        for widget in e.view:
            for v in widget.values():
                if isinstance(v, str):
                    assert medical_hits(v) == [] and verdict_hits(v) == [], v


# ---- the rule on its own: votes, objects, unsure ------------------------------------------------
REF = {"lab": [80.0, 0.0, -2.0], "spread": 4.0}
SETUP = {
    "kind": "box", "slot": 1, "frame": [640, 360],
    "outline": {"box": {"x": 0.3, "y": 0.3, "w": 0.4, "h": 0.4}, "empty": None},
    "compartments": [
        {"box": {"x": 0.32, "y": 0.32, "w": 0.16, "h": 0.36}, "empty": REF},
        {"box": {"x": 0.52, "y": 0.32, "w": 0.16, "h": 0.36}, "empty": REF},
    ],
    "beside": [{"box": {"x": 0.3, "y": 0.75, "w": 0.1, "h": 0.15}, "empty": REF}],
    "clips": [],
}  # fmt: skip
SESSION = K.part("tiffin", compartments=(1, 2), beside=(1,), once=True,
                 things=({"spot": 1, "label": "spoon"},)).model_dump(mode="json")  # fmt: skip


def _measure(regions: dict[str, Any], *, at: int = 100, slot: Any = SETUP) -> dict[str, Any]:
    return {"task": "measure", "at": at, "who": "me", "data": {"regions": regions},
            "setup": {"session": SESSION, "slot": slot}}  # fmt: skip


def _things(found: list[dict[str, Any]], *, at: int = 100) -> dict[str, Any]:
    return {"task": "objects", "at": at, "who": "me", "data": {"objects": found},
            "setup": {"session": SESSION, "slot": SETUP}}  # fmt: skip


def _mean(l: float, spread: float = 4.0) -> dict[str, float]:  # noqa: E741
    return {"l": l, "a": 0.0, "b": -2.0, "spread": spread}


SPOON = {"label": "spoon", "score": 0.8, "box": {"x": 0.32, "y": 0.78, "w": 0.04, "h": 0.06}}


def _run(looks: list[tuple[dict[str, Any], list[dict[str, Any]] | None]]) -> dict[str, Any]:
    rule, st = T.make(), None
    for i, (regions, found) in enumerate(looks):
        if found is not None:
            st = rule.on_result(_things(found, at=100 + i), st)
        st = rule.on_result(_measure(regions, at=100 + i), st)
    return rule.summary(st)


def test_the_fill_score_bands_filled_empty_and_unsure() -> None:
    assert T.fill_verdict(_mean(80.0), REF) == T.EMPTY
    assert T.fill_verdict(_mean(95.0), REF) == T.SEEN  # ΔE 15
    assert T.fill_verdict(_mean(80.0, spread=30.0), REF) == T.SEEN  # grainy rice: 0.5 x 26
    assert T.fill_verdict(_mean(89.0), REF) == T.UNSURE  # ΔE 9: between 6 and 12
    assert T.fill_verdict({"l": 80.0}, REF) == T.UNSURE  # numbers missing: never a guess
    assert T.fill_verdict(_mean(80.0), None) == T.UNSURE  # no empty look marked


def test_a_washed_out_picture_is_unsure_unless_the_grain_shows() -> None:
    bright = {"lab": [99.0, 0.0, 0.0], "spread": 2.0}
    assert T.fill_verdict(_mean(99.5, spread=2.5), bright) == T.UNSURE  # curd in a white glare
    assert T.fill_verdict(_mean(99.5, spread=12.0), bright) == T.SEEN  # rice's grain still shows


def test_majority_of_three_looks() -> None:
    assert T.majority(["seen", "seen", "empty"]) == "seen"
    assert T.majority(["empty", "unsure", "empty"]) == "empty"
    assert T.majority(["seen", "empty", "unsure"]) == "unsure"
    assert T.majority([]) == "unsure"


def test_an_unsure_compartment_asks_him_and_is_counted() -> None:
    mid = {"c1": _mean(95.0), "c2": _mean(89.0), "b1": _mean(95.0)}
    out = _run([(mid, None), (mid, None), (mid, None)])
    view, tally = out["view"], out["tally"]
    assert _checklist(view) == {"c1": "seen", "c2": "unsure", "b1": "seen"}
    assert LOOK_AT_COMPARTMENT.format(n=2) in _lines(view)
    assert tally["unsure"] == 1 and tally["missing"] == 0 and tally["items"] == 3


def test_an_unsure_spot_beside_the_box_asks_by_its_spot() -> None:
    mid = {"c1": _mean(95.0), "c2": _mean(95.0), "b1": _mean(89.0)}
    out = _run([(mid, []), (mid, []), (mid, [])])
    assert LOOK_AT_SPOT.format(n=1) in _lines(out["view"])


def test_a_spoon_found_by_objects_in_two_of_three_looks_counts() -> None:
    empty = {"c1": _mean(95.0), "c2": _mean(95.0), "b1": _mean(80.0)}  # a thin spoon: no fill
    out = _run([(empty, [SPOON]), (empty, []), (empty, [dict(SPOON, score=0.7)])])
    assert _checklist(out["view"])["b1"] == "seen" and out["tally"]["missing"] == 0
    once = _run([(empty, [SPOON]), (empty, []), (empty, [])])  # one look in three: its fill
    assert _checklist(once["view"])["b1"] == "empty"
    weak = _run([(empty, [dict(SPOON, score=0.3)])] * 3)  # under 0.5: not found
    assert _checklist(weak["view"])["b1"] == "empty"


def test_a_spoon_outside_its_spot_or_another_label_does_not_count() -> None:
    empty = {"c1": _mean(95.0), "c2": _mean(95.0), "b1": _mean(80.0)}
    away = dict(SPOON, box={"x": 0.8, "y": 0.1, "w": 0.04, "h": 0.06})
    fork = dict(SPOON, label="fork")
    for found in ([away], [fork]):
        out = _run([(empty, found)] * 3)
        assert _checklist(out["view"])["b1"] == "empty"


def test_while_it_looks_it_says_so_and_an_unfinished_check_keeps_nothing() -> None:
    rule = T.make()
    assert rule.summary(None) == {"view": [{"kind": "line", "text": T.CHECKING}], "tally": None}
    st = rule.on_result(_measure({"c1": _mean(95.0), "c2": _mean(95.0), "b1": _mean(95.0)}), None)
    st = rule.on_result(_measure({"c1": _mean(95.0), "c2": _mean(95.0), "b1": _mean(95.0)}), st)
    assert rule.summary(st) == {"view": [{"kind": "line", "text": T.CHECKING}], "tally": None}


def test_every_word_the_rule_says_may_be_said() -> None:
    for word in (T.CHECKING, T.NOT_SET_UP, T.SPOT_EMPTY.format(n=3)):
        assert medical_hits(word) == [] and verdict_hits(word) == [], word


# ---- his tiffin lists in the cloud -------------------------------------------------------------
UID = "u_r91_owner"
NOW = 1_764_570_600.0


def _store(ring: Keyring | None = Keyring(bytes(range(41, 73)))) -> KitchenCameraStore:  # noqa: B008
    return KitchenCameraStore(MemoryDocs(), ring, now=lambda: datetime.fromtimestamp(NOW, UTC))


async def test_a_list_is_kept_whole_with_fixed_names_tidied_and_his_words_as_data() -> None:
    store = _store()
    lists = ListService(store)
    items = [{"name": " Rice ", "compartment": 1}, {"name": "Cabbage thoran", "compartment": 3},
             {"name": "SPOON", "beside": 1}, {"name": "fruit", "beside": 2}]  # fmt: skip
    got = await lists.put(UID, 2, {"box": 1, "label": "School tiffin", "items": items})
    assert got.n == 2 and [i.name for i in got.items] == [
        "rice",
        "Cabbage thoran",
        "spoon",
        "fruit",
    ]
    doc = await store.get(UID)
    assert doc.list_n(2) == got and doc.rev == 1
    part = M.part_of(M.Session(use="tiffin", slot=1, started=NOW, until=NOW + 60, list_no=2), doc)
    assert part.compartments == (1, 3) and part.beside == (1, 2)
    assert {(t.spot, t.label) for t in part.things} == {(1, "spoon"), (2, "banana"), (2, "apple"),
                                                        (2, "orange")}  # fmt: skip
    assert "thoran" not in part.model_dump_json()  # his words never go to the laptop


async def test_the_lists_number_is_the_routes_and_a_list_is_replaced_whole() -> None:
    lists = ListService(_store())
    await lists.put(UID, 1, {"n": 4, "box": 1, "items": [{"name": "dal", "compartment": 1}]})
    again = await lists.put(UID, 1, {"box": 2, "items": [{"name": "curd", "compartment": 2}]})
    assert again.n == 1 and again.box == 2 and [i.name for i in again.items] == ["curd"]


@pytest.mark.parametrize(
    ("raw", "words"),
    [
        ({"box": 1, "items": []}, ListService.EMPTY),
        ({"box": 1, "items": [{"name": "rice", "compartment": 1},
                              {"name": "dal", "compartment": 1}]}, ListService.ONE_PLACE),
        ({"box": 1, "items": [{"name": "spoon", "beside": 2},
                              {"name": "fork", "beside": 2}]}, ListService.ONE_PLACE),
    ],
)  # fmt: skip
async def test_a_list_that_cannot_be_checked_is_refused_in_plain_words(
    raw: dict[str, Any], words: str
) -> None:
    store = _store()
    with pytest.raises(Refused) as err:
        await ListService(store).put(UID, 1, raw)
    assert str(err.value) == words and (await store.get(UID)).rev == 0


@pytest.mark.parametrize(
    "raw",
    [
        {"box": 9, "items": [{"name": "rice", "compartment": 1}]},
        {"box": 1, "items": [{"name": "rice", "compartment": 1, "beside": 1}]},
        {"box": 1, "items": [{"name": "<b>rice</b>", "compartment": 1}]},
        {"box": 1, "items": [{"name": "x" * 41, "compartment": 1}]},
        {"box": 1, "items": [{"name": "rice", "compartment": 9}]},
        {"box": 1, "items": [{"name": "rice", "compartment": 1}], "extra": True},
        {"box": 1, "items": "rice"},
    ],
)
async def test_a_list_that_is_not_one_is_a_bad_request(raw: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        await ListService(_store()).put(UID, 1, raw)


async def test_a_list_is_deleted_and_a_missing_one_says_so() -> None:
    store = _store()
    lists = ListService(store)
    await lists.put(UID, 3, {"box": 1, "items": [{"name": "rice", "compartment": 1}]})
    assert await lists.delete(UID, 3) is True
    assert await lists.delete(UID, 3) is False
    assert (await store.get(UID)).lists == ()


async def test_without_the_token_key_nothing_is_kept() -> None:
    with pytest.raises(KitchenCameraOff):
        await ListService(_store(ring=None)).put(UID, 1, {"box": 1, "items": [
            {"name": "rice", "compartment": 1}]})  # fmt: skip


def test_the_list_service_fills_the_lists_port() -> None:
    from jarvis.coach.kitchen.ports import Lists

    service: Lists = ListService(_store())
    assert callable(service.put) and callable(service.delete)


def test_a_big_box_shows_the_places_that_need_him_first_within_one_view() -> None:
    view = T.places_view({f"c{n}": "ok" for n in range(1, 9)} | {"b1": "warn", "b2": "wait"},
                         [{"kind": "big", "n": 8, "word": "of 10 seen"}])  # fmt: skip
    assert len(view) == T.MAX_VIEW and [v["item"] for v in view[:2]] == ["b1", "b2"]
    assert clean_view(view) is not None and len(clean_view(view) or ()) == T.MAX_VIEW
