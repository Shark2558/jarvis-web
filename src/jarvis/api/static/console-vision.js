// src/jarvis/api/static/console-vision.js -- R7 D13 (I0 core; Part B fills the tasks): the vision engine's ONE port.
// Tasks see pixels; use cases never do. Loaded by console-r7.js (an ES module); the same file runs on the phone and
// in the laptop browser. No task is built here: Part B registers text, code, objects, pose and quality.
//   JarvisVision.tasks()                      -> [{id, v, input: 'photo'|'live'|'both', ready, why}]
//   JarvisVision.run(task, source, opts)      -> Promise<Result>     one photo (a Blob, ImageBitmap or canvas)
//   JarvisVision.stream(task, opts, onResult) -> {stop()}            live, at the task's capped rate
//   JarvisVision.register(task)               (closed after the five built-in tasks: later tasks are added by editing
//                                             this engine, never from a use case) a task = {id, v, input, rate?, load() -> Promise, run(frame, opts) -> data,
//                                             check(data) -> bool}   (its schema: numbers in ranges, labels from its own
//                                             list, text <= 2,000 characters; the server's jarvis.vision.results)
//   JarvisVision.use(usecase)                 a use case = {id, tasks: [...], onResult(result, state), summary(state)}
//   JarvisVision.live(taskIds, {uses, rate, target, setup, onError}) -> {end(), tracks()}   R8 (INTEGRATION-B section 3)
//                                             the driver: frames from JarvisCamera while a tap-started look is live, only
//                                             to the use cases named in `uses`, ONE BODY AT A TIME (a use case keeps a state
//                                             per body); target {kind: 'all' (default) | 'me' | 'person', person: 'fp_...'}
//                                             picks the bodies (the owner's D6). Here no face is matched: a body is 'me'
//                                             only while it is the only one in view of this device. R8 I1: `setup` (plain
//                                             data, e.g. a recorded routine) rides on every Result the look hands its use
//                                             cases as `r.setup` (frozen once, the same object each time)
//   JarvisVision.still(taskIds, photo, {uses, setup, onError}) -> Promise<void>   R9 (INTEGRATION-B section 3, ADR-65)
//                                             the one-photo driver: each named task ONCE on one photo (a frame taken on his
//                                             tap, or a photo he picked; at most 4 tasks and 4 uses), only the use cases named
//                                             in `uses` told one Result each (`setup` as in live(); a task gets {setup, box:
//                                             setup.box}); a task that cannot load or run is said through onError, never told
//   JarvisVision.tally(id, track?) -> {view, tally, who}   frozen plain data from summary(state); view: fixed widgets only
//   JarvisVision.tracks(id) -> [{track, who}]  the bodies a use case holds a state for; reset(id) clears them all
//   Result = {task, v, at, ms, device: 'phone'|'browser'|'home', ok, data, quality: {light, sharp}, aspect}
//            R8 I1: `aspect` is the frame's width / height (null when unknown): points are 0..1 of each side, so an
//            angle is true only with x scaled by it (console-coach-geom.js angle(a, b, c, aspect))
// A Result is a frozen copy of plain data: a task's answer that fails its own check is dropped (ok: false, data {}),
// and a use case receives Results only, never a frame, never the task, never the source, and only during a live() that
// names it (R8: run() and stream() tell no use case) or a still() that names it (R9). This file holds no frame after
// run() returns. A use case's module
// may not read pixels or send bytes (Part B's static test lists the APIs).
const M = window.JarvisMobile;
const TASK_ID = /^[a-z][a-z-]{1,20}$/;
const INPUTS = ['photo', 'live', 'both'];
const LIVE_MAX_PER_S = 15; // D13: pose at most 15 a second, objects 5; a slow device slows itself
const VIEW_KINDS = Object.freeze(['big', 'line', 'tip', 'timer', 'pacer', 'targets', 'checklist', 'bar', 'paused']); // R8 4.3
const VIEW_MAX = 8;
const TARGETS = ['all', 'me', 'person'];
const PERSON = /^fp_[0-9a-f]{12}$/;
const LIVE_TASKS_MAX = 4;
const BODIES_MAX = 4;
const ONE = '-'; // the state key of a use case that asked for no pose: hands and things belong to no body
const NOT_THERE = 'That vision task is not installed.';
const CAMERA_TAP = 'The camera starts only from a tap.';
const CAMERA_STOPPED = 'The camera was stopped.';
const tasks = new Map();
const uses = new Map();
let sealed = false; // v7.0.2: after the five built-in tasks nobody adds one (a use case never reaches a frame)

const device = () => (/Android|iPhone|iPad/i.test(navigator.userAgent || '') ? 'phone' : 'browser');
const unit = (v) => (Number.isFinite(v) && v >= 0 && v <= 1 ? v : 0);

function plain(v, depth, items) { // a deep, frozen copy of JSON-shaped data only (no objects with prototypes, no buffers)
  const n = items || 100;
  if (depth > 6) return null;
  if (v === null || typeof v === 'boolean' || typeof v === 'string') return typeof v === 'string' ? v.slice(0, 2000) : v;
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  if (Array.isArray(v)) return Object.freeze(v.slice(0, n).map((x) => plain(x, depth + 1, n)));
  if (Object.prototype.toString.call(v) !== '[object Object]') return null;
  const out = {};
  Object.keys(v).slice(0, 50).forEach((k) => { out[k] = plain(v[k], depth + 1, n); });
  return Object.freeze(out);
}
const SETUP_ITEMS = 2000; // R8 I1: a recorded routine's rows (R8.1's tai-chi and dance compare against one)
const aspectOf = (v) => (typeof v === 'number' && Number.isFinite(v) && v >= 0.2 && v <= 5 ? Math.round(v * 1000) / 1000 : null);
function ratioOf(src) { // the frame's width / height, from what the camera handed (a canvas, a bitmap, a video)
  try { const w = src && (src.videoWidth || src.width), h = src && (src.videoHeight || src.height); return w > 0 && h > 0 ? w / h : null; } catch (_) { return null; }
}

function result(task, data, ms, quality, aspect) {
  const ok = !!data && typeof task.check === 'function' && task.check(data) === true;
  return Object.freeze({
    task: task.id, v: task.v, at: Math.floor(Date.now() / 1000), ms: Math.max(0, Math.round(ms)), device: device(), ok,
    data: ok ? plain(data, 0) : Object.freeze({}),
    quality: Object.freeze({ light: unit(quality && quality.light), sharp: unit(quality && quality.sharp) }),
    aspect: aspectOf(aspect),
  });
}

function sealRegistry() { sealed = true; }
function register(task) {
  if (sealed || !task || !TASK_ID.test(task.id || '') || tasks.has(task.id)) return false;
  if (typeof task.run !== 'function' || typeof task.check !== 'function' || !INPUTS.includes(task.input)) return false;
  tasks.set(task.id, { id: task.id, v: Number.isInteger(task.v) ? task.v : 1, input: task.input, rate: Math.min(LIVE_MAX_PER_S, task.rate || 5),
    load: typeof task.load === 'function' ? task.load : () => Promise.resolve(), run: task.run, check: task.check,
    ready: false, why: '', loading: null });
  return true;
}

