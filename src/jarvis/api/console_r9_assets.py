# src/jarvis/api/console_r9_assets.py
"""R9 I0 (docs/plans/r9-kitchen.md v9.0.1 section 7.1, seam S11): every console file R9 adds, joined
into `jarvis.api.console.APP_ASSETS`, the console's one exact allow-list (each name is a literal:
no route builds a path from request input). Kept here so console.py stays near its size guard. Who
loads each file is pinned by tests/test_r51_console_assets_linked.py."""

from __future__ import annotations

from typing import Final

_JS: Final = "application/javascript"

R9_ASSETS: Final[dict[str, str]] = {
    "console-vision-r9.js": _JS,  # C: measure's body; imported by console-vision.js
    "console-coach-kitchen.js": _JS,  # E: Camera -> Kitchen, a pixel pane; loaded by console-r7.js
    "console-coach-kitchen-meal.js": _JS,  # E: Meal, Label, Pantry, Basket, Jar
    "console-coach-kitchen-measure.js": _JS,  # E: Measures and Seal
    "console-kitchen.css": "text/css",  # E: the pane's places only
    # the use cases' modules (A, B, C, D), imported by the Kitchen pane; the seal's pure rule (C)
    "console-coach-dish.js": _JS,
    "console-coach-plate.js": _JS,
    "console-coach-label.js": _JS,
    "console-coach-fridge.js": _JS,
    "console-coach-fill.js": _JS,
    "console-coach-ripe.js": _JS,
    "console-coach-trim.js": _JS,
    "console-coach-browning.js": _JS,
    "console-coach-gasket.js": _JS,
    "console-coach-basket.js": _JS,
    "console-coach-jar.js": _JS,
    "console-voice-safety.js": _JS,  # I0 (S16, row 400): safety lines spoken even with Voice off
}

__all__ = ["R9_ASSETS"]
