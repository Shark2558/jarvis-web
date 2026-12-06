#!/usr/bin/env python3
# docs/plans/r12-mockups/tools/kit.py -- R12's copy of R10's kit (docs/plans/r10-mockups/tools/kit.py on r10-mockups,
# itself R9.1's and R9's): writes ONE shared stylesheet and ONE shared script that the screen pages link (kit/kit.css,
# kit/kit.js), so the branch carries the console's CSS and fonts once.
#   kit/kit.css  the console's OWN stylesheets, copied verbatim from src/jarvis/api/static (comments stripped,
#                whitespace folded) in the console's load order, with its self-hosted OFL fonts as data: URLs, then
#                tools/r12-common.css (the only new styling: the places R12's screens add, in the console's tokens)
#   kit/kit.js   tools/deck.js (the deck stand-in), tools/pics.js (the drawn stand-ins) and tools/r12.js (the screens'
#                pieces)
# R12 loads the sheets of the panels its screens live in: Integrations (console-telegram.css, console-alerts.css,
# console-r7-phone.css), Approvals -> Permissions (console-permissions.css), Home (console-home.css,
# console-home-panel.css), Privacy, the coach cards (console-coach.css, console-vitals.css) and R10's Care
# (console-care.css: the person picker R12's fall watch reuses), in console.html's order, then console-r7.js's.
# Standard library only; reads the repo, writes only kit/.
# Usage: python3 -I tools/kit.py
from __future__ import annotations

import base64
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOCKS = HERE.parent
KIT = MOCKS / "kit"
REPO = MOCKS.parents[2]
STATIC = REPO / "src" / "jarvis" / "api" / "static"
# console.html's links (the ones these screens use), then console-r7.js's (camera, phone, SOS, coach), then the panes'
SHEETS = ("console.css", "console-deck.css", "console-memory.css", "console-voice.css", "console-permissions.css",
          "console-telegram.css", "console-activity.css", "console-privacy.css", "console-home.css",
          "console-home-panel.css", "console-alerts.css", "console-vitals.css", "console-camera.css",
          "console-r7-phone.css", "console-r7-sos.css", "console-coach.css", "console-helpers.css",
          "console-kitchen.css", "console-care.css")
# the faces the console draws with (Orbitron 700, Rajdhani 600/700, Share Tech Mono 400)
FONTS = {
    "orbitron-latin-700-normal.woff2", "rajdhani-latin-600-normal.woff2", "rajdhani-latin-700-normal.woff2",
    "share-tech-mono-latin-400-normal.woff2",
}
SCRIPTS = ("deck.js", "pics.js", "r12.js")
FACE = re.compile(r"@font-face\{[^}]*?url\(/static/fonts/([\w.-]+)\?v=\d+\)[^}]*\}")


def fold(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return re.sub(r"\s+", " ", css).strip()


def inline_fonts(css: str) -> str:
    def face(m: re.Match[str]) -> str:
        name = m.group(1)
        if name not in FONTS:
            return ""
        data = base64.b64encode((STATIC / "fonts" / name).read_bytes()).decode("ascii")
        return m.group(0).replace(f"/static/fonts/{name}?v=1", f"data:font/woff2;base64,{data}")
    return FACE.sub(face, css)


def static_sha() -> str:
    out = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%h", "--", "src/jarvis/api/static"],
                         capture_output=True, text=True, check=False).stdout.strip()
    return out or "unknown"


def main(argv: list[str]) -> int:
    if argv:
        print("usage: kit.py (no arguments)", file=sys.stderr)
        return 2
    sha = static_sha()
    console = inline_fonts(" ".join(fold((STATIC / s).read_text(encoding="utf-8")) for s in SHEETS))
    common = (HERE / "r12-common.css").read_text(encoding="utf-8").strip()
    KIT.mkdir(exist_ok=True)
    css = (f"/* kit/kit.css -- made by tools/kit.py; edit tools/r12-common.css, never this file. The console's own CSS "
           f"({', '.join(SHEETS)} from src/jarvis/api/static at {sha}, comments stripped) with its OFL fonts inlined, "
           f"then tools/r12-common.css. */\n{console}\n{common}\n")
    (KIT / "kit.css").write_text(css, encoding="utf-8")
    parts = [(HERE / s).read_text(encoding="utf-8").strip() for s in SCRIPTS]
    js = ("// kit/kit.js -- made by tools/kit.py from " + ", ".join(f"tools/{s}" for s in SCRIPTS) +
          "; edit those, never this file.\n" + "\n".join(parts) + "\n")
    (KIT / "kit.js").write_text(js, encoding="utf-8")
    print(f"kit/kit.css: {len(css.encode()) // 1024} KB, kit/kit.js: {len(js.encode()) // 1024} KB (static at {sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