async function ready(t) {
  if (t.ready) return true;
  if (!t.loading) t.loading = Promise.resolve().then(() => t.load()).then(() => { t.ready = true; t.why = ''; }, (e) => { t.why = String((e && e.message) || 'not installed').slice(0, 120); });
  await t.loading;
  t.loading = t.ready ? t.loading : null;
  return t.ready;
}

function list() {
  return [...tasks.values()].map((t) => Object.freeze({ id: t.id, v: t.v, input: t.input, ready: t.ready, why: t.why }));
}

function feed(u, key, r, who) { // one body's state (or the one state) of one use case
  const s = u.states.get(key) || { state: undefined, who: '' };
  try { s.state = u.onResult(r, s.state); } catch (_) {}
  s.who = who;
  if (!u.states.has(key) && u.states.size < BODIES_MAX + 1) u.states.set(key, s);
}
function tell(r, names, bodies) { // R8: only the use cases a live look names, and only for a task each asked for
  names.forEach((id) => {
    const u = uses.get(id);
    if (!u || !u.tasks.includes(r.task)) return;
    if (!u.tasks.includes('pose')) { feed(u, ONE, r, ''); return; }
    if (r.task === 'pose') { bodies.forEach((b) => feed(u, b.track, b.r, b.who)); return; }
    u.states.forEach((s, key) => feed(u, key, r, s.who)); // a thing in view belongs to every body's session
  });
}

async function run(id, source, opts) {
  const t = tasks.get(id);
  if (!t) throw new Error(NOT_THERE);
  if (!(await ready(t))) throw new Error(t.why || NOT_THERE);
  const start = performance.now();
  const out = await t.run(source, opts || {});
  const aspect = aspectOf(out && out.aspect) || ratioOf(source); // R8 I1: the task's own decoded size first
  return result(t, out && out.data, performance.now() - start, out && out.quality, aspect); // R8: tells no use case
}

const NO_PICTURE = 'There is no picture to look at.';
const MISSES_MAX = 20; // frames in a row with no picture before a live look says so
function stream(id, opts, onResult) {
  const t = tasks.get(id);
  let on = !!t && t.input !== 'photo', timer = 0, misses = 0;
  const stop = () => { on = false; clearTimeout(timer); };
  const fail = (e) => { stop(); if (opts && typeof opts.onError === 'function') { try { opts.onError(e); } catch (_) {} } };
  if (!on) { if (opts && typeof opts.onError === 'function') fail(new Error(NOT_THERE)); return { stop }; }
  const asked = opts && Number(opts.rate) > 0 ? Number(opts.rate) : t.rate, rate = Math.min(t.rate, asked); // R8: opts.rate
  const source = opts && typeof opts.frame === 'function' ? opts.frame : null; // the camera hands a frame per call
  const loop = async () => {
    if (!on || !source) return;
    const start = performance.now();
    try {
      const r = await run(id, source(), opts);
      misses = 0;
      if (on && typeof onResult === 'function') onResult(r);
    } catch (e) {
      if (!(e && e.message === NO_PICTURE)) { fail(e); return; } // a task that cannot load or run is said, never silent
      misses += 1; // a frame that is not there yet (the camera is warming up) is skipped
      if (misses > MISSES_MAX) { fail(e); return; }
    }
    const took = performance.now() - start, gap = Math.max(1000 / rate, took * 2); // slows itself when slow
    if (on) timer = setTimeout(loop, gap);
  };
  loop();
  return { stop };
}

function use(usecase) {
  if (!usecase || !TASK_ID.test(usecase.id || '') || uses.has(usecase.id) || typeof usecase.onResult !== 'function') return false;
  const wanted = Array.isArray(usecase.tasks) ? usecase.tasks.filter((x) => typeof x === 'string').slice(0, 8) : [];
  uses.set(usecase.id, { id: usecase.id, tasks: wanted, onResult: usecase.onResult, summary: usecase.summary, states: new Map() });
  return true;
}

// ---- R8: the live driver (docs/plans/r8-vision.md 4.3; R7 INTEGRATION-B section 7a) -----------------------------------
function bodiesOf(r, look) { // the bodies of a pose Result the target asks for, each as its own one-body Result
  if (!r.ok || r.task !== 'pose') return [];
  const raw = r.data.bodies && r.data.bodies.length ? r.data.bodies : (r.data.points && r.data.points.length ? [{ track: 0, who: '', points: r.data.points }] : []);
  const all = raw.slice(0, BODIES_MAX).map((b) => ({ track: b.track, who: b.who || (raw.length === 1 ? 'me' : ''), points: b.points })); // no face matched here
  const t = look.target;
  const picked = all.filter((b) => t.kind === 'all' || (t.kind === 'me' ? b.who === 'me' : b.who === t.person));
  look.seen = Object.freeze(all.map((b) => Object.freeze({ track: b.track, who: b.who })));
  return picked.map((b) => ({ track: b.track, who: b.who, r: Object.freeze(Object.assign({}, r, { data: Object.freeze({ points: b.points }), track: b.track, who: b.who })) }));
}
function targetOf(t) {
  const kind = t && TARGETS.includes(t.kind) ? t.kind : 'all';
  if (kind === 'person') return PERSON.test((t && t.person) || '') ? { kind, person: t.person } : null; // a person nobody enrolled: nobody
  return { kind, person: '' };
}
function live(taskIds, opts) {
  const o = opts || {}, cam = window.JarvisCamera;
  const fail = (e) => { if (typeof o.onError === 'function') { try { o.onError(e); } catch (_) {} } };
  const ids = Array.isArray(taskIds) ? [...new Set(taskIds.filter((x) => typeof x === 'string' && tasks.has(x)))].slice(0, LIVE_TASKS_MAX) : [];
  const names = Array.isArray(o.uses) ? [...new Set(o.uses.filter((x) => typeof x === 'string' && uses.has(x)))].slice(0, 8) : [];
  const look = { names, target: targetOf(o.target), on: true, streams: [], off: null, seen: Object.freeze([]) };
  const setup = o.setup === undefined || o.setup === null ? undefined : plain(o.setup, 0, SETUP_ITEMS); // R8 I1, once
  const withSetup = (r) => (setup === undefined ? r : Object.freeze(Object.assign({}, r, { setup })));
  const end = () => { look.on = false; look.streams.splice(0).forEach((x) => x.stop()); if (look.off) { try { look.off(); } catch (_) {} } look.off = null; };
  const handle = Object.freeze({ end, tracks: () => look.seen });
  if (!ids.length || !names.length || !look.target) { look.on = false; fail(new Error(NOT_THERE)); return handle; }
  if (!cam || typeof cam.live !== 'function' || typeof cam.frame !== 'function' || !cam.live()) { look.on = false; fail(new Error(CAMERA_TAP)); return handle; }
  const stopped = (e) => { if (!look.on) return; end(); fail(e); };
  if (typeof cam.onChange === 'function') look.off = cam.onChange((d) => { if (!d || !d.live) stopped(new Error(CAMERA_STOPPED)); });
  const frame = () => (look.on && cam.live() ? cam.frame() : null);
  ids.forEach((id) => { look.streams.push(stream(id, { frame, rate: o.rate, onError: stopped }, (raw) => { if (!look.on) return; const r = withSetup(raw); tell(r, look.names, bodiesOf(r, look)); })); });
  return handle;
}
function tally(id, track) { // the panes' only way to a use case's state: frozen plain data, the fixed widget kinds only
  const u = uses.get(id);
  const s = u ? (u.states.get(track === undefined ? [...u.states.keys()][0] : track) || null) : null;
  let out = null;
  if (u && typeof u.summary === 'function') { try { out = u.summary(s ? s.state : undefined); } catch (_) { out = null; } }
  const o = out && typeof out === 'object' && !Array.isArray(out) ? out : {};
  const view = Array.isArray(o.view) ? o.view.filter((w) => !!w && typeof w === 'object' && VIEW_KINDS.includes(w.kind)).slice(0, VIEW_MAX) : [];
  const kept = o.tally === undefined || o.tally === null ? null : plain(o.tally, 0);
  return Object.freeze({ view: plain(view, 0), tally: kept && typeof kept === 'object' && !Array.isArray(kept) ? kept : null, who: s ? s.who : '' });
}
function tracks(id) {
  const u = uses.get(id);
  return Object.freeze(u ? [...u.states.entries()].filter(([k]) => k !== ONE).map(([track, s]) => Object.freeze({ track, who: s.who })) : []);
}
function reset(id) { const u = uses.get(id); if (u) u.states.clear(); return !!u; }

