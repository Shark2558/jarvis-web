# src/jarvis/api/console_r10_assets.py
"""R10 I0 (docs/plans/r10-care.md v10.0.1 section 7.1, seam S11): every console file R10 adds,
joined into `jarvis.api.console.APP_ASSETS`, the console's one exact allow-list (each name is a
literal: no route builds a path from request input). Kept here so console.py stays near its size
guard. Who loads each file is pinned by tests/test_r51_console_assets_linked.py."""

from __future__ import annotations

from typing import Final

_JS: Final = "application/javascript"

R10_ASSETS: Final[dict[str, str]] = {
    "console-coach-care.js": _JS,  # D: Camera -> Care, a pixel pane; loaded by console-r7.js
    "console-coach-care-people.js": _JS,  # D: the person picker, Add a person, Readings, Settings
    "console-coach-care-checks.js": _JS,  # D: the six checks' screens
    "console-care.css": "text/css",  # D: the pane's places only
    # the use cases' modules (A, B, C), imported by the Care pane; the tilt's pure rule (B)
    "console-coach-thermo.js": _JS,
    "console-coach-fallsurvey.js": _JS,
    "console-coach-sleepcam.js": _JS,
    "console-coach-incline.js": _JS,
    "console-coach-tilt.js": _JS,
    "console-coach-nebuliser.js": _JS,
    "console-coach-skin.js": _JS,
}

__all__ = ["R10_ASSETS"]
