// tests/fixtures/r7/b_dom.js -- R7 Part B: a small DOM, a fake camera and a network spy, enough to run the console's
// camera door (console-camera.js), the vision engine (console-vision.js) and the Camera panel (console-camera-panel.js)
// in Node (vm), with R5's real voice router (console-voice-commands.js). Used by tests/test_r7_b_dom.py and
// evals/r7/vision.py: behavioural checks, not matches on the source.
// The fake camera's every frame is a PLANTED PIXEL PATTERN (the bytes "R7PLANT" and 0xFF, repeated); the spy records
// every request (JarvisConsole.api, JarvisMobile.api, fetch, XMLHttpRequest, sendBeacon, WebSocket) and every call of
// the one picture door (parts.send), so a scenario can prove that no request body carries a picture.
// Input on stdin: {script, files: {name: source}, ...}. Output on stdout: JSON. ASCII only.
'use strict';
const vm = require('vm');
const fs = require('fs');
const path = require('path');

const PLANT = [0x52, 0x37, 0x50, 0x4c, 0x41, 0x4e, 0x54, 0xff];
const W = 64, H = 48;
const settle = () => new Promise((r) => setTimeout(r, 0));
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// ---- a DOM ----------------------------------------------------------------------------------------------------------------
class Ev { constructor(type, init) { this.type = type; this.detail = init && init.detail; this.defaultPrevented = false; this.isTrusted = !!(init && init.trusted); this.key = init && init.key; this.storageArea = init && init.storageArea; } preventDefault() { this.defaultPrevented = true; } }
class Target {
  constructor() { this.listeners = {}; this.caught = {}; }
  addEventListener(t, fn, opts) { const cap = opts === true || !!(opts && opts.capture); ((cap ? this.caught : this.listeners)[t] = (cap ? this.caught : this.listeners)[t] || []).push(fn); }
  removeEventListener(t, fn) { this.listeners[t] = (this.listeners[t] || []).filter((f) => f !== fn); }
  dispatchEvent(ev) { (this.listeners[ev.type] || []).slice().forEach((fn) => fn(ev)); return !ev.defaultPrevented; }
}
class El extends Target {
  constructor(tag) {
    super();
    this.tagName = String(tag).toUpperCase(); this.children = []; this.parentNode = null; this.attrs = {}; this._text = '';
    this.className = ''; this.id = ''; this.hidden = false; this.disabled = false; this.value = ''; this.type = ''; this.style = {};
    this.width = 0; this.height = 0; this.files = null;
  }
  get textContent() { return this._text + this.children.map((c) => c.textContent).join(''); }
  set textContent(v) { this.children.forEach((c) => { c.parentNode = null; }); this.children = []; this._text = v == null ? '' : String(v); }
  get firstChild() { return this.children[0] || null; }
  get nextSibling() { const p = this.parentNode; if (!p) return null; return p.children[p.children.indexOf(this) + 1] || null; }
  get options() { return this.children.filter((c) => c.tagName === 'OPTION'); }
  append(...nodes) { nodes.forEach((n) => this.appendChild(typeof n === 'string' ? text(n) : n)); }
  appendChild(n) { if (n.parentNode) n.parentNode.removeChild(n); n.parentNode = this; this.children.push(n); if (this.tagName === 'SELECT' && !this.value && n.value) this.value = n.value; return n; }
  insertBefore(n, ref) { if (n.parentNode) n.parentNode.removeChild(n); n.parentNode = this; const i = ref ? this.children.indexOf(ref) : -1; this.children.splice(i < 0 ? this.children.length : i, 0, n); return n; }
  removeChild(n) { this.children = this.children.filter((c) => c !== n); n.parentNode = null; return n; }
  replaceChildren(...nodes) { this.textContent = ''; this.append(...nodes); }
  setAttribute(k, v) { this.attrs[k] = String(v); if (k === 'id') this.id = String(v); }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; }
  removeAttribute(k) { delete this.attrs[k]; }
  dispatchEvent(ev) { // a click bubbles to the document, as a browser's does
    const ok = super.dispatchEvent(ev);
    if (ev.type === 'click' && this.parentNode) this.parentNode.dispatchEvent(ev);
    return ok;
  }
  click() { // a real tap: trusted, capture listeners first (document down to the target), then the target and its parents
    if (this.disabled) return;
    const ev = new Ev('click', { trusted: true }); ev.target = this;
    const chain = []; for (let n = this.parentNode; n; n = n.parentNode) chain.unshift(n);
    withTap(() => { chain.forEach((n) => (n.caught.click || []).slice().forEach((fn) => fn(ev))); this.focus(); this.dispatchEvent(ev); });
    if (this.tagName === 'INPUT' && this.type === 'file') pickers.push(this);
  }
  contains(n) { for (let x = n; x; x = x.parentNode) if (x === this) return true; return false; }
  closest(sel) { for (let n = this; n && n.tagName !== '#DOCUMENT'; n = n.parentNode) if (n.matches(sel)) return n; return null; }
  focus() { doc.activeElement = this; }
  cloneNode() { return new El(this.tagName); }
  getClientRects() { for (let n = this; n; n = n.parentNode) if (n.hidden) return []; return [{}]; }
  all() { return this.children.flatMap((c) => [c, ...c.all()]); }
  matches(sel) { if (sel.includes(',')) return sel.split(',').some((x) => this.matches(x.trim())); if (sel.startsWith('#')) return this.id === sel.slice(1); if (sel.startsWith('.')) return String(this.className).split(/\s+/).includes(sel.slice(1)); return this.tagName === sel.toUpperCase(); }
  querySelectorAll(sel) { return this.all().filter((n) => n.matches(sel)); }
  querySelector(sel) { return sel.includes(' ') ? null : this.querySelectorAll(sel)[0] || null; }
  getContext() { return this.tagName === 'CANVAS' ? ctx2d(this) : null; }
  toBlob(cb, type) { setTimeout(() => cb(new Blob([Buffer.from(this.px || [])], { type: type || 'image/png' })), 0); }
  play() { return cam.playHang ? new Promise(() => {}) : Promise.resolve(); }
  pause() {}
  get videoWidth() { if (cam.blank > 0) { cam.blank -= 1; cam.zero = true; return 0; } cam.zero = false; return this.srcObject ? W : 0; }
  get videoHeight() { return this.srcObject && !cam.zero ? H : 0; }
}
const text = (t) => { const n = new El('#text'); n._text = String(t); return n; };
function pattern(w, h) { const d = new Uint8ClampedArray(w * h * 4); for (let i = 0; i < d.length; i += 1) d[i] = PLANT[i % PLANT.length]; return d; }
function ctx2d(c) {
  return {
    drawImage(src) { c.px = src && (src.px || (src.srcObject ? pattern(W, H) : null)); },
    getImageData(x, y, w, h) { return { width: w, height: h, data: c.px && c.px.length === w * h * 4 ? c.px : pattern(w, h) }; },
    clearRect() {},
  };
}