// ---- R9: the one-photo driver (docs/plans/r9-kitchen.md 4.2, ADR-65; R7 INTEGRATION-B section 3) ----------------------
const STILL_MAX = 4;
const isBox = (b) => !!b && typeof b === 'object' && ['x', 'y', 'w', 'h'].every((k) => unit(b[k]) === b[k]);
async function still(taskIds, photo, opts) { // a photo coach: once per task, only the named use cases, then nothing kept
  const o = opts || {};
  const fail = (e) => { if (typeof o.onError === 'function') { try { o.onError(e); } catch (_) {} } };
  const ok = (x) => typeof x === 'string' && tasks.has(x) && tasks.get(x).input !== 'live';
  const ids = Array.isArray(taskIds) ? [...new Set(taskIds.filter(ok))].slice(0, STILL_MAX) : [];
  const names = Array.isArray(o.uses) ? [...new Set(o.uses.filter((x) => typeof x === 'string' && uses.has(x)))].slice(0, STILL_MAX) : [];
  if (!ids.length || !names.length) { fail(new Error(NOT_THERE)); return; }
  if (!photo) { fail(new Error(NO_PICTURE)); return; }
  const setup = o.setup === undefined || o.setup === null ? undefined : plain(o.setup, 0, SETUP_ITEMS);
  const given = Object.freeze({ setup, box: setup && isBox(setup.box) ? setup.box : undefined });
  const look = { target: { kind: 'all', person: '' }, seen: Object.freeze([]) };
  for (const id of ids) {
    let r = null;
    try { r = await run(id, photo, given); } catch (e) { fail(e); continue; } // a task that can't run is said, never told
    if (setup !== undefined) r = Object.freeze(Object.assign({}, r, { setup }));
    tell(r, names, bodiesOf(r, look));
  }
}

const api = Object.freeze({ tasks: list, run, stream, register, use, live, still, tally, tracks, reset });
window.JarvisVision = api;
if (M) M.part('vision', api);

// ==== R7 Part B: the five tasks (D13, D14) =============================================================================
// Each task is the only code that touches a frame; it returns plain data its own check() holds to the server's schema
// (jarvis.vision.results: labels from its own list, numbers in ranges, text <= 2,000 characters, nothing else). Its files
// come only from JARVIS (BASE: static/vendor/vision/<release>/, served only when they match MANIFEST.json's SHA-256),
// the first time the task is used; nothing is fetched from another site (connect-src 'self'). A drawn copy of a frame
// lives in one scratch canvas for the length of a run and is emptied after it.
//   text     tesseract.js 7 (worker, core and English data from BASE; workerBlobURL false, no IndexedDB cache)
//   code     zxing-wasm 3 reader (its .wasm from BASE, never the CDN default)
//   objects  MediaPipe Object Detector (80 everyday things)   } "not installed" until their model files arrive
//   pose     MediaPipe Pose Landmarker (33 body points)       } (D14; the model card's limits are the panel's words)
//   quality  light and sharpness: plain arithmetic, no model
// R8 I0: `pose` is v2 (one body and `others`) and `hands` v1 is added; both are shells here, their bodies in
// console-vision-r8.js (the R8 section below).
const BASE = '/static/vendor/vision/r7-1/';
const NOT_INSTALLED = 'not installed';
const NO_LOAD = 'The vision tools could not load. Check the connection and try again.';
const TEXT_MAX = 2000;
const SIDE_MAX = 2000; // a photo is read at most this many pixels on its long side
const SMALL = 160; // light and sharpness are measured on a copy this small
const POSE_MODEL = 'pose_landmarker_lite.task';
const OBJECT_MODEL = 'efficientdet_lite0.tflite';
const MP_FILES = { wasmLoaderPath: BASE + 'vision_wasm_internal.js', wasmBinaryPath: BASE + 'vision_wasm_internal.wasm' };
// the lists of jarvis.vision.results (tests/test_r7_b_console.py keeps them equal)
const OBJECT_LABELS = Object.freeze(/*LABELS-BEGIN*/('person bicycle car motorcycle airplane bus train truck boat traffic_light '
  + 'fire_hydrant stop_sign parking_meter bench bird cat dog horse sheep cow elephant bear zebra giraffe backpack umbrella '
  + 'handbag tie suitcase frisbee skis snowboard sports_ball kite baseball_bat baseball_glove skateboard surfboard '
  + 'tennis_racket bottle wine_glass cup fork knife spoon bowl banana apple sandwich orange broccoli carrot hot_dog pizza '
  + 'donut cake chair couch potted_plant bed dining_table toilet tv laptop mouse remote keyboard cell_phone microwave oven '
  + 'toaster sink refrigerator book clock vase scissors teddy_bear hair_drier toothbrush')/*LABELS-END*/.split(' '));
