# tests/test_r91_g_latch.py -- R9.1 builder G, row 259 (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6): the tiffin lid-latch check on the kitchen camera, read on the home laptop. Each clip he
# marked (with every clip shut, then open) against its two looks by a distance over mean Lab, edge
# strength and direction: shut when d(shut) <= 0.6 x d(open) and close to its shut look, open when
# d(open) <= 0.6 x d(shut), else unsure: "Please look at clip 3." (never a guess). The light since
# he marked them is the one that explains most clips. Made-up lids (tests/fixtures/r9_1/
# tiffin_scenes.py) through the REAL runtime.
from __future__ import annotations

import importlib.util
import json
import sys
from typing import Any

import pytest
import r91_fakes as K

from jarvis.coach import usecases as u
from jarvis.coach.home import REGISTRY
from jarvis.coach.home import latch as L
from jarvis.coach.home.kitchen_words import LOOK_AT_CLIP, verdict_hits
from jarvis.coach.home.report import clean_tally, clean_view
from jarvis.coach.home.tiffin import NOT_SET_UP
from jarvis.coach.words import medical_hits


def _fixtures() -> Any:
    """G's fixtures beside I0's (tests/fixtures/r9_1/tiffin_scenes.py), loaded by path."""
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


async def _check(case: Any) -> Any:
    w = K.kitchen(case.scene.frame, L.make(), measure=G.LabMeasure(), setups=case.setups.for_part)
    w.rt.apply(K.coach(1, case.part))
    await K.steps(w, 8)
    return w


