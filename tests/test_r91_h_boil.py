# tests/test_r91_h_boil.py -- R9.1 builder H, row 249 (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6, 4.7, D7, D8; ROWS.md): the boil-over early warning on the home laptop. An EXTRA warning only,
# never a fire or gas detector; JARVIS never controls the stove. Made-up pots (I0's
# tests/fixtures/r9_1/scenes.py and H's pot_scenes.py) through the REAL runtime with a stand-in
# measure that gives F's numbers by name (tests/r91_h_fakes.py); the rule's logic on made-up
# numbers; and the "no kitchen module calls a home device" scan.
from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import pytest
import r91_fakes as K
import r91_h_fakes as H

from jarvis.coach.home import MAX_ASKS, REGISTRY, MeasureAsk
from jarvis.coach.home import boil_over as B
from jarvis.coach.home.kitchen_words import (
    BOIL_OVER,
    EXTRA_WARNING,
    LID_ON,
    NOT_IN_VIEW,
    SAFETY_LINES,
    verdict_hits,
)
from jarvis.coach.usecases import parse_tally

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "jarvis"


P = H.load("pot_scenes")


def _texts(view: Any) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


def _warned_at(w: Any) -> list[float]:
    return [e.at - K.WALL0 for e in w.sink.events if BOIL_OVER in _texts(e.view)]


async def _watch(pot: Any, *, lid: Any = None, seconds: float | None = None) -> Any:
    w = H.world(pot.frame, H.pot_setup(pot.regions, lid=lid))
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await H.run_for(w, seconds if seconds is not None else pot.seconds)
    return w


# ---- the warning, on made-up pots ----------------------------------------------------------------
@pytest.mark.parametrize("rise_s", [10.0, 30.0, 60.0])
async def test_milk_foaming_up_is_warned_at_least_2_s_before_it_reaches_the_rim(
    rise_s: float,
) -> None:
    pot = P.foaming(rise_s=rise_s)
    w = await _watch(pot)
    warned = _warned_at(w)
    assert warned, pot.name
    assert pot.over_rim_at - warned[0] >= 2.0, (pot.name, warned[0])
    assert warned[0] >= P.FOAM_FROM  # never before the foam started


async def test_the_warning_is_the_safety_line_word_for_word_and_goes_up_as_an_urgent_view() -> None:
    w = await _watch(P.foaming(rise_s=20.0))
    urgent = [e for e in w.sink.events if BOIL_OVER in _texts(e.view)]
    assert urgent and BOIL_OVER in SAFETY_LINES
    line = next(x for x in urgent[0].view if x.get("text") == BOIL_OVER)
    assert line["kind"] == "line"  # the runtime's urgent test: a safety line in the view
    gaps = [b.at - a.at for a, b in zip(urgent, urgent[1:], strict=False)]
    assert all(g >= 9.9 for g in gaps)  # at most one urgent view in 10 s (the runtime's pace)
    assert all(e.who == "me" and e.use == "boil-over" for e in w.sink.events)


async def test_every_view_of_a_session_shows_the_extra_warning_words_from_the_first() -> None:
    w = await _watch(P.foaming(rise_s=30.0), seconds=40.0)
    views = [e for e in w.sink.events if e.tally is None]
    assert views and all(EXTRA_WARNING in _texts(e.view) for e in views)


@pytest.mark.parametrize("kind", ["steam", "rolling", "stir", "lid", "hand"])
async def test_steam_a_rolling_boil_stirring_the_lid_and_a_hand_never_warn(kind: str) -> None:
    scene = K.scenes().pot(4, kind=kind)
    pot = P.Pot(kind, scene.frame, dict(scene.regions), None, 90.0)
    w = await _watch(pot)
    assert _warned_at(w) == [], kind


async def test_the_first_20_seconds_are_the_baseline_and_never_warn() -> None:
    w = await _watch(P.foaming(rise_s=8.0, start_s=1.0), seconds=19.0)
    assert _warned_at(w) == []
    assert any(B.BASELINE in _texts(e.view) for e in w.sink.events)


async def test_with_the_lid_on_it_says_so_and_warns_nothing_while_it_is_on() -> None:
    scene = K.scenes().pot(4, kind="lid")
    pot = P.Pot("lid", scene.frame, dict(scene.regions), None, 45.0)
    w = await _watch(pot, lid=P.lid_frame(4))
    said = [e for e in w.sink.events if any(x.get("why") == LID_ON for x in e.view)]
    assert said and _warned_at(w) == []
    assert all(EXTRA_WARNING in _texts(e.view) for e in said)


