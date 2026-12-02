// src/jarvis/api/static/console-coach-care.js -- R10 builder D (docs/plans/r10-care.md v10.0.2 sections 4.3, 6, 9; seams
// S7, S11; the approved mockups r10-mockups @ 6c49f5d (screens 1-4) and r10-mockups-b @ fc8f489 (screens 5-8), where M1's
// person chips win). Camera -> Care, a PIXEL pane (tests/test_r13_seams.py PANELS), the Camera panel's eighth tab (4 + 4),
// mounted through the panel's mode hook: window.JarvisCameraModes.register('care', {mount(host, P), stop()}) (one pixel
// mode at a time; it stops when its tab or the panel goes). Loaded by console-r7.js; opened by the Camera tab and the
// deep link ?do=care (open, never act: the camera starts only from Start).
//   Care's home    the two fixed lines (6.2); whose care: the console's segmented control (Me and the people he added,
//                  each with their own yes), Add a person, Edit <name>, the yearly yes when it is due; the six checks in
//                  two groups, each a row with Start naming whose check it is; Readings and Settings; the 112 line with
//                  its source (D12: here only, never next to a reading)
//   a check        fills the phone's screen like a Kitchen coach (console-coach.css's #p-camera.r8-full); drawn by
//                  console-coach-care-checks.js with this pane's kit K
//   a sub-view     Add a person, Edit (remove with the passkey), Readings, Settings: console-coach-care-people.js
// The photo: the camera starts only from a tap (JarvisCamera, its one door); "Take the photo" copies ONE frame into this
// pane's own canvas and stops the camera; Choose a photo uses the system's picker. The photo is looked at here with
// JarvisVision.still(tasks, photo, {uses: [id], setup}) and read through JarvisVision.tally(id); it is emptied (its
// pixels dropped) on Confirm, Retake and Back. NOTHING is kept before Confirm, and never a picture, a point or a box.
// The blur (row 261's safeguard, row 264's photos): before a photo is SHOWN the pane runs R13's `face` and `objects` on it
// itself (never a use case's task) and draws a new canvas with every face box (grown by a quarter) and every personal
// thing's box pixelated; only that copy is ever shown, and when the blur can't run the photo is not shown at all.
// The measure protocol (measure is one region a call, plan 12 item 8): where a check needs regions (the sleep set-up's
// nine cells and the bed at night, the skin's 80 boxes, the mask's four bands, a nebuliser part), the checks part calls
// look(id, photo, {...setup, mode, box, region}, {fresh: false, tasks: ['measure']}) once a region; the use case adds up.
// Skin (the strictest, ADR-77): opened only by skinDoor(who).open(): JarvisPasskey.prove('care_open', who) FIRST, then
// POST /v1/care/skin/open {who, proof} gives a view token for 5 minutes; every skin request carries it in X-Care-View;
// the door closes by itself when the 5 minutes end (nothing of the skin left on screen) and on Back.
// It asks the server only /v1/care (and GET /v1/faces for the names a person can be linked to), through
// JarvisMobile.api, and nothing before sign-in (jarvis:ready). Every request body passes numbersOnly(): numbers, flags,
// fixed labels and his short words, never a picture, a point or a box (a passkey proof only on the two passkey routes).
// Names are his words, shown with textContent, never obeyed. The use cases' modules load lazily from USES (each
// registers itself with JarvisVision.use); every load below stays (tests/test_r51_console_assets_linked.py and
// tests/test_r10_console_seams.py read them). ASCII source.
const USES = Object.freeze({
  'thermo': () => import('./console-coach-thermo.js'),
  'fall-survey': () => import('./console-coach-fallsurvey.js'),
  'sleep-setup': () => import('./console-coach-sleepcam.js'),
  'skin': () => import('./console-coach-skin.js'),
  'bed-incline': () => import('./console-coach-incline.js'),
  'nebuliser': () => import('./console-coach-nebuliser.js'),
});
const PARTS = Object.freeze({
  people: () => import('./console-coach-care-people.js'),
  checks: () => import('./console-coach-care-checks.js'),
});
const TILT = () => import('./console-coach-tilt.js'); // the bed incline's pure rule (the checks part's)
const CSS = Object.freeze(['/static/console-kitchen.css', '/static/console-kitchen-camera.css', '/static/console-care.css']);
// the registry's tasks (jarvis.coach.usecases, S1, frozen): held equal by tests/test_r10_d_pane.py
const TASKS = Object.freeze({ 'thermo': ['digits', 'quality'], 'fall-survey': ['objects', 'quality'],
  'sleep-setup': ['objects', 'quality', 'measure'], 'skin': ['measure', 'quality'], 'bed-incline': ['quality'],
  'nebuliser': ['measure'] }); // I1: the registry's (pose only behind MASK_LIVE)
const M = window.JarvisMobile;
const PERSON = /^cp_[0-9a-f]{12}$/;
const WHO = '(?:me|cp_[0-9a-f]{12})';
const ASKS = new RegExp('^/v1/(?:faces$|care(?:$|/(?:settings|people(?:/(?:me|cp_[0-9a-f]{12}))?|readings(?:\\?who=' + WHO + // I1: people/me
  '&days=\\d{1,3}|/cr_[0-9a-f]{12})?|skin(?:/open|(?:/sk_[0-9a-f]{12})?\\?who=' + WHO + ')?)$))'); // I1: one skin result
