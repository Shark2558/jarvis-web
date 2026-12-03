# tests/test_r9_console_seams.py -- R9 I0 seams (docs/plans/r9-kitchen.md v9.0.1 section 7.1), the
# console's half: S2 the port core's still() (only the named use cases, once; through the REAL
# core in Node, tests/fixtures/r9/still.mjs) and CHECKS.measure equal to the server's MeasureData;
# S3 the measure body (C's, built: I1 narrowed I0's stub checks); S11 Camera -> Kitchen (a mode,
# a pixel pane), ?do=kitchen, every R9 console file served and loaded by code, the use cases
# registering their registry ids and tasks (built by A-D), the guards on each; R9's files' house
# rules. The server's half is tests/test_r9_seams.py.
from __future__ import annotations

import re
from typing import Any

import pytest
from r7_fakes_b import COACH_PANES, PURE_MODULES, pure_problems, use_case_modules, use_case_problems
from r9_fakes import FIXTURES, STATIC, run_node

from jarvis.api.console import APP_ASSETS
from jarvis.api.console_r9_assets import R9_ASSETS
from jarvis.coach.usecases import BY_ID, KITCHEN_USES
from jarvis.vision.results import MEASURE_BANDS, parse_result

STILL = FIXTURES / "still.mjs"
R9_USES = [u for u in KITCHEN_USES if BY_ID[u].release == "R9"]
CODED = [u for u in R9_USES if BY_ID[u].tasks]  # every R9 coach but the seal's guided test
PANE = "console-coach-kitchen.js"


