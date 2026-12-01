#!/usr/bin/env python3
# docs/plans/r9-mockups/tools/kit.py -- R9's copy of R8's kit (docs/plans/r8-mockups/tools/kit.py on r8-mockups): make
# each R9 mockup page self-contained: put the console's OWN stylesheets (copied verbatim from src/jarvis/api/static,
# comments stripped, whitespace folded), its self-hosted OFL fonts (as data: URLs), tools/r9-common.css, tools/deck.js,
# tools/pics.js (the drawn camera pictures) and tools/kitchen.js (the panes' shared pieces) between the
# <!-- KIT:BEGIN --> and <!-- KIT:END --> lines of every page given (default: all four).
# R9 adds three of the console's own sheets to R8's six: console-voice.css (the .vrange slider and the .vopt choice
# rows), console-camera-setup.css and console-coach.css (R8's Camera panes as built, which replaced r8-common.css).
# Standard library only; reads the repo, writes only the pages. Usage: python3 -I tools/kit.py [page.html ...]
from __future__ import annotations

import base64
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOCKS = HERE.parent
REPO = MOCKS.parents[2]
STATIC = REPO / "src" / "jarvis" / "api" / "static"
SHEETS = ("console.css", "console-deck.css", "console-memory.css", "console-voice.css", "console-helpers.css",
          "console-vitals.css", "console-camera.css", "console-camera-setup.css", "console-coach.css")
# the faces the console draws with (Orbitron 700, Rajdhani 600/700, Share Tech Mono 400); the two it declares but
# never uses on these screens (Orbitron 600, Rajdhani 500) are left out to keep each page small
FONTS = {
    "orbitron-latin-700-normal.woff2", "rajdhani-latin-600-normal.woff2", "rajdhani-latin-700-normal.woff2",
    "share-tech-mono-latin-400-normal.woff2",
}
PAGES = ("camera-kitchen.html", "meals-plate.html", "pantry-photo.html", "measure-coaches.html")
BEGIN, END = "<!-- KIT:BEGIN", "<!-- KIT:END -->"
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


def kit() -> str:
    sha = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%h", "--", "src/jarvis/api/static"],
                         capture_output=True, text=True, check=False).stdout.strip() or "unknown"
    console = inline_fonts(" ".join(fold((STATIC / s).read_text(encoding="utf-8")) for s in SHEETS))
    common = (HERE / "r9-common.css").read_text(encoding="utf-8").strip()
    deck = (HERE / "deck.js").read_text(encoding="utf-8").strip()
    pics = (HERE / "pics.js").read_text(encoding="utf-8").strip()
    kitchen = (HERE / "kitchen.js").read_text(encoding="utf-8").strip()
    if "</style" in common or any("</script" in js for js in (deck, pics, kitchen)):
        raise SystemExit("kit.py: a closing tag inside the kit sources")
    head = (f"{BEGIN} made by tools/kit.py: the console's own CSS ({', '.join(SHEETS)} from src/jarvis/api/static at {sha}, "
            "comments stripped) with its OFL fonts inlined, then tools/r9-common.css, tools/deck.js, tools/pics.js and "
            "tools/kitchen.js. "
            "Edit those files, never this block. -->")
    return (f'{head}\n<style id="kit-console">{console}</style>\n<style id="kit-r9">\n{common}\n</style>\n'
            f'<script id="kit-deck">\n{deck}\n</script>\n<script id="kit-pics">\n{pics}\n</script>\n'
            f'<script id="kit-kitchen">\n{kitchen}\n</script>\n{END}')


def main(argv: list[str]) -> int:
    block = kit()
    for name in argv or PAGES:
        page = (MOCKS / name).resolve()
        text = page.read_text(encoding="utf-8")
        a, b = text.find(BEGIN), text.find(END)
        if a < 0 or b < a:
            print(f"kit.py: no KIT markers in {page.name}", file=sys.stderr)
            return 1
        page.write_text(text[:a] + block + text[b + len(END):], encoding="utf-8")
        print(f"{page.name}: {page.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
