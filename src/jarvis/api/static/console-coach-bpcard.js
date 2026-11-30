// src/jarvis/api/static/console-coach-bpcard.js -- R8 builder K (docs/plans/r8-integration/K-PLAN.md; row 262, D7,
// ADR-51): the blood-pressure reading card on Camera -> Desk. NOT a pixel pane: it never names the camera or the engine
// and never asks the network itself. The Desk pane (console-coach-desk.js) mounts it and hands it its doors:
//   mountCard(host, {read, cancel, save, history, busy, session, button}) -> {el, cancel()}
//     read()     -> Promise<lines>   called INSIDE the Read / Retake tap (the camera starts there): the `digits` task's
//                   lines once two reads agree, or [] when none was sure; rejects with plain words
//     cancel()   stops a reading half way          save(body) -> Promise<reply>   POST /v1/coach/bp/readings
//     history()  -> Promise<results>  his kept results of the last 30 days      busy() -> words while the camera is taken
//     session()  a fresh cs_ id                    button(text, cls, fn)  the console's own button
// The states: idle -> reading -> confirm ("Is this right?": Confirm / Correct / Retake) or refused (D's CANT_READ: Type
// the numbers / Retake) -> edit (numbers only, the server's ranges) -> saving -> saved (the category with its source,
// the trend, the last 30 days, the note). Above 180/120 the AHA's own steps (D's SEVERE_STEPS) come FIRST, on the
// proposal and on the saved card. NOTHING is sent before Confirm, and then only the three numbers, when and how they
// were read. Never a diagnosis or a dose: the words are D's and the server's (tests/test_r8_not_medical.py reads this
// file). textContent only; ASCII source.
import { shown, steps as stepsOf, CANT_READ } from './console-coach-bp.js';

export const RANGES = Object.freeze({ systolic: [60, 260], diastolic: [30, 160], pulse: [30, 220] }); // jarvis.coach.bp
export const FIELDS = Object.freeze([['systolic', 'Top', 'mmHg'], ['diastolic', 'Bottom', 'mmHg'], ['pulse', 'Pulse', 'per minute']]);
export const TREND_DAYS = 30;
const DAY_S = 86400, WORDS_MAX = 600, POINTS_MAX = 120, DIGITS = /^[0-9]{1,3}$/;
export const WORDS = Object.freeze({
  title: 'Blood-pressure reading',
  idleLead: 'Hold your monitor up to this laptop\u2019s camera.',
  idleFine: 'JARVIS reads the three numbers on its screen for you to check. Nothing is kept until you confirm.',
  read: 'Read my monitor', type: 'Type the numbers', cancel: 'Cancel',
  reading: 'Reading the screen\u2026', readingFine: 'Hold the monitor still, its screen facing the camera, for a few seconds.',
  ask: 'Is this right?', confirm: 'Confirm', correct: 'Correct', retake: 'Retake',
  correctLead: 'Change what the camera read.', typeLead: 'Type what the monitor shows.',
  notYet: 'Nothing is kept until you confirm.', saving: 'Saving\u2026',
  kept: 'Your reading is kept.', keptCorrected: 'Your corrected reading is kept.', again: 'Read another', done: 'Done',
  stepsHead: 'Read this first', severe: 'Above 180/120', order: 'The top number is the larger one.', failed: 'That didn\u2019t work. Please try again.',
  trendHead: 'Last 30 days', trendOne: 'The chart starts with your second reading.',
  trendAway: 'Your earlier readings couldn\u2019t be read just now.', every: 'Every reading', today: 'Today',
});
const CHIPS = Object.freeze({ reading: ['ok', 'Camera on'], confirm: ['', 'Not kept yet'], edit: ['', 'Not kept yet'],
  refused: ['amber', 'Can\u2019t read'], saved: ['ok', 'Kept'] });