const CODE_FORMATS = Object.freeze(/*CODES-BEGIN*/['qr_code', 'ean_13', 'ean_8', 'upc_a', 'upc_e', 'code_128', 'code_39',
  'itf', 'data_matrix', 'pdf_417', 'aztec']/*CODES-END*/);
const ZX = [['QRCode', 'qr_code'], ['MicroQRCode', 'qr_code'], ['RMQRCode', 'qr_code'], ['EAN13', 'ean_13'], ['ISBN', 'ean_13'],
  ['EAN8', 'ean_8'], ['UPCA', 'upc_a'], ['UPCE', 'upc_e'], ['Code128', 'code_128'], ['Code39', 'code_39'],
  ['Code32', 'code_39'], ['ITF', 'itf'], ['DataMatrix', 'data_matrix'], ['PDF417', 'pdf_417'],
  ['CompactPDF417', 'pdf_417'], ['MicroPDF417', 'pdf_417'], ['Aztec', 'aztec']];

// ---- the checks: exactly the server's schema -------------------------------------------------------------------------
const isObj = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
const only = (o, keys) => isObj(o) && Object.keys(o).every((k) => keys.includes(k));
const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const inUnit = (v) => num(v, 0, 1);
const clamp = (v, lo, hi) => (Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : lo);
const text = (s) => typeof s === 'string' && s.length <= TEXT_MAX;
const WHO = /^(?:|me|fp_[0-9a-f]{12})$/; // unknown, the owner, or a consented person (R3's id): never a name
const bodyPoints = (ps) => Array.isArray(ps) && ps.length <= 33 && ps.every((p) => only(p, ['x', 'y', 'z', 'visibility'])
  && num(p.x, -1, 2) && num(p.y, -1, 2) && num(p.z, -10, 10) && inUnit(p.visibility));
const CHECKS = {
  text: (d) => only(d, ['text', 'confidence']) && text(d.text) && (d.confidence === undefined || d.confidence === null || inUnit(d.confidence)),
  code: (d) => only(d, ['codes']) && Array.isArray(d.codes) && d.codes.length <= 20
    && d.codes.every((c) => only(c, ['format', 'value']) && CODE_FORMATS.includes(c.format) && text(c.value)),
  objects: (d) => only(d, ['objects']) && Array.isArray(d.objects) && d.objects.length <= 50
    && d.objects.every((o) => only(o, ['label', 'score', 'box']) && OBJECT_LABELS.includes(o.label) && inUnit(o.score)
      && only(o.box, ['x', 'y', 'w', 'h']) && ['x', 'y', 'w', 'h'].every((k) => inUnit(o.box[k]))),
  pose: (d) => only(d, ['points', 'bodies']) && (d.points === undefined || bodyPoints(d.points))
    && (d.bodies === undefined || (Array.isArray(d.bodies) && d.bodies.length <= 4 && d.bodies.every((b) => only(b, ['track', 'who', 'points'])
      && Number.isInteger(b.track) && b.track >= 0 && b.track <= 63 && typeof b.who === 'string' && WHO.test(b.who) && bodyPoints(b.points))
      && new Set(d.bodies.map((b) => b.track)).size === d.bodies.length))
    && !(d.points && d.points.length && d.bodies && d.bodies.length), // R8 v2 (D6): bodies, each a track and who
  quality: (d) => only(d, ['light', 'sharp']) && inUnit(d.light) && inUnit(d.sharp),
  // R8 I0: at most 2 hands, each all 21 points (the server's HandsData)
  hands: (d) => only(d, ['hands']) && Array.isArray(d.hands) && d.hands.length <= 2
    && d.hands.every((h) => only(h, ['side', 'score', 'points']) && ['left', 'right'].includes(h.side) && inUnit(h.score)
      && Array.isArray(h.points) && h.points.length === 21
      && h.points.every((p) => only(p, ['x', 'y', 'z']) && num(p.x, -1, 2) && num(p.y, -1, 2) && num(p.z, -10, 10))),
  // R8 I0 (D7): a seven-segment display's lines, top to bottom (the server's DigitsData); R10 I0 (S6): v2, a line may
  // carry dp (0..2 digits after a decimal point) and unit ('', 'C' or 'F'), and value has at most 4 digits
  digits: (d) => only(d, ['lines']) && Array.isArray(d.lines) && d.lines.length <= 4
    && d.lines.every((l) => only(l, ['value', 'score', 'dp', 'unit']) && Number.isInteger(l.value) && l.value >= 0
      && l.value <= 9999 && inUnit(l.score) && (l.dp === undefined || [0, 1, 2].includes(l.dp))
      && (l.unit === undefined || ['', 'C', 'F'].includes(l.unit))),
  // R9 I0 (S1, ADR-65): numbers only, exactly one shape (the server's MeasureData)
  measure: (d) => measureOk(d),
};
const MEASURE_BANDS = Object.freeze(/*BANDS-BEGIN*/['green', 'light_green', 'yellow_green', 'yellow', 'orange', 'red', 'pink',
  'purple', 'brown', 'dark', 'white', 'cream', 'other']/*BANDS-END*/);
function measureOk(d) {
  if (!only(d, ['shares', 'lab', 'level', 'sure', 'area'])) return false;
  const has = (k) => d[k] !== undefined && d[k] !== null;
  if (has('level') !== has('sure') || ['shares', 'lab', 'level', 'area'].filter(has).length !== 1) return false;
  if (has('lab')) return only(d.lab, ['l', 'a', 'b']) && num(d.lab.l, 0, 100) && num(d.lab.a, -128, 127) && num(d.lab.b, -128, 127);
  if (has('level')) return inUnit(d.level) && inUnit(d.sure);
  if (has('area')) return inUnit(d.area);
  const s = d.shares;
  return Array.isArray(s) && s.length <= 16 && s.every((x) => only(x, ['band', 'share']) && MEASURE_BANDS.includes(x.band) && inUnit(x.share))
    && new Set(s.map((x) => x.band)).size === s.length && s.reduce((t, x) => t + x.share, 0) <= 1.001;
}

// ---- frames: whatever the camera or a photo gives, drawn into this run's own canvases ---------------------------------
function sizeOf(f) {
  return { w: f.videoWidth || f.naturalWidth || f.width || 0, h: f.videoHeight || f.naturalHeight || f.height || 0 };
}
async function drawable(frame) {
  if (!frame) throw new Error(NO_PICTURE);
  if (typeof Blob !== 'undefined' && frame instanceof Blob) {
    const bmp = await createImageBitmap(frame);
    return { img: bmp, w: bmp.width, h: bmp.height, done: () => bmp.close() };
  }
  const { w, h } = sizeOf(frame);
  if (!w || !h) throw new Error(NO_PICTURE);
  return { img: frame, w, h, done: () => {} };
}
function drawn(src, side) { // a canvas of this run only; look() empties it when the run ends
  const k = Math.min(1, side / Math.max(src.w, src.h));
  const w = Math.max(1, Math.round(src.w * k)), h = Math.max(1, Math.round(src.h * k));
  const c = document.createElement('canvas');
  src.pads.push(c);
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(src.img, 0, 0, w, h);
  return { c, ctx, w, h };
}
const empty = (c) => { c.width = 0; c.height = 0; };