const PROVES = /^\/v1\/care\/(?:skin\/open|people\/cp_[0-9a-f]{12})$/; // the two routes a passkey proof may ride
const NOT_KEYS = /^(?:x|y|box|boxes|point|points|tap|taps|photo|image|picture|frame|pixels|canvas|blob|url|src|video)$/i;
const VIEW_HEADER = 'X-Care-View';
const DOOR_S = 300; // D5: the skin's door stays open 5 minutes
const YEAR_MS = 365 * 864e5; // Faces' yearly question
const PHOTO_SIDE = 1600; // a photo is held at most this many pixels on its long side, in memory only
const PERSONAL = Object.freeze(['backpack', 'handbag', 'suitcase', 'laptop', 'cell_phone', 'book', 'tv', 'remote']);
const FACE_GROW = 0.25; // a face box grown by a quarter before it is blurred
const BLUR_STEP = 14; // a blurred box is redrawn from a copy this many times smaller
const L = Object.freeze({ // the plan's fixed lines (6.2, jarvis.coach.care.words), word for word
  promise: ['Pictures stay on this device.', 'Only the numbers you confirm are kept.'],
  advice: ['Not medical advice.', 'Talk to your doctor about any care decision.'],
  sos: ['In an emergency, call 112', ' (India\u2019s Emergency Response Support System).'],
  empty: 'Care is for you until you add someone, with their yes.', forSomeone: 'For someone at home who uses one.',
  fit: 'Fit the thermometer\u2019s screen inside the corners, flat and steady.', right: 'Is this right?',
  unread: 'I can\u2019t read that screen. Please type the number, or hold it steady and retake.',
  letters: 'The screen shows letters, not a number. Measure again, then retake.',
  body: 'That doesn\u2019t look like a body temperature. Check the screen, then retake or type it.',
  reading: 'Talk to your doctor about this reading.',
  inspect: ['This is not a safety inspection.', ' It points out what the camera can see; you decide what to change.'],
  cantSee: 'I can\u2019t see rugs, cords or wires, wet floors, loose steps or handrails: please tick those yourself.',
  blurred: 'Faces and personal things are blurred on this screen. The photo is never kept or sent.',
  cdc: 'Questions and tips from the CDC\u2019s STEADI checklist, Check for Safety (2017).',
  dim: 'The photo looks dim: is the room this dark at night?',
  clinic: ['Your sleep clinic\u2019s instructions come first.', 'This checks only what the camera will see.'],
  angleOnly: ['This measures the angle only.', 'Your clinician decides the angle.'],
  noAngle: 'Your clinician\u2019s angle isn\u2019t set. JARVIS never suggests one.',
  range: (word, lo, hi) => word + ' the ' + lo + '\u2013' + hi + '\u00b0 your clinician set.',
  nurse: ['Your nurse\u2019s or the leaflet\u2019s steps come first.', 'This checks the parts you show and where the mask sits.'],
  mirror: 'Not sure: please check the mask in a mirror.',
  fallback: 'Checking the mask live isn\u2019t reliable enough yet, so this is a checklist you tick.',
  door: 'Skin tracking is the most private part of Care: open it with your passkey.',
  agree: (n) => 'Only with ' + n + '\u2019s agreement.',
  colour: ['This measures colour only.', 'It can\u2019t tell why the skin changed. Show your stoma nurse any change that worries you.'],
  gone: 'Numbers only: the photo is gone.',
});
const WORDS = Object.freeze({
  failed: 'That didn\u2019t work. Please try again.', offline: 'Can\u2019t reach JARVIS. Check your connection.',
  blocked: 'The browser blocked the camera for JARVIS. Allow it for this site, or choose a photo instead.',
  noCamera: 'The camera didn\u2019t start. You can still choose a photo.', starting: 'Starting the camera\u2026',
  looking: 'Looking on this phone\u2026', live: 'Live view \u00b7 on this phone only', take: 'Take the photo',
  choose: 'Choose a photo', back: 'Back', start: 'Start', notHere: 'This check can\u2019t look on this device yet: its tool has not arrived.',
  noBlur: 'Faces couldn\u2019t be blurred on this device, so the photo isn\u2019t shown. It is still looked at here, then dropped.',
  noPasskey: 'Skin tracking opens only with your passkey, and this browser can\u2019t use passkeys.',
  passkeyStopped: 'The passkey check didn\u2019t finish, so skin tracking stayed closed.', closed: 'Open it with your passkey first.',
  loading: 'Loading Care\u2026', notSealed: 'Care can\u2019t keep anything here: this server has no key to seal it with.',
});
// D3: the checks' names, what each does and its short title (the mockups' words); D3's two groups
const CHECKS = Object.freeze({
  'thermo': ['Thermometer reading', 'Photograph a digital thermometer\u2019s screen; you confirm the number', 'Thermometer'],
  'fall-survey': ['Fall hazards at home', 'Photograph a room from its doorway; you tick what the camera can\u2019t see', 'Fall hazards'],
  'sleep-setup': ['Sleep-study camera', 'Is the whole bed, and the person on it, in view, lit and steady?', 'Sleep-study camera'],
  'bed-incline': ['Bed incline', 'The backrest\u2019s angle, with your phone flat on it', 'Bed incline'],
  'nebuliser': ['Nebuliser', 'The parts you show, the joins you tick, where the mask sits', 'Nebuliser'],
  'skin': ['Skin', 'Colour around a stoma, as numbers only', 'Skin tracking'],
});
const GROUPS = Object.freeze({ everyone: ['thermo', 'fall-survey'], for_someone: ['sleep-setup', 'bed-incline', 'nebuliser', 'skin'] });
const AGES = Object.freeze({ adult: 'adult', child: 'child', baby_3_6m: 'baby, 3 to 6 months', baby_under_3m: 'baby, under 3 months' });
const S = { P: null, host: null, el: null, data: null, who: 'me', part: null, view: '', check: '', counts: null, gen: 0, asked: false, seq: 0 };
const mk = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined && text !== null) n.textContent = String(text); return n; };
const vis = () => window.JarvisVision || null;
const cam = () => window.JarvisCamera || null;

function style() {
  CSS.forEach((href) => {
    if (document.querySelector('link[href="' + href + '"]')) return;
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = href;
    document.head.append(css);
  });
}
/** Every request body: numbers, flags, fixed labels and his short words; never a picture, a point or a box. A passkey
 *  proof rides only on the two routes that check one. */
function numbersOnly(body, path) {
  const plain = (v) => !!v && typeof v === 'object' && [Object.prototype, Array.prototype].includes(Object.getPrototypeOf(v));
  const proof = (v, d) => (d > 6 ? false : v === null || typeof v === 'boolean' || (typeof v === 'number' && Number.isFinite(v))
    || (typeof v === 'string' ? v.length <= 4096 && !/^(?:data|blob):/i.test(v) : plain(v) && Object.values(v).every((x) => proof(x, d + 1))));
  const walk = (v, d) => {
    if (d > 6) return false;
    if (v === null || typeof v === 'boolean') return true;
    if (typeof v === 'number') return Number.isFinite(v);
    if (typeof v === 'string') return v.length <= 64 && !/^(?:data|blob|https?):/i.test(v);
    if (!plain(v)) return false;
    if (Array.isArray(v)) return v.length <= 40 && v.every((x) => walk(x, d + 1));
    return Object.keys(v).length <= 24 && Object.entries(v).every(([k, x]) => !NOT_KEYS.test(k)
      && (k === 'proof' && d === 0 ? PROVES.test(String(path)) && proof(x, 0) : walk(x, d + 1)));
  };
  return body === undefined || walk(body, 0);
}
function api(path, opts) {
  const o = opts || {};
  if (!ASKS.test(String(path)) || !numbersOnly(o.body, path)) return Promise.reject(new Error(WORDS.failed));
  return M ? M.api(path, o) : Promise.reject(new Error('The console is still starting.'));
}
function said(e) { // plain words: the server's own words for a refusal, never library text
  if (e && (e.name === 'NotAllowedError' || e.name === 'SecurityError')) return WORDS.blocked;
  if (e && typeof e.status === 'number') return e.status < 500 && e.message ? String(e.message).slice(0, 200) : WORDS.failed;
  if (e && e.message === 'not installed') return WORDS.notHere;
  if (e && e.plain) return String(e.message).slice(0, 200);
  if (navigator.onLine === false || (e && e.name === 'TypeError')) return WORDS.offline;
  return WORDS.failed;
}
const plainErr = (text) => Object.assign(new Error(text), { plain: true });

