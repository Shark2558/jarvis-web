#!/usr/bin/env python3
# docs/plans/r13-3-mockups/tools/shoot.py -- R13.3's take on R10's shoot.py (docs/plans/r10-mockups/tools/shoot.py on
# r10-mockups, itself R9.1's, R9's and R8's): a screenshot of every state of every screen, on the phone (390 x 844, shot
# at 2x) and the laptop (1440 x 900, 1x), Night and Day (Playwright + Chromium, Motion Off, reduced motion), with a check
# pass on each (console errors, cut text, sideways overflow, a phone target under 44 px, WCAG contrast of every text line
# inside the panels and the confirm dialog, computed from the rendered colours), then:
#   png/<n>-<page>-<state>-<view>-<theme>.png   every shot (the committed pictures; tools/squash.py shrinks them)
#   contact-sheet.png                            every phone shot, small, on one page (its laptop twins beside it)
#   tools/check-report.json                      the checks' findings (not committed)
# Opens the pages as file:// URLs: no server. Run tools/kit.py first.
# Usage: python -I tools/shoot.py [--only <page>] [--sheet-only] [--chrome <path to chrome>]; then
#        python3 -I tools/squash.py png/*.png and python3 -I tools/squash.py --flat contact-sheet.png (Pillow)
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
MOCKS = HERE.parent
PNG = MOCKS / "png"
THEMES = ("night", "day")
VIEWS = ("phone", "laptop")
SIZE = {"laptop": (1440, 900, 1), "phone": (390, 844, 2)}
DATE = "7 Dec 2026"
# (number, page, states) -- the order of the files, INDEX.md and the contact sheet
MATRIX = (
    (1, "wardrobe-home", ("plan", "review", "household", "member")),
    (2, "trips", ("new", "place", "calendar", "list", "packing", "far")),
    (3, "capsule", ("pick", "result", "after")),
    (4, "kits", ("list", "fill", "edit")),
    (5, "before-you-buy", ("typed", "camera", "camera-result")),
    (6, "gaps", ("gaps",)),
    (7, "repair", ("new", "queue", "fixed")),
    (8, "wear", ("wear", "price")),
    (9, "unused", ("unused", "donate")),
    (10, "household", ("add", "child", "refused", "whose", "transfer")),
)
TITLES = {"wardrobe-home": "Helpers → Wardrobe: the new places", "trips": "Trips (row 367)", "capsule": "Capsules (row 368)",
          "kits": "Kits (row 369)", "before-you-buy": "Before you buy (row 370)", "gaps": "Repeated gaps (row 371)",
          "repair": "Repair and care (row 372)", "wear": "Wear and cost (row 373)", "unused": "Unused pieces (row 374)",
          "household": "Household wardrobes (row 375)"}

# runs in the page: every text line inside the panels and the dialog against the background it really sits on; labels
# wider than their boxes; phone targets under 44 px; sideways overflow
CHECK_JS = r"""
(phone) => {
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
  const out = { contrast: [], cut: [], wide: [], small: [], min: 99 };
  const dlg = document.querySelector('.x-dlg');
  const covered = (el) => { if (!dlg || dlg.contains(el)) return false; return true; }; // under the scrim: not checked
  const scope = [...document.querySelectorAll('.panel:not(#p-chat), .x-dlg')];
  const seen = new Set();
  scope.forEach((root) => [root, ...root.querySelectorAll('*')].forEach((el) => {
    if (seen.has(el)) return; seen.add(el);
    const own = [...el.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
    const r = el.getBoundingClientRect();
    if (!own || r.width === 0 || r.height === 0 || covered(el)) return;
    if (r.bottom < 0 || r.top > innerHeight) return;
    if (el.closest('[aria-hidden="true"]') || el.closest('svg') || el.closest('.sr-only') || el.closest('[hidden]') || el.disabled) return;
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
  document.querySelectorAll('.panel .hp-tab, .panel .seg-opt, .panel .btn, .x-dlg .btn').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width && el.scrollWidth > el.clientWidth + 1 && !covered(el)) out.cut.push(`label "${el.textContent.trim().slice(0, 32)}" ${el.scrollWidth}>${el.clientWidth}`);
  });
  if (phone) document.querySelectorAll('.panel .pbody button, .panel .pbody select, .panel .pbody input:not(.opt-in):not([type=checkbox]):not([type=radio]), .panel .seg-opt, .panel label.vopt, .x-dlg button').forEach((el) => {
    const r = el.getBoundingClientRect(); if (!r.width || r.bottom < 0 || r.top > innerHeight || covered(el) || el.closest('.hp-tabs')) return;
    if (r.height < 43.5 || r.width < 43.5) out.small.push(`${Math.round(r.width)}x${Math.round(r.height)} "${(el.getAttribute('aria-label') || el.textContent).trim().slice(0, 28)}"`);
  });
  document.querySelectorAll('.panel:not(#p-chat) .pbody').forEach((b) => { if (b.scrollWidth > b.clientWidth + 1) out.wide.push(`${b.closest('.panel').id} ${b.scrollWidth}>${b.clientWidth}`); });
  out.min = Math.round(out.min * 100) / 100;
  return out;
}
"""


