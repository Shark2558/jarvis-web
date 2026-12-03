# tests/test_r10_d_pane.py -- R10 builder D (docs/plans/r10-care.md v10.0.2 sections 4.3, 6.1, 7.2 row D; seams S7, S11):
# the Camera -> Care pane and its two parts, run in Node on a small fake page (HARNESS below: a fake DOM, a fake camera,
# a fake JarvisVision that records every task and photo, a fake JarvisMobile.api that records every request, a fake
# JarvisPasskey). Plan 7.2's row D, proved here:
#   - the blur draws BEFORE any photo shows: R13's face and objects run on the photo first, the shown canvas is a NEW
#     one with every face (grown by a quarter) and personal thing pixelated, never the photo itself; when the blur
#     can't run, no photo is shown at all (fail closed)
#   - the photo is emptied (its pixels dropped) on Confirm, Retake and Back
#   - skin opens only after the passkey (for "Me" too: the Workshop's decision): JarvisPasskey.prove('care_open', who)
#     comes first, a refused or missing passkey sends nothing, every skin request carries the view token, and the door
#     shuts by itself after 5 minutes with nothing of the skin left on screen
#   - only numbers in any request: numbersOnly() refuses a picture, a point, a box or a long string, and every request
#     the flows make passes it
# The screens themselves are proved in tests/browser/test_r10_care_pane.py (Chromium, 390 x 844 and 1920 x 1080).
# ruff: noqa: E501 -- JavaScript quoted word for word
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
from r7_jsguard import tokens

from jarvis.coach.care import words as care_words
from jarvis.coach.usecases import BY_ID, CARE_USES

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
PANE = "console-coach-care.js"
PEOPLE = "console-coach-care-people.js"
CHECKS = "console-coach-care-checks.js"
MINE = (PANE, PEOPLE, CHECKS)