// ---- pure: the card's states from the camera's lines, the typed numbers and the server's reply ---------------------
/** The camera's lines -> "Is this right?" with the proposal (and the AHA's steps above 180/120), or D's refusal. */
export function fromLines(lines) {
  const s = shown(Array.isArray(lines) ? lines : []);
  return s.proposal ? Object.freeze({ state: 'confirm', proposal: s.proposal, steps: s.steps, words: '' })
    : Object.freeze({ state: 'refused', proposal: null, steps: null, words: CANT_READ });
}
/** Typed numbers -> {reading, errors}: digits only, the server's ranges, the top number the larger. */
export function checkTyped(raw) {
  const r = raw && typeof raw === 'object' ? raw : {}, errors = [], reading = {};
  FIELDS.forEach(([k, label]) => {
    const v = String(r[k] === undefined || r[k] === null ? '' : r[k]).trim(), [lo, hi] = RANGES[k];
    const n = DIGITS.test(v) ? Number(v) : NaN;
    if (n >= lo && n <= hi) reading[k] = n;
    else errors.push({ field: k, words: label + ': a number from ' + lo + ' to ' + hi + '.' });
  });
  if (!errors.length && reading.diastolic >= reading.systolic) errors.push({ field: 'diastolic', words: WORDS.order });
  return errors.length ? { reading: null, errors } : { reading: Object.freeze(reading), errors: [] };
}
/** The one body Confirm sends (BpConfirm, with who and session beside it): the three numbers, when and how read. */
export function bodyOf(reading, opts) {
  const o = opts || {};
  return Object.freeze({
    who: 'me', session: String(o.session || ''), confirmed: true, corrected: o.corrected === true,
    reading: Object.freeze({ systolic: reading.systolic, diastolic: reading.diastolic, pulse: reading.pulse,
      taken_at: Math.floor(Number(o.takenAt) || Date.now() / 1000), source: o.source === 'typed' ? 'typed' : 'camera' }),
  });
}
const words = (v) => (typeof v === 'string' && v.trim() ? v.slice(0, WORDS_MAX) : null);
/** The server's reply ({kept, view}) -> the saved card, its steps first; null when it isn't that shape. */
export function savedOf(reply) {
  const ok = (v) => !!v && typeof v === 'object' && !Array.isArray(v);
  if (!ok(reply) || !ok(reply.kept) || !ok(reply.view) || typeof reply.kept.id !== 'string' || !reply.kept.id) return null;
  const v = reply.view, steps = words(v.steps);
  return Object.freeze({ state: 'saved', severe: !!steps, steps, id: reply.kept.id.slice(0, 40), corrected: reply.kept.corrected === true,
    category: words(v.category), trend: words(v.trend), note: words(v.note) });
}
/** His kept readings (use bp-reading, who me) of the last `days` days, oldest first: [{t, systolic, diastolic, pulse}]. */
export function seriesOf(results, nowS, days) {
  if (!Array.isArray(results)) return [];
  const now = Number(nowS) || Date.now() / 1000, from = now - (Number(days) || TREND_DAYS) * DAY_S;
  const fits = (t, k) => Number.isInteger(t[k]) && t[k] >= RANGES[k][0] && t[k] <= RANGES[k][1];
  return results.filter((i) => i && i.use === 'bp-reading' && i.who === 'me' && i.tally && typeof i.tally === 'object')
    .map((i) => i.tally)
    .filter((t) => FIELDS.every(([k]) => fits(t, k)) && Number.isInteger(t.taken_at) && t.taken_at >= from && t.taken_at <= now + DAY_S)
    .map((t) => Object.freeze({ t: t.taken_at, systolic: t.systolic, diastolic: t.diastolic, pulse: t.pulse }))
    .sort((a, b) => a.t - b.t).slice(-POINTS_MAX);
}

// ---- the DOM ----------------------------------------------------------------------------------------------------------
const NS = 'http://www.w3.org/2000/svg';
function mk(tag, cls, text) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  if (text !== undefined && text !== null) el.textContent = String(text);
  return el;
}
function svg(tag, attrs, text) {
  const el = document.createElementNS(NS, tag);
  Object.entries(attrs || {}).forEach(([k, v]) => el.setAttribute(k, String(v)));
  if (text) el.textContent = text;
  return el;
}
const nowS = () => Math.floor(Date.now() / 1000);
const said = (e) => (e && typeof e.message === 'string' && e.message.trim() ? e.message.slice(0, 300) : WORDS.failed);
const day = (t) => new Date(t * 1000).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
const clock = (t) => { const d = new Date(t * 1000); return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); };

function stepsBox(text) { // the AHA's own steps, word for word, first and prominent (an alert, a heading: never colour alone)
  const box = mk('div', 'bnote bad r8-bp-steps'), h = mk('h4', '', WORDS.stepsHead);
  box.setAttribute('role', 'alert');
  box.append(h, mk('p', '', text));
  return box;
}
function numbers(r) {
  const grid = mk('div', 'r8-bpnums');
  FIELDS.forEach(([k, label, unit]) => {
    const tile = mk('div', 'r8-bpnum');
    tile.append(mk('span', 'k', label), mk('b', '', r[k]), mk('small', '', unit));
    grid.append(tile);
  });
  return grid;
}
function lead(text) { const p = mk('p', 'r8-lead', text); p.tabIndex = -1; return p; }
function acts(C, list) {
  const row = mk('div', 'sacts');
  list.forEach(([text, cls, fn]) => row.append(C.button(text, cls, fn)));
  return row;
}