// ---- small builders (the console's own classes) -------------------------------------------------------------------------
function button(text, cls, fn) { // the Camera panel's own button (btn sact)
  const b = mk('button', 'btn sact' + (cls ? ' ' + cls : ''), text);
  b.type = 'button';
  if (fn) b.addEventListener('click', fn);
  return b;
}
function svgOf(paths, w) {
  const NS = 'http://www.w3.org/2000/svg', s = document.createElementNS(NS, 'svg');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('fill', 'none');
  s.setAttribute('stroke', 'currentColor'); s.setAttribute('stroke-width', String(w || 2)); s.setAttribute('stroke-linecap', 'round');
  s.setAttribute('stroke-linejoin', 'round');
  paths.forEach((d) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); s.append(p); });
  return s;
}
const ICONS = Object.freeze({
  eye: ['M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z', 'M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6z'],
  back: ['M15 18l-6-6 6-6'], shutter: ['M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z', 'M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8z'],
  image: ['M4 5h16v14H4z', 'M4 16l5-5 4 4 3-3 4 4'], plus: ['M12 5v14', 'M5 12h14'], warn: ['M12 3l10 18H2z', 'M12 10v5', 'M12 18v.5'],
  person: ['M12 4a4 4 0 1 0 0 8a4 4 0 1 0 0-8z', 'M4 21c1-4 4-6 8-6s7 2 8 6'], check: ['M5 12l5 5 9-10'],
  wait: ['M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z', 'M12 7v5l3 2'], lock: ['M6 11h12v10H6z', 'M8 11V7a4 4 0 0 1 8 0v4'],
  key: ['M8 11a4 4 0 1 0 0 .1z', 'M12 12h9', 'M18 12v3', 'M21 12v2'], up: ['M12 19V5', 'M6 11l6-6 6 6'],
});
function icon(name, w) { return svgOf(ICONS[name] || ICONS.eye, w); }
function iconButton(name, text, cls, fn) { const b = button(text, cls, fn); b.prepend(icon(name, 1.8)); return b; }
function chip(kind, text) { const c = mk('span', 'vt-chip', text); if (kind) c.dataset.status = kind; return c; }
function card(title, chipEl, cls, role) {
  const sec = mk('section', 'vt-card r8-card' + (cls ? ' ' + cls : '')), head = mk('div', 'rhead'), h = mk('h3', 'k nw', title);
  h.id = 'r10-h-' + (++S.gen);
  sec.setAttribute('aria-labelledby', h.id);
  if (role) sec.setAttribute('role', role);
  head.append(h);
  if (chipEl) head.append(chipEl);
  sec.append(head);
  return sec;
}
function acts(...els) { const a = mk('div', 'sacts'); a.append(...els.filter(Boolean)); return a; }
function tiles(list) {
  const box = mk('div', 'tiles');
  list.forEach(([v, k]) => { const t = mk('div', 'tile'); t.append(mk('b', '', String(v)), mk('span', '', k)); box.append(t); });
  return box;
}
function big(value, unit) { const b = mk('div', 'r8-big'); b.append(mk('b', '', String(value)), mk('span', '', unit || '')); return b; }
function fine(text, cls) { return mk('p', 'sfine' + (cls ? ' ' + cls : ''), text); }
function bold(cls, lead, rest, tag) { const p = mk(tag || 'p', cls); p.append(mk('b', '', lead), document.createTextNode(' ' + rest)); return p; }
function sec(title, id, cls) { const s = mk('section', 'hp-sec' + (cls ? ' ' + cls : '')); if (id) s.id = id; s.append(mk('h3', 'hp-h', title)); return s; }
function sub(text) { return mk('h4', 'r8-sub-h', text); }
/** The console's segmented control: a radio group. o: {name, options: [[value, label]], value, cls, onPick(value)} */
function seg(o) {
  const box = mk('div', 'seg' + (o.cls ? ' ' + o.cls : '')), slug = 'r10-' + (++S.gen);
  box.setAttribute('role', 'radiogroup'); box.setAttribute('aria-label', o.name);
  o.options.forEach(([v, label], i) => {
    const r = mk('input', 'opt-in'), l = mk('label', 'seg-opt', label);
    r.type = 'radio'; r.name = slug; r.id = slug + '-' + i; r.value = String(v); l.htmlFor = r.id;
    r.checked = String(v) === String(o.value);
    r.addEventListener('change', () => { if (r.checked && o.onPick) o.onPick(v); });
    box.append(r, l);
  });
  return box;
}
function field(label, control, soft) {
  const l = mk('label', 'hp-field'), s = mk('span', 'snote', label);
  if (soft) s.append(document.createTextNode(' '), mk('span', 'r10-soft', soft));
  l.append(s, control);
  return l;
}
function select(options, value) {
  const s = mk('select', 'minput');
  options.forEach(([v, t]) => { const o = mk('option', '', t); o.value = String(v); o.selected = String(v) === String(value); s.append(o); });
  return s;
}
/** A list of checks (console-coach.css .r8-checks): rows [kind 'ok' | 'warn' | '', mark, name, small, word]. */
function checks(rows) {
  const ul = mk('ul', 'r8-checks');
  rows.forEach(([kind, mark, name, small, word]) => {
    const li = mk('li', kind || ''), m = mk('span', 'r8-mark', mark), t = mk('span', '', name);
    m.setAttribute('aria-hidden', 'true');
    if (small) { const sm = mk('small', ''); sm.append(small); t.append(sm); }
    li.append(m, t, mk('em', '', word));
    ul.append(li);
  });
  return ul;
}
/** Numbered steps (console-kitchen.css .r9-steps): rows [title, small, state 'done' | 'now' | '']. */
function steps(rows) {
  const ol = mk('ol', 'r9-steps');
  rows.forEach(([t, s, st]) => {
    const li = mk('li', st === 'done' ? 'done' : st === 'now' ? 'r91-now' : '');
    if (st === 'now') li.setAttribute('aria-current', 'step');
    li.append(mk('b', '', t));
    if (s) li.append(mk('small', '', s));
    ol.append(li);
  });
  return ol;
}
function tick(id, title, small, on, fn) { // a .vopt checkbox row (the Kitchen pane's: the box, then its own label)
  const l = mk('div', 'vopt'), box = mk('input', 'vin'), lab = mk('label', 'vlab');
  box.type = 'checkbox'; box.id = id; box.checked = !!on; lab.htmlFor = id;
  lab.append(mk('b', '', title));
  if (small) lab.append(mk('small', '', small));
  l.append(box, lab);
  if (fn) box.addEventListener('change', () => fn(box.checked, l));
  return { el: l, box };
}
/** Every Care screen's two fixed lines (6.2), in the coaches' promise box. */
function promise() {
  const p = mk('p', 'r8-promise r10-promise'), span = mk('span', '');
  span.append(bold('', L.promise[0], L.promise[1], 'span'), bold('', L.advice[0], L.advice[1], 'span'));
  p.append(icon('eye'), span);
  return p;
}
/** A check's or a sub-view's head row: Back and its name. live(on): the "Camera on" chip's room. */
function head(title, onBack) {
  const el = mk('div', 'r9-head'), b = button(WORDS.back, 'r9-back', onBack || back), h = mk('h3', 'r9-title', title);
  el.id = 'r10-head';
  b.prepend(icon('back', 1.8));
  el.append(b, h);
  return { el, back: b, live: (on) => el.classList.toggle('r9-live', !!on) };
}

