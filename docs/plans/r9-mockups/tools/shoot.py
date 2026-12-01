#!/usr/bin/env python3
# docs/plans/r9-mockups/tools/shoot.py -- R9's copy of R8's shoot.py (docs/plans/r8-mockups/tools/shoot.py on
# r8-mockups): screenshots of every mockup state (Playwright + Chromium), a check pass on each (console errors, cut
# text, sideways overflow, a tab or segment label wider than its box, an icon grown past 24 px, WCAG contrast of every
# text line inside the panels, computed from the rendered colours), then the committed pictures: one phone strip per
# screen and theme (every state side by side, png/<n>-<page>-phone-<theme>.png), the laptop shots of screens 1 and 2,
# and contact-sheet.png. The single shots go to shots/ (not committed). Opens the pages as file:// URLs: no server.
# Usage: python -I tools/shoot.py [--only <page>] [--sheet-only] [--chrome <path to chrome>]; then tools/squash.py.
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
MOCKS = HERE.parent
PNG = MOCKS / "png"
SHOTS = MOCKS / "shots"
THEMES = ("night", "day")
# (number, page, view, states) -- the order of the strips and the contact sheet
MATRIX = (
    (1, "camera-kitchen", "phone", ("first", "more", "active", "result", "ask", "error")),
    (1, "camera-kitchen", "laptop", ("first", "result")),
    (2, "meals-plate", "phone", ("first", "log", "plate")),
    (2, "meals-plate", "laptop", ("log", "plate")),
    (3, "pantry-photo", "phone", ("first", "seen", "pantry", "error")),
    (4, "measure-coaches", "phone", ("fillset", "fill", "ripe", "trim", "brown", "error")),
)
TITLES = {"camera-kitchen": "Camera → Kitchen: the photo coaches", "meals-plate": "Meals and plate (Helpers → Kitchen)",
          "pantry-photo": "Pantry from a photo", "measure-coaches": "The measure coaches"}
STATE_WORDS = {
    "camera-kitchen": {"first": "1 First time: the picker", "more": "2 The picker, scrolled", "active": "3 Taking the photo",
                       "result": "4 Is this right?", "ask": "5 Ask Claude: the confirm step", "error": "6 Can’t read it"},
    "meals-plate": {"first": "1 First time: no meals yet", "log": "2 Today’s meals", "plate": "3 Plate balance"},
    "pantry-photo": {"first": "1 First time: empty pantry", "seen": "2 What the photo found", "pantry": "3 The pantry, marked",
                     "error": "4 Only part read (glare)"},
    "measure-coaches": {"fillset": "1 Fill level: set up a bottle", "fill": "2 Fill level: a reading", "ripe": "3 Ripeness",
                        "trim": "4 Trim yield", "brown": "5 Browning", "error": "6 Can’t find the bottle"},
}
SIZE = {"laptop": (1920, 1080, 1), "phone": (390, 844, 2)}