def name(num: int, page: str, state: str, view: str, theme: str) -> str:
    return f"{num}-{page}-{state}-{view}-{theme}.png"


def shoot(browser, only: str | None) -> int:
    PNG.mkdir(exist_ok=True)
    problems, report = 0, {}
    for num, page, states in MATRIX:
        if only and page != only:
            continue
        for state in states:
            for view in VIEWS:
                w, h, dsf = SIZE[view]
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf, is_mobile=view == "phone",
                                          has_touch=view == "phone", reduced_motion="reduce")
                for theme in THEMES:
                    pg = ctx.new_page()
                    errs: list[str] = []
                    pg.on("console", lambda m, e=errs: e.append(m.text) if m.type == "error" else None)
                    pg.on("pageerror", lambda x, e=errs: e.append(str(x)))
                    pg.goto((MOCKS / f"{page}.html").as_uri() + f"?v={view}&s={theme}&st={state}")
                    pg.wait_for_selector("html[data-ready='1']", timeout=10000)
                    pg.evaluate("document.fonts.ready")
                    pg.wait_for_timeout(250)
                    out = name(num, page, state, view, theme)
                    pg.screenshot(path=str(PNG / out))
                    res = pg.evaluate(CHECK_JS, view == "phone")
                    res["errors"] = errs
                    report[out] = res
                    bad = res["contrast"] or res["cut"] or res["wide"] or res["small"] or errs
                    problems += 1 if bad else 0
                    extra = json.dumps({k: v for k, v in res.items() if v and k != "min"}) if bad else ""
                    print(f"{'!!' if bad else 'ok'} {out}  min contrast {res['min']}  {extra}")
                    pg.close()
                ctx.close()
    (HERE / "check-report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return problems


def sheet(browser) -> None:
    """Every phone shot, Night then Day, small, one row per screen; its laptop frames are in png/."""
    sections = []
    for num, page, states in MATRIX:
        rows = []
        for theme in THEMES:
            cells = "".join(f'<figure><img src="png/{name(num, page, s, "phone", theme)}" alt=""><figcaption>{s}</figcaption></figure>' for s in states)
            rows.append(f'<div class="srow"><p class="lbl">{theme}</p>{cells}</div>')
        sections.append(f'<section><h2><span>{num}</span>{TITLES[page]}</h2>{"".join(rows)}</section>')
    css = ("body{margin:0;padding:32px 36px 36px;background:#04070D;color:#E6EDF6;font:14px/1.4 system-ui,sans-serif;width:1764px}"
           "h1{margin:0 0 4px;font:600 24px/1.2 ui-monospace,monospace;letter-spacing:.2em;text-transform:uppercase}"
           "p.v{margin:0 0 22px;color:#AEBACB;font:13px/1.4 ui-monospace,monospace;letter-spacing:.06em}"
           "section{margin:0 0 24px;padding:16px 16px 6px;border:1px solid #1d3550;border-radius:10px;background:#0A111B}"
           "h2{display:flex;align-items:center;gap:12px;margin:0 0 12px;font:600 17px/1 ui-monospace,monospace;letter-spacing:.16em;text-transform:uppercase;color:#2190FF}"
           "h2 span{display:grid;place-items:center;min-width:28px;height:28px;border-radius:50%;border:1px solid #2190FF}"
           ".srow{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;margin:0 0 10px}"
           ".lbl{flex:none;width:60px;margin:6px 0 0;color:#97A4B8;font:12px/1.5 ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase}"
           "figure{margin:0;display:flex;flex-direction:column;gap:5px}figure img{width:130px;height:281.3px}"
           "img{display:block;border:1px solid #1d3550;border-radius:6px}figcaption{max-width:130px;font-size:12px;color:#AEBACB}")
    html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>"
            "<h1>JARVIS R13.3 · Wardrobe extras · mockups</h1>"
            f"<p class='v'>Draft for the owner's approval · {DATE} · the console's own look (Workshop theme), Night and Day · "
            "phone 390 × 844 (each state's laptop 1440 × 900 twin is in png/)</p>" + "".join(sections) + "</body></html>")
    tmp = MOCKS / "sheet.src.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        ctx = browser.new_context(viewport={"width": 1836, "height": 800}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto(tmp.as_uri())
        pg.wait_for_load_state("load")
        pg.screenshot(path=str(MOCKS / "contact-sheet.png"), full_page=True)
        ctx.close()
    finally:
        tmp.unlink()
    print("contact-sheet.png")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--sheet-only", action="store_true")
    ap.add_argument("--chrome", default="")
    a = ap.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=a.chrome) if a.chrome and Path(a.chrome).exists() else p.chromium.launch()
        problems = 0 if a.sheet_only else shoot(browser, a.only)
        if not a.only:
            sheet(browser)
        browser.close()
    print(f"{problems} shot(s) with findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