// ---- whose care ---------------------------------------------------------------------------------------------------------
const people = () => (S.data ? S.data.people : []);
const personOf = (who) => people().find((p) => p.id === who) || null;
const nameOf = (who) => (who === 'me' ? 'you' : (personOf(who) || { name: 'them' }).name);
const titleName = (who) => (who === 'me' ? 'You' : nameOf(who));
const possessive = (who) => (who === 'me' ? 'Your' : nameOf(who) + '\u2019s');
const setupOf = (who) => (who === 'me' ? (S.data && S.data.me) || null : personOf(who)); // I1: a clinician's range and the kit, Me's too
const ageOf = (who) => (who === 'me' ? 'adult' : (personOf(who) || { age_group: 'adult' }).age_group);
const due = (p) => !!p && Number.isFinite(Date.parse(p.consent_at)) && Date.now() - Date.parse(p.consent_at) > YEAR_MS;
const cap = (t) => String(t).charAt(0).toUpperCase() + String(t).slice(1);
const DAY = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
const DAYTIME = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false });
const TIME = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false });
function day(iso) { const d = new Date(iso); return isNaN(d) ? '' : DAY.format(d); }
function short(iso) { const d = new Date(iso); return isNaN(d) ? '' : d.toDateString() === new Date().toDateString() ? 'today' : DAY.format(d).replace(/ \d{4}$/, ''); }
function dayTime(iso) { const d = new Date(iso); return isNaN(d) ? '' : DAYTIME.format(d); }
function today(iso) { const d = new Date(iso), n = new Date(); return isNaN(d) ? '' : d.toDateString() === n.toDateString() ? 'today ' + TIME.format(d) : dayTime(iso); }
/** M2's "whose check" line: For Amma \u00b7 Family \u00b7 Adult. */
function whoLine(who) {
  const p = mk('p', 'r10-forwho'), span = mk('span', ''), x = personOf(who);
  span.append(document.createTextNode('For '), mk('b', '', who === 'me' ? 'you' : x.name));
  if (x) span.append(document.createTextNode(' \u00b7 ' + cap(x.relation) + ' \u00b7 ' + cap(AGES[x.age_group] || x.age_group)));
  p.append(icon('person', 1.8), span);
  return p;
}
const clinOf = (c) => (c && Number.isInteger(c.bed_from) && Number.isInteger(c.bed_to) ? { from: c.bed_from, to: c.bed_to } : null);
const refsOf = (r) => (r && typeof r === 'object' ? r : { parts: [], mask: [] });
function normal(v) { // GET /v1/care, field by field
  const o = v && typeof v === 'object' ? v : {}, str = (x, n) => (typeof x === 'string' ? x.slice(0, n) : '');
  const int = (x, lo, hi, d) => (Number.isInteger(x) && x >= lo && x <= hi ? x : d);
  const list = (Array.isArray(o.people) ? o.people : []).filter((p) => p && PERSON.test(p.id) && typeof p.name === 'string' && p.name.trim()).slice(0, 8);
  const found = list.map((p) => Object.freeze({ id: p.id, name: p.name.slice(0, 40), relation: str(p.relation, 12) || 'other',
    age_group: AGES[p.age_group] ? p.age_group : 'adult', child: p.child === true, consent_at: str(p.consent_at, 40), face: str(p.face, 20),
    clinician: clinOf(p.clinician),
    references: refsOf(p.references) }));
  const me = o.me && typeof o.me === 'object' ? o.me : {}; // I1: "me"'s own bed range and nebuliser set-up
  const st = o.settings && typeof o.settings === 'object' ? o.settings : {}, k = st.keep_days || {};
  const groups = o.checks && typeof o.checks === 'object' ? o.checks : GROUPS, only = (g) => (Array.isArray(g) ? g.filter((x) => CHECKS[x]) : []);
  const statements = o.statements && typeof o.statements === 'object' ? o.statements : {};
  return Object.freeze({ sealed: o.sealed !== false, people: Object.freeze(found), rev: int(o.rev, 0, 1e9, 0), mask_live: o.mask_live === true,
    me: Object.freeze({ id: 'me', clinician: clinOf(me.clinician), references: refsOf(me.references) }),
    settings: Object.freeze({ readings: int(k.readings, 7, 365, 90), skin: int(k.skin, 7, 365, 30), unit: st.unit === 'F' ? 'F' : 'C' }),
    statements: Object.freeze({ version: str(statements.version, 8) || 'cc1', adult: str(statements.adult, 600), child: str(statements.child, 600) }),
    checks: Object.freeze({ everyone: only(groups.everyone), for_someone: only(groups.for_someone) }),
    sources: Object.freeze((Array.isArray(o.sources) ? o.sources : []).filter((r) => r && typeof r === 'object').slice(0, 120)) });
}
async function load() {
  if (!S.P || !S.P.signedIn() || !S.host || S.host.hidden) return; // nothing is asked while the pane is not shown
  const mine = ++S.seq;
  try { S.data = normal(await api('/v1/care')); S.error = ''; } catch (e) { S.error = said(e); }
  if (mine !== S.seq) return;
  if (S.data && S.who !== 'me' && !personOf(S.who)) S.who = 'me';
  if (!S.view && !S.check) paint();
  counts();
}
async function counts() { // the Readings row's words: the chosen person's last 30 days
  const who = S.who;
  S.counts = null;
  try {
    const v = await api('/v1/care/readings?who=' + who + '&days=30'), rs = Array.isArray(v && v.readings) ? v.readings : [];
    if (who === S.who) S.counts = { thermo: rs.filter((r) => r && r.use === 'thermo').length, survey: rs.filter((r) => r && r.use === 'fall-survey').length, other: rs.filter((r) => r && r.use !== 'thermo' && r.use !== 'fall-survey').length };
  } catch (_) { S.counts = null; }
  if (who !== S.who || S.view || S.check || !S.el) return;
  if (S.el.readsLine) S.el.readsLine.textContent = readsWords();
  else if (S.counts && S.counts.thermo + S.counts.survey + S.counts.other > 0) paint();
}
function readsWords() {
  const c = S.counts, head = possessive(S.who) + ' last 30 days';
  if (!c) return head;
  const n = (k, one, many) => (c[k] ? c[k] + ' ' + (c[k] === 1 ? one : many) : '');
  const parts = [n('thermo', 'reading', 'readings'), n('survey', 'survey', 'surveys'), n('other', 'check', 'checks')].filter(Boolean);
  return head + ': ' + (parts.length ? parts.join(', ') : 'nothing kept yet');
}

