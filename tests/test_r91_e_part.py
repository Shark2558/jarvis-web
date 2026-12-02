# tests/test_r91_e_part.py -- R9.1 builder E (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.7, 4.9, 6; D7, D8,
# D10, D15; seams S12, S13): Camera -> Kitchen -> Kitchen camera (console-coach-kitchen-camera.js) in Node, on a fake
# browser voice: the boil-over banner's line is said through console-voice-safety.js even with Voice off, again every
# 20 s while it lasts and at most 3 times; the 10 s lost-pot watchdog; Dismiss quiets one warning, a new one speaks;
# nothing is named from the laptop (his list and recipe name every place; a laptop line shows only when it is a fixed
# kitchen word, the same list as kitchen_words.py); the local phrases ("next" alone only after "Jarvis"), each opening
# the section first; and the static rules (ASCII, under 800 lines, no pixel API, no network but the allow-list, the
# console's tokens only). The screens themselves: tests/browser/test_r91_kitchen_camera.py.
# ruff: noqa: E501 -- JavaScript lines quoted word for word
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
from r7_jsguard import tokens

from jarvis.api.console import APP_ASSETS
from jarvis.coach.home import kitchen_words as K
from jarvis.meals import words as kitchen
from jarvis.voice.commands import R91_PHRASES

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
PART = STATIC / "console-coach-kitchen-camera.js"
CSS = STATIC / "console-kitchen-camera.css"
PANE = STATIC / "console-coach-kitchen.js"
HELPERS = STATIC / "console-helpers-kitchen.js"
T0 = 1_764_640_000.0  # 2 Dec 2026, a morning (made up)

