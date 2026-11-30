# tests/test_r8_review_model_pins.py
"""R8 review, must-fix 9: the model pins. The Workshop pinned them on 30 Nov 2026 from the pull
request's `vision-models` run (ADR-50's fallback: two fresh fetches on GitHub's machines agreed),
so the shipped pins are the vendored files' own SHA-256, the same in the browser's SUMS8 block,
both manifests, the home laptop's `POSE_MODELS` and the kit's MODELS.txt. The safety property
stays tested on copies with a blank or a wrong pin: every unpinned or mismatching model is
REFUSED, never loaded: in the browser (an empty SUMS8 entry answers "not installed" even when the
bytes are served), on the server's list (`GET /v1/vision`: a file that doesn't match its pin isn't
served, so hands are not installed) and on the home laptop (an empty or wrong pin matches no
file)."""

from __future__ import annotations

import dataclasses
import json
import re
import shutil
from pathlib import Path

import pytest
from r8_fakes import FIXTURES, ROOT, STATIC, run_node

from jarvis.api import console
from jarvis.api.console import vision_files
from jarvis.coach.home.engines import POSE_MODELS, pinned
from jarvis.vision import assets

ENGINE = FIXTURES / "engine.mjs"
NOT_INSTALLED = "not installed"
POSE_FULL = "r8-1/pose_landmarker_full.task"
WHERE = {"lite": assets.RELEASE, "full": assets.R8_RELEASE}  # the laptop's pins, by release


def _sums8() -> dict[str, str]:
    js = (STATIC / "console-vision-r8.js").read_text(encoding="utf-8")
    sums = re.search(r"/\*SUMS8-BEGIN\*/(.*?)/\*SUMS8-END\*/", js, re.S)
    assert sums is not None
    found = json.loads(sums.group(1))
    assert isinstance(found, dict)
    return found


def test_review_the_shipped_r8_pins_are_the_files_own_and_agree_everywhere() -> None:
    sums = _sums8()
    assert set(sums) == {f"r7-1/{assets.POSE_MODEL}", f"r8-1/{assets.HAND_MODEL}", POSE_FULL}
    for key, digest in sums.items():
        release, name = key.split("/")
        doc = json.loads((assets.FOLDER / release / "MANIFEST.json").read_text(encoding="utf-8"))
        assert doc["files"][name]["sha256"] == digest and name not in doc["models"], key
        assert vision_files(release).get(name) == "application/octet-stream", key  # served
    listed = (ROOT / "deploy" / "home" / "models" / "MODELS.txt").read_text(encoding="utf-8")
    for kind, pin in POSE_MODELS.items():
        assert sums[f"{WHERE[kind]}/{pin.name}"] == pin.sha256, kind
        assert re.search(rf"^{pin.sha256}\s+{pin.size}\s+Apache-2.0\s+{pin.name}\s", listed, re.M)
        assert pinned(assets.FOLDER / WHERE[kind] / pin.name, pin) is True, kind


def test_review_the_server_says_hands_are_installed_only_while_pinned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    served, served8 = vision_files(assets.RELEASE), vision_files(assets.R8_RELEASE)
    assert assets.installed(served, None, served8)["hands"] is True  # the shipped pin
    for pin in ("", "0" * 64):  # a blank pin, then a wrong one: the bytes stay, the pin doesn't fit
        folder = tmp_path / (pin[:1] or "blank")
        shutil.copytree(assets.FOLDER, folder)
        path = folder / assets.R8_RELEASE / "MANIFEST.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["files"][assets.HAND_MODEL]["sha256"] = pin
        path.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
        monkeypatch.setattr(console, "_VISION", folder)
        vision_files.cache_clear()
        try:
            served8 = vision_files(assets.R8_RELEASE)
            assert assets.HAND_MODEL not in served8 and assets.POSE_FULL_MODEL in served8
            assert assets.installed(served, None, served8)["hands"] is False
            assert assets.why("hands", served, None, served8) == NOT_INSTALLED
        finally:
            vision_files.cache_clear()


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


def test_review_the_laptop_loads_no_model_whose_pin_is_empty_or_wrong(tmp_path: Path) -> None:
    for kind, pin in POSE_MODELS.items():
        real = assets.FOLDER / WHERE[kind] / pin.name  # the reviewed bytes themselves
        blank = dataclasses.replace(pin, sha256="", size=0)
        wrong = dataclasses.replace(pin, sha256="0" * 64)
        assert pinned(real, blank) is False and pinned(real, wrong) is False, kind
        assert pinned(real, pin) is True, kind  # the control: the shipped pin fits them
        other = tmp_path / pin.name
        other.write_bytes(b"any bytes at all")
        assert pinned(other, pin) is False and pinned(other, blank) is False, kind