async def test_its_tally_fits_the_model_and_keeps_no_region_or_picture() -> None:
    pot = P.foaming(rise_s=15.0)
    w = await _watch(pot)
    w.rt.apply(K.coach(2))  # he stops the watch: its tally goes up
    await H.run_for(w, pot.seconds + 2)
    tallies = [e for e in w.sink.events if e.tally is not None]
    assert len(tallies) == 1
    t = tallies[0].tally
    assert parse_tally("boil-over", t) is not None
    assert t["warnings"] == 1 and t["dismissed"] == 0 and 0.5 <= t["minutes"] <= 2.0
    wire = "\n".join(e.model_dump_json() for e in w.sink.events)
    for word in ('"box"', '"x"', '"regions"', '"shares"', '"hist"', '"f1"', '"rim"'):
        assert word not in wire
    assert w.rt.refused == 0


# ---- the rule on made-up numbers -----------------------------------------------------------------
SETUP = {"session": {"use": "boil-over", "slot": 1}, "slot": H.pot_setup(
    {"rim": K.scenes().RIM, "pot": K.scenes().POT}).for_part(K.part("boil-over"))}  # fmt: skip


def _r(at: int, rises: list[float], *, base: float = 50.0, white: float = 0.3, change: float = 0.0,
       strength: float = 10.0, rim_l: float = 50.0) -> dict[str, Any]:  # fmt: skip
    regions: dict[str, Any] = {f"f{i + 1}": {"l": base + r, "a": 0.0, "b": 0.0, "spread": 20.0}
                               for i, r in enumerate(rises)}  # fmt: skip
    shares = [0.0] * 13
    shares[10] = white
    regions |= {"rim": {"shares": shares}, "rimm": {"change": change},
                "rime": {"strength": strength, "hist": [0.125] * 8},
                "rimc": {"l": rim_l, "a": 0.0, "b": 0.0, "spread": 20.0}}  # fmt: skip
    return {"task": "measure", "at": at, "who": "me", "data": {"regions": regions},
            "setup": SETUP}  # fmt: skip


def _feed(rule: Any, rows: list[tuple[int, list[float]]], state: Any = None, **kw: Any) -> Any:
    for at, rises in rows:
        for _ in range(2):  # two looks a second
            state = rule.on_result(_r(at, rises, **kw), state)
    return state


CALM = [0.0] * 6


def _up(k: int) -> list[float]:
    return [12.0] * k + [0.0] * (6 - k)


def _summary_line(rule: Any, state: Any) -> list[str]:
    return _texts(rule.summary(state)["view"])


def test_the_foam_line_must_climb_from_the_bottom_and_rise_over_three_looks() -> None:
    rule = B.make()
    s = _feed(rule, [(t, CALM) for t in range(0, 21)])
    assert BOIL_OVER not in _summary_line(rule, s)
    s = _feed(rule, [(21, _up(1)), (22, _up(2)), (23, _up(3)), (24, _up(4))], s)
    assert BOIL_OVER in _summary_line(rule, s) and s.warnings == 1


def test_a_whole_picture_lifted_at_once_steam_or_a_light_is_not_foam() -> None:
    rule = B.make()
    s = _feed(rule, [(t, CALM) for t in range(0, 21)])
    s = _feed(rule, [(21 + n, [6.0 + n] * 6) for n in range(8)], s)  # all brighter together
    s = _feed(rule, [(30 + n, [4.0, 6.0, 9.0, 12.0, 15.0, 18.0]) for n in range(8)], s)  # haze
    assert BOIL_OVER not in _summary_line(rule, s) and s.warnings == 0


def test_a_jump_of_half_the_band_in_one_look_is_a_changed_scene_and_takes_a_new_baseline() -> None:
    rule = B.make()
    s = _feed(rule, [(t, CALM) for t in range(0, 21)])
    s = rule.on_result(_r(21, [20.0, 18.0, 15.0, 10.0, 0.0, -10.0]), s)  # the lid came off
    assert s.warnings == 0 and B.BASELINE in _summary_line(rule, s)


def test_a_new_warning_comes_only_after_30_seconds_clear() -> None:
    rule = B.make()
    s = _feed(rule, [(t, CALM) for t in range(0, 21)])
    climb = [(21, _up(1)), (22, _up(2)), (23, _up(3)), (24, _up(4)), (25, _up(5))]
    s = _feed(rule, climb, s)
    assert s.warnings == 1
    s = _feed(rule, [(26 + n, CALM) for n in range(20)], s)  # clear for 20 s: still the same one
    s = _feed(rule, [(46 + at - 21, r) for at, r in climb], s)
    assert s.warnings == 1 and BOIL_OVER in _summary_line(rule, s)
    s = _feed(rule, [(60 + n, CALM) for n in range(31)], s)  # 30 s clear
    assert BOIL_OVER not in _summary_line(rule, s)
    s = _feed(rule, [(91 + at - 21, r) for at, r in climb], s)
    assert s.warnings == 2