# the harness: a fake browser voice, a fake document and phrase registry, the part imported, one scenario run
HARNESS = r"""
const [path, scenario, arg] = JSON.parse(process.argv[1]);
const said = [], events = [], registered = {};
const phrases = arg && arg.phrases ? arg.phrases : {};
globalThis.CustomEvent = class { constructor(type, o) { this.type = type; this.detail = o && o.detail; } };
globalThis.document = { addEventListener() {}, dispatchEvent(e) { events.push(e.type); return true; } };
globalThis.window = {
  speechSynthesis: { cancel() {}, speak(u) { said.push(u.text); } },
  SpeechSynthesisUtterance: class { constructor(t) { this.text = t; } },
  addEventListener() {},
  JarvisDeck: { open(id) { events.push('open:' + id); } },
  JarvisVoiceCommands: { register(id, spec) { registered[id] = spec; return () => {}; },
    exact(id) { const s = new Set(phrases[id] || []); return (norm) => (s.has(norm) ? {} : null); },
    addressed(raw) { return /^\s*jarvis\b/i.test(String(raw)); } },
};
const mod = await import(path);
let out = null;
const step = (g, t, running, at, urgent) => g.step(t, { running, at, urgent });
if (scenario === 'words') out = { words: [...mod.LAPTOP_WORDS], shown: arg.lines.map((l) => mod.shown(l)) };
else if (scenario === 'repeats') { // a warning that lasts 70 s: said at once, at +20 and +40, never a 4th time
  mod.setVoice(false);
  const g = mod.guard(mod.speak), log = [];
  for (let t = 0; t <= 80; t += 1) { const urgent = t >= 2 && t <= 72; const s = step(g, T0 + t, true, T0 + Math.floor(t / 2) * 2, urgent);
    if (said.length > log.length) log.push([t, said[said.length - 1], !!s.banner]); }
  out = { log, said, banner: g.state().banner !== null, count: g.state().count };
} else if (scenario === 'watchdog') { // views every 2 s until t=6, then none: the lost line after 10 s, at most 3 times
  mod.setVoice(false);
  const g = mod.guard(mod.speak), lost = [];
  for (let t = 0; t <= 90; t += 1) { const at = t <= 6 ? T0 + Math.floor(t / 2) * 2 : T0 + 6; const s = step(g, T0 + t, true, at, false); lost.push(s.lost); }
  const back = step(g, T0 + 91, true, T0 + 91, false);
  out = { said, firstLost: lost.indexOf(true), back: back.lost };
} else if (scenario === 'start') { // no view at all after a watch starts: the grace, then the lost line
  mod.setVoice(false);
  const g = mod.guard(mod.speak), lost = [];
  for (let t = 0; t <= 25; t += 1) lost.push(step(g, T0 + t, true, null, false).lost);
  out = { firstLost: lost.indexOf(true), said };
} else if (scenario === 'dismiss') {
  mod.setVoice(false);
  const g = mod.guard(mod.speak);
  step(g, T0, true, T0, true);
  const shownFirst = g.state().banner !== null;
  g.dismiss();
  for (let t = 1; t <= 45; t += 1) step(g, T0 + t, true, T0 + t, true);
  const quiet = [...said];
  for (let t = 46; t <= 50; t += 1) step(g, T0 + t, true, T0 + t, false); // calm again
  const s = step(g, T0 + 51, true, T0 + 51, true); // a new warning
  out = { shownFirst, quiet, after: said, banner: s.banner, count: s.count };
} else if (scenario === 'voice') { // a tip follows Voice; the safety lines don't
  mod.setVoice(false); const off = arg.lines.map((l) => mod.speak(l));
  mod.setVoice(true); const on = arg.lines.map((l) => mod.speak(l));
  out = { off, on, said };
} else if (scenario === 'steps') { // each case: [the screen's step, the laptop's step now, its step in the last view or null]
  out = arg.cases.map(([cur, now, before]) => mod.stepAfter(cur, now, before));
} else if (scenario === 'ours') out = arg.cases.map(([at, started]) => mod.ofThisSession(at, started === null ? null : { started }));
else if (scenario === 'recipe') out = arg.rows.map((r) => mod.recipeOf(r));
else if (scenario === 'visual') out = arg.cases.map(([cam, tag]) => mod.visualFor(cam, tag));
else if (scenario === 'looking') { // R9.1 review: the Camera panel's header hears when the kitchen camera looks
  const seen = []; globalThis.document.dispatchEvent = (e) => { seen.push([e.type, e.detail && e.detail.looking]); return true; };
  arg.calls.forEach((on) => mod.tellLooking(on)); out = seen;
}
else if (scenario === 'names') out = arg.ids.map((id) => mod.nameOf(id, arg.ctx));
else if (scenario === 'items') out = mod.items(arg.view);
else if (scenario === 'rows') {
  const ctxOf = (c) => Object.assign({ sess: {}, view: {}, sets: [], lists: [], held: {}, tally: {}, ticks: new Set(), step: 0, recipe: null, cook: null, plan: null, alarm: null },
    c, { ctxOf: () => ({ list: (c.lists || [])[0], recipe: c.recipe || null, plan: c.plan || null }) });
  out = arg.cases.map(([id, c]) => mod.rowOf(id, ctxOf(c)));
} else if (scenario === 'phrases') {
  const r = (id, norm, raw) => { const sp = registered[id]; return sp ? sp.match(norm, raw) : 'missing'; };
  const runs = {};
  for (const id of ['kitchen.tiffin', 'kitchen.watch', 'kitchen.next']) { events.length = 0; const got = await registered[id].run({}, { state: 'listening' }); runs[id] = { say: got.say, events: [...events] }; }
  out = { ids: Object.keys(registered).sort(), nextAlone: r('kitchen.next', 'next', 'next'), nextNamed: r('kitchen.next', 'next', 'Jarvis, next'),
    nextStep: r('kitchen.next', 'next step', 'next step'), tiffin: r('kitchen.tiffin', 'check the tiffin', 'check the tiffin'), runs };
}
process.stdout.write(JSON.stringify(out));
"""