const doc = new El('#document');
doc.head = doc.appendChild(new El('head'));
doc.body = doc.appendChild(new El('body'));
doc.readyState = 'complete';
doc.hidden = false;
doc.createElement = (tag) => new El(tag);
doc.createTextNode = (t) => text(t);
doc.getElementById = (id) => doc.all().find((n) => n.id === id) || null;
doc.querySelector = () => null;
const pickers = [];

// ---- the browser around it: storage, activation, the camera, the network spy ---------------------------------------
const store = new Map();
const localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k) };
let tap = false;
function withTap(fn) { const was = tap; tap = true; try { return fn(); } finally { setTimeout(() => { tap = was; }, 0); } }
const cam = { asked: 0, tracks: [], blank: 0, zero: false, playHang: false, held: [], wake: [] };
const net = [];
const door = [];
function body(b) {
  if (b === undefined || b === null) return '';
  if (typeof b === 'string') return b;
  if (b instanceof Blob || ArrayBuffer.isView(b) || b instanceof ArrayBuffer) return '[binary ' + (b.size || b.byteLength || 0) + ']';
  try { return JSON.stringify(b); } catch (_) { return String(b); }
}
function spy(kind, path, opts) { net.push({ kind, path: String(path), method: (opts && opts.method) || (opts && opts.body !== undefined ? 'POST' : 'GET'), body: body(opts && opts.body), binary: !!(opts && opts.body && typeof opts.body === 'object' && (opts.body instanceof Blob || ArrayBuffer.isView(opts.body))) }); }

