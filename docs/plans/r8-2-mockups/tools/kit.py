#!/usr/bin/env python3
# docs/plans/r8-2-mockups/tools/kit.py -- R8.2's copy of R10's kit (docs/plans/r10-mockups/tools/kit.py on r10-mockups,
# itself R9.1's and R9's): writes the shared stylesheets and ONE shared script that the screen pages link, so the branch
# carries the console's CSS and fonts once.
#   kit/kit.css   the console's OWN stylesheets, copied verbatim from src/jarvis/api/static (comments stripped, whitespace
#                 folded) in the console's load order, with its self-hosted OFL fonts as data: URLs, then
#                 tools/r82-common.css (the only new styling: the Gestures card's and the gesture chip's places, in the
#                 console's tokens)
#   kit/book.css  the Book's chapter page's own sheets (book-read.html's: console.css, console-book.css, book-read.css,
#                 book-read-reader.css) and console-camera.css (the "Camera on" chip, which the page loads with Gestures),
#                 then tools/r82-common.css
#   kit/kit.js    tools/deck.js (the deck stand-in), tools/hands.js (the drawn hands) and tools/gesture.js (the pieces)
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
# the console's load order: console.html's links, then console-r7.js's (camera, coach), then the panes' own on mount
SHEETS = ("console.css", "console-deck.css", "console-memory.css", "console-voice.css", "console-vitals.css",
          "console-helpers.css", "console-camera.css", "console-wardrobe.css", "console-coach.css",
          "console-camera-setup.css", "console-kitchen.css", "console-kitchen-camera.css")
BOOK = ("console.css", "console-book.css", "book-read.css", "book-read-reader.css", "console-camera.css")
# the faces the console draws with (Orbitron 600/700, Rajdhani 600/700, Share Tech Mono 400)
FONTS = {
    "orbitron-latin-600-normal.woff2", "orbitron-latin-700-normal.woff2", "rajdhani-latin-600-normal.woff2",
    "rajdhani-latin-700-normal.woff2", "share-tech-mono-latin-400-normal.woff2",
}
SCRIPTS = ("deck.js", "hands.js", "gesture.js")
FACE = re.compile(r"@font-face\{[^}]*?url\(/static/fonts/([\w.-]+)\?v=\d+\)[^}]*\}")
# book-read.html declares its fonts in a <style> block, not in its sheets: the same faces, written here
BOOK_FACES = "".join(
    f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;'
    f'src:url(/static/fonts/{f}?v=1) format("woff2")}}'
    for fam, w, f in (("Orbitron", 600, "orbitron-latin-600-normal.woff2"), ("Orbitron", 700, "orbitron-latin-700-normal.woff2"),
                      ("Rajdhani", 600, "rajdhani-latin-600-normal.woff2"),
                      ("Share Tech Mono", 400, "share-tech-mono-latin-400-normal.woff2")))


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


def sheet(names: tuple[str, ...], lead: str, sha: str, common: str, extra: str = "") -> str:
    console = inline_fonts(extra + " " + " ".join(fold((STATIC / s).read_text(encoding="utf-8")) for s in names))
    return (f"/* {lead} -- made by tools/kit.py; edit tools/r82-common.css, never this file. The console's own CSS "
            f"({', '.join(names)} from src/jarvis/api/static at {sha}, comments stripped) with its OFL fonts inlined, "
            f"then tools/r82-common.css. */\n{console}\n{common}\n")


def main(argv: list[str]) -> int:
    if argv:
        print("usage: kit.py (no arguments)", file=sys.stderr)
        return 2
    sha = static_sha()
    common = (HERE / "r82-common.css").read_text(encoding="utf-8").strip()
    KIT.mkdir(exist_ok=True)
    css = sheet(SHEETS, "kit/kit.css", sha, common)
    (KIT / "kit.css").write_text(css, encoding="utf-8")
    book = sheet(BOOK, "kit/book.css", sha, common, BOOK_FACES)
    (KIT / "book.css").write_text(book, encoding="utf-8")
    parts = [(HERE / s).read_text(encoding="utf-8").strip() for s in SCRIPTS]
    js = ("// kit/kit.js -- made by tools/kit.py from " + ", ".join(f"tools/{s}" for s in SCRIPTS) +
          "; edit those, never this file.\n" + "\n".join(parts) + "\n")
    (KIT / "kit.js").write_text(js, encoding="utf-8")
    print(f"kit/kit.css: {len(css.encode()) // 1024} KB, kit/book.css: {len(book.encode()) // 1024} KB, "
          f"kit/kit.js: {len(js.encode()) // 1024} KB (static at {sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