// ---- Care's home ------------------------------------------------------------------------------------------------------
function whoSection() {
  const s = sec('Whose care', 'r10-who', 'r10-who'), add = iconButton('plus', 'Add a person', 'r10-add', () => openView('add'));
  if (!people().length) { s.append(mk('p', 'bnote r10-empty', L.empty), acts(add)); return s; }
  const x = personOf(S.who);
  s.append(seg({ name: 'Whose care', cls: 'r10-people', value: S.who, options: [['me', 'Me'], ...people().map((p) => [p.id, p.name])],
    onPick: (v) => { S.who = v; paint(); counts(); } }));
  if (!x) s.append(fine('Your own checks: no yes is needed for you.', 'r10-wholine'));
  else {
    const line = fine(x.name + ' \u00b7 ' + x.relation + ' \u00b7 ' + (AGES[x.age_group] || '') + ' \u00b7 ', 'r10-wholine');
    line.append(mk('span', 'r10-nw', 'yes given ' + day(x.consent_at)));
    s.append(line);
  }
  const edit = x ? button('Edit ' + x.name, '', () => openView('edit')) : null;
  if (edit) edit.setAttribute('aria-label', 'Edit ' + x.name + ', or remove ' + x.name);
  s.append(acts(add, edit));
  return s;
}
function dueCard(x) {
  const c = card(x.name + '\u2019s yearly yes', chip('amber', 'Due'), 'r8-warn');
  c.id = 'r10-due';
  const yes = button('Yes, still OK', 'primary', async () => {
    yes.disabled = true;
    try { await api('/v1/care/people/' + x.id, { method: 'PUT', body: { renew: true } }); await load(); } catch (e) { yes.disabled = false; S.el.state.textContent = said(e); }
  });
  yes.setAttribute('aria-label', x.name + ' says yes again');
  c.append(mk('p', 'r8-lead', 'Still OK to keep ' + x.name + '\u2019s care readings?'),
    fine(x.name + ' said yes on ' + day(x.consent_at) + '. Ask ' + x.name + ' again before you tap. Care asks once a year, as Faces does.'),
    acts(yes, button('Remove ' + x.name, '', () => openView('edit', { remove: true }))));
  return c;
}
function checkRow(id) {
  const [name, what] = CHECKS[id], row = mk('div', 'hp-row r8-sess'), txt = mk('div', 'hp-txt'), b = mk('b', '', name), a = mk('div', 'hp-acts');
  row.id = 'r10-c-' + id;
  if (id === 'skin') b.append(chip('', 'Passkey'));
  txt.append(b, mk('small', '', what));
  const go = button(WORDS.start, '', () => openCheck(id));
  go.setAttribute('aria-label', 'Start ' + name + ' for ' + nameOf(S.who));
  go.dataset.check = id;
  a.append(go);
  row.append(txt, a);
  return row;
}
function openRow(name, line, label, fn) {
  const row = mk('div', 'hp-row r8-sess'), txt = mk('div', 'hp-txt'), a = mk('div', 'hp-acts'), go = button('Open', '', fn);
  const small = mk('small', '', line);
  go.setAttribute('aria-label', label);
  go.dataset.view = name.toLowerCase();
  txt.append(mk('b', '', name), small);
  a.append(go);
  row.append(txt, a);
  return { row, small };
}
function paint() {
  if (!S.el) return;
  const root = S.el.root, d = S.data;
  root.classList.remove('r10-check');
  S.el.state = mk('p', 'snote');
  S.el.state.setAttribute('role', 'status');
  if (!d) { root.replaceChildren(promise(), mk('p', 'snote', S.error || WORDS.loading)); return; }
  const x = personOf(S.who), whose = x ? x.name : 'you';
  const one = sec('Checks for ' + whose, 'r10-g1', 'r8-add r10-group'), two = sec('Set-up and skin checks', 'r10-g2', 'r8-add r10-group');
  d.checks.everyone.forEach((id) => one.append(checkRow(id)));
  two.append(fine(L.forSomeone, 'r10-for'));
  d.checks.for_someone.forEach((id) => two.append(checkRow(id)));
  const out = [promise(), whoSection()];
  if (!d.sealed) out.push(mk('p', 'bnote', WORDS.notSealed));
  if (x && due(x)) out.push(dueCard(x));
  out.push(one, two);
  if (people().length || (S.counts && S.counts.thermo + S.counts.survey + S.counts.other > 0)) {
    const more = sec('Readings and settings', 'r10-more', 'r8-add');
    const reads = openRow('Readings', readsWords(), 'Open readings', () => openView('readings'));
    const sets = openRow('Settings', 'How long each kind is kept, the unit, a clinician\u2019s bed angle', 'Open settings', () => openView('settings'));
    S.el.readsLine = reads.small;
    more.append(reads.row, sets.row);
    out.push(more);
  }
  const sos = mk('p', 'bnote r10-sos');
  sos.id = 'r10-sos';
  sos.append(mk('b', '', L.sos[0]), document.createTextNode(L.sos[1]));
  out.push(sos, S.el.state);
  root.replaceChildren(...out);
}
function full(on) { const panel = document.getElementById('p-camera'); if (panel) panel.classList.toggle('r8-full', !!on); }
async function openCheck(id) { // a check, from a Start tap (the camera may start inside it)
  if (S.check || S.view || !S.P.signedIn() || !CHECKS[id]) return;
  S.check = id;
  S.el.root.classList.add('r10-check');
  S.el.root.replaceChildren();
  full(true);
  try {
    const part = await (id === 'skin' ? PARTS.people() : PARTS.checks()); // skin sits beside the person's yes
    if (S.check !== id) return;
    S.part = (id === 'skin' ? part.skin : part.mount)(S.el.root, S.P, kit());
  } catch (e) { S.el.root.replaceChildren(head(CHECKS[id][2]).el, promise(), mk('p', 'snote', said(e))); }
}
async function openView(view, opts) { // Add a person, Edit, Readings, Settings
  if (S.check || S.view || !S.P.signedIn()) return;
  S.view = view;
  const screen = view === 'add' || view === 'edit';
  S.el.root.classList.toggle('r10-check', screen);
  S.el.root.replaceChildren();
  full(screen);
  try {
    const part = await PARTS.people();
    if (S.view !== view) return;
    S.part = part.mount(S.el.root, S.P, Object.freeze(Object.assign({}, kit(), { view, opts: opts || {} })));
  } catch (e) { S.el.root.replaceChildren(head(view === 'add' ? 'Add a person' : cap(view)).el, mk('p', 'snote', said(e))); }
}
function back(refresh) { // to Care's home: the part stops (its camera, photo and door go), nothing is kept
  const was = S.check || S.view;
  if (S.part) { try { S.part.stop(); } catch (_) {} }
  S.part = null; S.check = ''; S.view = '';
  forgetAll(); // the use cases' states (numbers only) go with the check
  const k = cam(); if (k && k.live()) k.stop('panel');
  full(false);
  if (!S.el) return;
  paint();
  if (refresh !== false) load();
  const go = was && S.el.root.querySelector('button[data-check="' + was + '"], button[data-view="' + was + '"]');
  if (go) go.focus();
}