function track() {
  const t = new Target();
  t.readyState = 'live'; t.kind = 'video';
  t.stop = () => { t.readyState = 'ended'; };
  cam.tracks.push(t);
  return t;
}
function stream() { const t = track(); return { getTracks: () => [t], px: pattern(W, H) }; }

function sandbox(input) {
  const win = new Target();
  const answers = Object.assign({ '/v1/vision': { part: 'vision', ready: 'ready', sealed: true, keep_days: 90,
    tasks: { text: { installed: true, why: '' }, code: { installed: true, why: '' }, quality: { installed: true, why: '' },
      objects: { installed: false, why: 'not installed' }, pose: { installed: false, why: 'not installed' } } },
  '/v1/vision/results': { kept: { id: 'vr_000000000001' } }, '/v1/vision/results?days=90': { sealed: true, results: [] } }, input.answers || {});
  const signed = { on: input.signed !== false };
  cam.playHang = input.play === 'hang'; cam.blank = input.blank || 0;
  const api = (p, opts) => {
    spy('api', p, opts); const a = answers[p];
    if (a && a.__fail) { const e = new Error(a.__fail.message); e.status = a.__fail.status; return Promise.reject(e); }
    return Promise.resolve(a || {});
  };
  const sendDoor = {
    canAsk: () => (input.sees ? { ok: true, why: '' } : { ok: false, why: 'The brain answering now can’t see pictures.' }),
    ask: (f, t) => { door.push({ how: 'ask', name: f && f.name, text: t }); return Promise.resolve(true); },
    attach: (fs) => { door.push({ how: 'attach', n: fs.length }); return Promise.resolve(fs.length); },
    vault: (f) => { door.push({ how: 'vault', name: f && f.name }); return Promise.resolve(null); },
    sentToday: () => door.length, line: () => 'Pictures sent from this device today: ' + door.length,
  };
  const parts = { send: sendDoor };
  const s = {
    document: doc, localStorage, console, URL, Blob, File, CustomEvent: Ev, Date, Math, JSON, Promise, Object, Array, Set, Map,
    Uint8Array, Uint8ClampedArray, Float32Array, Number, String, Error, Buffer, isNaN, encodeURIComponent,
    setTimeout, clearTimeout, setInterval, clearInterval, performance: { now: () => Date.now() },
    addEventListener: (t, f) => win.addEventListener(t, f), dispatchEvent: (e) => win.dispatchEvent(e),
    navigator: {
      userAgent: 'Mozilla/5.0 (Linux; Android 16)',
      get userActivation() { return { isActive: tap }; },
      mediaDevices: { getUserMedia: (c) => {
        cam.asked += 1; cam.constraints = c;
        if (input.gum && input.gum.error) { const e = new Error('raw browser text: ' + input.gum.error); e.name = input.gum.error; return Promise.reject(e); }
        if (input.gum && input.gum.hold) return new Promise((res) => cam.held.push(() => res(stream())));
        return Promise.resolve(stream());
      } },
      wakeLock: input.wake ? { request: () => new Promise((res) => cam.wake.push(() => { const w = { released: false, release() { this.released = true; return Promise.resolve(); } }; cam.sentinels = (cam.sentinels || []).concat(w); res(w); })) } : undefined,
      sendBeacon: (p, b) => { spy('beacon', p, { body: b, method: 'POST' }); return true; },
    },
    fetch: (p, o) => { spy('fetch', p, o); return Promise.resolve({ ok: false, status: input.fetchStatus || 404, arrayBuffer: () => Promise.resolve(new ArrayBuffer(0)) }); },
    XMLHttpRequest: function XHR() { this.open = (m, p) => { this.m = m; this.p = p; }; this.send = (b) => spy('xhr', this.p, { body: b, method: this.m }); },
    WebSocket: function WS(p) { spy('websocket', p, {}); this.send = (b) => spy('websocket', p, { body: b, method: 'SEND' }); },
    createImageBitmap: (src) => Promise.resolve({ width: W, height: H, px: pattern(W, H), close() {} }),
    JarvisConsole: { ready: () => (signed.on ? { returning: true } : null), api, brain: () => ({ sees: !!input.sees }) },
    JarvisMobile: { mk: (tag, cls, t) => { const n = new El(tag); if (cls) n.className = cls; if (t !== undefined) n.textContent = t; return n; }, api, parts,
      part: (name, obj) => { if (!parts[name]) parts[name] = obj; return obj; } },
    JarvisChat: { honorific: () => 'Sir', send: (t) => { spy('chat', 'JarvisChat.send', { body: t, method: 'SEND' }); return Promise.resolve(true); } },
    JarvisDeck: { open: () => {} },
  };
  s.window = s; s.self = s; s.globalThis = s;
  s.__importR8 = () => import(require('url').pathToFileURL(R8_FILE).href);
  vm.createContext(s);
  return { s, win, signed };
}
// R8 I0: the engine imports console-vision-r8.js on first use; here that import is the real file, loaded by Node
const R8_FILE = path.join(__dirname, '..', '..', '..', 'src', 'jarvis', 'api', 'static', 'console-vision-r8.js');
const R8_IMPORT = "import('./console-vision-r8.js')";
function load(ctx, name, src) {
  const code = src.split(R8_IMPORT).join('__importR8()');
  vm.runInContext("'use strict';(function(){\n" + code + '\n})();', ctx, { filename: name });
}
function voice() { return fs.readFileSync(path.join(__dirname, '..', '..', '..', 'src', 'jarvis', 'api', 'static', 'console-voice-commands.js'), 'utf8'); }
function boot(input, names) {
  const box = sandbox(input);
  vm.runInContext(voice(), box.s, { filename: 'console-voice-commands.js' });
  for (const n of names) load(box.s, n, input.files[n]);
  return box;
}
function camState(s) {
  const C = s.JarvisCamera, chip = doc.all().find((n) => String(n.className).includes('cam-chip'));
  return { live: C.live(), locked: C.locked(), chip: !!(chip && !chip.hidden && chip.parentNode), asked: cam.asked,
    liveTracks: cam.tracks.filter((t) => t.readyState === 'live').length, stored: localStorage.getItem('jarvis_cam_off_v1'),
    wakeHeld: (cam.sentinels || []).filter((w) => !w.released).length };
}

