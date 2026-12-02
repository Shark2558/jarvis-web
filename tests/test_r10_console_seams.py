# tests/test_r10_console_seams.py -- R10 I0 seams S7 and S11 (docs/plans/r10-care.md v10.0.1 4.3,
# 7.1, D1): Camera -> Care, the panel's eighth tab (4 + 4) and a pixel pane among its modes, inside
# the panel's 483 lines; its load line inside console-r7.js's 99; ?do=care (open, never act) in
# LAUNCH_WORDS and the links module; every R10 console file served by R10_ASSETS, ASCII, under 800
# lines; the six use-case stubs register their registry ids and tasks and say they are not built
# (never a made-up tally); the tilt rule is pure; every file holds to its guard.
from __future__ import annotations

from r7_fakes_b import COACH_PANES, PURE_MODULES, pure_problems, use_case_modules, use_case_problems
from r9_fakes import FIXTURES, STATIC, run_node

from jarvis.api.console import APP_ASSETS
from jarvis.api.console_r10_assets import R10_ASSETS
from jarvis.coach.usecases import BY_ID, CARE_USES

STILL = FIXTURES / "still.mjs"  # R9's harness: each module imported with a fake JarvisVision
PANE = "console-coach-care.js"
PARTS = ("console-coach-care-people.js", "console-coach-care-checks.js")
TILT = "console-coach-tilt.js"


def _read(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


# ---- S7 · Camera -> Care, the deep link ----------------------------------------------------------
def test_care_is_the_panels_eighth_tab_and_a_pixel_mode_inside_its_guard() -> None:
    js = _read("console-camera-panel.js")
    assert "['workout', 'Workout'], ['kitchen', 'Kitchen'], ['care', 'Care']];" in js
    assert "MODE_IDS = ['wardrobe', 'desk', 'workout', 'cameras', 'kitchen', 'care']" in js
    assert "PIXEL_MODES = ['wardrobe', 'desk', 'workout', 'kitchen', 'care']" in js
    assert len(js.splitlines()) <= 483  # the panel's own guard
    pane = _read(PANE)
    assert "modes.register('care', { mount, stop })" in pane
    assert "document.addEventListener('jarvis:camera-modes', join, { once: true })" in pane
    loader = _read("console-r7.js")
    assert "['console-coach-care.js', 'Camera, Care', 'camera', () => import(" in loader
    assert len(loader.splitlines()) <= 99


def test_the_deep_link_opens_care_and_never_the_camera() -> None:
    from r7_fakes_a import links_words

    from jarvis.mobile.ports import LAUNCH_WORDS

    assert links_words() == list(LAUNCH_WORDS) and LAUNCH_WORDS[-1] == "care"
    js = _read("console-r7-links.js")
    assert "const PANES = ['desk', 'workout', 'cameras', 'kitchen', 'care'];" in js
    assert "start(" not in js and "JarvisCamera" not in js


# ---- S11 · the files -----------------------------------------------------------------------------
def test_every_r10_console_file_is_served_exists_and_stays_plain() -> None:
    assert len(R10_ASSETS) == 11
    for name, kind in R10_ASSETS.items():
        assert APP_ASSETS[name] == kind and (STATIC / name).is_file(), name
        text = _read(name)
        assert text.isascii() and len(text.splitlines()) <= 800, name
        for bad in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "console.log"):
            assert bad not in text, (name, bad)
    assert "'/static/console-care.css'" in _read(PANE)


def test_the_pane_loads_every_care_use_case_its_parts_and_the_tilt_rule() -> None:
    pane = _read(PANE)
    for use in CARE_USES:
        assert f"'{use}': () => import('./{BY_ID[use].module}')" in pane, use
        assert BY_ID[use].module in R10_ASSETS, use
    for part in (*PARTS, TILT):
        assert f"import('./{part}')" in pane, part
    assert {PANE, *PARTS} <= set(COACH_PANES) and TILT in PURE_MODULES


def test_each_care_use_case_registers_its_registry_id_and_tasks_and_says_not_built() -> None:
    """I0: each stub registers the registry's id and tasks and says it is not built yet; an empty
    Result gives no tally (never a made-up one). A, B and C replace the stubs."""
    files = [BY_ID[u].module for u in CARE_USES]
    got = run_node(STILL, "mod.registered", files)
    assert [g["id"] for g in got] == list(CARE_USES)
    for g in got:
        use = BY_ID[g["id"]]
        assert tuple(g["tasks"]) == use.tasks and use.module == g["file"], g["id"]
        assert g["tally"] is None and [w["kind"] for w in g["view"]] == ["tip"], g["id"]


def test_the_guards_hold_every_r10_coach_file() -> None:
    modules = {p.name for p in use_case_modules()}
    for use in CARE_USES:
        name = BY_ID[use].module
        assert name in modules and use_case_problems(_read(name)) == [], name
    assert pure_problems(_read(TILT)) == []
    tilt = _read(TILT)
    assert "export const SAMPLE_S = 2;" in tilt and "export const STILL_SPREAD = 0.3;" in tilt
    for name in (PANE, *PARTS):
        assert "fetch(" not in _read(name) and "localStorage" not in _read(name), name