/** Light (mean luminance) and sharpness (spread of the Laplacian), both 0..1: plain arithmetic. */
function measure(img) {
  const d = img.data, w = img.width, h = img.height, n = w * h;
  if (!n) return { light: 0, sharp: 0 };
  const lum = new Float32Array(n);
  let sum = 0;
  for (let i = 0; i < n; i += 1) { const l = 0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]; lum[i] = l; sum += l; }
  let acc = 0, cnt = 0;
  for (let y = 1; y < h - 1; y += 1) {
    for (let x = 1; x < w - 1; x += 1) {
      const i = y * w + x, lap = 4 * lum[i] - lum[i - 1] - lum[i + 1] - lum[i - w] - lum[i + w];
      acc += lap * lap; cnt += 1;
    }
  }
  const round = (v) => Math.round(clamp(v, 0, 1) * 1000) / 1000;
  return { light: round(sum / n / 255), sharp: round(cnt ? Math.sqrt(acc / cnt) / 50 : 0) };
}
function qualityOf(src) {
  const s = drawn(src, SMALL);
  return measure(s.ctx.getImageData(0, 0, s.w, s.h));
}
async function look(frame, fn) { // one run on one frame; every copy drawn for it is emptied after it
  const src = Object.assign(await drawable(frame), { pads: [] });
  try { // R8 I1: the decoded frame's width / height rides on the Result (`aspect`), whatever the source was
    const out = await fn(src);
    return out && typeof out === 'object' && out.aspect === undefined && src.w > 0 && src.h > 0 ? Object.assign({}, out, { aspect: src.w / src.h }) : out;
  } finally { src.done(); src.pads.forEach(empty); }
}

// ---- loading a task's own files, from JARVIS only ----------------------------------------------------------------------
// Whatever goes wrong while loading is said in two plain ways only: "not installed" (a model file that has not arrived)
// or NO_LOAD; the browser's own wording never reaches the screen (a task's load() runs through guard()).
const guard = (load) => async () => {
  try { await load(); } catch (e) { throw e && e.message === NOT_INSTALLED ? e : new Error(NO_LOAD); }
};
const scripts = new Map();
function script(src, global) { // one <script> per file: a failed one is removed so the next try starts clean
  if (window[global]) return Promise.resolve(window[global]);
  if (scripts.has(src)) return scripts.get(src);
  const p = new Promise((resolve, reject) => {
    const s = document.createElement('script');
    const fail = () => { scripts.delete(src); if (s.parentNode) s.parentNode.removeChild(s); reject(new Error(NO_LOAD)); };
    s.src = src;
    s.addEventListener('load', () => (window[global] ? resolve(window[global]) : fail()));
    s.addEventListener('error', fail);
    document.head.append(s);
  });
  scripts.set(src, p);
  return p;
}
async function model(name) { // 404: the model file has not arrived (D14)
  const r = await fetch(BASE + name, { credentials: 'same-origin' });
  if (r.status === 404) throw new Error(NOT_INSTALLED);
  if (!r.ok) throw new Error(NO_LOAD);
  return new Uint8Array(await r.arrayBuffer());
}
let mediapipe = null;
const mp = () => { // a failed import is not kept: the next request tries again
  if (!mediapipe) mediapipe = import(BASE + 'vision_bundle.mjs').catch(() => { mediapipe = null; throw new Error(NO_LOAD); });
  return mediapipe;
};

// ---- the tasks -----------------------------------------------------------------------------------------------------------
let ocr = null;
const textTask = {
  id: 'text', v: 1, input: 'both',
  load: guard(async () => {
    const T = (await import(BASE + 'tesseract.esm.min.js')).default;
    ocr = await T.createWorker('eng', 1, {
      workerPath: BASE + 'tesseract-worker.min.js', corePath: BASE + 'tesseract-core-simd-lstm.js', langPath: BASE,
      workerBlobURL: false, cacheMethod: 'none', gzip: false, logger: () => {}, errorHandler: () => {},
    });
  }),
  run: (frame) => look(frame, async (src) => {
    const quality = qualityOf(src);
    const s = drawn(src, SIDE_MAX);
    const { data } = await ocr.recognize(s.c);
    const read = String((data && data.text) || '').replace(/[ \t]+\n/g, '\n').trim().slice(0, TEXT_MAX);
    return { data: { text: read, confidence: clamp(Number(data && data.confidence) / 100, 0, 1) }, quality };
  }),
  check: CHECKS.text,
};

let zx = null;
const codeOf = (format) => { const hit = ZX.find(([name]) => String(format).startsWith(name)); return hit ? hit[1] : null; };
const codeTask = {
  id: 'code', v: 1, input: 'both',
  load: guard(async () => {
    const Z = await script(BASE + 'zxing-reader.iife.js', 'ZXingWASM');
    await Z.prepareZXingModule({ overrides: { locateFile: (p, pre) => (p.endsWith('.wasm') ? BASE + 'zxing_reader.wasm' : pre + p) }, fireImmediately: true });
    zx = Z;
  }),
  run: (frame) => look(frame, async (src) => {
    const quality = qualityOf(src);
    const s = drawn(src, SIDE_MAX);
    const found = await zx.readBarcodes(s.ctx.getImageData(0, 0, s.w, s.h), { tryHarder: true, maxNumberOfSymbols: 20 });
    const codes = (found || []).filter((r) => r && r.isValid !== false && codeOf(r.format))
      .map((r) => ({ format: codeOf(r.format), value: String(r.text || '').slice(0, TEXT_MAX) })).slice(0, 20);
    return { data: { codes }, quality };
  }),
  check: CHECKS.code,
};