def node(scenario: str, **arg: Any) -> Any:
    exe = shutil.which("node")
    if exe is None:
        pytest.skip("node is not installed")
    done = subprocess.run(
        [
            exe,
            "--input-type=module",
            "-e",
            f"const T0 = {T0};\n" + HARNESS,
            json.dumps([PART.as_uri(), scenario, arg]),
        ],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    return json.loads(done.stdout)


def _code(path: Path) -> str:
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", path.read_text("utf-8"), flags=re.S)


def _strings(path: Path) -> list[str]:
    return [t.text for t in tokens(path.read_text("utf-8")) if t.kind in ("str", "tmpl")]


# ---- R9.1 review (row 4): the Camera panel's header says "Kitchen camera on" while it looks ------------------------
def test_the_section_tells_the_panel_when_the_kitchen_camera_starts_and_stops_looking() -> None:
    got = node("looking", calls=[True, True, False, False, True])
    assert got == [
        ["jarvis:kitchen-looking", True],
        ["jarvis:kitchen-looking", False],
        ["jarvis:kitchen-looking", True],
    ]


# ---- R9.1 I1: the laptop's refresh never undoes his "Jarvis, next" --------------------------------------------------
def test_the_screen_moves_to_the_laptops_step_only_forward_and_only_when_it_rose() -> None:
    cases = [
        [0, 1, None],  # the first view, step 1 of n: the screen is there already
        [2, 2, 2],  # he said "Jarvis, next" twice; the laptop's refresh still says 2: stays
        [2, 1, 1],  # the same, step 1 on the laptop: stays
        [0, 2, 1],  # the camera saw step 1 done: the screen moves to step 2
        [3, 3, 2],  # the camera saw step 2 done, but he is ahead already: stays on 4
        [1, 3, 3],  # he went back a step; the laptop's view is the same as before: stays
        [0, 4, None],  # the screen opened mid-recipe: it catches up, forward
    ]
    assert node("steps", cases=cases) == [None, None, None, 1, None, None, 3]


def test_cooking_steps_say_watching_only_when_the_gate_passed_and_a_step_is_seen() -> None:
    on, off = {"visual": True}, {"visual": False}
    tagged = {"recipe": "upma0001", "events": ["none", "added", "stirring"]}
    voice = {"recipe": "upma0001", "events": ["none", "none"]}
    cases = [[on, tagged], [on, voice], [on, None], [off, tagged], [None, tagged]]
    assert node("visual", cases=cases) == [True, False, False, False, False]


def test_his_recipe_from_helpers_kitchen_gives_the_ingredient_names_the_screen_reads() -> None:
    rows = [
        {
            "id": "upma0001",
            "title": "Upma",
            "ingredients": 2,
            "names": ["Rava", "Onion"],
            "steps": ["Heat", "Add"],
        },
        {"id": "dosa0001", "title": "Dosa", "ingredients": [{"name": "Batter"}], "steps": ["Pour"]},
        {"id": "idli0001", "title": "Idli", "ingredients": 3},
    ]
    got = node("recipe", rows=rows)
    assert [[i["name"] for i in r["ingredients"]] for r in got] == [
        ["Rava", "Onion"],
        ["Batter"],
        [],
    ]
    assert [r["steps"] for r in got] == [["Heat", "Add"], ["Pour"], []]


def test_a_view_from_the_session_before_this_one_is_never_shown_as_this_ones() -> None:
    # HomeLive keeps a coach's newest view for 2 minutes: a batter started again at once must not
    # draw the last session's rise as its first point (the smoke run's chart)
    cases = [[T0 + 10, T0], [T0 - 2, T0], [T0 - 30, T0], [T0 + 10, None]]
    assert node("ours", cases=cases) == [True, True, False, False]  # no session: none is its


# ---- D7: the warning is said through the safety helper even with Voice off, every 20 s, at most 3 times ---------------
def test_the_banners_line_is_said_with_voice_off_at_once_then_every_20_s_at_most_3_times() -> None:
    got = node("repeats")
    assert got["said"] == [K.BOIL_OVER] * 3
    assert [t for t, _, _ in got["log"]] == [
        2,
        22,
        42,
    ]  # at once, +20 s, +40 s; never a 4th (it lasts to 72 s)
    assert all(banner for _, _, banner in got["log"])
    assert got["banner"] is True and got["count"] == 1  # the banner never closes by itself


def test_dismiss_quiets_this_warning_and_a_new_warning_speaks_again() -> None:
    got = node("dismiss")
    assert got["shownFirst"] is True and got["quiet"] == [K.BOIL_OVER]  # no repeat after Dismiss
    assert (
        got["after"] == [K.BOIL_OVER, K.BOIL_OVER]
        and got["banner"] is not None
        and got["count"] == 2
    )


# ---- D8: the watchdog ---------------------------------------------------------------------------------------------------
def test_no_new_boil_over_view_for_10_s_says_the_lost_pot_line_at_most_3_times() -> None:
    got = node("watchdog")
    assert got["firstLost"] == 17  # the last new view came at 6 s: more than 10 s later
    assert got["said"] == [K.LOST_POT] * 3 and got["back"] is False


def test_a_watch_that_never_sees_a_view_says_so_after_its_start_grace() -> None:
    got = node("start")
    assert got["firstLost"] == 21 and got["said"] == [
        K.LOST_POT
    ]  # 10 s to open the stream, then 10 s


def test_voice_off_mutes_a_tip_but_never_a_safety_line() -> None:
    lines = [K.BOIL_OVER, K.LID_ON, K.LOST_POT, K.BATTER_DOUBLED, "Add the carrot and beans."]
    got = node("voice", lines=lines)
    assert got["off"] == [True, False, True, False, False] and got["on"] == [True] * 5
    assert got["said"][:2] == [K.BOIL_OVER, K.LOST_POT]
    code = _code(PART)
    assert "import { speak as sayLine } from './console-voice-safety.js';" in code
    assert "SpeechSynthesisUtterance" not in code and code.count("sayLine(") == 1  # the one speak()


# ---- nothing named from the laptop -------------------------------------------------------------------------------------
def test_the_laptops_fixed_lines_are_kitchen_words_py_word_for_word() -> None:
    planted = [
        "Dal",
        "Your dal is ready.",
        "Please look at compartment 9.",
        "Please look at compartment 2. Now.",
    ]
    fixed = [
        K.LOOK_AT_COMPARTMENT.format(n=2),
        K.LOOKS_EMPTY.format(n=8),
        K.LOOK_AT_CLIP.format(n=3),
        K.NOT_IN_VIEW,
        K.TOO_SMALL,
    ]
    got = node("words", lines=fixed + planted)
    assert sorted(got["words"]) == sorted(K.KITCHEN_WORDS)
    assert got["shown"] == [True] * len(fixed) + [False] * len(planted)


def test_every_place_is_named_from_his_list_or_recipe_never_by_the_laptop() -> None:
    ctx = {"list": {"items": [{"name": "Curd", "compartment": 4}, {"name": "Spoon", "beside": 1}]},
           "recipe": {"ingredients": [{"name": "Rava"}, {"name": "Onion"}, {"name": "Mustard seeds"}]}, "plan": {"spots": [1, 2, 0]}}  # fmt: skip
    got = node("names", ids=["c4", "c2", "b1", "b3", "k3", "s2", "s5", "i3", "x1", "c9"], ctx=ctx)
    assert got == [
        "Curd",
        "Compartment 2",
        "Spoon",
        "Beside spot 3",
        "Clip 3",
        "Onion",
        "Bowl 5",
        "Mustard seeds",
        "",
        "",
    ]
    view = [{"kind": "checklist", "item": "c4", "state": "warn", "text": "Dal"}, {"kind": "checklist", "item": "Curd", "state": "ok"},
            {"kind": "checklist", "item": "k2", "state": "open"}, {"kind": "line", "text": "Dal"}]  # fmt: skip
    assert node("items", view=view) == [
        {"id": "c4", "state": "warn"},
        {"id": "k2", "state": "wait"},
    ]


# ---- the coaches' rows (the mockup's words) ---------------------------------------------------------------------------
CAM = {"on": True, "passed": True, "coach": True, "seen_at": T0}
SETS = [{"kind": "box", "slot": 1, "parts": 4, "beside": 1, "clips": 4}, {"kind": "prep", "slot": 1, "parts": 6},
        {"kind": "pot", "slot": 1}, {"kind": "jar", "slot": 1}]  # fmt: skip
LIST = {"n": 1, "box": 1, "label": "School tiffin", "items": [{"name": "Rice", "compartment": 1}, {"name": "Dal", "compartment": 2},
        {"name": "Cabbage thoran", "compartment": 3}, {"name": "Curd", "compartment": 4}, {"name": "Spoon", "beside": 1}]}  # fmt: skip


def test_the_rows_say_the_approved_mockups_words() -> None:
    ready = {"cam": CAM, "sets": SETS, "lists": [LIST]}
    tiffin_view = [
        {"kind": "checklist", "item": f"c{n}", "state": "warn" if n == 4 else "ok"}
        for n in (1, 2, 3, 4)
    ]
    cases = [
        ["tiffin", {}],
        ["tiffin", ready],
        ["latch", ready],
        ["prep", ready],
        ["boil-over", ready],
        ["cook-steps", ready],
        ["tiffin", {"cam": dict(CAM, passed=False), "sets": SETS, "lists": [LIST]}],
        ["batter", {"cam": CAM, "sets": SETS[:1], "lists": [LIST]}],
        ["tiffin", {"cam": CAM, "sets": SETS, "lists": []}],
        [
            "boil-over",
            dict(
                ready,
                sess={
                    "boil-over": {"use": "boil-over", "slot": 1, "started": T0, "until": T0 + 7200}
                },
            ),
        ],
        ["tiffin", dict(ready, held={"tiffin": {"at": T0, "view": tiffin_view}})],
    ]
    got = node("rows", cases=cases)
    assert got[0] == ["", "Waits", "Checks the packed tiffin against your packing list", ""]
    assert got[1] == ["", "Ready", "Box 1 · your list “School tiffin”: 5 things", "Check"]
    assert got[2] == ["", "Ready", "Box 1 · 4 clips marked", "Check"]
    assert got[3] == ["", "Ready", "Pick a saved recipe; 6 prep bowls marked", "Start"]
    assert got[4] == ["", "Ready", "Pot 1’s rim marked · watches for up to 2 hours", "Start"]
    assert got[5] == ["", "Voice-guided", "Runs with Boil-over watch on the same pot", "Start"]
    assert got[6] == [
        "amber",
        "Not checked",
        K.NOT_PASSED,
        "",
    ]  # D4: no Start before the no-cloud check
    assert got[7] == ["", "Not set up", "Mark a batter jar on the home laptop first", ""]
    assert got[8][:2] == ["", "No list"] and got[8][3] == ""
    assert (
        got[9][:2] == ["ok", "Calm"]
        and got[9][2].startswith("Pot 1 · running until ")
        and got[9][3] == "Stop"
    )
    assert got[10][:2] == ["amber", "Missing 1"] and got[10][2].endswith(
        " · compartment 4, curd, looks empty"
    )


# ---- the local phrases: each opens the section first; "next" alone only after "Jarvis" ----------------------------------
def test_the_phrases_open_the_section_first_and_next_alone_needs_the_name() -> None:
    got = node("phrases", phrases={k: list(v) for k, v in R91_PHRASES.items()})
    assert got["ids"] == sorted(R91_PHRASES)
    assert (
        got["nextAlone"] is None
        and got["nextNamed"] == {}
        and got["nextStep"] == {}
        and got["tiffin"] == {}
    )
    for run in got["runs"].values():
        assert run["events"][:2] == [
            "open:camera",
            "jarvis:kitchen-camera",
        ]  # the section shows before anything is done
    assert got["runs"]["kitchen.tiffin"]["say"] == "Checking the tiffin now, Sir."
    assert K.EXTRA_WARNING in got["runs"]["kitchen.watch"]["say"]
    assert got["runs"]["kitchen.next"]["say"] == "No cooking steps are running."


# ---- the static rules ---------------------------------------------------------------------------------------------------
def test_the_part_and_its_stylesheet_are_served_ascii_small_and_take_no_picture() -> None:
    for path in (PART, CSS):
        text = path.read_text("utf-8")
        assert text.isascii() and len(text.splitlines()) <= 800, path.name
        assert APP_ASSETS[path.name] in ("application/javascript", "text/css")
    code, raw = _code(PART), PART.read_text("utf-8")
    for never in ("JarvisVision", "JarvisCamera", "getImageData", "drawImage", "innerHTML"):
        assert never not in raw, never  # the kitchen camera is read on the laptop, never here
    for never in ("toBlob", "createImageBitmap", "captureStream", "createObjectURL", "new Blob", "FileReader", "fetch(", "XMLHttpRequest",
                  "sendBeacon", "WebSocket", "localStorage", "sessionStorage", "indexedDB", "outerHTML", "insertAdjacentHTML", "eval(", "console.log"):  # fmt: skip
        assert never not in code, never
    assert not re.search(
        r"(?:mk|createElement(?:NS)?)\((?:NS, )?'(?:img|canvas|video|picture|image|object|embed|iframe)'",
        code,
    )  # nothing that holds a picture
    asks = re.search(r"const ASKS = (/.*?/);", code)
    assert asks is not None
    paths = [s for s in _strings(PART) if s.startswith("/v1/")]
    assert set(paths) == {
        "/v1/kitchen/camera",
        "/v1/helpers/kitchen",
        "/v1/coach/results?days=1",
        "/v1/camera/spots",
    }


def test_the_stylesheet_uses_only_the_consoles_tokens() -> None:
    css = re.sub(r"/\*.*?\*/", "", CSS.read_text("utf-8"), flags=re.S)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b", css)  # no colour of its own
    assert not re.search(r"rgba?\(|hsla?\(", css)
    for font in re.findall(r"font(?:-family)?:([^;}]*)", css):
        assert "var(--" in font or not re.search(r"[a-z]{4,}", font.replace("var(", "")), font


def test_every_string_passes_the_kitchen_scan_and_never_gives_a_verdict() -> None:
    helpers = HELPERS.read_text("utf-8")
    mine = helpers[helpers.index("// ---- R9.1 E:") : helpers.index("  function draw(v) {")]
    said = _strings(PART) + [t.text for t in tokens(mine) if t.kind in ("str", "tmpl")]
    bad = [
        (s, kitchen.kitchen_hits(s) + K.verdict_hits(s))
        for s in said
        if kitchen.kitchen_hits(s) or K.verdict_hits(s)
    ]
    assert len(said) > 100 and bad == []


# ---- D15 and the pane's two-way choice -----------------------------------------------------------------------------------
def test_d15_no_kitchen_file_builds_a_chip_colour_as_a_class() -> None:
    old = re.compile(r"'vt-chip'\s*\+\s*\(kind \? ' ' \+ kind")
    for name in (
        "console-coach-kitchen.js",
        "console-coach-kitchen-meal.js",
        "console-coach-kitchen-measure.js",
        "console-helpers-kitchen.js",
        PART.name,
    ):
        assert not old.search((STATIC / name).read_text("utf-8")), name
    assert "if (kind) c.dataset.status = kind;" in PANE.read_text("utf-8")


def test_the_kitchen_pane_opens_on_the_kitchen_camera_and_photo_coaches_is_r9s_pane() -> None:
    pane = _code(PANE)
    assert "[['camera', 'Kitchen camera'], ['photos', 'Photo coaches']]" in pane
    assert "view('camera');\n}" in pane  # the first view
    assert "view('photos', true); // R9.1 E: a meal is a photo coach" in PANE.read_text("utf-8")
    assert "CAMERA().then((m) =>" in pane and "m.mount(S.el.cam, K)" in pane
    assert "document.dispatchEvent(new CustomEvent('jarvis:kitchen-photos'));" in HELPERS.read_text(
        "utf-8"
    )
