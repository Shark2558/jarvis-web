#!/usr/bin/env python3
# docs/plans/r10-mockups/tools/shoot.py -- R10 mockup agent M2's copy of R9.1's shoot.py (docs/plans/r9-1-mockups/tools/
# shoot.py on r9-1-mockups, itself R9's and R8's): screenshots of every mockup state (Playwright + Chromium, Motion Off,
# reduced motion), a check pass on each (console errors, cut text, sideways overflow, a label wider than its box, an icon
# grown past 24 px in a panel button, a phone target under 44 px, a mark outside its picture, WCAG contrast of every
# text line inside the panels, computed from the rendered colours), then the committed pictures:
#   png/<n>-<page>-phone-<theme>.png           one phone sheet per screen and theme: every state, in rows of up to
#                                              STRIP_ROW, captioned (R10 is phone first: Care runs on the phone)
#   png/<n>-<page>-laptop-<state>-<theme>.png  the one full 1920 x 1080 frame per screen and theme (context)
#   contact-sheet.png                          every shot, small, on one page
# The single shots go to shots/ (not committed). Opens the pages as file:// URLs: no server.
# Usage: python -I tools/shoot.py [--only <page>] [--sheet-only] [--chrome <path to chrome>]; then tools/squash.py
# (png/*.png, and contact-sheet.png with --flat).
from __future__ import annotations

import argparse
import json
import re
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
STRIP_ROW = 6
# (number, page, view, states) -- the order of the sheets and the contact sheet
MATRIX = (
    (5, "sleep-incline", "phone", ("sleep-day", "sleep-night", "sleep-usable", "sleep-unusable", "incline-zero",
                                   "incline-measure", "incline-photo", "incline-inside", "incline-below", "incline-unset")),
    (5, "sleep-incline", "laptop", ("incline-inside",)),
    (6, "nebuliser", "phone", ("setup", "part", "joins", "mask-fit", "mask-still", "mask-covers", "mask-low", "mask-high",
                               "mask-unsure", "checklist", "kept")),
    (6, "nebuliser", "laptop", ("mask-covers",)),
    (7, "skin", "phone", ("door", "agree", "photo", "measuring", "result", "review", "history", "timeout")),
    (7, "skin", "laptop", ("result",)),
    (8, "readings-settings", "phone", ("readings", "readings-delete", "settings", "settings-angle")),
    (8, "readings-settings", "laptop", ("readings",)),
)
TITLES = {"sleep-incline": "Sleep-study camera set-up · bed incline", "nebuliser": "Nebuliser", "skin": "Skin tracking",
          "readings-settings": "Readings and Settings"}
STATE_WORDS = {
    "sleep-incline": {"sleep-day": "1 Sleep: the day photo (live)", "sleep-night": "2 Sleep: the night photo (live)",
                      "sleep-usable": "3 Sleep: usable", "sleep-unusable": "4 Sleep: not usable, each fix",
                      "incline-zero": "5 Incline: Zero", "incline-measure": "6 Incline: Measure, hold still",
                      "incline-photo": "7 Incline: the photo way, above", "incline-inside": "8 Incline: inside the range",
                      "incline-below": "9 Incline: below the range", "incline-unset": "10 Incline: angle isn’t set",
                      "incline-inside-laptop": "Incline: inside (laptop)"},
    "nebuliser": {"setup": "1 Set up the kit (live)", "part": "2 Parts: seen, not sure", "joins": "3 The joins you tick",
                  "mask-fit": "4 Mask: face not in the oval", "mask-still": "5 Mask: hold still", "mask-covers": "6 Mask: covers",
                  "mask-low": "7 Mask: low", "mask-high": "8 Mask: high", "mask-unsure": "9 Mask: not sure",
                  "checklist": "10 The checklist fallback", "kept": "11 Kept", "mask-covers-laptop": "Mask: covers (laptop)"},
    "skin": {"door": "1 The passkey door", "agree": "2 The person’s agreement", "photo": "3 The paper and the two taps",
             "measuring": "4 Measuring", "result": "5 Numbers and the ring", "review": "6 Matches what I see?",
             "history": "7 History, behind the passkey", "timeout": "8 The door timed out", "result-laptop": "Numbers and the ring (laptop)"},
    "readings-settings": {"readings": "1 Readings: the line, the checks", "readings-delete": "2 Delete asks first",
                          "settings": "3 Settings: keep, the unit", "settings-angle": "4 Settings: the bed angle",
                          "readings-laptop": "Readings (laptop)"},
}
FULL = {"sleep-incline": "incline-inside", "nebuliser": "mask-covers", "skin": "result", "readings-settings": "readings"}