HARNESS = r"""
// a small fake page: enough DOM for the Care pane, its parts, the camera, the engine and the console's api
const LOG = []; let N = 0;
const camel = (s) => s.replace(/-([a-z])/g, (_, c) => c.toUpperCase());
class Node0 { constructor() { this.parentNode = null; this.children = []; this.nodeType = 1; } }
class Text0 { constructor(t) { this.nodeType = 3; this.data = String(t); this.parentNode = null; } get textContent() { return this.data; } set textContent(v) { this.data = String(v); } remove() { if (this.parentNode) this.parentNode._drop(this); } }
class El extends Node0 {
  constructor(tag) {
    super(); this.tagName = String(tag).toUpperCase(); this.attrs = {}; this.style = {}; this._ev = {}; this.__id = ++N;
    this.value = ''; this.checked = false; this.disabled = false; this.width = 300; this.height = 150; this.hidden = false;
    const el = this;
    this.dataset = new Proxy({}, { set(o, k, v) { o[k] = String(v); el.attrs['data-' + k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase())] = String(v); return true; } });
    this.classList = { add: (...c) => c.forEach((x) => { if (!el._cls().includes(x)) el.attrs.class = [...el._cls(), x].join(' '); }),
      remove: (...c) => { el.attrs.class = el._cls().filter((x) => !c.includes(x)).join(' '); },
      toggle: (c, on) => { const has = el._cls().includes(c), want = on === undefined ? !has : !!on; if (want) el.classList.add(c); else el.classList.remove(c); return want; },
      contains: (c) => el._cls().includes(c) };
  }
  _cls() { return String(this.attrs.class || '').split(/\s+/).filter(Boolean); }
  get className() { return this.attrs.class || ''; } set className(v) { this.attrs.class = String(v); }
  get id() { return this.attrs.id || ''; } set id(v) { this.attrs.id = String(v); }
  get htmlFor() { return this.attrs.for || ''; } set htmlFor(v) { this.attrs.for = String(v); }
  get childNodes() { return this.children; }
  get textContent() { return this.children.map((c) => c.textContent).join(''); }
  set textContent(v) { this.children.forEach((c) => { c.parentNode = null; }); this.children = v === '' ? [] : [this._node(String(v))]; this.children.forEach((c) => { c.parentNode = this; }); }
  get innerText() { return this.hidden ? '' : this.children.map((c) => (c.nodeType === 3 ? c.data : c.innerText)).join(' '); }
  get selectedOptions() { return this.children.filter((o) => o.selected); }
  get options() { return this.children; }
  get open() { return !!this.attrs.open; }
  get clientWidth() { return 100; } get clientHeight() { return 100; }
  _node(x) { return x instanceof Node0 || x instanceof Text0 ? x : new Text0(x); }
  _drop(c) { this.children = this.children.filter((x) => x !== c); c.parentNode = null; }
  _add(list, at) { const nodes = list.filter((x) => x !== null && x !== undefined).map((x) => this._node(x)); nodes.forEach((n) => { if (n.parentNode) n.parentNode._drop(n); n.parentNode = this; LOG.push(['append', this.__id, n.__id || 0, n.tagName || 'text']); }); if (at === 0) this.children.unshift(...nodes); else this.children.push(...nodes); }
  append(...xs) { this._add(xs); } prepend(...xs) { this._add(xs, 0); }
  replaceChildren(...xs) { this.children.forEach((c) => { c.parentNode = null; }); this.children = []; this._add(xs); }
  replaceWith(x) { const p = this.parentNode; if (!p) return; const i = p.children.indexOf(this); const n = p._node(x); if (n.parentNode) n.parentNode._drop(n); p.children[i] = n; n.parentNode = p; this.parentNode = null; }
  remove() { if (this.parentNode) this.parentNode._drop(this); }
  contains(x) { for (let n = x; n; n = n.parentNode) if (n === this) return true; return false; }
  setAttribute(k, v) { if (k === 'hidden') this.hidden = true; else this.attrs[k] = String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; } hasAttribute(k) { return k in this.attrs; } removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(t, f) { (this._ev[t] = this._ev[t] || []).push(f); } removeEventListener(t, f) { this._ev[t] = (this._ev[t] || []).filter((x) => x !== f); }
  dispatchEvent(e) { e.target = e.target || this; (this._ev[e.type] || []).slice().forEach((f) => f(e)); return true; }
  click() {
    if (this.disabled) return;
    if (this.tagName === 'LABEL' && this.htmlFor) { const t = DOC.getElementById(this.htmlFor); if (t) t.click(); return; }
    if (this.tagName === 'INPUT' && (this.type === 'radio' || this.type === 'checkbox')) { this.checked = this.type === 'radio' ? true : !this.checked; this.dispatchEvent({ type: 'change' }); }
    this.dispatchEvent({ type: 'click', preventDefault() {}, stopPropagation() {} });
  }
  focus() { DOC.activeElement = this; } scrollIntoView() {} setPointerCapture() {} showModal() { this.attrs.open = ''; } close() { delete this.attrs.open; this.dispatchEvent({ type: 'close' }); }
  getBoundingClientRect() { return { left: 0, top: 0, width: 100, height: 100, right: 100, bottom: 100 }; }
  closest(sel) { for (let n = this; n && n instanceof El; n = n.parentNode) if (match(n, sel)) return n; return null; }
  querySelectorAll(sel) { const out = []; const walk = (n) => n.children.forEach((c) => { if (c instanceof El) { if (match(c, sel)) out.push(c); walk(c); } }); walk(this); return out; }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  getContext() { // a canvas's 2d context: every draw recorded (which canvas drew which, and where)
    if (this.tagName !== 'CANVAS') return null;
    const me = this; me.ops = me.ops || [];
    return { set imageSmoothingEnabled(v) {}, get imageSmoothingEnabled() { return true; },
      drawImage: (src, ...n) => { me.ops.push({ src: src && src.__id, n }); LOG.push(['draw', me.__id, src && src.__id, n.length]); } };
  }
}
function one(el, part) { // tag#id.class[attr="v"][attr]
  const m = part.match(/^([a-z0-9]*)((?:[#.][\w-]+|\[[^\]]+\])*)$/i);
  if (!m) return false;
  if (m[1] && el.tagName !== m[1].toUpperCase()) return false;
  for (const q of m[2].match(/[#.][\w-]+|\[[^\]]+\]/g) || []) {
    if (q[0] === '#' && el.id !== q.slice(1)) return false;
    if (q[0] === '.' && !el._cls().includes(q.slice(1))) return false;
    if (q[0] === '[') { const [, k, v] = q.match(/^\[([\w-]+)(?:="([^"]*)")?\]$/); if (!(k in el.attrs) || (v !== undefined && el.attrs[k] !== v)) return false; }
  }
  return true;
}
function match(el, sel) {
  return sel.split(',').some((s) => { const parts = s.trim().split(/\s+/); if (!one(el, parts[parts.length - 1])) return false;
    let n = el.parentNode; for (let i = parts.length - 2; i >= 0; i -= 1) { while (n && !(n instanceof El && one(n, parts[i]))) n = n.parentNode; if (!n) return false; n = n.parentNode; } return true; });
}
const DOC = { activeElement: null, _ev: {}, head: new El('head'), body: new El('body'),
  createElement: (t) => new El(t), createElementNS: (_, t) => new El(t), createTextNode: (t) => new Text0(t),
  addEventListener(t, f) { (this._ev[t] = this._ev[t] || []).push(f); }, dispatchEvent(e) { (this._ev[e.type] || []).forEach((f) => f(e)); },
  getElementById(id) { return this.body.querySelector('#' + id); }, querySelector(s) { return this.head.querySelector(s) || this.body.querySelector(s); },
  contains(x) { return this.body.contains(x); } };
globalThis.document = DOC;
const panel = new El('div'); panel.id = 'p-camera'; DOC.body.append(panel);
const host = new El('div'); panel.append(host);
const REQ = [], PROVES = [], STILLS = [], RUNS = [];
const SC = JSON.parse(process.argv[2]);
const at = Date.parse('2026-12-03T13:35:00Z'); let shift = 0;
const realNow = Date.now; Date.now = () => realNow() + shift;
const care = { sealed: true, rev: 1, mask_live: false, people: SC.people || [], settings: { keep_days: { readings: 90, skin: 30 }, unit: 'C' },
  statements: { version: 'cc1', adult: '{name} agreed.', child: '{name} is a child.' }, checks: { everyone: ['thermo', 'fall-survey'], for_someone: ['sleep-setup', 'bed-incline', 'nebuliser', 'skin'] }, sources: [] };
const answer = (path, o) => {
  const m = (o && o.method) || (o && o.body !== undefined ? 'POST' : 'GET');
  REQ.push({ path, method: m, body: o && o.body !== undefined ? o.body : null, headers: (o && o.headers) || {} });
  LOG.push(['api', m + ' ' + path]);
  if (path === '/v1/care') return care;
  if (path.startsWith('/v1/care/readings?')) return { readings: SC.readings || [] };
  if (path === '/v1/care/readings') return { kept: { id: 'cr_000000000001', at: new Date(at).toISOString() } };
  if (path === '/v1/care/skin/open') return { token: 'view-token-1', expires_in: 300 };
  if (path.startsWith('/v1/care/skin')) return { skin: [] };
  return {};
};
let camOn = false;
const frame = () => { const c = new El('canvas'); c.width = 640; c.height = 480; c.kind = 'frame'; return c; };
globalThis.window = globalThis;
Object.defineProperty(globalThis, 'navigator', { configurable: true, value: { onLine: true, userAgent: 'Node' } });
globalThis.MutationObserver = class { observe() {} };
globalThis.matchMedia = () => ({ matches: true });
globalThis.JarvisMobile = { api: async (p, o) => answer(p, o), mk: (t) => new El(t) };
globalThis.JarvisCamera = { live: () => camOn, start: async () => { camOn = true; return { video: new El('video'), frame }; }, frame: () => (camOn ? frame() : null),
  stop: () => { camOn = false; }, photo: async () => null, onChange: () => () => {} };
const blurFails = SC.blur === 'fails';
globalThis.JarvisVision = { use() {}, reset() {}, tasks: () => [],
  still: async (tasks, photo, o) => { STILLS.push({ tasks, uses: o.uses, setup: o.setup || null, photo: photo.__id }); LOG.push(['still', photo.__id]); },
  tally: (id) => (SC.tallies && SC.tallies[id]) || { view: [], tally: null },
  run: async (task, photo) => { RUNS.push(task); LOG.push(['run', task, photo.__id]);
    if (task === 'face') { if (blurFails) throw new Error('not installed'); return { ok: true, data: { found: true, count: 1, boxes: [{ x: 0.4, y: 0.1, w: 0.2, h: 0.2 }] } }; }
    if (task === 'objects') return { ok: true, data: { objects: [{ label: 'handbag', score: 0.9, box: { x: 0.6, y: 0.6, w: 0.1, h: 0.1 } }, { label: 'chair', score: 0.9, box: { x: 0.1, y: 0.5, w: 0.3, h: 0.4 } }] } };
    return { ok: true, data: { lab: { l: 50, a: 10, b: 10 } } }; } };
globalThis.JarvisPasskey = { supported: () => SC.passkey !== 'unsupported', message: () => 'The passkey check was stopped.',
  prove: async (purpose, target) => { PROVES.push([purpose, target]); LOG.push(['prove', purpose, target]); if (SC.passkey === 'refuse') throw new Error('no'); return { challenge_id: 'ch_1', credential: { id: 'c1', rawId: 'AAAA' } }; } };
const settle = async (n) => { for (let i = 0; i < (n || 12); i += 1) await new Promise((r) => setTimeout(r, 0)); };
const all = (sel) => host.querySelectorAll(sel);
const button = (text) => all('button').find((b) => b.textContent.trim() === text && !b.hidden);
const press = async (text) => { const b = button(text); if (!b) throw new Error('no button: ' + text + ' in ' + host.innerText.slice(0, 400)); b.click(); await settle(); };
let modes = null;
globalThis.JarvisCameraModes = { register(id, m) { modes = m; m.mount(host, { signedIn: () => true }); return true; } };
const base = (process.argv[3] || '');
const pane = await import(base + 'console-coach-care.js');
await settle();
const out = { log: LOG, req: REQ, proves: PROVES, stills: STILLS, runs: RUNS };
const start = async (id) => { const b = all('button').find((x) => x.attrs['data-check'] === id); b.click(); await settle(20); };
const photoOf = () => { const s = STILLS[0]; return s ? findCanvas(s.photo) : null; };
const CANVASES = new Map(); const mkCanvas = DOC.createElement;
DOC.createElement = (t) => { const e = mkCanvas(t); if (String(t).toLowerCase() === 'canvas') CANVASES.set(e.__id, e); return e; };
const findCanvas = (id) => CANVASES.get(id) || null;
if (SC.run === 'thermo') {
  await start('thermo');
  await press('Take the photo');
  await settle(20);
  const p = photoOf();
  out.photoBefore = p ? p.width : -1;
  out.text = host.innerText;
  if (SC.end === 'Back') { all('.r9-back')[0].click(); await settle(); } else await press(SC.end);
  await settle(20);
  out.photoAfter = p ? p.width : -1;
  out.canvasesLeft = [...CANVASES.values()].filter((c) => c.width > 0 && c.kind !== 'frame' && host.contains(c)).length;
  out.after = host.innerText;
}
if (SC.run === 'survey') {
  await start('fall-survey');
  await press('Start');
  await press('Take the photo');
  await settle(30);
  const fig = host.querySelector('.r10-still'), shown = fig ? fig.querySelector('canvas') : null, p = photoOf();
  out.shown = shown ? { id: shown.__id, isPhoto: !!p && shown === p, ops: shown.ops || [] } : null;
  out.photo = p ? p.__id : null;
  out.noBlur = host.innerText.includes('isn’t shown');
  out.text = host.innerText;
  if (SC.then) { // R10 review: the next photo, or a retake: this photo goes at once (its pixels and its blurred copy)
    out.photoBefore = p ? p.width : -1; out.shownBefore = shown ? shown.width : -1;
    await press(SC.then); await settle(30);
    out.photoAfter = p ? p.width : -1; out.shownAfter = shown ? shown.width : -1;
  }
}
if (SC.run === 'skin') {
  await start('skin');
  out.before = host.innerText;
  await press('Open with your passkey');
  await settle(20);
  out.opened = host.innerText;
  if (SC.then === 'history') { await press('Earlier results'); await settle(20); }
  if (SC.then === 'timeout') { shift = 301000; await new Promise((r) => setTimeout(r, 1300)); await settle(); out.closed = host.innerText; }
}
if (SC.run === 'unit') {
  out.ok = SC.bodies.map(([path, body]) => pane.numbersOnly(body, path));
  out.asks = SC.paths.map((p) => pane.ASKS.test(p));
  out.tasks = pane.TASKS;
  const photo = new El('canvas'); photo.width = 400; photo.height = 300;
  const made = [];
  const deps = { vision: globalThis.JarvisVision, canvas: (w, h) => { const c = new El('canvas'); c.width = w; c.height = h; made.push(c); return c; } };
  const blurred = await pane.masked(photo, deps);
  out.masked = blurred ? { isPhoto: blurred === photo, ops: blurred.ops, made: made.length } : null;
  out.grown = pane.grown({ x: 0.4, y: 0.1, w: 0.2, h: 0.2 }, 0.25);
  out.L = Object.fromEntries(Object.entries(pane.L).map(([k, v]) => [k, typeof v === 'function' ? (k === 'range' ? v('A', 1, 2) : v('A')) : v]));
  const t0 = Date.now(), door = pane.skinDoor('me', { api: async (p, o) => answer(p, o), passkey: globalThis.JarvisPasskey, now: () => t0 + shift });
  out.doorBefore = door.isOpen();
  try { await door.api('/v1/care/skin?who=me'); out.closedCall = 'sent'; } catch (e) { out.closedCall = e.message; }
  await door.open();
  out.doorOpen = door.isOpen(); out.left = door.left();
  await door.api('/v1/care/skin?who=me');
  shift = 300001;
  out.doorAfter = door.isOpen();
  try { await door.api('/v1/care/skin?who=me'); out.lateCall = 'sent'; } catch (e) { out.lateCall = e.message; }
  door.close();
}
if (SC.run === 'readings') { // R10 review: the chosen person's readings, opened from Care's home
  const b = all('button').find((x) => x.attrs['data-view'] === 'readings'); b.click(); await settle(30);
  out.text = host.innerText;
}
if (SC.run === 'voice') { // I1 (D13): a result is read only with Voice on, through S16's speak()
  const SPOKEN = [];
  globalThis.speechSynthesis = { cancel() {}, speak(u) { SPOKEN.push(u.text); } };
  globalThis.SpeechSynthesisUtterance = class { constructor(t) { this.text = t; } };
  out.said = {};
  for (const mode of ['always', 'voice', 'never', 'none']) {
    globalThis.JarvisVoice = mode === 'none' ? undefined : { device: () => ({ speak: mode }) };
    SPOKEN.length = 0; out.said[mode] = [await pane.say('Is this right? 37.8 degrees Celsius.'), SPOKEN.slice()];
  }
}
for (const t of Object.values(globalThis)) { if (t && t.unref) t.unref(); }
process.stdout.write(JSON.stringify(out));
process.exit(0);
"""