let finder = null, coco = null;
// R8 I1 (D9, ADR-50): EfficientDet-Lite0 serves `objects` only once its file has arrived with its licence read; while
// it is "not installed", R13's vendored SSD-MobileNet v1 (r13-1, the `person` task's file and self-check) serves it,
// its COCO ids mapped to OBJECT_LABELS by console-vision-r8.js cocoObjects (tests/test_r8_i1_engine.py)
const OBJECT_MIN = 0.5, OBJECTS_MAX = 50;
async function loadCoco() {
  await r8();
  await open13('objects', PERSON_MODEL, CHECKS_AT_LOAD.person);
  coco = sessions.objects;
}
const objectsTask = {
  id: 'objects', v: 1, input: 'both', rate: 5,
  load: guard(async () => {
    let bytes = null;
    try { bytes = await model(OBJECT_MODEL); } catch (e) { if (!e || e.message !== NOT_INSTALLED) throw e; }
    if (!bytes) { await loadCoco(); return; } // D9's fallback
    const V = await mp();
    finder = await V.ObjectDetector.createFromOptions(MP_FILES, { baseOptions: { modelAssetBuffer: bytes, delegate: 'CPU' }, runningMode: 'VIDEO', scoreThreshold: OBJECT_MIN, maxResults: 20 });
  }),
  run: (frame) => look(frame, async (src) => {
    const quality = qualityOf(src);
    if (!finder && coco) {
      const { o, s } = coco;
      const out = await s.run({ inputs: new o.Tensor('uint8', R.rgb(sized(src, 300, 300), 300 * 300), [1, 300, 300, 3]) });
      const found = R8.cocoObjects(out.detection_classes.data, out.detection_scores.data, out.detection_boxes.data, out.num_detections.data[0], OBJECT_MIN, OBJECTS_MAX);
      return { data: { objects: found.filter((x) => OBJECT_LABELS.includes(x.label)) }, quality };
    }
    const r = finder.detectForVideo(src.img, performance.now());
    const objects = ((r && r.detections) || []).map((d) => {
      const c = (d.categories && d.categories[0]) || {}, b = d.boundingBox || {};
      return { label: String(c.categoryName || '').replace(/ /g, '_'), score: clamp(Number(c.score), 0, 1),
        box: { x: clamp(b.originX / src.w, 0, 1), y: clamp(b.originY / src.h, 0, 1), w: clamp(b.width / src.w, 0, 1), h: clamp(b.height / src.h, 0, 1) } };
    }).filter((o) => OBJECT_LABELS.includes(o.label)).slice(0, 50);
    return { data: { objects }, quality };
  }),
  check: CHECKS.objects,
};
const qualityTask = {
  id: 'quality', v: 1, input: 'both', rate: 2,
  run: (frame) => look(frame, async (src) => { const q = qualityOf(src); return { data: q, quality: q }; }),
  check: CHECKS.quality,
};

// ==== R13 Part D: the wardrobe's four tasks (docs/plans/r13-wardrobe.md D7-D9) ==========================================
// Run ONLY by the two named pixel panels (Camera and Camera -> Wardrobe: tests/test_r13_seams.py PANELS). Their results
// are checked like the others (the server's jarvis.vision.results WARDROBE_DATA) and are never kept vision results.
//   embed   MobileNet v2 int8, cut after its pool: the piece's fingerprint, uint8 x 1,280 (1,708 base64) and its model
//   colour  plain arithmetic: the box's centre in Lab, the nearest of 18 named colours; "multicolour" for two far apart
//   person  SSD-MobileNetV1 int8: "person" >= 0.5        } the check before a photo, a fingerprint or an AI tag is kept
//   face    UltraFace RFB-320: a face >= 0.7, after NMS  } or sent (D9); either one found refuses all three
// The model files come only from BASE13 (vendor/vision/r13-1/, served only when they match MANIFEST.json), the first
// time a task is used. The runtime is the wake word's own onnxruntime-web 1.30.0: the same module URL and the same
// env.wasm values (one thread, no proxy), so a page has one runtime (console-wakeword.js is not edited). Each load()
// runs its fixed self-check input (CHECKS_AT_LOAD below, with console-vision-r13.js's ramp and silhouette) and compares
// the answer with SELF13, the manifest's references:
// a mismatch is "not installed", so a quantized operator that runs wrongly on a phone is found and never trusted.
const BASE13 = '/static/vendor/vision/r13-1/';
const ORT_BASE = '/static/vendor/ort-1.30.0/';
const EMBED_MODEL = 'mobilenetv2-int8-embed.onnx';
const FACE_MODEL = 'version-RFB-320.onnx';
const PERSON_MODEL = 'ssd_mobilenet_v1_12-int8.onnx';
const INT8_SCALE = 0.019110053777694702; // 472_quantized: uint8, zero point 0 (the fp32 fallback would quantize with it)
const EMBED_DIMS = 1280, EMBED_B64 = 1708, EMBED_MODELS = ['mnv2-int8-1', 'mnv2-fp32-1'];
const PERSON_MIN = 0.5, FACE_MIN = 0.7, NMS_IOU = 0.3, BOXES_MAX = 20;
const COLOUR_SIDE = 96; // the colour is read on a copy this small
const SELF13 = Object.freeze(/*SELF13-BEGIN*/{"embed": {"sha256": "e5b53d7e5bf35dda17217bb1feed42f900451b5fe1f2db3eca1f50442bf15abd", "model": "mnv2-int8-1"}, "face": {"top": [0.07956, 0.07937, 0.07899, 0.07852, 0.07781], "tol": 0.002}, "person": {"class": 1, "score": 0.9449, "box": [0.1013, 0.2648, 0.8171, 0.7278], "tol": 0.03}}/*SELF13-END*/);
const SUMS13 = Object.freeze(/*SUMS13-BEGIN*/{"mobilenetv2-int8-embed.onnx": "c32ba47ca0cadf3845f771da1e429aa992e7b92d598b1e1a68054ed6b54e4ab0", "version-RFB-320.onnx": "34cd7e60aeff28744c657de7a3dc64e872d506741de66987f3426f2b79f88017", "ssd_mobilenet_v1_12-int8.onnx": "2b79e6a7fb1ec6a33f332b9b10d82d9de4b7b49dcd26b5946921bb356895c954"}/*SUMS13-END*/); // MANIFEST.json's file sums
const SESSION = { executionProviders: ['wasm'], graphOptimizationLevel: 'all', logSeverityLevel: 3 };
// The tasks' plain arithmetic lives in console-vision-r13.js (REVIEW-D-1 split), imported on first use: a failed import is
// not kept (the next use tries again) and is "could not load" for these four tasks only; R7's five never wait for it.
let R = null, pureLoad = null;
const pure = () => {
  if (!pureLoad) pureLoad = import('./console-vision-r13.js').then((m) => { R = m; return m; }, () => { pureLoad = null; throw new Error(NO_LOAD); });
  return pureLoad;
};

// ---- their checks: exactly the server's WARDROBE_DATA -----------------------------------------------------------------
const B64 = /^[A-Za-z0-9+/]+=*$/;
const unitBox13 = (b) => only(b, ['x', 'y', 'w', 'h']) && ['x', 'y', 'w', 'h'].every((k) => inUnit(b[k]));
const foundOk = (d) => only(d, ['found', 'count', 'boxes']) && typeof d.found === 'boolean' && Number.isInteger(d.count)
  && d.count >= 0 && d.count <= BOXES_MAX && Array.isArray(d.boxes) && d.boxes.length === d.count && d.boxes.every(unitBox13)
  && d.found === d.count > 0;
const CHECKS13 = {
  embed: (d) => only(d, ['v', 'dims', 'model']) && typeof d.v === 'string' && d.v.length === EMBED_B64 && B64.test(d.v)
    && d.dims === EMBED_DIMS && EMBED_MODELS.includes(d.model),
  colour: (d) => !!R && only(d, ['name', 'second', 'share']) && (R.COLOUR_NAMES.includes(d.name) || d.name === 'multicolour')
    && (d.second === undefined || R.COLOUR_NAMES.includes(d.second)) && inUnit(d.share),
  person: foundOk,
  face: foundOk,
};

