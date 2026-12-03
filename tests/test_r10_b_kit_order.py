# tests/test_r10_b_kit_order.py -- R10 builder B, R9.1 follow-up 1 (docs/plans/r10-care.md v10.0.1
# section 7.4 item 1, owner step 7): the home kit's set-up order and words. The no-cloud check finds
# a camera's login only in bridge.env (`HOMEVISION_RTSP_URL`, `KITCHEN_RTSP_URL`, written by the
# set-up steps) or in a login file nothing writes, so a camera that needs a login can't pass "Check
# a camera" before its set-up step. The order is: run `-KitchenCamera` (or `-HomeCamera`) first,
# then Check a camera until it says Works (the console's word, never "Passed"); the kitchen camera
# still looks only after its pass (ADR-74). The script and the README are read as text.
from __future__ import annotations

import re
from pathlib import Path

from jarvis.homebridge import camcheck

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "deploy" / "home"
SCRIPT = HOME / "setup-windows.ps1"
README = HOME / "README.txt"
KITCHEN_HEAD = "Kitchen camera (optional, R9.1)"


def _ps() -> str:
    return SCRIPT.read_text(encoding="utf-8")


def _kitchen_section() -> str:
    return README.read_text(encoding="utf-8").split(KITCHEN_HEAD, 1)[1].split("\n\n", 1)[0]


def _block(ps: str, start: str) -> str:
    """A function's or an `if` block's text, from its first line to the next blank line."""
    return ps[ps.index(start) :].split("\n\n", 1)[0]


def test_the_script_never_asks_for_a_pass_before_the_set_up_step() -> None:
    ps = _ps()
    assert "Passed" not in ps and "passed Check a camera" not in ps
    step = _block(ps, "function KitchenCameraStep(")
    assert "First run JARVIS -> Camera -> Cameras -> Check a camera" not in step
    update = ps[ps.index("\nif ($Update) {") :]
    asked = update[: update.index("exit 0")]
    assert "only once Check a camera said" not in asked and "KitchenCameraStep" in asked
    home = _block(ps, "\nif ($HomeCamera) {")
    assert "from JARVIS -> Camera -> Cameras -> Check a camera" not in home


def test_the_script_says_set_up_first_then_check_until_it_says_works() -> None:
    ps = _ps()
    header = ps[: ps.index("param(")]
    assert re.search(r"-KitchenCamera\b.*\bfirst\b.*Check a camera", header, re.S) is not None
    step = _block(ps, "function KitchenCameraStep(")
    assert "Check a camera" in step and "Works" in step  # the next step, in the console's word
    kitchen = _block(ps, "\nif ($KitchenCamera) {")
    assert kitchen.index("Check a camera") < kitchen.index("localhost:8098/kitchen")
    assert "Works" in kitchen
    home = _block(ps, "\nif ($HomeCamera) {")
    assert "Check a camera" in home and "Works" in home  # after the set-up step, never before
    assert home.index("setup-wsl.sh home-camera") < home.index("Check a camera")
    update = ps[ps.index("\nif ($Update) {") :]
    assert "Works" in update[: update.index("exit 0")]


def test_the_readme_puts_the_set_up_step_before_check_a_camera() -> None:
    section = _kitchen_section()
    assert "Passed" not in section and "Works" in section
    assert section.index("setup-windows.ps1 -KitchenCamera") < section.index("Check a camera")
    assert "localhost:8098/kitchen" in section  # the spots are still marked last


def test_the_login_words_name_the_set_up_step_not_a_page_that_does_not_exist() -> None:
    words = camcheck.W_LOGIN_NEED
    assert "camera check page" not in words and "type them" not in words
    assert "-KitchenCamera" in words and "-HomeCamera" in words
    assert "user name and password" in words and words.endswith("then check again.")
    assert len(words) <= 300  # the cloud's view takes at most 300 characters (CheckView.missing)