def words(page: str, view: str, state: str) -> str:
    return STATE_WORDS[page].get(f"{state}-{view}", STATE_WORDS[page][state])


SIZE = {"laptop": (1920, 1080, 1), "phone": (390, 844, 2)}
SAY_SHOTS = {"laptop": "laptop 1920 × 1080", "phone": "phone 390 × 844"}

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
  const chipEl = document.querySelector('.cam-chip');
  const covered = () => false;
  const under = (el) => { if (!chipEl || chipEl.contains(el)) return false; const a = chipEl.getBoundingClientRect(), r = el.getBoundingClientRect();
    return r.top < a.bottom && r.bottom > a.top && r.left < a.right && r.right > a.left; }; // text under the "Camera on" chip: a finding
  const scope = [...document.querySelectorAll('.panel:not(#p-chat), .cam-chip')];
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
    if (under(el)) out.cut.push(`"${text}" under the Camera on chip`);
    if ((cs.overflowX === 'hidden' || cs.overflowX === 'clip' || cs.textOverflow === 'ellipsis') && el.scrollWidth > el.clientWidth + 1) out.cut.push(`"${text}" ${el.scrollWidth}>${el.clientWidth}`);
  }));
  // a label wider than its box (tabs, segments, chips, buttons, the marks' tags, the clip labels)
  document.querySelectorAll('.panel .hp-tab, .panel .seg-opt, .panel .vt-chip, .panel .btn, .r10-tag, .r10-rc span').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width && el.scrollWidth > el.clientWidth + 1) out.cut.push(`label "${el.textContent.trim().slice(0, 32)}" ${el.scrollWidth}>${el.clientWidth}`);
    const p = el.parentElement && el.parentElement.getBoundingClientRect();
    if (p && r.width && (r.right > p.right + 1 && getComputedStyle(el.parentElement).overflowX !== 'visible')) out.cut.push(`"${el.textContent.trim().slice(0, 32)}" past its box`);
  });
  // the marks' tags must stay inside the still
  document.querySelectorAll('.r10-stage, .r10-kitpic').forEach((s) => { const b = s.getBoundingClientRect(); s.querySelectorAll('.r10-tag, .r10-badge, .r10-spot').forEach((t) => { const r = t.getBoundingClientRect();
    if (r.left < b.left - 1 || r.right > b.right + 1 || r.top < b.top - 1 || r.bottom > b.bottom + 1) out.cut.push(`mark "${t.textContent.trim().slice(0, 24) || t.className}" outside its picture`); }); });
  document.querySelectorAll('.panel .btn svg').forEach((s) => { const r = s.getBoundingClientRect(); if (r.width > 24 || r.height > 24) out.cut.push(`icon ${Math.round(r.width)} px in "${s.parentElement.textContent.trim().slice(0, 32)}"`); });
  if (phone) document.querySelectorAll('.panel button, .panel select, .panel input:not(.opt-in):not([type=checkbox]):not([type=radio]), .panel .seg-opt, .panel label.vopt').forEach((el) => {
    const r = el.getBoundingClientRect(); if (!r.width || r.bottom < 0 || r.top > innerHeight || el.closest('.ptitle') || covered(el)) return;
    if (r.height < 43.5 || r.width < 43.5) out.small.push(`${Math.round(r.width)}x${Math.round(r.height)} "${(el.getAttribute('aria-label') || el.textContent).trim().slice(0, 28)}"`);
  });
  document.querySelectorAll('.panel:not(#p-chat) .pbody').forEach((b) => { if (b.scrollWidth > b.clientWidth + 1) out.wide.push(`${b.closest('.panel').id} ${b.scrollWidth}>${b.clientWidth}`); });
  if (document.documentElement.scrollWidth > innerWidth + 1) out.wide.push(`page ${document.documentElement.scrollWidth}>${innerWidth}`);
  out.min = Math.round(out.min * 100) / 100;
  return out;
}
"""
# the care scan (the plan's 6.3): R8's NOT_MEDICAL (jarvis.coach.words) plus R10's CARE_NOT_MEDICAL additions, matched
# as jarvis.coach.words does (a plain substring that starts on a word boundary), over every word a panel shows or labels
NOT_MEDICAL = ("you have", "you may have", "you might have", "you suffer", "diagnos", "disease", "disorder", "condition is",
               "hypertension", "hypotension", "arrhythmi", "normal range", "abnormal", "healthy range", "risk of", "mg", "dose",
               "dosage", "take your", "tablet", "pill", "medicine", "medication", "prescri", "treat", "cure", "therapy for",
               "symptom", "injury is", "you are sick", "illness",
               "infection", "infected", "inflam", "ulcer", "heal", "wound is", "leak", "allerg", "dermatit", "rash is",
               "fever is", "febrile", "apnoea", "apnea", "you need", "should be", "is safe", "safe home", "puff", "drug",
               "steroid", "antibiotic", "paracetamol", "ml of")
_WORDISH = [(w, re.compile(rf"(?<![a-z]){re.escape(w)}")) for w in NOT_MEDICAL]
WORDS_JS = r"""
() => [...document.querySelectorAll('.panel:not(#p-chat)')].map((p) => p.innerText + ' ' +
  [...p.querySelectorAll('[aria-label]')].map((e) => e.getAttribute('aria-label')).join(' ') + ' ' +
  [...p.querySelectorAll('svg text')].map((e) => e.textContent).join(' ')).join(' ')
