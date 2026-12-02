#!/usr/bin/env python3
# docs/plans/r10-mockups/tools/shoot.py -- R10's copy of R9.1's shoot.py (docs/plans/r9-1-mockups/tools/shoot.py on
# r9-1-mockups, itself R9's and R8's): screenshots of every mockup state (Playwright + Chromium, Motion Off, reduced
# motion), a check pass on each (console errors, cut text, sideways overflow, a label wider than its box, an icon grown
# past 24 px in a panel button, a phone target under 44 px, a mark outside the photo, WCAG contrast of every text line
# inside the panels and the confirm dialog, computed from the rendered colours), then the committed pictures:
#   png/<n>-<page>-phone-<theme>.png           one phone strip per screen and theme: every state side by side (Care runs
#                                              on the phone in his hand: the phone comes first)
#   png/<n>-<page>-laptop-<state>-<theme>.png  the one full 1920 x 1080 frame per screen and theme (context)
#   contact-sheet.png                          every shot, small, on one page
# The single shots go to shots/ (not committed). Opens the pages as file:// URLs: no server. R10: the phone strips are
# drawn at 1.5x (the shots are taken at 2x and checked there) to keep the branch under 6 MB.
# Usage: python -I tools/shoot.py [--only <page>] [--sheet-only] [--chrome <path to chrome>]; then tools/squash.py
# (png/*-phone-*.png and png/*-laptop-*-day.png dithered; png/*-laptop-*-night.png and contact-sheet.png with --flat:
# the night frames are context, flat shows no banding on them, and it keeps the four screens under 6 MB).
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
DATE = "3 Dec 2026"
# (number, page, view, states) -- the order of the strips and the contact sheet
MATRIX = (
    (1, "care-home", "phone", ("empty", "me", "person", "due", "footer")),
    (1, "care-home", "laptop", ("me",)),
    (2, "add-person", "phone", ("adult", "child", "refused", "remove")),
    (2, "add-person", "laptop", ("adult",)),
    (3, "thermometer", "phone", ("take", "confirm", "correct", "unread", "letters", "implausible", "kept", "baby")),
    (3, "thermometer", "laptop", ("kept",)),
    (4, "fall-survey", "phone", ("room", "photo", "findings", "ticks", "kept")),
    (4, "fall-survey", "laptop", ("photo",)),
)
FULL = {"care-home": "me", "add-person": "adult", "thermometer": "kept", "fall-survey": "photo"}  # the laptop's one frame
TITLES = {"care-home": "Camera → Care: home", "add-person": "Add a person and their yes",
          "thermometer": "Thermometer reading (row 260)", "fall-survey": "Fall hazards at home (row 261)"}
STATE_WORDS = {
    "care-home": {"empty": "1 Empty: Care is for you", "me": "2 Me chosen", "person": "3 A person chosen: Amma",
                  "due": "4 Amma’s yearly yes is due", "footer": "5 Set-up and skin checks, 112", "me-laptop": "the whole frame: Me chosen"},
    "add-person": {"adult": "1 An adult: their own yes", "child": "2 A baby: a guardian’s yes", "refused": "3 Refused: not ticked",
                   "remove": "4 Remove Amma: the passkey", "adult-laptop": "the whole frame: an adult"},
    "thermometer": {"take": "1 Taking the photo", "confirm": "2 Is this right? 37.8 °C", "correct": "3 Correct: type it",
                    "unread": "4 Can’t read the screen", "letters": "5 Letters on the screen", "implausible": "6 Not a body temperature",
                    "kept": "7 Kept: trend, NHS line", "baby": "8 A baby: the urgent row", "kept-laptop": "the whole frame: kept"},
    "fall-survey": {"room": "1 The room", "photo": "2 The photo: blurred, floor, path", "findings": "3 What the camera sees",
                    "ticks": "4 Your ticks: the CDC’s questions", "kept": "5 Kept", "photo-laptop": "the whole frame: the photo"},
}
def words(page: str, view: str, state: str) -> str:
    return STATE_WORDS[page].get(f"{state}-{view}", STATE_WORDS[page][state])


SIZE = {"laptop": (1920, 1080, 1), "phone": (390, 844, 2)}
SAY_SHOTS = {"laptop": "laptop 1920 × 1080", "phone": "phone 390 × 844"}
STRIP_DSF = 1.5  # the phone strips: shot at 2x, drawn at 1.5x

