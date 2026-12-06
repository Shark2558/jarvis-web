# tests/test_v10_0_1_hotfix.py -- v10.0.1, "R10 hotfix 1": the small fixes after R10 went live.
#   1. the home kit is 0.4.1: R10 changed its set-up words, so a 0.4.0 kit is told it is older
#   3. the nebuliser never says its kit is kept only for a person (R10's join gave "Me" a kit)
#   5. the registry's docstring: the nebuliser is the still `measure` path (MASK_LIVE is off)
from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

from jarvis.coach import usecases
from jarvis.coach.care.nebuliser import MASK_LIVE
from jarvis.home import kit
from jarvis.homebridge import config as bridge_config

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"


# ---- 1 · the home kit's version ------------------------------------------------------------------
def test_the_kit_is_0_4_1_so_a_0_4_0_kit_is_told_it_is_older() -> None:
    """R10 changed the kit's set-up words (setup-windows.ps1, README) but left it 0.4.0, so
    Integrations -> Home never said "Your home kit is older than this JARVIS" to a 0.4.0 kit."""
    assert bridge_config.BRIDGE_VERSION == kit.KIT_VERSION == "0.4.1"
    assert kit.outdated("0.4.0") and kit.outdated("0.3.0") and not kit.outdated("0.4.1")
    assert not kit.outdated(None) and not kit.outdated("not a version")


def test_the_kit_zip_carries_its_own_version() -> None:
    zf = zipfile.ZipFile(io.BytesIO(kit.build("https://jarvis.example.app")))
    init = zf.read("JARVIS-Home/bridge-src/jarvis/__init__.py").decode()
    assert '__version__ = "0.4.1"' in init


# ---- 3 · the nebuliser's parts line --------------------------------------------------------------
def test_the_nebuliser_never_says_the_kit_is_kept_only_for_a_person() -> None:
    """R10's join gave "Me" a nebuliser kit (PUT people/me), so "For you, the parts are your ticks:
    the kit's colours are kept only for a person you added." was untrue. With no set-up to read,
    the parts are his ticks, for "Me" and for a person alike."""
    code = (STATIC / "console-coach-care-checks.js").read_text(encoding="utf-8")
    words = code.replace("\\u2019", "\u2019")
    assert "kept only for a person" not in words
    assert "For you, the parts are your ticks" not in words
    nebuliser = words[words.index("function nebuliser(") :]
    ticks = re.search(r"if \(!setUp\) \{(.*?)\n    \}", nebuliser, re.S)
    assert ticks is not None
    line = "The kit\u2019s set-up couldn\u2019t be read just now, so the parts are your ticks."
    assert line in ticks[1]
    assert "for you" not in ticks[1].lower() and "person you added" not in ticks[1]


# ---- 5 · the registry's docstring ---------------------------------------------------------------
def test_the_registry_docstring_says_the_nebuliser_is_still_measure_photos() -> None:
    """The docstring called the nebuliser's mask "a live `pose` look", but its entry is the still
    `measure` path: the live mask check is off (`MASK_LIVE` is False)."""
    entry = usecases.BY_ID["nebuliser"]
    assert (entry.mode, entry.tasks, MASK_LIVE) == ("still", ("measure",), False)
    doc = " ".join((usecases.__doc__ or "").split())
    care = doc[doc.index("R10 I0") :]
    assert "live `pose` look" not in care and "Five are photos" not in care
    assert "All six are photos on his tap (`still`)" in care and "`MASK_LIVE`" in care