# runs in the page: every text line inside the panels, its colour against the background it really sits on (R8's check)
CHECK_JS = r"""
() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = 'rgba(0,0,0,0)'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (top, bot) => { const a = top[3]; return [0, 1, 2].map((i) => top[i] * a + bot[i] * (1 - a)).concat(1); };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  function bgOf(el) {
    const layers = []; let n = el;
    while (n && n.nodeType === 1) { const c = rgba(getComputedStyle(n).backgroundColor); if (c[3] > 0) { layers.push(c); if (c[3] >= 0.999) break; } n = n.parentElement; }
    let base = layers.length && layers[layers.length - 1][3] >= 0.999 ? layers.pop() : rgba(getComputedStyle(document.body).backgroundColor);
    if (base[3] < 0.999) base = [4, 7, 13, 1];
    while (layers.length) base = over(layers.pop(), base);
    return base;
  }
  function opacityOf(el) { let o = 1, n = el; while (n && n.nodeType === 1) { o *= parseFloat(getComputedStyle(n).opacity) || 1; n = n.parentElement; } return o; }
  const out = { contrast: [], cut: [], wide: [], min: 99 };
  const scope = [...document.querySelectorAll('.panel:not(#p-chat), .cam-chip')];
  const seen = new Set();
  scope.forEach((root) => root.querySelectorAll('*').forEach((el) => {
    if (seen.has(el)) return; seen.add(el);
    const own = [...el.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
    const r = el.getBoundingClientRect();
    if (!own || r.width === 0 || r.height === 0) return;
    if (el.closest('[aria-hidden="true"]') || el.closest('svg') || el.closest('.sr-only') || el.disabled || el.closest('[disabled]') || el.closest('[aria-disabled="true"]')) return;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') return;
    const bg = bgOf(el), fg0 = rgba(cs.color), op = opacityOf(el);
    const fg = over([fg0[0], fg0[1], fg0[2], fg0[3] * op], bg);
    const k = ratio(fg, bg), size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
    const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5;
    const text = [...el.childNodes].filter((t) => t.nodeType === 3).map((t) => t.textContent.trim()).join(' ').slice(0, 48);
    out.min = Math.min(out.min, k);
    if (k < need) out.contrast.push(`${k.toFixed(2)} < ${need} "${text}"`);
    if ((cs.overflowX === 'hidden' || cs.overflowX === 'clip' || cs.textOverflow === 'ellipsis') && el.scrollWidth > el.clientWidth + 1) out.cut.push(`"${text}" ${el.scrollWidth}>${el.clientWidth}`);
  }));
  // a label wider than its box (tabs, segments, chips, buttons): R9 adds a seventh Camera tab and 4-up segments
  document.querySelectorAll('.panel .hp-tab, .panel .seg-opt, .panel .vt-chip, .panel .btn, .r9-cap span, .r9-scale li').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width && el.scrollWidth > el.clientWidth + 1) out.cut.push(`label "${el.textContent.trim().slice(0, 32)}" ${el.scrollWidth}>${el.clientWidth}`);
    const p = el.parentElement && el.parentElement.getBoundingClientRect();
    if (p && r.width && (r.right > p.right + 1 && getComputedStyle(el.parentElement).overflowX !== 'visible')) out.cut.push(`"${el.textContent.trim().slice(0, 32)}" past its box`);
  });
  document.querySelectorAll('.panel .btn svg').forEach((s) => { const r = s.getBoundingClientRect(); if (r.width > 24 || r.height > 24) out.cut.push(`icon ${Math.round(r.width)} px in "${s.parentElement.textContent.trim().slice(0, 32)}"`); });
  document.querySelectorAll('.panel:not(#p-chat) .pbody').forEach((b) => { if (b.scrollWidth > b.clientWidth + 1) out.wide.push(`${b.closest('.panel').id} ${b.scrollWidth}>${b.clientWidth}`); });
  if (document.documentElement.scrollWidth > innerWidth + 1) out.wide.push(`page ${document.documentElement.scrollWidth}>${innerWidth}`);
  out.min = Math.round(out.min * 100) / 100;
  return out;
}
"""


def shots(only: str | None) -> list[tuple[int, str, str, str, str]]:
    rows = []
    for num, page, view, states in MATRIX:
        if only and page != only:
            continue
        for theme in THEMES:
            for s in states:
                rows.append((num, page, view, s, theme))
    return rows


def name(num: int, page: str, view: str, state: str, theme: str) -> str:
    return f"{num}-{page}-{view}-{state}-{theme}.png"


def shoot(browser, only: str | None) -> int:
    SHOTS.mkdir(exist_ok=True)
    problems = 0
    report = {}
    for num, page, view, state, theme in shots(only):
        w, h, dsf = SIZE[view]
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf, is_mobile=view == "phone",
                                  has_touch=view == "phone", reduced_motion="reduce")
        pg = ctx.new_page()
        errs: list[str] = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto((MOCKS / f"{page}.html").as_uri() + f"?v={view}&s={theme}&st={state}")
        pg.wait_for_selector("html[data-ready='1']", timeout=10000)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(250)
        out = name(num, page, view, state, theme)
        pg.screenshot(path=str(SHOTS / out))
        res = pg.evaluate(CHECK_JS)
        res["errors"] = errs
        report[out] = res
        bad = res["contrast"] or res["cut"] or res["wide"] or errs
        problems += 1 if bad else 0
        print(f"{'!!' if bad else 'ok'} {out}  min contrast {res['min']}" + (f"  {json.dumps({k: v for k, v in res.items() if v and k != 'min'})}" if bad else ""))
        ctx.close()
    (HERE / "check-report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return problems


SHEET_CSS = ("body{margin:0;padding:28px 32px 32px;background:#04070D;color:#E6EDF6;font:15px/1.4 system-ui,sans-serif}"
             "h1{margin:0 0 4px;font:600 22px/1.2 ui-monospace,monospace;letter-spacing:.2em;text-transform:uppercase}"
             "p.v{margin:0 0 20px;color:#AEBACB;font:13px/1.4 ui-monospace,monospace;letter-spacing:.06em}"
             ".row{display:flex;gap:24px;align-items:flex-start}"
             "figure{margin:0;display:flex;flex-direction:column;gap:8px}"
             "figcaption{font-size:15px;color:#E6EDF6}figcaption b{font-weight:600}"
             "img{display:block;border:1px solid #1d3550;border-radius:8px}")


def render(browser, html: str, out: Path, width: int, dsf: float) -> None:
    tmp = MOCKS / "sheet.src.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        ctx = browser.new_context(viewport={"width": width, "height": 800}, device_scale_factor=dsf)
        pg = ctx.new_page()
        pg.goto(tmp.as_uri())
        pg.wait_for_load_state("load")
        pg.screenshot(path=str(out), full_page=True)
        ctx.close()
    finally:
        tmp.unlink()


def strips(browser, only: str | None) -> None:
    """One phone PNG per screen and theme: every state side by side at 390 x 844, captioned."""
    PNG.mkdir(exist_ok=True)
    for num, page, view, states in MATRIX:
        if view != "phone" or (only and page != only):
            continue
        for theme in THEMES:
            figs = "".join(f'<figure><figcaption><b>{STATE_WORDS[page][s]}</b></figcaption>'
                           f'<img src="shots/{name(num, page, view, s, theme)}" width="390" height="844" alt=""></figure>' for s in states)
            width = 64 + len(states) * 390 + (len(states) - 1) * 24
            html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{SHEET_CSS}</style></head><body>"
                    f"<h1>{num} · {TITLES[page]}</h1><p class='v'>JARVIS R9 mockup · phone 390 × 844 · {theme} · "
                    f"draft for the owner's approval, 1 Dec 2026</p><div class='row'>{figs}</div></body></html>")
            render(browser, html, PNG / f"{num}-{page}-phone-{theme}.png", width, 2)
        print(f"strip {num}-{page}-phone-{{night,day}}.png")
    for num, page, view, states in MATRIX:  # the laptop shots go in as they are
        if view == "laptop" and not (only and page != only):
            for theme in THEMES:
                for s in states:
                    shutil.copyfile(SHOTS / name(num, page, view, s, theme), PNG / name(num, page, view, s, theme))