// ---- scenarios -------------------------------------------------------------------------------------------------------------
function smallWindow() { // R8 I1: a Document Picture-in-Picture window's shape (closed, its document, its events)
  const on = (map) => (t, f) => { (map[t] = map[t] || []).push(f); };
  const fire = (map) => (t) => (map[t] || []).splice(0).forEach((f) => f());
  const W1 = {}, D1 = {};
  const d = { hidden: false, addEventListener: on(D1), fire: fire(D1) };
  return { closed: false, document: d, addEventListener: on(W1), fire: fire(W1) };
}
async function camera(input) { // steps: [{op, ...}] -> the state after each
  const { s, win } = boot(input, ['console-camera.js']);
  const C = s.JarvisCamera, out = [];
  // the camera's own button (inside #p-camera) and one elsewhere: a tap counts only on the first
  const panel = doc.body.appendChild(new El('section')); panel.id = 'p-camera';
  const own = panel.appendChild(new El('button')), elsewhere = doc.body.appendChild(new El('button'));
  let job = null, pip = null;
  [own, elsewhere].forEach((b) => b.addEventListener('click', () => { if (job) { const j = job; job = null; j(); } }));
  const tapped = (st, fn) => { // tap: true = on the camera's button, 'elsewhere' = a real tap on another part of the page
    if (!st.tap) return fn();
    let r; job = () => { r = fn(); }; (st.tap === 'elsewhere' ? elsewhere : own).click(); return r;
  };
  for (const st of input.steps || []) {
    let ok = null, code = '';
    try {
      if (st.op === 'lock') C.lock(st.by || 'button');
      else if (st.op === 'unlock') ok = tapped(st, () => C.unlock('panel'));
      else if (st.op === 'start') { const p = tapped(st, () => C.start({})); if (st.nowait) { p.catch(() => {}); ok = null; } else { await p; ok = true; } }
      else if (st.op === 'release') { cam.held.splice(0).forEach((f) => f()); }
      else if (st.op === 'wake') { cam.wake.splice(0).forEach((f) => f()); }
      else if (st.op === 'stop') C.stop('panel');
      else if (st.op === 'hide') { doc.hidden = true; doc.dispatchEvent(new Ev('visibilitychange')); doc.hidden = false; }
      // R8 I1: keepWhile(win), the small window on top (a fake Window with its own document)
      else if (st.op === 'pip') { pip = smallWindow(); ok = typeof C.keepWhile(pip) === 'function'; }
      else if (st.op === 'hideStay') { doc.hidden = true; doc.dispatchEvent(new Ev('visibilitychange')); }
      else if (st.op === 'show') { doc.hidden = false; doc.dispatchEvent(new Ev('visibilitychange')); }
      else if (st.op === 'pipHide') { pip.document.hidden = true; pip.document.fire('visibilitychange'); }
      else if (st.op === 'pipClose') { pip.closed = true; pip.fire('pagehide'); }
      else if (st.op === 'keepSelf') ok = typeof C.keepWhile(s.window || win) === 'function';
      else if (st.op === 'chipStop') doc.all().find((n) => String(n.className).includes('cam-chip')).click();
      else if (st.op === 'voice') { const r = await s.JarvisVoiceCommands.handle(st.text, { source: 'voice', state: 'listening' }); ok = r.handled; code = (r.result && r.result.say) || r.id || ''; }
      else if (st.op === 'storage') { store.set('jarvis_cam_off_v1', st.value); if (st.value === null) store.delete('jarvis_cam_off_v1'); win.dispatchEvent(new Ev('storage', { trusted: st.trusted, key: 'jarvis_cam_off_v1', storageArea: localStorage })); }
      else if (st.op === 'frame') ok = !!C.frame();
    } catch (e) { ok = false; code = e.code || e.name || String(e.message); }
    await settle();
    out.push(Object.assign({ op: st.op, ok, code }, camState(s)));
  }
  return { steps: out };
}