// ---- one runtime, the model files from JARVIS, the self-checks -----------------------------------------------------
let ortLoad = null;
const runtime = () => { // a failed import is not kept: the next use tries again
  if (!ortLoad) {
    ortLoad = import(ORT_BASE + 'ort.wasm.min.mjs').then((mod) => {
      const o = mod.InferenceSession ? mod : mod.default;
      o.env.wasm.numThreads = 1; o.env.wasm.proxy = false; o.env.wasm.wasmPaths = ORT_BASE; // the wake word's values
      return o;
    }, () => { ortLoad = null; throw new Error(NO_LOAD); });
  }
  return ortLoad;
};
async function model13(name) { // 404: the model file has not arrived (D8); other bytes than the manifest's: not installed (L3)
  const r = await fetch(BASE13 + name, { credentials: 'same-origin' });
  if (r.status === 404) throw new Error(NOT_INSTALLED);
  if (!r.ok) throw new Error(NO_LOAD);
  const bytes = new Uint8Array(await r.arrayBuffer());
  if (!SUMS13[name] || (await sha256hex(bytes)) !== SUMS13[name]) throw new Error(NOT_INSTALLED);
  return bytes;
}
const sessions = {};
async function open13(id, name, check) { // the session is kept only once its self-check matched SELF13
  await pure();
  const o = await runtime();
  const s = await o.InferenceSession.create(await model13(name), SESSION);
  let ok = false;
  try { ok = await check(o, s); } catch (_) { ok = false; }
  if (!ok) { try { await s.release(); } catch (_) {} throw new Error(NOT_INSTALLED); }
  sessions[id] = { o, s };
}
async function sha256hex(bytes) {
  if (!(crypto && crypto.subtle)) return ''; // no digest here: the check fails closed
  const h = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  return Array.from(h, (b) => b.toString(16).padStart(2, '0')).join('');
}
const CHECKS_AT_LOAD = {
  embed: async (o, s) => {
    const out = await s.run({ input: new o.Tensor('float32', R.ramp(3 * 224 * 224), [1, 3, 224, 224]) });
    return (await sha256hex(out['472_quantized'].data)) === SELF13.embed.sha256;
  },
  face: async (o, s) => {
    const out = await s.run({ input: new o.Tensor('float32', R.ramp(3 * 240 * 320), [1, 3, 240, 320]) });
    const top = R.topScores(out.scores.data, 5);
    return SELF13.face.top.every((v, i) => R.near(top[i], v, SELF13.face.tol));
  },
  person: async (o, s) => {
    const out = await s.run({ inputs: new o.Tensor('uint8', R.silhouette(), [1, 300, 300, 3]) });
    const ref = SELF13.person;
    return out.num_detections.data[0] >= 1 && Math.round(out.detection_classes.data[0]) === ref.class
      && R.near(out.detection_scores.data[0], ref.score, ref.tol) && ref.box.every((v, i) => R.near(out.detection_boxes.data[i], v, ref.tol));
  },
};
function sized(src, w, h) { // a canvas of this run only, exactly w x h (look() empties it when the run ends)
  const c = document.createElement('canvas');
  src.pads.push(c);
  c.width = w; c.height = h;
  const ctx = c.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(src.img, 0, 0, w, h);
  return ctx.getImageData(0, 0, w, h).data;
}
function centreOf(box, w, h) { // the middle half of the box, in pixels of a w x h copy
  const b = box && unitBox13(box) ? box : { x: 0, y: 0, w: 1, h: 1 };
  const x0 = Math.floor((b.x + b.w / 4) * w), y0 = Math.floor((b.y + b.h / 4) * h);
  return { x: x0, y: y0, w: Math.max(1, Math.round(b.w / 2 * w)), h: Math.max(1, Math.round(b.h / 2 * h)) };
}

// ---- the four tasks -------------------------------------------------------------------------------------------------
const embedTask = {
  id: 'embed', v: 1, input: 'photo',
  load: guard(() => open13('embed', EMBED_MODEL, CHECKS_AT_LOAD.embed)),
  run: (frame) => look(frame, async (src) => {
    const quality = qualityOf(src), { o, s } = sessions.embed;
    const out = await s.run({ input: new o.Tensor('float32', R.chw(sized(src, 224, 224), 224, 224, R.MEAN13, R.STD13), [1, 3, 224, 224]) });
    return { data: { v: R.b64(out['472_quantized'].data), dims: EMBED_DIMS, model: SELF13.embed.model }, quality };
  }),
  check: CHECKS13.embed,
};
const colourTask = {
  id: 'colour', v: 1, input: 'photo',
  load: guard(() => pure()),
  run: (frame, opts) => look(frame, async (src) => {
    const quality = qualityOf(src), k = Math.min(1, COLOUR_SIDE / Math.max(src.w, src.h));
    const w = Math.max(1, Math.round(src.w * k)), h = Math.max(1, Math.round(src.h * k));
    const all = sized(src, w, h), c = centreOf(opts && opts.box, w, h), px = [];
    for (let y = c.y; y < Math.min(h, c.y + c.h); y += 1) for (let x = c.x; x < Math.min(w, c.x + c.w); x += 1) px.push(...all.subarray((y * w + x) * 4, (y * w + x) * 4 + 4));
    return { data: R.colourOf(px), quality };
  }),
  check: CHECKS13.colour,
};
const personTask = {
  id: 'person', v: 1, input: 'photo',
  load: guard(() => open13('person', PERSON_MODEL, CHECKS_AT_LOAD.person)),
  run: (frame) => look(frame, async (src) => {
    const quality = qualityOf(src), { o, s } = sessions.person;
    const out = await s.run({ inputs: new o.Tensor('uint8', R.rgb(sized(src, 300, 300), 300 * 300), [1, 300, 300, 3]) });
    const boxes = R.personBoxes(out.detection_classes.data, out.detection_scores.data, out.detection_boxes.data, out.num_detections.data[0], PERSON_MIN, BOXES_MAX);
    return { data: R.found(boxes), quality };
  }),
  check: CHECKS13.person,
};
const faceTask = {
  id: 'face', v: 1, input: 'photo',
  load: guard(() => open13('face', FACE_MODEL, CHECKS_AT_LOAD.face)),
  run: (frame) => look(frame, async (src) => {
    const quality = qualityOf(src), { o, s } = sessions.face;
    const out = await s.run({ input: new o.Tensor('float32', R.chwFace(sized(src, 320, 240), 320 * 240), [1, 3, 240, 320]) });
    return { data: R.found(R.faceBoxes(out.scores.data, out.boxes.data, FACE_MIN, NMS_IOU, BOXES_MAX)), quality };
  }),
  check: CHECKS13.face,
};
function unload13() { // the page left: the three sessions go; the next use loads them again
  ['embed', 'person', 'face'].forEach((id) => {
    const t = tasks.get(id), got = sessions[id];
    delete sessions[id];
    if (t) { t.ready = false; t.loading = null; }
    if (got) { try { Promise.resolve(got.s.release()).catch(() => {}); } catch (_) {} }
  });
}
window.addEventListener('pagehide', unload13);