def _final(w: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    [last] = w.sink.tallies()
    return [dict(v) for v in last.view], dict(last.tally)


WORD = {"ok": "shut", "warn": "open", "wait": "unsure"}


def _marks(view: list[dict[str, Any]]) -> dict[str, Any]:
    """The clips as builder E reads them: one checklist widget each, {item, state}."""
    clips = [v for v in view if v["kind"] == "checklist"]
    assert all(set(v) == {"kind", "item", "state"} for v in clips), clips
    return {v["item"]: WORD[v["state"]] for v in clips}


def _lines(view: list[dict[str, Any]]) -> list[str]:
    return [str(v.get("text") or v.get("why")) for v in view if v["kind"] in ("line", "paused")]


# ---- the rule's shape ----------------------------------------------------------------------------
def test_the_registry_makes_the_built_latch_rule() -> None:
    rule = REGISTRY["latch"]()
    assert rule.id == "latch" and rule.tasks == ("measure",) and rule.once is True
    assert u.BY_ID["latch"].tasks == rule.tasks


def test_it_asks_for_each_marked_clips_colour_and_edges() -> None:
    case = G.clip_case(G.LabMeasure(), seed=4, states=("shut", "open", "shut"))
    setup = {"session": case.part.model_dump(mode="json"), "slot": case.setups.for_part(case.part)}
    asks = L.make().measure_asks(None, setup)
    assert [(a.region, a.mode) for a in asks] == [
        ("k1", "mean"), ("k1e", "edges"), ("k2", "mean"), ("k2e", "edges"),
        ("k3", "mean"), ("k3e", "edges"),
    ]  # fmt: skip
    assert all(a.ok() for a in asks)


def test_without_his_set_up_or_clips_it_says_so_and_asks_for_nothing() -> None:
    rule = L.make()
    assert rule.measure_asks(None, None) == ()
    st = rule.on_result(_measure({}, slot=None), None)
    assert rule.summary(st)["view"] == [{"kind": "paused", "why": NOT_SET_UP}]
    bare = {**SLOT, "clips": []}
    assert rule.measure_asks(None, {"session": SESSION, "slot": bare}) == ()
    out = rule.summary(rule.on_result(_measure({}, slot=bare), None))
    assert out["view"] == [{"kind": "paused", "why": L.NO_CLIPS}]
    assert out["tally"] == {**out["tally"], "clips": 0, "open": 0, "unsure": 0, "asked": False}


# ---- through the real runtime on made-up lids ----------------------------------------------------
async def test_an_open_clip_is_found_among_shut_ones() -> None:
    case = G.clip_case(G.LabMeasure(), seed=5, states=("shut", "open", "shut", "shut"))
    w = await _check(case)
    assert w.src.reads == 3 and w.sink.tallies()[0].who == "me"
    view, tally = _final(w)
    assert _marks(view) == {"k1": "shut", "k2": "open", "k3": "shut", "k4": "shut"}
    assert tally["clips"] == 4 and tally["open"] == 1 and tally["unsure"] == 0
    assert tally["asked"] is False and L.CLIP_OPEN.format(n=2) in _lines(view)
    assert clean_tally("latch", tally) is not None and clean_view(view) is not None


async def test_every_clip_shut_says_so() -> None:
    view, tally = _final(await _check(G.clip_case(G.LabMeasure(), seed=6, states=("shut",) * 4)))
    assert set(_marks(view).values()) == {"shut"} and tally["open"] == 0
    assert {"kind": "big", "n": 4, "word": "of 4 shut"} in view


async def test_a_half_shut_clip_is_never_called_shut_and_he_is_asked() -> None:
    case = G.clip_case(G.LabMeasure(), seed=7, states=("shut", "shut", "half", "shut"))
    view, tally = _final(await _check(case))
    assert _marks(view)["k3"] in ("unsure", "open")
    if _marks(view)["k3"] == "unsure":
        assert LOOK_AT_CLIP.format(n=3) in _lines(view)
        assert tally["unsure"] == 1 and tally["asked"] is True


async def test_without_the_open_still_an_open_clip_is_still_found() -> None:
    case = G.clip_case(G.LabMeasure(), seed=8, states=("open", "shut", "shut", "half"),
                       with_open=False)  # fmt: skip
    view, _ = _final(await _check(case))
    assert _marks(view)["k1"] == "open" and _marks(view)["k2"] == "shut"
    assert _marks(view)["k4"] != "shut"


@pytest.mark.parametrize("look", S.VARIATIONS, ids=lambda v: f"{v.tint}-{v.light}-{v.grey}")
async def test_an_open_clip_is_never_called_shut_whatever_the_light_since_he_marked_it(
    look: Any,
) -> None:
    case = G.clip_case(G.LabMeasure(), seed=9, states=("shut", "shut", "open", "half"),
                       look=look, setup_look=S.Look())  # fmt: skip
    marks = _marks(_final(await _check(case))[0])
    assert marks["k3"] != "shut" and marks["k4"] != "shut"
    assert marks["k1"] in ("shut", "unsure") and marks["k2"] in ("shut", "unsure")


async def test_a_lone_half_shut_clip_is_never_explained_away_as_light() -> None:
    case = G.clip_case(G.LabMeasure(), seed=10, states=("half",))
    assert _marks(_final(await _check(case))[0])["k1"] != "shut"


async def test_nothing_of_the_frame_or_his_regions_leaves_in_a_report() -> None:
    case = G.clip_case(G.LabMeasure(), seed=11, states=("shut", "open", "half", "shut"))
    w = await _check(case)
    wire = "\n".join(e.model_dump_json() for e in w.sink.events)
    assert '"box"' not in wire and '"hist"' not in wire and '"strength"' not in wire
    for box in case.scene.regions.values():
        assert not any(json.dumps(v) in wire for v in box if round(v, 3) != v)
    for e in w.sink.events:
        for widget in e.view:
            for v in widget.values():
                if isinstance(v, str):
                    assert medical_hits(v) == [] and verdict_hits(v) == [], v


# ---- the rule on its own ------------------------------------------------------------------------
SHUT_REF = {"lab": [60.0, 0.0, 0.0], "spread": 4.0, "strength": 8.0,
            "hist": [0.05, 0.05, 0.05, 0.05, 0.6, 0.1, 0.05, 0.05]}  # fmt: skip
OPEN_REF = {"lab": [45.0, 0.0, 0.0], "spread": 9.0, "strength": 18.0,
            "hist": [0.6, 0.1, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05]}  # fmt: skip
CLIP_BOX = {"x": 0.25, "y": 0.38, "w": 0.045, "h": 0.08}
SLOT = {"kind": "box", "slot": 1, "frame": [640, 360],
        "outline": {"box": {"x": 0.28, "y": 0.3, "w": 0.44, "h": 0.3}, "empty": None},
        "compartments": [], "beside": [],
        "clips": [{"box": CLIP_BOX, "shut": SHUT_REF, "open": OPEN_REF}]}  # fmt: skip
SESSION = K.part("latch", once=True).model_dump(mode="json")


def _measure(regions: dict[str, Any], *, at: int = 100, slot: Any = SLOT) -> dict[str, Any]:
    return {"task": "measure", "at": at, "who": "me", "data": {"regions": regions},
            "setup": {"session": SESSION, "slot": slot}}  # fmt: skip


def _like(ref: dict[str, Any], **kw: Any) -> dict[str, dict[str, Any]]:
    lab = kw.get("lab", ref["lab"])
    mean = {"l": lab[0], "a": lab[1], "b": lab[2], "spread": ref["spread"]}
    edges = {"strength": kw.get("strength", ref["strength"]), "hist": kw.get("hist", ref["hist"])}
    return {"k1": mean, "k1e": edges}


def _three(regions: dict[str, Any]) -> dict[str, Any]:
    rule, st = L.make(), None
    for i in range(3):
        st = rule.on_result(_measure(regions, at=100 + i), st)
    return rule.summary(st)


def test_a_clip_like_its_shut_look_is_shut_and_like_its_open_look_is_open() -> None:
    assert _marks(_three(_like(SHUT_REF))["view"]) == {"k1": "shut"}
    assert _marks(_three(_like(OPEN_REF))["view"]) == {"k1": "open"}


def test_a_clip_between_its_two_looks_is_unsure_and_asks_him() -> None:
    out = _three(_like(SHUT_REF, lab=[52.0, 0.0, 0.0], strength=13.0))
    assert _marks(out["view"]) == {"k1": "unsure"} and LOOK_AT_CLIP.format(n=1) in _lines(
        out["view"]
    )
    assert out["tally"]["unsure"] == 1 and out["tally"]["asked"] is True


def test_a_clip_like_neither_look_is_unsure() -> None:
    hand = _like(SHUT_REF, lab=[75.0, 15.0, 20.0], strength=2.0, hist=[0.125] * 8)
    assert _marks(_three(hand)["view"]) == {"k1": "unsure"}


def test_missing_numbers_are_unsure_never_a_guess() -> None:
    assert _marks(_three({})["view"]) == {"k1": "unsure"}
    assert _marks(_three({"k1": {"l": 60.0}})["view"]) == {"k1": "unsure"}


def test_the_verdict_rule() -> None:
    assert L.clip_verdict(0.2, 5.0) == L.SHUT
    assert L.clip_verdict(5.0, 0.2) == L.OPEN
    assert L.clip_verdict(1.5, 5.0) == L.UNSURE  # nearer shut, but not close to it
    assert L.clip_verdict(0.7, 1.0) == L.UNSURE  # not 0.6 x nearer either way
    assert L.clip_verdict(0.3, None) == L.SHUT  # no open look marked: near shut,
    assert L.clip_verdict(4.0, None) == L.OPEN  # far from it,
    assert L.clip_verdict(1.5, None) == L.UNSURE  # or between
    assert L.clip_verdict(None, 0.2) == L.UNSURE


def test_every_word_the_rule_says_may_be_said() -> None:
    for word in (L.CHECKING, L.NO_CLIPS, L.CLIP_OPEN.format(n=2)):
        assert medical_hits(word) == [] and verdict_hits(word) == [], word