// ---- the photo: the camera from a tap and one frame copied, or a photo he picks -------------------------------------------
function newPhoto(src, w, h) { // this pane's own canvas, in memory only, at most PHOTO_SIDE on its long side
  const s = Math.min(1, PHOTO_SIDE / Math.max(w, h, 1)), c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w * s));
  c.height = Math.max(1, Math.round(h * s));
  const g = c.getContext('2d');
  if (!g) return null;
  g.drawImage(src, 0, 0, c.width, c.height);
  return c;
}
function drop(photo) { if (photo && photo.width) { photo.width = 0; photo.height = 0; } } // the pixels go at once
async function pickPhoto() { // the system's picker (inside a tap) -> canvas | null
  const k = cam();
  if (!k) return null;
  const file = await k.photo();
  if (!file) return null;
  let bmp = null;
  try { bmp = await createImageBitmap(file); } catch (_) { throw plainErr('This picture can\u2019t be read here. Try a JPEG or PNG.'); }
  const c = newPhoto(bmp, bmp.width, bmp.height);
  if (bmp.close) bmp.close();
  return c;
}
/** The camera's view (the Kitchen pane's .r9-stage) with optional corners. o: {corners: 'cls', cap} */
function stageEl(o) {
  const stage = mk('div', 'r9-stage r10-stage'), cap = mk('div', 'r9-cap'), words = mk('span', '');
  if (o && o.corners !== undefined) {
    const c = mk('div', 'r9-corners' + (o.corners ? ' ' + o.corners : ''));
    c.setAttribute('aria-hidden', 'true');
    for (let i = 0; i < 4; i += 1) c.append(mk('i', ''));
    stage.append(c);
  }
  words.append(icon('eye'), document.createTextNode((o && o.cap) || WORDS.live));
  cap.append(words);
  stage.append(cap);
  return stage;
}
// the live view and the ways in. o: {hint, head, corners, onPhoto(canvas), more: [buttons], status, start: false}
// -> {el, stop(), start()}; the camera starts at once unless o.start is false (inside the tap that made this)
function shoot(o) {
  const el = mk('div', 'r9-shoot'), stage = o.stage || stageEl(o), st = mk('p', 'snote r10-status', o.status || WORDS.starting), ctl = mk('div', 'r9-ctl');
  st.setAttribute('role', 'status');
  let view = null, on = true, off = null;
  const stopCam = () => { if (off) off(); off = null; if (view && view.video) view.video.remove(); view = null; const k = cam(); if (k && k.live()) k.stop('panel'); if (o.head) o.head.live(false); };
  const take = iconButton('shutter', o.takeWords || WORDS.take, 'primary', () => (view && cam() && cam().live() ? snap() : start()));
  const choose = iconButton('image', WORDS.choose, '', async () => {
    try { const p = await pickPhoto(); if (p && on) { stopCam(); o.onPhoto(p); } } catch (e) { st.textContent = said(e); }
  });
  ctl.append(take, choose, ...(o.more || []));
  el.append(stage, ...(o.hint ? [mk('p', 'r9-hint', o.hint)] : []), st, ctl);
  function snap() {
    const k = cam(), f = k && k.live() ? k.frame() : null, p = f ? newPhoto(f, f.width, f.height) : null;
    if (!p) { st.textContent = WORDS.noCamera; return; }
    stopCam();
    o.onPhoto(p);
  }
  async function start() {
    const k = cam();
    if (!k) { st.textContent = WORDS.noCamera; return; }
    st.textContent = WORDS.starting;
    try {
      const v = await k.start({ facing: 'environment' });
      view = v;
      if (!on) { stopCam(); return; }
      v.video.className = 'cam-view r9-video';
      stage.prepend(v.video);
      st.textContent = o.status || 'Hold it still; the picture is looked at on this phone.';
      if (o.head) o.head.live(true);
      if (typeof k.onChange === 'function') off = k.onChange((d) => { if (d && !d.live && view) { stopCam(); st.textContent = 'The camera was switched off. Tap ' + WORDS.take + ' to start it again.'; } });
    } catch (e) { view = null; st.textContent = e && typeof e.code === 'string' && e.message ? String(e.message) : (said(e) === WORDS.failed ? WORDS.noCamera : said(e)); }
  }
  if (o.start !== false) start();
  return { el, stop() { on = false; stopCam(); }, start, status: st };
}
function thumb(photo, cls) { // a small copy for a card, on this page only (an already blurred copy where blurring applies)
  const c = document.createElement('canvas');
  c.className = cls || 'r9-thumb';
  c.setAttribute('aria-hidden', 'true');
  c.width = 208; c.height = 156;
  const g = c.getContext('2d');
  if (g && photo && photo.width) {
    const s = Math.max(c.width / photo.width, c.height / photo.height);
    g.drawImage(photo, (c.width - photo.width * s) / 2, (c.height - photo.height * s) / 2, photo.width * s, photo.height * s);
  }
  return c;
}

// ---- the blur: every face and personal thing, on this pane's own canvas, BEFORE a photo is shown -------------------------
function grown(b, k) {
  const x0 = Math.max(0, b.x - b.w * k / 2), y0 = Math.max(0, b.y - b.h * k / 2);
  const x1 = Math.min(1, b.x + b.w * (1 + k / 2)), y1 = Math.min(1, b.y + b.h * (1 + k / 2));
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}
const unitBox = (b) => !!b && ['x', 'y', 'w', 'h'].every((k) => Number.isFinite(b[k]) && b[k] >= 0 && b[k] <= 1);
/** The boxes to blur, from R13's face and the objects task (each run on this photo here, never a use case's task).
 *  -> [{x, y, w, h}] (0..1), or null when either can't run: then the photo is never shown. */
async function blurBoxes(photo, V) {
  try {
    const f = await V.run('face', photo, {}), o = await V.run('objects', photo, {});
    if (!f || !f.ok || !o || !o.ok) return null;
    const faces = (Array.isArray(f.data && f.data.boxes) ? f.data.boxes : []).filter(unitBox).map((b) => grown(b, FACE_GROW));
    const things = (Array.isArray(o.data && o.data.objects) ? o.data.objects : []).filter((x) => x && PERSONAL.includes(x.label) && unitBox(x.box)).map((x) => grown(x.box, 0));
    return [...faces, ...things];
  } catch (_) { return null; }
}
/** A NEW canvas: the photo with every box pixelated, or null (fail closed). The boxes are never kept or sent. */
async function masked(photo, deps) {
  const V = (deps && deps.vision) || vis(), make = (deps && deps.canvas) || ((w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; });
  if (!V || !photo || !photo.width) return null;
  const boxes = await blurBoxes(photo, V);
  if (!boxes) return null;
  const W = photo.width, H = photo.height, out = make(W, H), g = out.getContext('2d');
  g.drawImage(photo, 0, 0, W, H);
  boxes.forEach((b) => {
    const bx = Math.floor(b.x * W), by = Math.floor(b.y * H), bw = Math.max(1, Math.ceil((b.x + b.w) * W) - bx), bh = Math.max(1, Math.ceil((b.y + b.h) * H) - by); // every pixel of the box
    const small = make(Math.max(1, Math.round(bw / BLUR_STEP)), Math.max(1, Math.round(bh / BLUR_STEP)));
    const sg = small.getContext('2d');
    sg.imageSmoothingEnabled = true;
    sg.drawImage(photo, bx, by, bw, bh, 0, 0, small.width, small.height);
    g.imageSmoothingEnabled = true;
    g.drawImage(small, 0, 0, small.width, small.height, bx, by, bw, bh);
    drop(small);
  });
  return out;
}

