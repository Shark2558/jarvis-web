# tests/test_v10_0_1_hotfix.py -- v10.0.1, "R10 hotfix 1": the small fixes after R10 went live.
#   1. the home kit is 0.4.1: R10 changed its set-up words, so a 0.4.0 kit is told it is older
from __future__ import annotations

import io
import zipfile

from jarvis.home import kit
from jarvis.homebridge import config as bridge_config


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