function paint(C, st, focus) { // one state's body; the chip says it in words too
  C.st = st;
  const [status, word] = st.severe || st.steps ? ['red', WORDS.severe] : CHIPS[st.state] || ['', ''];
  C.chip.hidden = !word; C.chip.textContent = word;
  if (status) C.chip.dataset.status = status; else delete C.chip.dataset.status;
  C.sec.classList.toggle('r8-bp-alert', !!(st.severe || st.steps));
  C.say.textContent = '';
  const parts = (DRAW[st.state] || DRAW.idle)(C, st);
  C.body.replaceChildren(...parts);
  const a = document.activeElement, mine = !a || a === document.body || C.sec.contains(a);
  const target = C.body.querySelector(st.state === 'edit' ? 'input' : '.r8-lead, .r8-bp-refused');
  if (focus !== false && mine && target) target.focus();
}
const DRAW = Object.freeze({
  idle: (C, st) => [lead(WORDS.idleLead), mk('p', 'sfine', WORDS.idleFine), ...(st.note ? [mk('p', 'bnote', st.note)] : []),
    acts(C, [[WORDS.read, 'primary', () => read(C)], [WORDS.type, '', () => edit(C, 'type', null)]])],
  reading: (C) => [lead(WORDS.reading), mk('p', 'sfine', WORDS.readingFine), acts(C, [[WORDS.cancel, '', () => cancel(C, true)]])],
  confirm: (C, st) => [...(st.steps ? [stepsBox(st.steps)] : []), lead(WORDS.ask), numbers(st.proposal),
    acts(C, [[WORDS.confirm, 'primary', () => save(C, st.proposal, { source: 'camera', corrected: false, takenAt: C.readAt })],
      [WORDS.correct, '', () => edit(C, 'correct', st.proposal)], [WORDS.retake, '', () => read(C)]]), mk('p', 'sfine', WORDS.notYet)],
  refused: (C, st) => [Object.assign(mk('p', 'bnote r8-bp-refused', st.words), { tabIndex: -1 }),
    acts(C, [[WORDS.type, 'primary', () => edit(C, 'type', null)], [WORDS.retake, '', () => read(C)]])],
  edit: (C, st) => editParts(C, st),
  saved: (C, st) => savedParts(C, st),
});