def _read(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def _still(**o: Any) -> dict[str, Any]:
    out: dict[str, Any] = run_node(STILL, "mod.scenario", o)
    return out


# ---- S2 · still(): only the named use cases, once ------------------------------------------------
def test_still_tells_only_the_named_use_cases_once_each_with_the_setup() -> None:
    setup = {"mode": "level", "box": {"x": 0.1, "y": 0.2, "w": 0.5, "h": 0.6}, "rows": [1, 2]}
    out = _still(
        tasks=["fake-a", "fake-b"],
        uses=["named"],
        registered=[{"id": "named", "tasks": ["fake-a", "fake-b"]},
                    {"id": "other", "tasks": ["fake-a"]}],
        setup=setup,
    )  # fmt: skip
    assert "still" in out["api"] and out["errors"] == []
    told = out["told"]
    assert list(told) == ["named"]  # a use case it doesn't name is never told
    assert [t["task"] for t in told["named"]] == ["fake-a", "fake-b"]  # each task once
    assert all(t["setup"] == setup and t["box"] == 1 for t in told["named"])  # setup and its box
    assert out["states"] == {"named": {"n": 2}, "other": {"n": 0}}


def test_still_runs_only_the_tasks_a_use_case_asked_for_and_never_a_live_only_task() -> None:
    out = _still(
        tasks=["fake-a", "fake-c", "fake-live"],
        uses=["one"],
        registered=[{"id": "one", "tasks": ["fake-c", "fake-live"]}],
    )
    assert [t["task"] for t in out["told"]["one"]] == ["fake-c"]


def test_a_task_that_cannot_run_is_said_and_never_told() -> None:
    out = _still(
        tasks=["fake-a", "fake-b"],
        uses=["one"],
        registered=[{"id": "one", "tasks": ["fake-a", "fake-b"]}],
        fail=["fake-a"],
    )
    assert out["errors"] == ["not installed"] and [t["task"] for t in out["told"]["one"]] == [
        "fake-b"
    ]


@pytest.mark.parametrize(
    "o",
    [
        {"tasks": ["fake-a"], "uses": ["nobody"],
         "registered": [{"id": "one", "tasks": ["fake-a"]}]},
        {"tasks": ["no-such-task"], "uses": ["one"], "registered": [{"id": "one", "tasks": ["x"]}]},
        {"tasks": ["fake-a"], "uses": ["one"], "registered": [{"id": "one", "tasks": ["fake-a"]}],
         "photo": False},
    ],
)  # fmt: skip
def test_still_refuses_without_a_task_a_named_use_or_a_photo(o: dict[str, Any]) -> None:
    out = _still(**o)
    assert out["told"] == {} and len(out["errors"]) == 1


def test_still_takes_at_most_four_tasks_and_four_uses() -> None:
    names = [f"use-{c}" for c in "abcdef"]  # a use case's id: letters and hyphens
    out = _still(
        tasks=["fake-a", "fake-b", "fake-c", "fake-d", "fake-e"],
        uses=names,
        registered=[{"id": n, "tasks": ["fake-a", "fake-b", "fake-c", "fake-d", "fake-e"]}
                    for n in names],
    )  # fmt: skip
    assert sorted(out["told"]) == names[:4]
    assert all(len(v) == 4 for v in out["told"].values())


def test_a_use_case_may_not_call_still() -> None:
    use = "JarvisVision.use({ id: 'x', tasks: ['measure'], onResult: (r, s) => s });"
    assert use_case_problems(use) == []
    assert use_case_problems(use + "\nJarvisVision.still(['measure'], p, {uses: ['x']});") != []


SAMPLES: list[dict[str, Any]] = [
    {"shares": [{"band": "yellow", "share": 0.6}, {"band": "dark", "share": 0.1}]},
    {"lab": {"l": 55.0, "a": 10.0, "b": 30.0}},
    {"level": 0.5, "sure": 0.8},
    {"area": 0.25},
    {},
    {"area": 0.2, "level": 0.5, "sure": 0.5},
    {"level": 0.5},
    {"area": 1.5},
    {"shares": [{"band": "gold", "share": 0.2}]},
    {"shares": [{"band": "red", "share": 0.6}, {"band": "red", "share": 0.1}]},
    {"shares": [{"band": "red", "share": 0.6}, {"band": "pink", "share": 0.6}]},
    {"lab": {"l": 50.0, "a": 200.0, "b": 0.0}},
    {"area": 0.2, "box": {"x": 0, "y": 0, "w": 1, "h": 1}},
]


def test_the_engines_measure_check_is_the_servers() -> None:
    js = run_node(STILL, "mod.measureChecks", SAMPLES)
    base = {"task": "measure", "v": 1, "at": 1764570600, "ms": 5, "device": "phone", "ok": True}
    py = [parse_result({**base, "data": d, "quality": {"light": 0.5, "sharp": 0.5}}) is not None
          for d in SAMPLES]  # fmt: skip
    assert js == py and js[:4] == [True] * 4 and not any(js[4:])
    assert tuple(run_node(STILL, "mod.bands")) == MEASURE_BANDS


# ---- S3 · measure's body (builder C; I1: built) -------------------------------------------------
def test_the_measure_body_is_built_and_the_core_loads_it() -> None:
    """I1 (was I0's "not installed" check): C's body names its four modes and refuses a run with
    none named; it loads only with the engine's kit (a bare kit still says "not installed"). Its
    own rules (no camera, no network) are tests/test_r9_c_measure.py's; it stays in ENGINE."""
    from test_r13_seams import ENGINE

    said = run_node(STILL, "mod.stubSays")
    assert said == {"load": "not installed", "run": "No measure was named.",
                    "modes": ["bands", "mean", "level", "area"]}  # fmt: skip
    js = _read("console-vision.js")
    assert "import('./console-vision-r9.js')" in js and "id: 'measure', v: 1, input: 'photo'" in js
    assert "console-vision-r9.js" in ENGINE and "not built yet" not in _read("console-vision-r9.js")


# ---- S11 · Camera -> Kitchen, the deep link, the files -------------------------------------------
def test_the_camera_panel_has_a_kitchen_mode_among_its_pixel_panes() -> None:
    js = _read("console-camera-panel.js")
    # R10 I0 (S7): Care after Kitchen, the eighth tab (4 + 4)
    assert "['workout', 'Workout'], ['kitchen', 'Kitchen'], ['care', 'Care']]" in js
    assert "PIXEL_MODES = ['wardrobe', 'desk', 'workout', 'kitchen', 'care']" in js
    assert len(js.splitlines()) <= 483  # the panel's own guard
    pane = _read(PANE)
    assert "modes.register('kitchen', { mount, stop })" in pane
    assert "document.addEventListener('jarvis:camera-modes', join, { once: true })" in pane


def test_the_kitchen_pane_loads_every_r9_use_case_its_parts_and_its_stylesheet() -> None:
    pane = _read(PANE)
    for use in CODED:
        assert f"'{use}': () => import('./{BY_ID[use].module}')" in pane, use
    assert "import('./console-coach-gasket.js')" in pane  # the seal's pure rule
    for part in ("console-coach-kitchen-meal.js", "console-coach-kitchen-measure.js"):
        assert f"import('./{part}')" in pane, part
    assert "'/static/console-kitchen.css'" in pane
    loader = _read("console-r7.js")
    assert "import('./console-coach-kitchen.js')" in loader and len(loader.splitlines()) <= 99


def test_the_deep_link_opens_the_kitchen_pane_and_never_the_camera() -> None:
    from r7_fakes_a import links_words

    from jarvis.mobile.ports import LAUNCH_WORDS

    assert links_words() == list(LAUNCH_WORDS) and LAUNCH_WORDS[-2:] == ("kitchen", "care")  # R10
    js = _read("console-r7-links.js")
    assert "const PANES = ['desk', 'workout', 'cameras', 'kitchen', 'care'];" in js  # R10 I0 (S7)
    assert "start(" not in js and "JarvisCamera" not in js


def test_every_r9_console_file_is_served_and_exists() -> None:
    assert len(R9_ASSETS) == 17
    for name, kind in R9_ASSETS.items():
        assert APP_ASSETS[name] == kind and (STATIC / name).is_file(), name
    stubs = [n for n in R9_ASSETS if n.endswith(".js")]
    for name in stubs:
        js = _read(name)
        assert js.isascii() and len(js.splitlines()) <= 800, name
        for bad in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "console.log"):
            assert bad not in js, (name, bad)