// ==== R8 I0: pose v2 and hands (docs/plans/r8-vision.md 4.2, seams S2 and S3; INTEGRATION-B section 3) =================
// Their shells (id, v, input, rate, check) are here and registered before the seal; their bodies live in
// console-vision-r8.js (R8 builder A), imported on first use like R13's arithmetic: a failed import is not kept (the
// next use tries again) and is "could not load" for these two only. That module's API, called only from here:
//   loadPose(kit), runPose(frame, opts, kit) -> {data, quality}, loadHands(kit), runHands(frame, opts, kit),
//   loadDigits(kit), runDigits(frame, opts, kit), unload()
// `pose` v2 runs the landmarker with up to 4 poses and gives each body a `track` that follows it (who: '' here, no
// face is matched in a browser); `hands` gives at most 2 hands of 21 points; `digits` reads a seven-segment display
// (D7: a blood-pressure monitor's) from one photo or frame, on a tap. Its kit is the engine's
// own helpers (KIT8); a use case never sees it. BASE8 is the r8-1 release (jarvis.vision.assets.R8_RELEASE): the hand
// model and the full pose model; R7's lite pose model stays in BASE.
const BASE8 = '/static/vendor/vision/r8-1/';
const HAND_MODEL = 'hand_landmarker.task';
const POSE_FULL_MODEL = 'pose_landmarker_full.task';
let R8 = null, r8Load = null;
const r8 = () => {
  if (!r8Load) r8Load = import('./console-vision-r8.js').then((m) => { R8 = m; return m; }, () => { r8Load = null; throw new Error(NO_LOAD); });
  return r8Load;
};
async function model8(name) { // 404: the model file has not arrived (D8); the route serves only what its manifest lists
  const r = await fetch(BASE8 + name, { credentials: 'same-origin' });
  if (r.status === 404) throw new Error(NOT_INSTALLED);
  if (!r.ok) throw new Error(NO_LOAD);
  return new Uint8Array(await r.arrayBuffer());
}
const KIT8 = Object.freeze({ NOT_INSTALLED, NO_PICTURE, POSE_MODEL, POSE_FULL_MODEL, HAND_MODEL, MP_FILES, look, qualityOf, clamp,
  drawn, model, model8, mp, sha256hex });
const poseTask = {
  id: 'pose', v: 2, input: 'both', rate: 15,
  load: guard(async () => { await r8(); await R8.loadPose(KIT8); }),
  run: (frame, opts) => R8.runPose(frame, opts || {}, KIT8),
  check: CHECKS.pose,
};
const handsTask = {
  id: 'hands', v: 1, input: 'both', rate: 15,
  load: guard(async () => { await r8(); await R8.loadHands(KIT8); }),
  run: (frame, opts) => R8.runHands(frame, opts || {}, KIT8),
  check: CHECKS.hands,
};
const digitsTask = { // R10 I0 (S6): v2, a thermometer's decimal point and its C or F (the body: console-vision-r8.js)
  id: 'digits', v: 2, input: 'both',
  load: guard(async () => { await r8(); await R8.loadDigits(KIT8); }),
  run: (frame, opts) => R8.runDigits(frame, opts || {}, KIT8),
  check: CHECKS.digits,
};
function unload8() { // the page left: A's landmarkers go; the next use loads them again
  ['pose', 'hands', 'digits'].forEach((id) => { const t = tasks.get(id); if (t) { t.ready = false; t.loading = null; } });
  if (R8 && typeof R8.unload === 'function') { try { R8.unload(); } catch (_) {} }
}
window.addEventListener('pagehide', unload8);

// ==== R9 I0: measure (docs/plans/r9-kitchen.md 4.2, seams S2 and S3; ADR-65; INTEGRATION-B section 3) =================
// Its shell (id, v, input, check) is here and registered before the seal; its body lives in console-vision-r9.js (R9
// builder C), imported on first use like R8's and R13's modules: a failed import is not kept (the next use tries again)
// and is "could not load" for measure only. That module's API, called only from here:
//   loadMeasure(kit), runMeasure(frame, opts, kit) -> {data, quality}, unload()
// `measure` is plain arithmetic on one photo's pixels (no model file): opts.setup names its mode (bands, mean, level,
// area) and the region he tapped (opts.box, 0..1); it returns numbers only (CHECKS.measure). KIT9 is the engine's own
// helpers; a use case never sees it.
let R9 = null, r9Load = null;
const r9 = () => {
  if (!r9Load) r9Load = import('./console-vision-r9.js').then((m) => { R9 = m; return m; }, () => { r9Load = null; throw new Error(NO_LOAD); });
  return r9Load;
};
const KIT9 = Object.freeze({ NOT_INSTALLED, NO_PICTURE, MEASURE_BANDS, look, qualityOf, clamp, drawn, sized });
const measureTask = {
  id: 'measure', v: 1, input: 'photo',
  load: guard(async () => { await r9(); await R9.loadMeasure(KIT9); }),
  run: (frame, opts) => R9.runMeasure(frame, opts || {}, KIT9),
  check: CHECKS.measure,
};
function unload9() { // the page left: the next use loads it again
  const t = tasks.get('measure');
  if (t) { t.ready = false; t.loading = null; }
  if (R9 && typeof R9.unload === 'function') { try { R9.unload(); } catch (_) {} }
}
window.addEventListener('pagehide', unload9);

[textTask, codeTask, objectsTask, poseTask, qualityTask].forEach((t) => register(t));
[embedTask, colourTask, personTask, faceTask].forEach((t) => register(t)); // R13 D: before the seal
[handsTask, digitsTask].forEach((t) => register(t)); // R8 I0: before the seal
[measureTask].forEach((t) => register(t)); // R9 I0: before the seal
sealRegistry();

// When the page is left, the worker and the landmarkers are let go (a phone keeps no 100 MB it no longer needs); the
// next look loads them again.
function unload() {
  const gone = [[ocr, 'text', (o) => o.terminate()], [finder, 'objects', (o) => o.close()]]; // pose: unload8 (R8)
  if (coco) { gone.push([coco.s, 'objects', (o) => o.release()]); delete sessions.objects; } // R8 I1: D9's fallback
  ocr = null; finder = null; coco = null;
  gone.forEach(([o, id, close]) => {
    const t = tasks.get(id);
    if (t) t.ready = false;
    if (o) { try { Promise.resolve(close(o)).catch(() => {}); } catch (_) {} }
  });
}
window.addEventListener('pagehide', unload);