# runs in the page: every text line inside the panels and the banner, its colour against the background it really sits
# on (R8's check); labels wider than their boxes; icons past 24 px; phone targets under 44 px; sideways overflow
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
  const alarm = document.querySelector('.r10-dlg');
  const covered = (el) => { if (!alarm || alarm.contains(el)) return false; const a = alarm.getBoundingClientRect(), r = el.getBoundingClientRect();
    return r.top >= a.top && r.bottom <= a.bottom && r.left >= a.left && r.right <= a.right; }; // hidden under the banner: not seen
  const scope = [...document.querySelectorAll('.panel:not(#p-chat), .cam-chip, .r10-dlg')];
  const seen = new Set();
  scope.forEach((root) => [root, ...root.querySelectorAll('*')].forEach((el) => {
    if (seen.has(el)) return; seen.add(el);
    const own = [...el.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
    const r = el.getBoundingClientRect();
    if (!own || r.width === 0 || r.height === 0 || covered(el)) return;
    if (r.bottom < 0 || r.top > innerHeight) return; // scrolled out of the shot
    if (el.closest('[aria-hidden="true"]:not(.r10-marks)') || el.closest('svg') || el.closest('.sr-only') || el.disabled || el.closest('[disabled]') || el.closest('[aria-disabled="true"]')) return;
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
  // a label wider than its box (tabs, segments, chips, buttons, the marks' tags, the clip labels)
  document.querySelectorAll('.panel .hp-tab, .panel .seg-opt, .panel .vt-chip, .panel .btn, .r10-dlg .btn, .r10-tag, .r10-num').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width && el.scrollWidth > el.clientWidth + 1) out.cut.push(`label "${el.textContent.trim().slice(0, 32)}" ${el.scrollWidth}>${el.clientWidth}`);
    const p = el.parentElement && el.parentElement.getBoundingClientRect();
    if (p && r.width && (r.right > p.right + 1 && getComputedStyle(el.parentElement).overflowX !== 'visible')) out.cut.push(`"${el.textContent.trim().slice(0, 32)}" past its box`);
  });
  // the marks' tags must stay inside the still
  document.querySelectorAll('.r10-still').forEach((s) => { const b = s.getBoundingClientRect(); s.querySelectorAll('.r10-tag, .r10-num, .r10-grab').forEach((t) => { const r = t.getBoundingClientRect();
    if (r.left < b.left - 1 || r.right > b.right + 1 || r.top < b.top - 1 || r.bottom > b.bottom + 1) out.cut.push(`mark "${t.textContent.trim().slice(0, 24)}" outside the still`); }); });
  document.querySelectorAll('.panel .btn svg, .r10-dlg .btn svg').forEach((s) => { const r = s.getBoundingClientRect(); if (r.width > 24 || r.height > 24) out.cut.push(`icon ${Math.round(r.width)} px in "${s.parentElement.textContent.trim().slice(0, 32)}"`); });
  if (phone) document.querySelectorAll('.panel button, .panel select, .panel input:not(.opt-in):not([type=checkbox]):not([type=radio]), .panel .seg-opt, .panel label.vopt, .r10-dlg button').forEach((el) => {
    const r = el.getBoundingClientRect(); if (!r.width || r.bottom < 0 || r.top > innerHeight || el.closest('.ptitle') || covered(el)) return;
    if (r.height < 43.5 || r.width < 43.5) out.small.push(`${Math.round(r.width)}x${Math.round(r.height)} "${(el.getAttribute('aria-label') || el.textContent).trim().slice(0, 28)}"`);
  });
  document.querySelectorAll('.panel:not(#p-chat) .pbody').forEach((b) => { if (b.scrollWidth > b.clientWidth + 1) out.wide.push(`${b.closest('.panel').id} ${b.scrollWidth}>${b.clientWidth}`); });
  if (document.documentElement.scrollWidth > innerWidth + 1) out.wide.push(`page ${document.documentElement.scrollWidth}>${innerWidth}`);
  out.min = Math.round(out.min * 100) / 100;
  return out;
}
"""
def shots(only: str | None) -> list[tuple[int, str, str, str, str]]:
    return [(num, page, view, s, theme) for num, page, view, states in MATRIX if not (only and page != only)
            for theme in THEMES for s in states]


def name(num: int, page: str, view: str, state: str, theme: str, suffix: str = "") -> str:
    return f"{num}-{page}-{view}-{state}-{theme}{suffix}.png"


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
        res = pg.evaluate(CHECK_JS, view == "phone")
        res["errors"] = errs
        report[out] = res
        bad = res["contrast"] or res["cut"] or res["wide"] or res["small"] or errs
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
    """One phone strip per screen and theme (every state side by side, captioned, drawn at STRIP_DSF); the laptop's one
    full 1920 x 1080 frame per screen and theme copied as it was shot."""
    PNG.mkdir(exist_ok=True)
    for num, page, view, states in MATRIX:
        if only and page != only:
            continue
        if view == "laptop":
            for theme in THEMES:
                f = name(num, page, view, FULL[page], theme)
                shutil.copyfile(SHOTS / f, PNG / f)
            print(f"frame {num}-{page}-laptop-{FULL[page]}-{{night,day}}.png")
            continue
        for theme in THEMES:
            files = [name(num, page, view, s, theme) for s in states]
            figs = "".join(f'<figure><figcaption><b>{words(page, view, s)}</b></figcaption>'
                           f'<img src="shots/{f}" width="390" height="844" alt=""></figure>' for s, f in zip(states, files))
            width = 64 + 390 * len(states) + (len(states) - 1) * 24
            html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{SHEET_CSS}</style></head><body>"
                    f"<h1>{num} · {TITLES[page]}</h1><p class='v'>JARVIS R10 mockup · {SAY_SHOTS[view]} · {theme} · "
                    f"draft for the owner's approval, {DATE}</p><div class='row'>{figs}</div></body></html>")
            render(browser, html, PNG / f"{num}-{page}-{view}-{theme}.png", width, STRIP_DSF)
        print(f"strip {num}-{page}-{view}-{{night,day}}.png")


def sheet(browser) -> None:
    """Every shot of every screen, small, on one page."""
    sections = []
    for num in sorted({m[0] for m in MATRIX}):
        rows = []
        for theme in THEMES:  # one row per theme: the phone's states, then the laptop's
            cells = "".join(f'<figure class="{view}"><img src="shots/{name(n, page, view, s, theme)}" alt="">'
                            f'<figcaption>{view} · {words(page, view, s)}</figcaption></figure>'
                            for n, page, view, states in MATRIX if n == num for s in states)
            rows.append(f'<div class="srow"><p class="lbl">{theme}</p>{cells}</div>')
        page = next(m[1] for m in MATRIX if m[0] == num)
        sections.append(f'<section><h2><span>{num}</span>{TITLES[page]}</h2>{"".join(rows)}</section>')
    css = ("body{margin:0;padding:32px 36px 36px;background:#04070D;color:#E6EDF6;font:14px/1.4 system-ui,sans-serif;width:1764px}"
           "h1{margin:0 0 4px;font:600 24px/1.2 ui-monospace,monospace;letter-spacing:.2em;text-transform:uppercase}"
           "p.v{margin:0 0 22px;color:#AEBACB;font:13px/1.4 ui-monospace,monospace;letter-spacing:.06em}"
           "section{margin:0 0 24px;padding:16px 16px 6px;border:1px solid #1d3550;border-radius:10px;background:#0A111B}"
           "h2{display:flex;align-items:center;gap:12px;margin:0 0 12px;font:600 17px/1 ui-monospace,monospace;letter-spacing:.16em;text-transform:uppercase;color:#2190FF}"
           "h2 span{display:grid;place-items:center;width:28px;height:28px;border-radius:50%;border:1px solid #2190FF}"
           ".srow{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;margin:0 0 10px}.lbl{flex:none;width:60px;margin:6px 0 0;color:#97A4B8;font:12px/1.5 ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase}"
           "figure{margin:0;display:flex;flex-direction:column;gap:5px}"
           "figure.laptop img{width:300px;height:168.75px}figure.phone img{width:130px;height:281.3px}"
           "img{display:block;border:1px solid #1d3550;border-radius:6px}"
           "figcaption{max-width:130px;font-size:12px;color:#AEBACB}figure.laptop figcaption{max-width:300px}")
    html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>"
            "<h1>JARVIS R10 · Care · mockups, screens 1–4 (M1)</h1>"
            f"<p class='v'>Draft for the owner's approval · {DATE} · the console's own look (Workshop theme), Night and Day · phone 390 × 844 first, laptop 1920 × 1080 (one frame a screen)</p>"
            + "".join(sections) + "</body></html>")
    render(browser, html, MOCKS / "contact-sheet.png", 1836, 1)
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
