# src/jarvis/api/console_r91_assets.py
"""R9.1 I0 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 7.1, seam S13): every console file
R9.1 adds, joined into `jarvis.api.console.APP_ASSETS`, the console's one exact allow-list (each
name is a literal: no route builds a path from request input). Who loads each file is pinned by
tests/test_r51_console_assets_linked.py."""

from __future__ import annotations

from typing import Final

R91_ASSETS: Final[dict[str, str]] = {
    # E: Camera -> Kitchen -> Kitchen camera, a part of the Kitchen pane (no pixels), and its places
    "console-coach-kitchen-camera.js": "application/javascript",
    "console-kitchen-camera.css": "text/css",
}

__all__ = ["R91_ASSETS"]