// ---- looking and keeping ----------------------------------------------------------------------------------------------
// one photo, one use case: -> {view, tally, error}. o.fresh (default true): a new photo, its state cleared first; false:
// the same check's next photo or region. o.tasks: fewer tasks than the registry's (the measure protocol: ['measure']).
async function look(id, photo, setup, o) {
  const V = vis(), opts = o || {};
  if (!V || !USES[id]) throw new Error(WORDS.failed);
  await USES[id]();
  if (opts.fresh !== false) V.reset(id);
  let error = null;
  await V.still(Array.isArray(opts.tasks) ? opts.tasks : TASKS[id], photo, { uses: [id], setup: setup || undefined, onError: (e) => { error = error || e; } });
  const t = V.tally(id);
  return Object.freeze({ view: t.view, tally: t.tally, error });
}
// D13 (I1): with Voice on (his "Speak replies: Always" on this device) a result is read through S16's one speak();
// never with it off, and no Care line is a safety line (SAFETY_LINES never grows for Care)
const SAY = () => import('./console-voice-safety.js');
function voiceOn() { const V = window.JarvisVoice, d = V && typeof V.device === 'function' ? V.device() : null; return !!(d && d.speak === 'always'); }
function say(text) { return !voiceOn() || typeof text !== 'string' || !text ? Promise.resolve(false) : SAY().then((m) => m.speak(text.slice(0, 120), { voice: true })).catch(() => false); }
function forgetAll() { const V = vis(); if (V) Object.keys(USES).forEach((id) => { try { V.reset(id); } catch (_) {} }); }
async function runTask(task, photo, opts) { const V = vis(); if (!V) throw new Error(WORDS.failed); const r = await V.run(task, photo, opts || {}); return r && r.ok ? r.data : null; }
/** Confirm: a reading of `use` for `who`, the use case's tally only (numbers and fixed labels). */
function keep(use, who, tally) { return api('/v1/care/readings', { method: 'POST', body: { use, who, tally, confirmed: true } }); }
const of = (view, kind) => (Array.isArray(view) ? view : []).filter((w) => w && w.kind === kind);
const texts = (view, kinds) => (Array.isArray(view) ? view : []).filter((w) => w && kinds.includes(w.kind) && typeof (w.text || w.why) === 'string').map((w) => String(w.text || w.why).slice(0, 200));
const unix = () => Math.floor(Date.now() / 1000);

// ---- skin's door: the passkey first, every time; a view token for 5 minutes ----------------------------------------------
/** skinDoor(who, deps) -> {open(), close(), api(path, opts), left(), isOpen()}. deps (tests): {api, passkey, now, onChange}. */
function skinDoor(who, deps) {
  const d = deps || {}, call = d.api || api, now = d.now || (() => Date.now()), D = { token: '', until: 0, timer: null };
  const changed = (why) => { if (typeof d.onChange === 'function') { try { d.onChange(why); } catch (_) {} } };
  const left = () => (D.token ? Math.max(0, Math.ceil((D.until - now()) / 1000)) : 0);
  function close(why) {
    if (D.timer) clearInterval(D.timer);
    const was = !!D.token;
    D.timer = null; D.token = ''; D.until = 0;
    if (was) changed(why || 'closed');
  }
  async function open() {
    close('again');
    const P = d.passkey || window.JarvisPasskey;
    if (!P || typeof P.prove !== 'function' || (typeof P.supported === 'function' && !P.supported())) throw plainErr(WORDS.noPasskey);
    let proof = null;
    try { proof = await P.prove('care_open', who); } catch (e) { throw plainErr((typeof P.message === 'function' && P.message(e)) || WORDS.passkeyStopped); }
    if (!proof || typeof proof !== 'object') throw plainErr(WORDS.passkeyStopped);
    const r = await call('/v1/care/skin/open', { method: 'POST', body: { who, proof } });
    const token = r && typeof r.token === 'string' && r.token.length <= 128 ? r.token : '';
    if (!token) throw plainErr(WORDS.failed);
    const life = Math.min(DOOR_S, Number.isFinite(r.expires_in) && r.expires_in > 0 ? r.expires_in : DOOR_S);
    D.token = token; D.until = now() + life * 1000;
    D.timer = setInterval(() => { if (left() <= 0) close('timeout'); else changed('tick'); }, 1000);
    changed('open');
    return true;
  }
  function doorApi(path, opts) {
    if (!D.token || left() <= 0) { close('timeout'); return Promise.reject(plainErr(WORDS.closed)); }
    const o = Object.assign({}, opts || {}, { headers: Object.assign({}, (opts && opts.headers) || {}, { [VIEW_HEADER]: D.token }) });
    return call(path, o);
  }
  return Object.freeze({ open, close, api: doorApi, left, isOpen: () => !!D.token && left() > 0 });
}