async function sealed(input) { // the engine as shipped: the five tasks, then the registry is closed
  const { s } = boot(input, ['console-vision.js']);
  const V = s.JarvisVision, before = V.tasks().map((t) => t.id);
  const added = V.register({ id: 'mine', v: 1, input: 'both', run: () => ({ data: {} }), check: () => true });
  return { before, added, after: V.tasks().map((t) => t.id) };
}

function kinds(v, seen) { // every value's kind in what a use case received, deeply
  if (v === null || typeof v !== 'object') return [typeof v];
  const tag = Object.prototype.toString.call(v);
  const here = [tag + (Object.isFrozen(v) ? ':frozen' : ':open')];
  return here.concat(...Object.keys(v).map((k) => kinds(v[k], seen)));
}
async function engine(input) {
  // the probe task below is registered by this scenario, so the shipped file's closing call is left out
  input.files['console-vision.js'] = input.files['console-vision.js'].replace(/\nsealRegistry\(\);\n?/, '\n');
  const { s } = boot(input, ['console-vision.js']);
  const V = s.JarvisVision, got = [];
  V.register({ id: 'probe', v: 1, input: 'both', run: () => ({ data: input.probe, quality: { light: 0.5, sharp: 0.5 } }), check: (d) => !!d && d.n === 1 });
  V.use({ id: 'watcher', tasks: ['probe', 'quality'], onResult: (r, st) => { got.push({ keys: Object.keys(r).sort(), kinds: kinds(r), r: JSON.parse(JSON.stringify(r)) }); return st; } });
  const canvas = new El('canvas'); canvas.width = W; canvas.height = H; canvas.px = pattern(W, H);
  const results = [];
  for (const id of ['probe', 'quality']) results.push(JSON.parse(JSON.stringify(await V.run(id, canvas))));
  const told = got.length; // R8: run() tells no use case; a live look that names it does (the first Result of each task)
  s.JarvisCamera = { live: () => true, frame: () => canvas, onChange: () => () => {} };
  const h = V.live(['probe', 'quality'], { uses: ['watcher'], people: 'partner' });
  for (let i = 0; i < 40 && !['probe', 'quality'].every((t) => got.some((g) => g.r.task === t)); i += 1) await wait(10);
  h.end();
  const first = ['probe', 'quality'].map((t) => got.find((g) => g.r.task === t)).filter(Boolean);
  return { tasks: V.tasks(), results, got: first, told };
}