def sheet(browser) -> None:
    """Every shot of every screen, small, on one page."""
    sections = []
    for num in sorted({m[0] for m in MATRIX}):
        rows = []
        for n, page, view, states in MATRIX:
            if n != num:
                continue
            for theme in THEMES:
                cells = "".join(f'<figure class="{view}"><img src="shots/{name(n, page, view, s, theme)}" alt="">'
                                f'<figcaption>{STATE_WORDS[page][s]}</figcaption></figure>' for s in states)
                rows.append(f'<div class="srow"><p class="lbl">{theme}<br>{view}</p>{cells}</div>')
        page = next(m[1] for m in MATRIX if m[0] == num)
        sections.append(f'<section><h2><span>{num}</span>{TITLES[page]}</h2>{"".join(rows)}</section>')
    css = ("body{margin:0;padding:32px 36px 36px;background:#04070D;color:#E6EDF6;font:14px/1.4 system-ui,sans-serif;width:2440px}"
           "h1{margin:0 0 4px;font:600 24px/1.2 ui-monospace,monospace;letter-spacing:.2em;text-transform:uppercase}"
           "p.v{margin:0 0 22px;color:#AEBACB;font:13px/1.4 ui-monospace,monospace;letter-spacing:.06em}"
           "section{margin:0 0 24px;padding:16px 16px 6px;border:1px solid #1d3550;border-radius:10px;background:#0A111B}"
           "h2{display:flex;align-items:center;gap:12px;margin:0 0 12px;font:600 17px/1 ui-monospace,monospace;letter-spacing:.16em;text-transform:uppercase;color:#2190FF}"
           "h2 span{display:grid;place-items:center;width:28px;height:28px;border-radius:50%;border:1px solid #2190FF}"
           ".srow{display:flex;gap:12px;align-items:flex-start;margin:0 0 10px}.lbl{flex:none;width:60px;margin:6px 0 0;color:#97A4B8;font:12px/1.5 ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase}"
           "figure{margin:0;display:flex;flex-direction:column;gap:5px}"
           "figure.laptop img{width:384px;height:216px}figure.phone img{width:150px;height:324.6px}"
           "img{display:block;border:1px solid #1d3550;border-radius:6px}"
           "figcaption{max-width:150px;font-size:12px;color:#AEBACB}figure.laptop figcaption{max-width:384px}")
    html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>"
            "<h1>JARVIS R9 · Kitchen &amp; nutrition vision · mockups</h1>"
            "<p class='v'>Draft for the owner's approval · 1 Dec 2026 · the console's own look (Workshop theme), Night and Day · phone 390 × 844, laptop 1920 × 1080</p>"
            + "".join(sections) + "</body></html>")
    render(browser, html, MOCKS / "contact-sheet.png", 2512, 1)
    print("contact-sheet.png")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--sheet-only", action="store_true")
    ap.add_argument("--chrome", default="/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")
    a = ap.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=a.chrome) if a.chrome and Path(a.chrome).exists() else p.chromium.launch()
        problems = 0 if a.sheet_only else shoot(browser, a.only)
        strips(browser, a.only)
        if not a.only:
            sheet(browser)
        browser.close()
    print(f"{problems} shot(s) with findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