def _node(scenario: dict[str, Any], tmp_path: Path) -> dict[str, Any]:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    script = tmp_path / "harness.mjs"
    script.write_text(HARNESS, encoding="utf-8")
    done = subprocess.run(
        [node, str(script), json.dumps(scenario), STATIC.as_uri() + "/"],
        capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr[-3000:]
    out: dict[str, Any] = json.loads(done.stdout)
    return out


def _read(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def _code(name: str) -> str:
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", _read(name), flags=re.S)


THERMO = {
    "view": [],
    "tally": {
        "started_at": 1764768900,
        "ended_at": 1764768905,
        "temp_c10": 378,
        "unit": "C",
        "read": "camera",
        "corrected": False,
        "score": 93,
    },
}
SURVEY = {"view": [{"kind": "checklist", "items": [{"text": "Furniture in the way", "why": "A chair covers part of the path.", "ok": None, "x": 0.4, "y": 0.66}]}],
          "tally": {"started_at": 1764768900, "ended_at": 1764768905, "room": "bedroom", "seen": {"furniture": 1, "floor": 0, "pet": 0, "dim": False}, "said_not": 0, "ticks": [], "photos": 1}}  # fmt: skip


def _bodies_ok(out: dict[str, Any]) -> None:
    """Every request the flow made: only numbers, flags, fixed labels and short words (never a picture or a point)."""
    for r in out["req"]:
        text = json.dumps(r["body"])
        assert "data:" not in text and "blob:" not in text, r
        assert not re.search(
            r'"(?:x|y|box|boxes|points?|taps?|photo|image|frame|pixels)"\s*:', text
        ), r
        assert len(text) <= 2048 or r["path"] in ("/v1/care/skin/open",), r


# ---- the blur draws before any photo shows -------------------------------------------------------------------------------
def test_the_blur_is_drawn_on_a_new_canvas_from_face_and_objects_and_fails_closed(
    tmp_path: Path,
) -> None:
    out = _node({"run": "unit", "bodies": [], "paths": []}, tmp_path)
    m = out["masked"]
    assert m is not None and m["isPhoto"] is False  # a NEW canvas, never the photo itself
    assert out["runs"][:2] == [
        "face",
        "objects",
    ]  # R13's face and the objects task, run by the pane
    # the photo drawn whole, then each box (the face and the handbag; never the chair) redrawn from a small copy
    assert len(m["ops"]) == 3 and m["ops"][0]["n"] == [0, 0, 400, 300] and m["made"] == 3
    face = m["ops"][1]["n"][
        4:
    ]  # the face box grown by a quarter: x 0.375..0.625, y 0.075..0.325 of 400 x 300
    assert face == [150, 22, 100, 76]
    g = out["grown"]
    assert round(g["x"], 3) == 0.375 and round(g["w"], 3) == 0.25 and round(g["y"], 3) == 0.075


def test_the_survey_shows_only_the_blurred_copy_after_both_tasks_ran(tmp_path: Path) -> None:
    out = _node({"run": "survey", "tallies": {"fall-survey": SURVEY}}, tmp_path)
    shown = out["shown"]
    assert shown is not None and shown["isPhoto"] is False and out["photo"] is not None
    assert (
        shown["ops"][0]["src"] == out["photo"] and len(shown["ops"]) == 3
    )  # the photo, then the face and the bag
    log = out["log"]
    first_shown = next(i for i, e in enumerate(log) if e[0] == "append" and e[2] == shown["id"])
    runs = [i for i, e in enumerate(log) if e[0] == "run" and e[1] in ("face", "objects")]
    draws = [i for i, e in enumerate(log) if e[0] == "draw" and e[1] == shown["id"]]
    assert (
        len(runs) == 2 and max(runs) < min(draws) and max(draws) < first_shown
    )  # blurred, THEN shown
    assert (
        "This is not a safety inspection." in out["text"]
        and care_words.BLURRED.replace("'", "’") in out["text"]
    )
    assert "Furniture in the way" in out["text"] and "Yes, a hazard" in out["text"]
    _bodies_ok(out)


def test_when_the_blur_cant_run_no_photo_is_shown(tmp_path: Path) -> None:
    out = _node({"run": "survey", "blur": "fails", "tallies": {"fall-survey": SURVEY}}, tmp_path)
    assert out["shown"] is None and out["noBlur"] is True
    assert (
        "Furniture in the way" in out["text"]
    )  # the check still ran on the photo, which was never shown


# ---- the photo is emptied on Confirm, Retake and Back ------------------------------------------------------------------
@pytest.mark.parametrize("end", ["Confirm", "Retake", "Back"])
def test_the_photo_is_emptied_on_confirm_retake_and_back(tmp_path: Path, end: str) -> None:
    out = _node({"run": "thermo", "end": end, "tallies": {"thermo": THERMO}}, tmp_path)
    assert out["photoBefore"] > 0 and "37.8" in out["text"] and "Is this right?" in out["text"]
    assert out["photoAfter"] == 0  # the pixels are gone
    assert out["canvasesLeft"] == 0  # and every copy drawn on screen (the small one on the card)
    posts = [r for r in out["req"] if r["method"] == "POST"]
    if end == "Confirm":
        assert [p["path"] for p in posts] == ["/v1/care/readings"]
        body = posts[0]["body"]
        assert body["use"] == "thermo" and body["who"] == "me" and body["confirmed"] is True
        assert set(body["tally"]) == {
            "started_at",
            "ended_at",
            "temp_c10",
            "unit",
            "read",
            "corrected",
            "score",
        }
        assert body["tally"]["temp_c10"] == 378 and body["tally"]["read"] == "camera"
    else:
        assert posts == []  # nothing is kept before Confirm
    _bodies_ok(out)


@pytest.mark.parametrize("n", [1, 3])
def test_one_thermometer_reading_is_the_last_reading_never_last_1_readings(
    tmp_path: Path, n: int
) -> None:
    """R10 review: with one reading kept, Readings said "Last 1 readings"."""
    rows = [{"id": f"cr_00000000000{i}", "at": f"2026-12-0{i + 1}T08:00:00+00:00", "use": "thermo",
             "who": "me", "tally": THERMO["tally"]} for i in range(n)]  # fmt: skip
    amma = {"id": "cp_0123456789ab", "name": "Amma", "relation": "family", "age_group": "adult",
            "child": False, "consent_at": "2026-12-01T00:00:00+00:00"}  # fmt: skip
    out = _node({"run": "readings", "people": [amma], "readings": rows}, tmp_path)
    assert "Last 1 readings" not in out["text"]
    assert ("Last reading" if n == 1 else "Last 3 readings") in out["text"], out["text"][:600]


@pytest.mark.parametrize("then", ["Retake", "Next photo"])
def test_a_survey_photo_is_emptied_on_retake_and_on_the_next_photo(
    tmp_path: Path, then: str
) -> None:
    """R10 review: the survey kept its photo (unblurred, in memory) after Retake or Next photo
    until another was taken or he went back; it goes at once now, its blurred copy with it."""
    out = _node({"run": "survey", "then": then, "tallies": {"fall-survey": SURVEY}}, tmp_path)
    assert out["photoBefore"] > 0 and out["shownBefore"] > 0
    assert out["photoAfter"] == 0 and out["shownAfter"] == 0
    assert [r["path"] for r in out["req"] if r["method"] == "POST"] == []  # nothing kept
    _bodies_ok(out)


# ---- skin opens only after the passkey, for "Me" too; the door shuts after 5 minutes -----------------------------------
def test_skin_asks_the_passkey_first_then_opens_with_its_proof(tmp_path: Path) -> None:
    out = _node({"run": "skin", "then": "history"}, tmp_path)
    assert care_words.SKIN_DOOR.replace("'", "’") in out["before"]
    assert out["proves"] == [["care_open", "me"]]
    log = [e for e in out["log"] if e[0] in ("prove", "api")]
    skin = [i for i, e in enumerate(log) if e[0] == "api" and "/v1/care/skin" in e[1]]
    assert skin and log.index(["prove", "care_open", "me"]) < min(
        skin
    )  # the passkey before any skin request
    opened = [r for r in out["req"] if r["path"] == "/v1/care/skin/open"]
    assert (
        len(opened) == 1
        and opened[0]["body"]["who"] == "me"
        and opened[0]["body"]["proof"]["challenge_id"] == "ch_1"
    )
    listed = [r for r in out["req"] if r["path"].startswith("/v1/care/skin?")]
    assert listed and all(r["headers"].get("X-Care-View") == "view-token-1" for r in listed)
    assert "Only with your agreement." in out["opened"] and "left" in out["opened"]


@pytest.mark.parametrize("passkey", ["refuse", "unsupported"])
def test_without_the_passkey_skin_sends_nothing(tmp_path: Path, passkey: str) -> None:
    out = _node({"run": "skin", "passkey": passkey}, tmp_path)
    assert [r for r in out["req"] if "/skin" in r["path"]] == []
    assert (
        "Only with your agreement." not in out["opened"]
        and "Open with your passkey" in out["opened"]
    )


def test_the_skin_door_shuts_after_five_minutes_and_leaves_nothing_on_screen(
    tmp_path: Path,
) -> None:
    out = _node({"run": "skin", "then": "timeout"}, tmp_path)
    assert (
        "Closed after 5 minutes" in out["closed"]
        and "Open again with your passkey" in out["closed"]
    )
    assert "agreement" not in out["closed"] and "left" not in out["closed"]


def test_the_door_itself_refuses_before_open_and_after_its_five_minutes(tmp_path: Path) -> None:
    out = _node({"run": "unit", "bodies": [], "paths": []}, tmp_path)
    assert out["doorBefore"] is False and out["closedCall"] == "Open it with your passkey first."
    assert out["doorOpen"] is True and out["left"] == 300
    assert out["doorAfter"] is False and out["lateCall"] == "Open it with your passkey first."
    sent = [r for r in out["req"] if r["path"].startswith("/v1/care/skin")]
    assert [r["path"] for r in sent] == [
        "/v1/care/skin/open",
        "/v1/care/skin?who=me",
    ]  # nothing before, nothing after
    assert sent[1]["headers"] == {"X-Care-View": "view-token-1"}


# ---- only numbers in any request -----------------------------------------------------------------------------------------
NUMBERS = [
    (
        "/v1/care/readings",
        {"use": "thermo", "who": "me", "tally": THERMO["tally"], "confirmed": True},
        True,
    ),
    (
        "/v1/care/readings",
        {
            "use": "skin",
            "who": "me",
            "tally": {"reach_d10": [10, 12, 14, 19, 11, 10, 10, 13], "change_d10": 68},
        },
        True,
    ),
    (
        "/v1/care/people",
        {
            "name": "Amma",
            "relation": "family",
            "age_group": "adult",
            "given_by": "self",
            "consent_version": "cc1",
            "confirm": True,
        },
        True,
    ),
    (
        "/v1/care/people/cp_0123456789ab",
        {
            "references": {
                "parts": [{"part": "cup", "shares": [0.1, 0.2], "lab": [50, 1, 2]}],
                "mask": [],
            }
        },
        True,
    ),
    (
        "/v1/care/skin/open",
        {"who": "me", "proof": {"challenge_id": "ch_1", "credential": {"id": "c" * 600}}},
        True,
    ),
    (
        "/v1/care/readings",
        {
            "use": "fall-survey",
            "who": "me",
            "tally": {"box": {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4}},
        },
        False,
    ),
    (
        "/v1/care/readings",
        {"use": "bed-incline", "who": "me", "tally": {"taps": [[0.1, 0.2]]}},
        False,
    ),
    ("/v1/care/readings", {"use": "skin", "who": "me", "tally": {"x": 0.5}}, False),
    (
        "/v1/care/readings",
        {"use": "thermo", "who": "me", "photo": "data:image/jpeg;base64,/9j/4AAQ"},
        False,
    ),
    ("/v1/care/readings", {"use": "thermo", "who": "me", "note": "A" * 65}, False),
    (
        "/v1/care/readings",
        {"use": "thermo", "who": "me", "proof": {"challenge_id": "x"}},
        False,
    ),  # a proof only rides the passkey routes
    ("/v1/care/readings", {"use": "thermo", "list": list(range(41))}, False),
]


def test_only_numbers_flags_and_short_words_pass_the_request_guard(tmp_path: Path) -> None:
    paths = ["/v1/care", "/v1/care/people/cp_0123456789ab", "/v1/care/readings?who=me&days=30", "/v1/care/readings/cr_0123456789ab",
             "/v1/care/skin/open", "/v1/care/skin?who=cp_0123456789ab", "/v1/care/settings", "/v1/faces",
             "/v1/care/people/me", "/v1/care/skin/sk_0123456789ab?who=me",  # I1: Me's set-up, one skin result
             "/v1/kitchen/meals", "/v1/care/readings?who=fp_0123456789ab&days=30", "/v1/coach/results", "/v1/care/skin/x",
             "/v1/care/skin/sk_0123456789ab", "/v1/care/people/fp_0123456789ab"]  # fmt: skip
    out = _node(
        {"run": "unit", "bodies": [[p, b] for p, b, _ in NUMBERS], "paths": paths}, tmp_path
    )
    assert out["ok"] == [ok for _, _, ok in NUMBERS]
    assert out["asks"] == [True] * 10 + [False] * 6


def test_the_panes_tasks_are_the_registrys() -> None:
    from_js = json.loads(
        subprocess.run(
            [shutil.which("node") or "node", "-e", "const s=require('fs').readFileSync(process.argv[1],'utf8');const m=s.match(/const TASKS = Object\\.freeze\\((\\{[\\s\\S]*?\\})\\);/);process.stdout.write(JSON.stringify(eval('('+m[1]+')')))", str(STATIC / PANE)],
            capture_output=True, text=True, check=True,
        ).stdout
    ) if shutil.which("node") else None  # fmt: skip
    if from_js is None:
        pytest.skip("node is not installed")
    assert from_js == {u: list(BY_ID[u].tasks) for u in CARE_USES}


# ---- the static rules the three files keep ---------------------------------------------------------------------------------
@pytest.mark.parametrize("name", MINE)
def test_no_network_storage_or_markup_outside_the_kit(name: str) -> None:
    code = _code(name)
    for bad in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "sessionStorage", "indexedDB",
                "innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "console.log", "FormData", "toBlob", "toDataURL",
                "JarvisChat", ".raw(", "parts.send"):  # fmt: skip
        assert bad not in code, (name, bad)
    js = _read(name)
    assert js.isascii() and len(js.splitlines()) <= 800, name
    if name != PANE:
        assert "M.api(" not in code and "JarvisMobile" not in code, (
            name
        )  # the parts ask only through K.api
    paths = [t.text for t in tokens(js) if t.kind in ("str", "tmpl") and t.text.startswith("/v1/")]
    for path in paths:
        assert re.match(r"^/v1/(?:care(?:$|/)|faces$)", path), (name, path)


def test_every_string_passes_the_care_scan() -> None:
    for name in MINE:
        strings = [t.text for t in tokens(_read(name)) if t.kind in ("str", "tmpl")]
        assert care_words.scan(strings) == [], name


def test_the_fixed_lines_are_the_plans_word_for_word(tmp_path: Path) -> None:
    got = _node({"run": "unit", "bodies": [], "paths": []}, tmp_path)["L"]
    flat = {k: (" ".join(v) if k in ("promise", "advice", "clinic", "angleOnly", "nurse", "colour") else "".join(v)) if isinstance(v, list) else v
            for k, v in got.items()}  # fmt: skip
    plan = {"promise": care_words.PROMISE, "advice": care_words.NOT_ADVICE, "sos": care_words.EMERGENCY, "empty": care_words.EMPTY,
            "forSomeone": care_words.FOR_SOMEONE + ".", "fit": care_words.FIT_SCREEN, "right": care_words.IS_THIS_RIGHT,
            "unread": care_words.CANT_READ, "letters": care_words.LETTERS, "body": care_words.NOT_BODY, "reading": "Talk to your doctor about this reading.",
            "inspect": care_words.NOT_INSPECTION, "cantSee": care_words.CANT_SEE, "blurred": care_words.BLURRED, "cdc": care_words.CDC_CREDIT,
            "dim": care_words.DIM, "clinic": care_words.CLINIC_FIRST, "angleOnly": care_words.ANGLE_ONLY, "noAngle": care_words.NO_ANGLE,
            "range": care_words.INSIDE.format(lo=1, hi=2).replace("Inside", "A"), "nurse": care_words.STEPS_FIRST, "mirror": care_words.MIRROR,
            "fallback": care_words.CHECKLIST_ONLY, "door": care_words.SKIN_DOOR, "agree": care_words.AGREEMENT.format(name="A"),
            "colour": care_words.COLOUR_ONLY, "gone": care_words.PHOTO_GONE}  # fmt: skip
    for key, line in plan.items():
        assert flat[key].replace("\u2019", "'") == line, key
    from jarvis.coach.bp import TALK_TO_DOCTOR

    assert plan["reading"] == TALK_TO_DOCTOR


def test_skin_is_only_ever_reached_through_its_door() -> None:
    people = _code(PEOPLE)
    skin = people[people.index("export function skin(") :]
    assert (
        "K.api(" not in skin
    )  # every skin request goes through door.api (the view token), never the plain api
    assert (
        skin.count("door.api(") == 3  # I1: + one result's Delete, through the same door
        and "'/v1/care/skin'" in skin
        and "'/v1/care/skin?who=' + who" in skin
        and "'/v1/care/skin/' + r.id + '?who=' + who, { method: 'DELETE' }" in skin
    )
    pane = _code(PANE)
    assert "P.prove('care_open', who)" in pane and pane.index(
        "P.prove('care_open', who)"
    ) < pane.index("'/v1/care/skin/open'")


# ---- I1 (plan D13): with Voice on a result is read through S16; never a safety line -----------------------------------
def test_a_result_is_read_only_with_voice_on_and_never_as_a_safety_line(tmp_path: Path) -> None:
    out = _node({"run": "voice", "bodies": [], "paths": []}, tmp_path)
    line = "Is this right? 37.8 degrees Celsius."
    assert out["said"]["always"] == [True, [line]]
    assert all(out["said"][m] == [False, []] for m in ("voice", "never", "none"))
    safety = (STATIC / "console-voice-safety.js").read_text(encoding="utf-8")
    listed = safety[safety.index("SAFETY_LINES = Object.freeze([") : safety.index("]);")]
    from jarvis.coach.care.words import CARE_WORDS

    assert not [
        w for ws in CARE_WORDS.values() for w in ws if w in listed
    ]  # Care adds no safety line
    for name in MINE:
        code = _code(name)
        assert "SAFETY_LINES" not in code and "isSafety" not in code, name
    checks = _code("console-coach-care-checks.js")
    assert checks.count("K.say(") >= 5 and "K.say(" in _code(
        PEOPLE
    )  # thermometer, sleep, bed, skin