// ---- R8 I0 (docs/plans/r8-vision.md 4.3): the live driver, tally and reset; the R8 task shells ----------------------
async function driver(input) { // steps: [{op, ...}] on a fake camera and two probe tasks ('probe', and 'pose' with bodies)
  let src = input.files['console-vision.js'].replace(/\nsealRegistry\(\);\n?/, '\n');
  src = src.replace("id: 'pose', v: 2,", "id: 'pose-shell', v: 2,"); // this scenario's own pose says who is in view
  input.files['console-vision.js'] = src;
  const { s } = boot(input, ['console-vision.js']);
  const V = s.JarvisVision;
  const fake = { on: input.camera !== false, frames: 0, subs: new Set(), bodies: [''], poseRuns: 0 };
  const canvas = new El('canvas'); canvas.width = W; canvas.height = H;
  s.JarvisCamera = { live: () => fake.on, frame: () => { if (!fake.on) return null; fake.frames += 1; return canvas; },
    onChange: (fn) => { fake.subs.add(fn); return () => fake.subs.delete(fn); } };
  const picture = (f) => { if (!f) throw new Error('There is no picture to look at.'); };
  V.register({ id: 'probe', v: 1, input: 'both', rate: 15, run: (f) => { picture(f); return { data: { n: 1 } }; }, check: (d) => !!d && d.n === 1 });
  const point = { x: 0.5, y: 0.4, z: 0, visibility: 0.9 };
  V.register({ id: 'pose', v: 2, input: 'both', rate: 15, run: (f) => { picture(f); fake.poseRuns += 1;
    return { data: { bodies: fake.bodies.map((who, track) => ({ track, who, points: [point] })) } }; },
  check: (d) => !!d && Array.isArray(d.bodies) });
  const got = {}, errors = [], tallies = [], resets = [], tracks = [], seen = [], whos = {}, res = {}; // res: R8 I1
  let handle = null, sh = null, ran = 0, streamed = 0, marked = null;
  const summary = (st) => ({ view: [{ kind: 'big', n: (st && st.count) || 0, word: 'counted' }, { kind: 'evil', x: 1 },
    { kind: 'paused', why: 'others', fn: () => 1 }, 'text'], tally: { count: (st && st.count) || 0 } });
  for (const st of input.steps || []) {
    if (st.op === 'use') { got[st.id] = 0; whos[st.id] = []; res[st.id] = []; V.use({ id: st.id, tasks: st.tasks, summary, onResult: (r, state) => { got[st.id] += 1;
      if (res[st.id].length < 3) res[st.id].push({ setup: r.setup === undefined ? null : JSON.parse(JSON.stringify(r.setup)), frozen: r.setup === undefined || Object.isFrozen(r.setup), aspect: r.aspect, has: 'setup' in r });
      if (r.task === 'pose' && !whos[st.id].includes(r.track + ':' + r.who)) whos[st.id].push(r.track + ':' + r.who); return { count: ((state && state.count) || 0) + 1 }; } }); }
    else if (st.op === 'live') handle = V.live(st.tasks, { uses: st.uses, rate: st.rate, target: st.target, setup: st.setup, onError: (e) => errors.push(String(e && e.message)) });
    else if (st.op === 'end') handle.end();
    else if (st.op === 'run') { await V.run(st.task, canvas); ran += 1; }
    else if (st.op === 'stream') sh = V.stream(st.task, { frame: () => canvas }, () => { streamed += 1; });
    else if (st.op === 'stopstream') sh.stop();
    else if (st.op === 'tally') { const t = V.tally(st.id, st.track); tallies.push({ view: JSON.parse(JSON.stringify(t.view)), tally: JSON.parse(JSON.stringify(t.tally)), who: t.who, frozen: Object.isFrozen(t) && Object.isFrozen(t.view) && (t.tally === null || Object.isFrozen(t.tally)) }); }
    else if (st.op === 'tracks') { tracks.push(JSON.parse(JSON.stringify(V.tracks(st.id)))); seen.push(JSON.parse(JSON.stringify(handle.tracks()))); }
    else if (st.op === 'bodies') fake.bodies = st.value;
    else if (st.op === 'reset') resets.push(V.reset(st.id));
    else if (st.op === 'camera') { fake.on = !!st.on; fake.subs.forEach((fn) => fn({ locked: false, live: fake.on, by: 'panel' })); }
    else if (st.op === 'mark') marked = Object.assign({}, got);
    else if (st.op === 'wait') await wait(st.ms || 50);
    await settle();
  }
  if (handle) handle.end();
  return { got, errors, frames: fake.frames, ran, streamed, tallies, resets, tracks, seen, whos, marked, pose_runs: fake.poseRuns, res };
}