def test_the_white_share_path_needs_a_rise_motion_and_sharp_edges() -> None:
    rule = B.make()
    s = _feed(rule, [(t, CALM) for t in range(0, 21)])

    def whiter(change: float, strength: float, bottom: int = 1) -> Any:
        out = s
        for n, white in enumerate((0.45, 0.52, 0.60)):
            out = _feed(rule, [(21 + n, _up(bottom))], out, white=white, change=change,
                        strength=strength)  # fmt: skip
        return out

    assert whiter(4.0, 10.0).warnings == 1  # foam: whiter, moving, sharp, from the bottom
    assert whiter(4.0, 4.0).warnings == 0  # steam's soft white
    assert whiter(0.0, 10.0).warnings == 0  # nothing moves
    assert whiter(4.0, 10.0, bottom=0).warnings == 0  # no foam at the bottom of the band


def test_no_numbers_for_the_rim_means_it_cannot_see_the_pot_and_never_guesses() -> None:
    rule = B.make()
    s = _feed(rule, [(t, CALM) for t in range(0, 21)])
    s = rule.on_result({"task": "measure", "at": 22, "data": {"regions": {}}, "setup": SETUP}, s)
    out = rule.summary(s)
    assert {"kind": "paused", "why": NOT_IN_VIEW} in out["view"] and s.warnings == 0


def test_it_asks_only_for_regions_inside_his_rim_box_and_none_without_a_setup() -> None:
    rule = B.make()
    asks = list(rule.measure_asks(None, SETUP))
    assert 0 < len(asks) <= MAX_ASKS and all(isinstance(a, MeasureAsk) and a.ok() for a in asks)
    x, y, w, h = K.scenes().RIM
    for a in asks:
        ax, ay, aw, ah = a.box
        assert x - 1e-9 <= ax and ay >= y - 1e-9 and ax + aw <= x + w + 1e-9
        assert ay + ah <= y + h + 1e-9
    assert list(rule.measure_asks(None, None)) == []
    assert list(rule.measure_asks(None, {"session": {}, "slot": None})) == []


def test_its_view_refreshes_every_4_seconds_so_cooking_steps_keep_room_in_the_minute() -> None:
    assert B.BoilOver.view_every_s == 4.0  # 15 views a minute of the runtime's 20; under 10 s
    assert REGISTRY["boil-over"]().id == "boil-over"


def test_its_words_never_give_a_verdict_and_never_touch_the_stove() -> None:
    words = [BOIL_OVER, EXTRA_WARNING, B.BASELINE, B.WATCHING, B.CALM, B.NOT_SET_UP]
    assert all(verdict_hits(w) == [] for w in words)


# ---- no kitchen module calls a home device (JARVIS never controls the stove) ---------------------
KITCHEN_MODULES = (
    *(SRC / "coach" / "home" / f for f in ("tiffin.py", "latch.py", "prep.py", "boil_over.py",
      "batter.py", "cook_steps.py", "kitchen_words.py", "measure.py", "setups.py")),
    *sorted((SRC / "coach" / "kitchen").glob("*.py")),
)  # fmt: skip
HOME_DEVICE_MODULES = ("jarvis.home.devices", "jarvis.home.tools", "jarvis.home.client",
                       "jarvis.home.link", "jarvis.homebridge", "jarvis.tools")  # fmt: skip
DEVICE_CALLS = frozenset({"call_service", "turn_on", "turn_off", "toggle", "set_state",
                          "HomeCaller", "DeviceService", "HomeTools", "call"})  # fmt: skip


def device_calls(source: str) -> list[str]:
    """What in a module could reach a home device: an import of the device path, or a call of a
    device service by name. Empty: it never controls the stove or anything else at home."""
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom | ast.Import):
            names = [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            names += [a.name for a in node.names]
            if isinstance(node, ast.ImportFrom) and node.module == "jarvis.home.ports":
                names = [a.name for a in node.names if a.name in DEVICE_CALLS]
            found += [n for n in names if n.startswith(HOME_DEVICE_MODULES) or n in DEVICE_CALLS]
        elif isinstance(node, ast.Attribute) and node.attr in DEVICE_CALLS:
            found.append(node.attr)
        elif isinstance(node, ast.Name) and node.id in DEVICE_CALLS:
            found.append(node.id)
    return found


@pytest.mark.parametrize("path", KITCHEN_MODULES, ids=lambda p: p.name)
def test_no_kitchen_module_calls_a_home_device(path: Path) -> None:
    assert path.is_file(), path
    assert device_calls(path.read_text("utf-8")) == [], path.name


def test_the_device_scan_finds_a_rule_that_switches_the_stove() -> None:
    planted = (
        "from jarvis.home.devices import DeviceService\n"
        "async def off(d):\n    await d.call('stove')"
    )
    assert device_calls(planted) != []
    assert device_calls("x.turn_off('switch.stove')") == ["turn_off"]
    assert device_calls(json.dumps({"ok": 1})) == []
