#!/usr/bin/env python3
# docs/plans/r13-3-mockups/tools/kit.py -- R13.3's copy of R10's kit (docs/plans/r10-mockups/tools/kit.py on r10-mockups,
# itself R9.1's and R9's): writes ONE shared stylesheet and ONE shared script that the screen pages link (kit/kit.css,
# kit/kit.js), so the branch carries the console's CSS and fonts once.
#   kit/kit.css  the console's OWN stylesheets, copied verbatim from src/jarvis/api/static (comments stripped,
#                whitespace folded) in the console's load order, with its self-hosted OFL fonts as data: URLs, then
#                tools/r133-common.css (the only new styling: where the new Wardrobe sections place things, in the
#                console's tokens)
#   kit/kit.js   tools/deck.js (the deck stand-in), tools/wardrobe.js (the Wardrobe tab's sections and the new screens'
#                pieces, with fixed made-up data)
# R13.3 loads the sheets the Helpers -> Wardrobe and Camera -> Wardrobe tabs draw with: the console's own, Helpers',
# the Camera panel's, R13's console-wardrobe.css, R13.1's console-tryon.css, the coaches' (chips and the promise box)
# and Faces' (the statement's look, as R10's yes used it). Standard library only; reads the repo, writes only kit/.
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
# the console's load order: console.html's links, then console-r7.js's (camera, coach), then the panes' own on mount
SHEETS = ("console.css", "console-deck.css", "console-memory.css", "console-voice.css", "console-vitals.css",
          "console-faces.css", "console-helpers.css", "console-camera.css", "console-wardrobe.css", "console-tryon.css",
          "console-coach.css")
# the faces the console draws with (Orbitron 700, Rajdhani 600/700, Share Tech Mono 400); the two it declares but
# never uses on these screens (Orbitron 600, Rajdhani 500) are left out to keep the kit small
FONTS = {
    "orbitron-latin-700-normal.woff2", "rajdhani-latin-600-normal.woff2", "rajdhani-latin-700-normal.woff2",
    "share-tech-mono-latin-400-normal.woff2",
}
SCRIPTS = ("deck.js", "wardrobe.js")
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
    common = (HERE / "r133-common.css").read_text(encoding="utf-8").strip()
    KIT.mkdir(exist_ok=True)
    css = (f"/* kit/kit.css -- made by tools/kit.py; edit tools/r133-common.css, never this file. The console's own CSS "
           f"({', '.join(SHEETS)} from src/jarvis/api/static at {sha}, comments stripped) with its OFL fonts inlined, "
           f"then tools/r133-common.css. */\n{console}\n{common}\n")
    (KIT / "kit.css").write_text(css, encoding="utf-8")
    parts = [(HERE / s).read_text(encoding="utf-8").strip() for s in SCRIPTS]
    js = ("// kit/kit.js -- made by tools/kit.py from " + ", ".join(f"tools/{s}" for s in SCRIPTS) +
          "; edit those, never this file.\n" + "\n".join(parts) + "\n")
    (KIT / "kit.js").write_text(js, encoding="utf-8")
    print(f"kit/kit.css: {len(css.encode()) // 1024} KB, kit/kit.js: {len(js.encode()) // 1024} KB (static at {sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
