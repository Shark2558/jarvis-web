# tests/test_r8_review_model_pins.py
"""R8 review, must-fix 9: the model pins are empty on this branch (the Workshop pins them from the
pull request's `vision-models` run, ADR-50). Until then every unpinned model is REFUSED, never
loaded: in the browser (the engine's SUMS8 is empty, so the hand and full pose models answer "not
installed" even when their bytes are served), on the server's list (`GET /v1/vision`: hands not
installed, the lite pose model named) and on the home laptop (an empty pin matches no file)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from r8_fakes import FIXTURES, STATIC, run_node

from jarvis.api.console import vision_files
from jarvis.coach.home.engines import POSE_MODELS, pinned
from jarvis.vision import assets

ENGINE = FIXTURES / "engine.mjs"
NOT_INSTALLED = "not installed"
POSE_FULL = "r8-1/pose_landmarker_full.task"


def test_review_the_shipped_r8_pins_are_empty_and_agree() -> None:
    js = (STATIC / "console-vision-r8.js").read_text(encoding="utf-8")
    sums = re.search(r"/\*SUMS8-BEGIN\*/(.*?)/\*SUMS8-END\*/", js, re.S)
    assert sums is not None and json.loads(sums.group(1)) == {}
    manifest = json.loads((STATIC / "vendor" / "vision" / "r8-1" / "MANIFEST.json").read_text())
    assert manifest["files"] == {} and all(
        m["state"] == NOT_INSTALLED for m in manifest["models"].values()
    )
    assert all(not pin.sha256 and pin.size == 0 for pin in POSE_MODELS.values())


def test_review_the_server_says_hands_are_not_installed_until_pinned() -> None:
    served, served8 = vision_files(assets.RELEASE), vision_files(assets.R8_RELEASE)
    assert assets.HAND_MODEL not in served8 and assets.POSE_FULL_MODEL not in served8
    assert assets.installed(served, None, served8)["hands"] is False


def test_review_the_browser_refuses_a_served_hand_model_with_no_pin() -> None:
    got = run_node(ENGINE, "mod.loads", {"sums": {"r8-1/hand_landmarker.task": ""}})
    assert got["out"]["hands"] == {"ran": False, "error": NOT_INSTALLED}
    assert "FAKE hand model" not in [c["model"] for c in got["created"]]  # never made


def test_review_the_browser_never_makes_an_unpinned_full_pose_model() -> None:
    full = {"opts": {"seconds": 1, "model": "full"}, "slow": {"FAKE pose full model": 5}}
    unpinned = run_node(ENGINE, "mod.setupTest", {**full, "sums": {POSE_FULL: ""}})
    assert unpinned["result"]["model"] == "lite"  # served but unpinned: lite, no error
    assert "FAKE pose full model" not in unpinned["created"]
    pinned_ = run_node(ENGINE, "mod.setupTest", full)
    assert pinned_["result"]["model"] == "full"  # the control: with its pin it is used


def test_review_the_laptop_loads_no_model_while_its_pin_is_empty(tmp_path: Path) -> None:
    for pin in POSE_MODELS.values():
        f = tmp_path / pin.name
        f.write_bytes(b"any bytes at all")
        assert pinned(f, pin) is False