"""


def medical_hits(text: str) -> list[str]:
    low = text.lower()
    return [w for w, rx in _WORDISH if rx.search(low)]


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
        res["words"] = medical_hits(pg.evaluate(WORDS_JS))
        report[out] = res
        bad = res["contrast"] or res["cut"] or res["wide"] or res["small"] or res["words"] or errs
        problems += 1 if bad else 0
        print(f"{'!!' if bad else 'ok'} {out}  min contrast {res['min']}" + (f"  {json.dumps({k: v for k, v in res.items() if v and k != 'min'})}" if bad else ""))
        ctx.close()
    (HERE / "check-report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return problems


SHEET_CSS = ("body{margin:0;padding:28px 32px 32px;background:#04070D;color:#E6EDF6;font:15px/1.4 system-ui,sans-serif}"
             ".row + .row{margin-top:24px}"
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
    """One sheet per screen and theme: every phone state, in rows of up to STRIP_ROW, captioned; the laptop's one frame."""
    PNG.mkdir(exist_ok=True)
    for num, page, view, states in MATRIX:
        if only and page != only:
            continue
        if view == "laptop":  # the one full frame per screen and theme
            for theme in THEMES:
                f = name(num, page, view, FULL[page], theme)
                shutil.copyfile(SHOTS / f, PNG / f)
            print(f"frame {num}-{page}-laptop-{FULL[page]}-{{night,day}}.png")
            continue
        for theme in THEMES:
            rows = [states[k:k + STRIP_ROW] for k in range(0, len(states), STRIP_ROW)]
            figs = "".join("<div class='row'>" + "".join(
                f'<figure><figcaption><b>{words(page, view, s)}</b></figcaption>'
                f'<img src="shots/{name(num, page, view, s, theme)}" width="390" height="844" alt=""></figure>' for s in row) + "</div>"
                for row in rows)
            width = 64 + min(len(states), STRIP_ROW) * 390 + (min(len(states), STRIP_ROW) - 1) * 24
            html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{SHEET_CSS}</style></head><body>"
                    f"<h1>{num} · {TITLES[page]}</h1><p class='v'>JARVIS R10 mockup · {SAY_SHOTS[view]} · {theme}"
                    f" · draft for the owner's approval, {DATE}</p>{figs}</body></html>")
            render(browser, html, PNG / f"{num}-{page}-{view}-{theme}.png", width, 2)
        print(f"sheet {num}-{page}-{view}-{{night,day}}.png")


def sheet(browser) -> None:
    """Every shot of every screen, small, on one page."""
    sections = []
    for num in sorted({m[0] for m in MATRIX}):
        rows = []
        for theme in THEMES:  # one row per theme: the phone's states, then the laptop's frame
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
           "figure.laptop img{width:300px;height:168.75px}figure.phone img{width:120px;height:259.7px}"
           "img{display:block;border:1px solid #1d3550;border-radius:6px}"
           "figcaption{max-width:120px;font-size:12px;color:#AEBACB}figure.laptop figcaption{max-width:300px}")
    html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>"
            "<h1>JARVIS R10 · Care · mockups 5 to 8</h1>"
            f"<p class='v'>Draft for the owner's approval · {DATE} · the console's own look (Workshop theme), Night and Day · phone 390 × 844 first, laptop 1920 × 1080 for context</p>"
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