async function r8tasks(input) { // the engine as shipped: pose v2 and hands, their load through console-vision-r8.js
  const { s } = boot(input, ['console-vision.js']);
  const V = s.JarvisVision, errors = {};
  const canvas = new El('canvas'); canvas.width = W; canvas.height = H; canvas.px = pattern(W, H);
  for (const id of ['pose', 'hands', 'digits']) { try { await V.run(id, canvas); errors[id] = 'ran'; } catch (e) { errors[id] = String(e && e.message); } }
  const added = V.register({ id: 'mine', v: 1, input: 'both', run: () => ({ data: {} }), check: () => true });
  return { tasks: V.tasks(), errors, sealed: added === false };
}

async function look(input) { // the Camera panel end to end, with the spy
  const files = ['console-vision.js', 'console-camera.js', 'console-camera-panel.js'];
  const panel = doc.body.appendChild(new El('section')); panel.id = 'p-camera';
  const pbody = panel.appendChild(new El('div')); pbody.id = 'cameraBody';
  const metaEl = panel.appendChild(new El('span')); metaEl.id = 'cameraMeta';
  const form = doc.body.appendChild(new El('form')); const clip = form.appendChild(new El('button')); clip.id = 'attachBtn';
  const { s, signed } = boot(input, files);
  if (input.runDelays) { // the i-th run answers after runDelays[i] ms, with light = (i+1)/10 so a stale answer shows
    const orig = s.JarvisVision; let i = 0;
    s.JarvisVision = Object.freeze(Object.assign({}, orig, { run: async (id, src, o) => {
      const n = i; i += 1; const r = await orig.run(id, src, o); await wait(input.runDelays[n] || 0);
      return id === 'quality' ? Object.freeze(Object.assign({}, r, { data: { light: (n + 1) / 10, sharp: 0.5 } })) : r;
    } }));
  }
  const fire = (name, detail) => doc.dispatchEvent(new Ev(name, { detail }));
  const press = (label) => { const b = doc.all().find((n) => n.tagName === 'BUTTON' && n.textContent === label && !n.hidden && n.getClientRects().length); if (!b) throw new Error('no button ' + label); b.click(); return b; };
  const marks = {};
  const mark = (name) => { marks[name] = { net: net.length, door: door.length }; };
  for (const st of input.steps || []) {
    if (st.op === 'open') fire('jarvis:panel', { id: 'camera', open: true });
    else if (st.op === 'signin') { signed.on = true; fire('jarvis:ready', { returning: true }); }
    else if (st.op === 'task') { const sel = doc.getElementById('camTask'); sel.value = st.task; sel.dispatchEvent(new Ev('change')); }
    else if (st.op === 'press') press(st.label);
    else if (st.op === 'pick') { const p = pickers.pop(); p.files = [new File([Buffer.from(pattern(W, H))], 'label.png', { type: 'image/png' })]; p.dispatchEvent(new Ev('change')); }
    else if (st.op === 'wait') await wait(st.ms || 50);
    else if (st.op === 'mark') mark(st.name);
    else if (st.op === 'release') cam.held.splice(0).forEach((f) => f());
    else if (st.op === 'lock') s.JarvisCamera.lock('voice');
    else if (st.op === 'wake') cam.wake.splice(0).forEach((f) => f());
    else if (st.op === 'close') { panel.hidden = true; fire('jarvis:panel', { id: 'camera', open: false }); }
    else if (st.op === 'kitchen') fire('jarvis:kitchen-looking', { looking: !!st.looking }); // R9.1 review
    for (let i = 0; i < 6; i += 1) await settle();
  }
  const out = doc.all().find((n) => n.className === 'cam-out');
  const buttons = doc.all().filter((n) => n.tagName === 'BUTTON' && !n.hidden && n.getClientRects().length).map((b) => b.textContent);
  const sel = doc.getElementById('camTask');
  const disabled = doc.all().filter((n) => n.tagName === 'BUTTON' && n.disabled).map((b) => b.textContent);
  const notes = doc.all().filter((n) => n.className === 'sfine' && n.textContent).map((n) => n.textContent);
  const stateEl = doc.all().find((n) => n.attrs.role === 'status');
  const act = doc.activeElement;
  const box = doc.all().find((n) => n.className === 'cam-result');
  const stage = doc.all().find((n) => n.className === 'cam-stage');
  return { net, door, marks, cam: camState(s), out: out ? out.textContent : '', state: stateEl ? stateEl.textContent : '',
    boxHidden: !!(box && box.hidden), stageKids: stage ? stage.children.length : -1,
    focus: act && act.tagName === 'BUTTON' && act.getClientRects().length ? act.textContent : '', buttons, disabled, notes, meta: metaEl.textContent,
    options: sel ? sel.options.map((o) => o.textContent) : [],
    sent: (doc.all().find((n) => String(n.textContent).startsWith('Pictures sent')) || { textContent: '' }).textContent };
}

async function main() {
  const input = JSON.parse(fs.readFileSync(0, 'utf8'));
  const run = { camera, engine, look, sealed, driver, r8tasks }[input.script];
  if (!run) throw new Error('unknown scenario ' + input.script);
  const res = await run(input);
  res.plant = { ascii: 'R7PLANT', base64: Buffer.from(PLANT.concat(PLANT)).toString('base64').slice(0, 10), numbers: PLANT.slice(0, 7).join(',') };
  process.stdout.write(JSON.stringify(res));
  process.exit(0); // the camera's idle watch keeps a timer: the scenario is over
}
main().catch((e) => { process.stdout.write(JSON.stringify({ crashed: String((e && e.stack) || e) })); process.exit(0); });