def test_each_r9_use_case_registers_its_registry_id_and_tasks_and_is_built() -> None:
    """I1 (was I0's "not built yet" check): A-D built every R9 use case, so none says it is not
    built; an empty Result still gives no tally (never a made-up one). E's pane is checked at E."""
    files = [BY_ID[u].module for u in CODED]
    got = run_node(STILL, "mod.registered", files)
    assert [g["id"] for g in got] == CODED
    for g in got:
        use = BY_ID[g["id"]]
        assert tuple(g["tasks"]) == use.tasks and use.module == g["file"], g["id"]
        assert g["tally"] is None and g["view"], g["id"]  # never a made-up tally
        assert {w["kind"] for w in g["view"]} <= {"line", "tip"}, g["id"]
        assert not any("not built yet" in w.get("text", "") for w in g["view"]), g["id"]


def test_the_guards_hold_every_r9_coach_file() -> None:
    modules = {p.name for p in use_case_modules()}
    for use in CODED:
        name = BY_ID[use].module
        assert name in modules and use_case_problems(_read(name)) == [], name
    assert "console-coach-gasket.js" in PURE_MODULES
    assert pure_problems(_read("console-coach-gasket.js")) == []
    for pane in (PANE, "console-coach-kitchen-meal.js", "console-coach-kitchen-measure.js"):
        assert pane in COACH_PANES and pane not in modules, pane
        code = re.sub(r"//[^\n]*", "", _read(pane))
        for bad in ("fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "indexedDB"):
            assert bad not in code, (pane, bad)


def test_the_kitchen_stylesheet_only_places_things() -> None:
    css = re.sub(r"/\*.*?\*/", "", _read("console-kitchen.css"), flags=re.S)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|font-family|box-shadow", css)
    assert len(css.splitlines()) <= 200


# ---- S16 · safety lines spoken even with Voice off (row 400, G58) --------------------------------
VOICE = FIXTURES / "voice.mjs"


def test_only_the_listed_safety_lines_are_spoken_with_voice_off() -> None:
    lines = run_node(VOICE, "mod.lines")
    handstand = _read("console-coach-handstand.js")
    # R9.1 I0 (S12): the handstand's three, then the kitchen camera's two (boil-over, lost pot)
    from jarvis.coach.home.kitchen_words import BOIL_OVER, LOST_POT

    assert lines[3:] == [BOIL_OVER, LOST_POT]
    assert lines and all(f"'{line}'" in handstand for line in lines[:3])  # its own words, exactly
    off = run_node(VOICE, "mod.spoken", ["Ten.", "Hips drifting.", *lines, "come down now."], False)
    assert off == {"said": lines, "answers": [False, False, *[True] * len(lines), False]}
    on = run_node(VOICE, "mod.spoken", ["Ten.", lines[0]], True)
    assert on == {"said": ["Ten.", lines[0]], "answers": [True, True]}  # Voice on: every line
    assert run_node("console-voice-safety.js", "mod.shouldSpeak", "Ten.", False) is False
    assert run_node("console-voice-safety.js", "mod.shouldSpeak", lines[0], False) is True


def test_the_safety_voice_is_a_panes_module_never_a_use_cases() -> None:
    assert "import('./console-voice-safety.js')" in _read(PANE)
    use = "JarvisVision.use({ id: 'x', tasks: ['pose'], onResult: (r, s) => s });"
    sneak = "import { speak } from './console-voice-safety.js';\n" + use
    assert use_case_problems(sneak) != []  # a use case can't speak over Voice off
    js = _read("console-voice-safety.js")
    assert js.isascii() and "fetch(" not in js and "localStorage" not in js