// ---- reading, editing, saving -----------------------------------------------------------------------------------------
function read(C) { // only from a tap: the Desk pane starts the camera inside it, before anything waits
  const busy = typeof C.d.busy === 'function' ? C.d.busy() : '';
  if (busy) { C.say.textContent = busy; return; }
  const g = ++C.gen;
  let p;
  try { p = Promise.resolve(C.d.read()); } catch (e) { p = Promise.reject(e); }
  paint(C, { state: 'reading' });
  p.then((lines) => { if (g === C.gen) { C.readAt = nowS(); C.last = fromLines(lines); paint(C, C.last); } },
    (e) => { if (g === C.gen) paint(C, { state: 'idle', note: said(e) }); });
}
function cancel(C, show) {
  C.gen += 1;
  if (typeof C.d.cancel === 'function') { try { C.d.cancel(); } catch (_) { /* the camera is stopped either way */ } }
  if (show) paint(C, { state: 'idle' });
}
function edit(C, mode, proposal) { paint(C, { state: 'edit', mode, proposal, errors: [] }); }
function editParts(C, st) {
  const grid = mk('div', 'r8-reading'), err = mk('p', 'lerr', ''), inputs = {};
  err.id = 'r8-bp-err'; err.setAttribute('role', 'alert');
  FIELDS.forEach(([k, label]) => {
    const l = mk('label', 'hp-field'), inp = mk('input', 'minput');
    Object.entries({ type: 'text', inputmode: 'numeric', pattern: '[0-9]*', autocomplete: 'off',
      enterkeyhint: 'done', 'aria-describedby': err.id }).forEach(([a, v]) => inp.setAttribute(a, v));
    inp.value = st.proposal ? String(st.proposal[k]) : '';
    inp.addEventListener('input', () => { const v = inp.value.replace(/[^0-9]+/g, '').slice(0, 3); if (v !== inp.value) inp.value = v; });
    inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); confirmTyped(C, st, inputs, err); } });
    l.append(mk('span', 'snote', label), inp);
    grid.append(l);
    inputs[k] = inp;
  });
  const back = () => (st.mode === 'correct' && C.last ? paint(C, C.last) : paint(C, { state: 'idle' }));
  return [lead(st.mode === 'correct' ? WORDS.correctLead : WORDS.typeLead), grid, err,
    acts(C, [[WORDS.confirm, 'primary', () => confirmTyped(C, st, inputs, err)], [WORDS.cancel, '', back]]), mk('p', 'sfine', WORDS.notYet)];
}
function confirmTyped(C, st, inputs, err) {
  const got = checkTyped(Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, i.value])));
  const bad = new Set(got.errors.map((e) => e.field));
  Object.entries(inputs).forEach(([k, i]) => { if (bad.has(k)) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid'); });
  err.textContent = got.errors.map((e) => e.words).join(' ');
  if (!got.reading) { const first = Object.keys(inputs).find((k) => bad.has(k)); if (first) inputs[first].focus(); return; }
  const p = st.proposal, changed = !!p && FIELDS.some(([k]) => p[k] !== got.reading[k]);
  save(C, got.reading, st.mode === 'type' ? { source: 'typed', corrected: false, takenAt: nowS() }
    : { source: 'camera', corrected: changed, takenAt: C.readAt });
}
function hold(C, on) {
  C.body.querySelectorAll('button, input').forEach((b) => { b.disabled = on; if (on) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled'); });
}
async function save(C, reading, opts) { // Confirm: the one write, the server's view after it
  const g = ++C.gen, body = bodyOf(reading, { ...opts, session: typeof C.d.session === 'function' ? C.d.session() : '' });
  hold(C, true);
  C.say.textContent = WORDS.saving;
  let reply = null;
  try { reply = await C.d.save(body); } catch (e) {
    if (g === C.gen) { hold(C, false); C.say.textContent = said(e); }
    return;
  }
  if (g !== C.gen) return;
  const s = savedOf(reply) || savedOf({ kept: { id: 'kept', corrected: body.corrected }, view: { steps: stepsOf(reading) } });
  paint(C, { ...s, reading });
  trend(C, g);
}
function savedParts(C, st) {
  C.trendBox = mk('div', 'r8-bp-trend');
  C.trendBox.append(mk('h4', 'r8-sub-h', WORDS.trendHead));
  return [...(st.steps ? [stepsBox(st.steps)] : []), lead(st.corrected ? WORDS.keptCorrected : WORDS.kept), numbers(st.reading),
    ...(st.category ? [mk('p', 'r8-bp-cat', st.category)] : []), ...(st.trend ? [mk('p', 'sfine', st.trend)] : []), C.trendBox,
    ...(st.note ? [mk('p', 'sfine', st.note)] : []),
    acts(C, [[WORDS.again, 'primary', () => read(C)], [WORDS.done, '', () => paint(C, { state: 'idle' })]])];
}

// ---- the last 30 days: a small chart (solid top, dashed bottom, both named) and its table -------------------------------
async function trend(C, g) {
  let results = null;
  try { results = await C.d.history(); } catch (_) { results = null; }
  if (g !== C.gen || !C.trendBox) return;
  const box = C.trendBox, head = box.firstChild;
  if (!Array.isArray(results)) { box.replaceChildren(head, mk('p', 'sfine', WORDS.trendAway)); return; }
  const pts = seriesOf(results, nowS(), TREND_DAYS);
  box.replaceChildren(head, ...(pts.length < 2 ? [mk('p', 'sfine', WORDS.trendOne)] : [key(), chart(pts, nowS()), table(pts)]));
}
function key() {
  const ul = mk('ul', 'r8-bp-key');
  [['top', 'Top (solid line)'], ['bot', 'Bottom (dashed line)']].forEach(([k, text]) => {
    const li = mk('li', ''), sw = mk('i', 'r8-bp-sw ' + k);
    sw.setAttribute('aria-hidden', 'true');
    li.append(sw, mk('span', '', text));
    ul.append(li);
  });
  return ul;
}
const G = Object.freeze({ W: 320, H: 132, L: 30, R: 56, T: 10, B: 22 });
function chart(pts, now) {
  const from = now - TREND_DAYS * DAY_S, w = G.W - G.L - G.R, h = G.H - G.T - G.B;
  const lo = Math.floor((Math.min(...pts.map((p) => p.diastolic)) - 10) / 10) * 10, hi = Math.ceil((Math.max(...pts.map((p) => p.systolic)) + 10) / 10) * 10;
  const x = (t) => (G.L + ((Math.min(now, t) - from) / (now - from)) * w).toFixed(1), y = (v) => (G.T + ((hi - v) / (hi - lo)) * h).toFixed(1);
  const el = svg('svg', { viewBox: '0 0 ' + G.W + ' ' + G.H, class: 'r8-bp-chart', role: 'img',
    'aria-label': 'Your top and bottom numbers: ' + pts.length + ' readings from ' + day(pts[0].t) + ' to ' + day(pts[pts.length - 1].t) + '. Every reading is listed below.' });
  [lo, hi].forEach((v) => {
    el.append(svg('line', { class: 'r8-bp-grid', x1: G.L, x2: G.L + w, y1: y(v), y2: y(v) }));
    el.append(svg('text', { x: G.L - 5, y: Number(y(v)) + 3, 'text-anchor': 'end' }, String(v)));
  });
  el.append(svg('text', { x: G.L, y: G.H - 6 }, day(from)), svg('text', { x: G.L + w, y: G.H - 6, 'text-anchor': 'end' }, WORDS.today));
  [['top', 'systolic'], ['bot', 'diastolic']].forEach(([k, f]) => {
    el.append(svg('path', { class: 'r8-bp-line ' + k, d: pts.map((p, i) => (i ? 'L' : 'M') + x(p.t) + ' ' + y(p[f])).join(' ') }));
  });
  pts.forEach((p) => {
    const tip = day(p.t) + ' ' + clock(p.t) + ': ' + p.systolic + '/' + p.diastolic + ', pulse ' + p.pulse;
    [['top', 'systolic'], ['bot', 'diastolic']].forEach(([k, f]) => {
      const dot = svg('circle', { class: 'r8-bp-dot ' + k, cx: x(p.t), cy: y(p[f]), r: 4 });
      dot.append(svg('title', {}, tip));
      el.append(dot);
    });
  });
  const last = pts[pts.length - 1], ys = Number(y(last.systolic)), yd = Math.max(Number(y(last.diastolic)), ys + 12);
  el.append(svg('text', { class: 'r8-bp-lab', x: G.L + w + 8, y: ys + 3 }, 'Top'), svg('text', { class: 'r8-bp-lab', x: G.L + w + 8, y: yd + 3 }, 'Bottom'));
  return el;
}
function table(pts) {
  const d = mk('details', 'r8-bp-every'), t = mk('table', 'r8-bp-table'), head = mk('tr', ''), body = mk('tbody', '');
  d.append(mk('summary', '', WORDS.every + ' (' + pts.length + ')'));
  ['Date', 'Top / bottom', 'Pulse'].forEach((c) => { const th = mk('th', '', c); th.scope = 'col'; head.append(th); });
  pts.slice().reverse().forEach((p) => {
    const tr = mk('tr', '');
    tr.append(mk('td', '', day(p.t) + ', ' + clock(p.t)), mk('td', '', p.systolic + '/' + p.diastolic), mk('td', '', p.pulse));
    body.append(tr);
  });
  const th = mk('thead', '');
  th.append(head);
  t.append(th, body);
  d.append(t);
  return d;
}

/** Draw the card into `host`; the Desk pane's doors in `deps`. -> {el, cancel()} (cancel: a reading stops, the card rests). */
export function mountCard(host, deps) {
  const d = deps || {}, sec = mk('section', 'vt-card r8-card r8-bp'), head = mk('div', 'rhead'), h = mk('h3', 'k nw', WORDS.title);
  const C = { d, sec, chip: mk('span', 'vt-chip', ''), body: mk('div', 'r8-bp-body'), say: mk('p', 'sfine r8-bp-say', ''),
    gen: 0, st: null, last: null, readAt: 0, trendBox: null,
    button: typeof d.button === 'function' ? d.button : (text, cls, fn) => { const b = mk('button', 'btn sact' + (cls ? ' ' + cls : ''), text); b.type = 'button'; b.addEventListener('click', fn); return b; } };
  h.id = 'r8-bp-h';
  sec.setAttribute('aria-labelledby', h.id);
  C.say.setAttribute('role', 'status');
  head.append(h, C.chip);
  sec.append(head, C.body, C.say);
  if (host && typeof host.replaceChildren === 'function') host.replaceChildren(sec);
  paint(C, { state: 'idle' }, false);
  return { el: sec, cancel: () => { if (C.st && C.st.state === 'reading') cancel(C, true); } };
}