// ---- charts (console-coach.css .r8-bp-chart: the BP card's material) -----------------------------------------------------
const NS = 'http://www.w3.org/2000/svg';
function sv(tag, attrs, text) { const e = document.createElementNS(NS, tag); Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, String(v))); if (text !== undefined) e.textContent = text; return e; }
const shownTemp = (c10, unit) => (unit === 'F' ? ((c10 * 9 / 5 + 320) / 10).toFixed(1) : (c10 / 10).toFixed(1));
/** The thermometer's line: rows [{at, c10, how}] oldest first; o: {unit, label, whole} (whole: M2's whole-degree grid). */
function tempChart(rows, o) {
  const u = o.unit === 'F' ? 'F' : 'C', vals = rows.map((r) => Number(shownTemp(r.c10, u)));
  const lo0 = Math.min(...vals), hi0 = Math.max(...vals), lo = Math.floor(lo0 - (o.whole ? 0 : 0.2)), hi = Math.max(lo + 1, Math.ceil(hi0 + (o.whole ? 0 : 0.2)));
  const G = { W: 360, H: o.whole ? 150 : 132, L: 40, R: o.whole ? 10 : 34, T: 10, B: 24 }, w = G.W - G.L - G.R, h = G.H - G.T - G.B;
  const x = (i) => G.L + (rows.length > 1 ? i / (rows.length - 1) : 0.5) * w, y = (v) => G.T + ((hi - v) / (hi - lo)) * h;
  const svg = sv('svg', { viewBox: '0 0 ' + G.W + ' ' + G.H, class: 'r8-bp-chart', role: 'img', 'aria-label': o.label });
  const grid = o.whole ? Array.from({ length: hi - lo + 1 }, (_, i) => lo + i) : [lo, hi];
  grid.forEach((v) => { svg.append(sv('line', { class: 'r8-bp-grid', x1: G.L, x2: G.L + w, y1: y(v), y2: y(v) }), sv('text', { x: G.L - 6, y: y(v) + 3.5, 'text-anchor': 'end' }, o.whole ? v + ' \u00b0' + u : v.toFixed(1))); });
  const first = rows[0], last = rows[rows.length - 1];
  svg.append(sv('text', { x: G.L, y: G.H - 6 }, day(first.at).replace(/ \d{4}$/, '')), sv('text', { x: G.L + w, y: G.H - 6, 'text-anchor': 'end' }, today(last.at).startsWith('today') ? 'Today' : day(last.at).replace(/ \d{4}$/, '')));
  svg.append(sv('polyline', { class: 'r8-bp-line top', points: vals.map((v, i) => x(i).toFixed(1) + ',' + y(v).toFixed(1)).join(' ') }));
  vals.forEach((v, i) => { const c = sv('circle', { class: 'r8-bp-dot top', cx: x(i).toFixed(1), cy: y(v).toFixed(1), r: i === vals.length - 1 ? 4.5 : 3.2 }); c.append(sv('title', {}, dayTime(rows[i].at) + ': ' + v.toFixed(1) + ' \u00b0' + u)); svg.append(c); });
  if (!o.whole) svg.append(sv('text', { class: 'r8-bp-lab', x: G.L + w + 8, y: y(vals[vals.length - 1]) + 3 }, '\u00b0' + u));
  return svg;
}
// the bed incline's drawings: the bed side on (where the phone goes) and the angle against his clinician's range
function bedGuide(onBack, deg) { // the bed side on, in the console's tokens, the phone where it goes
  const r = (deg || 0) * Math.PI / 180, hx = 150, hy = 120, svg = sv('svg', { class: 'r10-guide', viewBox: '0 0 320 160', role: 'img', 'aria-label': onBack ? 'The phone laid flat along the raised backrest' : 'The phone laid flat on the mattress' });
  const g = sv('g', { transform: 'rotate(' + deg + ' ' + hx + ' ' + hy + ')' });
  g.append(sv('rect', { class: 'g-bed', x: hx - 120, y: hy - 10, width: 120, height: 16, rx: 3 }));
  if (onBack) g.append(sv('rect', { class: 'g-phone', x: hx - 98, y: hy - 22, width: 64, height: 12, rx: 3 }));
  svg.append(sv('line', { class: 'g-floor', x1: 10, y1: 150, x2: 310, y2: 150 }), sv('rect', { class: 'g-bed', x: hx, y: hy - 10, width: 150, height: 16, rx: 3 }), g,
    sv('line', { class: 'g-leg', x1: hx - 110, y1: hy + 6, x2: hx + 140, y2: hy + 6 }), sv('line', { class: 'g-leg', x1: hx - 100, y1: hy + 6, x2: hx - 100, y2: 150 }), sv('line', { class: 'g-leg', x1: hx + 130, y1: hy + 6, x2: hx + 130, y2: 150 }));
  if (onBack) svg.append(sv('path', { class: 'g-arc', d: 'M' + (hx - 44) + ' ' + hy + 'A44 44 0 0 1 ' + (hx - 44 * Math.cos(r)).toFixed(1) + ' ' + (hy - 44 * Math.sin(r)).toFixed(1) }));
  else svg.append(sv('rect', { class: 'g-phone', x: hx + 50, y: hy - 22, width: 64, height: 12, rx: 3 }));
  svg.append(sv('circle', { class: 'g-hinge', cx: hx, cy: hy, r: 4 }));
  const fg = mk('figure', 'r10-guidebox');
  fg.append(svg, mk('figcaption', '', onBack ? 'Step 2 \u00b7 the phone along the backrest' : 'Step 1 \u00b7 the phone flat on the mattress'));
  return fg;
}
function gauge(deg, clin) { // the angle against his clinician's range: a bullet chart 0-80 deg, its key in words
  const W = 360, H = 62, Lx = 14, R = 14, x = (d) => Lx + (W - Lx - R) * Math.min(80, d) / 80, y0 = 16, y1 = 36;
  const svg = sv('svg', { class: 'r8-bp-chart r10-gauge', viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'The backrest at about ' + deg + ' degrees' + (clin ? ', against the ' + clin.from + ' to ' + clin.to + ' degrees your clinician set' : ', no clinician range set') });
  svg.append(sv('rect', { class: 'r10-track', x: Lx, y: y0 + 7, width: W - Lx - R, height: 6, rx: 3 }));
  if (clin) svg.append(sv('rect', { class: 'r10-band', x: x(clin.from), y: y0, width: x(clin.to) - x(clin.from), height: y1 - y0, rx: 3 }));
  [0, 10, 20, 30, 40, 50, 60, 70, 80].forEach((d) => { svg.append(sv('line', { class: 'r8-bp-grid', x1: x(d), x2: x(d), y1: y1 + 2, y2: y1 + (d % 20 ? 6 : 9) })); if (!(d % 20)) svg.append(sv('text', { x: x(d), y: H - 4, 'text-anchor': 'middle' }, d + '\u00b0')); });
  svg.append(sv('line', { class: 'r10-mark', x1: x(deg), x2: x(deg), y1: y0 - 4, y2: y1 + 4 }), sv('path', { class: 'r10-markhead', d: 'M' + (x(deg) - 6) + ' ' + (y0 - 12) + 'h12l-6 8z' }));
  const key = mk('ul', 'r8-bp-key r10-gkey');
  if (clin) { const li = mk('li', ''), sw = mk('i', 'r10-sw band'); sw.setAttribute('aria-hidden', 'true'); li.append(sw, document.createTextNode('Your clinician: ' + clin.from + '\u2013' + clin.to + '\u00b0')); key.append(li); }
  const li = mk('li', ''), sw = mk('i', 'r10-sw mark'); sw.setAttribute('aria-hidden', 'true'); li.append(sw, document.createTextNode('Backrest: ' + deg + '\u00b0')); key.append(li);
  return [svg, key];
}
/** The NHS's own lines for a reading (GET /v1/care's sources, builder A's rows): urgent first, then the band, then "Talk
 *  to your doctor about this reading." -> {urgent: [text], band: [text]} (both empty below every band). */
function bandLines(c10, age) {
  const rows = (S.data ? S.data.sources : []).filter((r) => r.use === 'thermo' && typeof r.line === 'string' && String(r.ages || '').split(' ').includes(age)
    && Number(r.from_c10) <= c10);
  const urgent = rows.filter((r) => r.urgent === 'yes').map((r) => r.line.slice(0, 300)), band = rows.filter((r) => r.urgent !== 'yes').map((r) => r.line.slice(0, 300));
  return { urgent, band: band.length ? [...band, L.reading] : [] };
}

// ---- the kit the parts draw with, and the mode -------------------------------------------------------------------------
function kit() {
  return Object.freeze({ check: S.check, who: S.who, data: () => S.data, person: () => personOf(S.who), setup: () => setupOf(S.who), personOf, nameOf, titleName, possessive, ageOf,
    mk, button, iconButton, icon, chip, card, acts, tiles, big, fine, bold, sec, sub, seg, field, select, checks, steps, tick, promise, head, whoLine,
    shoot, stageEl, newPhoto, drop, pickPhoto, thumb, masked, look, run: runTask, keep, say, api, said, plainErr, back, reload: load, of, texts, unix,
    skinDoor: (who, deps) => skinDoor(who, deps), tempChart, bandLines, bedGuide, gauge, shownTemp, day, short, dayTime, today, cap, sv, tilt: TILT, vision: vis, camera: cam,
    open: openView, pick: (who) => { S.who = who === 'me' || personOf(who) || PERSON.test(who) ? who : 'me'; }, reopen, opts: {}, L, WORDS, CHECKS, AGES, DOOR_S });
}
function reopen(view, opts) { // the same sub-view again (another person's readings): the part stops first
  if (S.part) { try { S.part.stop(); } catch (_) {} }
  S.part = null; S.view = '';
  openView(view, opts);
}
function mount(host, P) {
  style();
  if (!host || !P) return;
  S.P = P;
  S.host = host;
  const root = mk('div', 'r10-care care-pane');
  S.el = { root };
  host.replaceChildren(root);
  paint();
  document.addEventListener('jarvis:ready', () => load());
  new MutationObserver(() => { if (!host.hidden && !S.check && !S.view) load(); }).observe(host, { attributes: true, attributeFilter: ['hidden'] }); // the tab shown
  load();
}
function stop() { if (S.check || S.view) back(false); }
function join() { const modes = window.JarvisCameraModes; return !!(modes && modes.register('care', { mount, stop })); }
if (!join()) document.addEventListener('jarvis:camera-modes', join, { once: true });
export { USES, PARTS, TILT, TASKS, ASKS, L, WORDS, CHECKS, PERSONAL, FACE_GROW, DOOR_S, numbersOnly, masked, grown, skinDoor, normal, bandLines, say };
