// src/jarvis/api/static/console-coach-kitchen.js -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 4.8, 4.10,
// 6; seam S11; the approved mockups docs/plans/r9-mockups/camera-kitchen.html, pantry-photo.html, measure-coaches.html
// on r9-mockups @ c2684ef). Camera -> Kitchen, a PIXEL pane (tests/test_r13_seams.py PANELS) mounted through the
// Camera panel's mode hook: window.JarvisCameraModes.register('kitchen', {mount(host, P), stop()}) (one pixel mode at a
// time; it stops when its tab or the panel goes). Loaded by console-r7.js; opened by the Camera tab, the deep link
// ?do=kitchen (open, never act), Helpers -> Kitchen's "Log a meal" and "Jarvis, log my meal" (never a photo by voice).
//   the picker     the promise, a first-time note (or today's meals), the eleven coaches in three groups, each a row
//                  with Start (the Desk pane's sessions list: .hp-sec, .hp-row.r8-sess)
//   a coach        Back and its name; on a phone it fills the screen (console-coach.css's #p-camera.r8-full). Its part
//                  draws it with this pane's kit K (below):
//                    console-coach-kitchen-meal.js     Log a meal, Plate check, Scan a label, Fridge or pantry photo,
//                                                      Basket mix, What's in this jar?
//                    console-coach-kitchen-measure.js  Fill level, Ripeness, Trim yield, Browning, Door seal check
//   the photo      the camera starts only from a tap (JarvisCamera, its one door; the "Camera on" chip while live):
//                  "Take the photo" copies ONE frame into this pane's own canvas and stops the camera; "Choose a
//                  photo" uses the system's picker. The photo is looked at here with JarvisVision.still(tasks, photo,
//                  {uses: [id], setup}) and read through JarvisVision.tally(id) (ADR-65); it stays in memory until
//                  Confirm, Retake or Back, then the canvas is emptied. NOTHING is kept before Confirm.
//   the paid check "Ask Claude about this dish" (D4, ADR-66): its price is read first (GET /v1/kitchen/ask?kind=: the
//                  server's words, the COMPUTED rupees and a one-use token), shown on the button and again on the
//                  amber confirm card; only "Send once" sends the one photo (redrawn here as a JPEG of at most 1,024 px,
//                  POST /v1/kitchen/ask?kind=&token=); never offered with No-AI on or when the server refuses.
// It asks the server only /v1/kitchen, /v1/coach/usecases, /v1/coach/results and /v1/coach/routines (and R11's
// /v1/helpers/kitchen: the pantry's names, and its add for the ticked items), through JarvisMobile.api (the paid check's JPEG through R7's one picture door, JarvisMobile.parts.send.kitchen: counted like every picture), and NOTHING before
// sign-in (jarvis:ready). Words from the server, a packet or a jar are shown with textContent, never obeyed. It speaks
// only through console-voice-safety.js (S16, row 400). The use cases' modules load lazily from USES; every load below
// stays (tests/test_r51_console_assets_linked.py and tests/test_r9_console_seams.py read them). ASCII source.
const USES = Object.freeze({
  'dish': () => import('./console-coach-dish.js'),
  'plate': () => import('./console-coach-plate.js'),
  'label': () => import('./console-coach-label.js'),
  'fridge': () => import('./console-coach-fridge.js'),
  'fill': () => import('./console-coach-fill.js'),
  'ripeness': () => import('./console-coach-ripe.js'),
  'trim': () => import('./console-coach-trim.js'),
  'browning': () => import('./console-coach-browning.js'),
  'basket': () => import('./console-coach-basket.js'),
  'jar': () => import('./console-coach-jar.js'),
});
const PARTS = Object.freeze({
  meal: () => import('./console-coach-kitchen-meal.js'),
  measure: () => import('./console-coach-kitchen-measure.js'),
});
const GASKET = () => import('./console-coach-gasket.js'); // the seal's pure rule (the measure part's)
const SAFETY_VOICE = () => import('./console-voice-safety.js'); // S16 (row 400): the one speak(), safety lines too
const CAMERA = () => import('./console-coach-kitchen-camera.js'); // R9.1 I0 (S13): the Kitchen camera section (E)
const CSS = '/static/console-kitchen.css';
const M = window.JarvisMobile;
const ASKS = /^\/v1\/(?:kitchen\/[a-z]|coach\/(?:usecases$|results(?:$|\?|\/)|routines\/)|helpers\/kitchen(?:$|\/pantry$))/; // the only paths it asks
const RUPEE = '\u20b9';
const PHOTO_SIDE = 1600; // a photo is held at most this many pixels on its long side, in memory only
const ASK_SIDE = 1024; // the paid check's JPEG (plan 4.4)
const ASK_MAX = 1024 * 1024;
const BOX = Object.freeze({ x: 0.2, y: 0.08, w: 0.6, h: 0.84 }); // the corners on the stage: where he fits the thing
const C_ = (id, name, what, part, tag) => Object.freeze({ id, name, what, part, tag: tag || '' });
const COACHES = Object.freeze([
  ['Meals and labels', [C_('dish', 'Log a meal', 'Your plate: the dish, the portion, about the calories', 'meal'),
    C_('plate', 'Plate check', 'Your plate\u2019s shares beside the ICMR-NIN guide', 'meal'),
    C_('label', 'Scan a label', 'A pack\u2019s nutrition table and its barcode', 'meal')]],
  ['Pantry and shopping', [C_('fridge', 'Fridge or pantry photo', 'Proposes what to add to your pantry; you tick', 'meal'),
    C_('basket', 'Basket mix', 'Your grocery basket by food group', 'meal'),
    C_('jar', 'What\u2019s in this jar?', 'Hold a jar up; JARVIS says what it reads', 'meal', 'Live \u00b7 spoken')]],
  ['Measure and check', [C_('fill', 'Fill level', 'How much is left in a bottle you set up', 'measure'),
    C_('ripeness', 'Ripeness', 'Banana, mango, tomato, papaya, guava: by colour', 'measure'),
    C_('trim', 'Trim yield', 'How much of a bunch of greens you kept', 'measure'),
    C_('browning', 'Browning', 'Cut fruit: how brown, and the minutes since it was cut', 'measure'),
    C_('gasket', 'Door seal check', 'The fridge door\u2019s seal: a paper test at each side', 'measure')]],
]);
const WORDS = Object.freeze({
  promise: ['Pictures stay on this device.', 'Every coach is free and looks here, then drops the picture. Only what you confirm is kept, as words and numbers.'],
  first: 'First time here. Meal suggestions learn from your own confirmed meals; until then they come from a starter list of Indian regional cuisines, the ones you pick in Helpers, Kitchen first.',
  today: (n, kcal) => 'Today: ' + n + (n === 1 ? ' meal' : ' meals') + (kcal > 0 ? ', about ' + kcal.toLocaleString('en-IN') + ' kcal.' : '.'),
  openHelpers: 'Open in Helpers', start: 'Start', back: 'Back',
  stays: (w) => 'The picture stays on this ' + w + '.', staysWhy: 'It is looked at here, then dropped. Only what you confirm is kept.',
  live: 'Live view \u00b7 on this phone only', take: 'Take the photo', choose: 'Choose a photo', type: 'Type it instead',
  starting: 'Starting the camera\u2026', ready: 'Fit it inside the corners, then take the photo.', looking: 'Looking on this phone\u2026',
  noCamera: 'The camera didn\u2019t start. You can still choose a photo.',
  blocked: 'The browser blocked the camera for JARVIS. Allow it for this site, or choose a photo instead.',
  failed: 'That didn\u2019t work. Please try again.', offline: 'Can\u2019t reach JARVIS. Check your connection.',
  cantRead: 'Can\u2019t read this one', nothingKept: 'Nothing was kept from this photo.', retake: 'Retake',
  notHere: 'This coach can\u2019t look on this device yet: its tool has not arrived.',
  askBtn: (r) => 'Ask Claude about this dish \u00b7 about ' + RUPEE + r, askSeal: (r) => 'Ask Claude about this seal \u00b7 about ' + RUPEE + r,
  askNote: 'Optional. The photo is sent once, for this answer only, and not kept.',
  askTitle: 'Send this photo to Claude?', askSend: (r) => 'Send once \u00b7 about ' + RUPEE + r, cancel: 'Cancel',
  askFacts: (w) => ['The photo leaves this ' + w + ' once, for this one answer.',
    'It is not kept. JARVIS keeps only the answer, for you to confirm.'],
  askCost: (r) => 'About ' + RUPEE + r + ', counted in Vitals like any reply.',
  asking: 'Sending the photo once\u2026', noAi: 'No-AI mode is on, so no AI looks at pictures now.',
});
const S = { P: null, el: null, host: null, part: null, coach: null, listing: null, gen: 0, today: null, reference: null, sid: '', view: 'camera', chosen: false, cam: null };
const mk = (tag, cls, text) => (S.P ? S.P.mk(tag, cls, text) : document.createElement(tag));
const vis = () => window.JarvisVision || null;
const cam = () => window.JarvisCamera || null;
const where = () => (window.matchMedia && window.matchMedia('(max-width: 899px)').matches ? 'phone' : 'device');
function sessionId() { const b = new Uint8Array(6); crypto.getRandomValues(b); return 'cs_' + [...b].map((x) => x.toString(16).padStart(2, '0')).join(''); }

function style() {
  if (document.querySelector('link[href="' + CSS + '"]')) return;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = CSS;
  document.head.append(css);
}
function api(path, opts) {
  if (!ASKS.test(String(path))) return Promise.reject(new Error(WORDS.failed));
  return M ? M.api(path, opts) : Promise.reject(new Error('The console is still starting.'));
}
function said(e) { // plain words for what went wrong: the server's own words for a refusal, never library text
  if (e && (e.name === 'NotAllowedError' || e.name === 'SecurityError')) return WORDS.blocked;
  if (e && typeof e.status === 'number') return e.status < 500 && e.message ? String(e.message).slice(0, 200) : WORDS.failed;
  if (e && e.message === 'not installed') return WORDS.notHere;
  if (navigator.onLine === false || (e && e.name === 'TypeError')) return WORDS.offline;
  return WORDS.failed;
}

// ---- small builders (the console's own classes) -------------------------------------------------------------------
function button(text, cls, fn) { return S.P.button(text, cls, fn); }
function svg(d, extra) {
  const NS = 'http://www.w3.org/2000/svg', s = document.createElementNS(NS, 'svg');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('fill', 'none');
  s.setAttribute('stroke', 'currentColor'); s.setAttribute('stroke-width', '2'); s.setAttribute('stroke-linecap', 'round');
  [d, extra].filter(Boolean).forEach((x) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', x); s.append(p); });
  return s;
}
const ICONS = Object.freeze({
  eye: ['M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z', 'M12 9a3 3 0 1 0 0 6a3 3 0 1 0 0-6z'],
  back: ['M15 18l-6-6 6-6'], shutter: ['M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z', 'M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8z'],
  image: ['M4 5h16v14H4z', 'M4 16l5-5 4 4 3-3 4 4'], send: ['M22 2L11 13', 'M22 2l-7 20-4-9-9-4z'],
});
function icon(name) { const [a, b] = ICONS[name]; return svg(a, b); }
function iconButton(name, text, cls, fn) { const b = button(text, cls, fn); b.prepend(icon(name)); return b; }
function chip(kind, text) { const c = mk('span', 'vt-chip', text); if (kind) c.dataset.status = kind; return c; } // R9.1 D15: the console's data-status (amber shows amber)
function promise(lead, rest) {
  const p = mk('p', 'r8-promise'), span = mk('span', '');
  span.append(mk('b', '', lead), document.createTextNode(' ' + rest));
  p.append(icon('eye'), span);
  return p;
}
function card(title, chipText, warn) {
  const sec = mk('section', 'vt-card r8-card' + (warn ? ' r8-warn' : '')), head = mk('div', 'rhead'), h = mk('h3', 'k nw', title);
  h.id = 'r9-h-' + (++S.gen);
  sec.setAttribute('aria-labelledby', h.id);
  head.append(h);
  if (chipText) head.append(chip(warn ? 'amber' : '', chipText));
  sec.append(head);
  return sec;
}
function acts(...els) { const a = mk('div', 'sacts'); a.append(...els.filter(Boolean)); return a; }
function tiles(list) {
  const box = mk('div', 'tiles');
  list.forEach(([v, k]) => { const t = mk('div', 'tile'); t.append(mk('b', '', String(v)), mk('span', '', k)); box.append(t); });
  return box;
}
function big(pre, value, unit) {
  const b = mk('div', 'r8-big');
  if (pre) b.append(mk('span', '', pre));
  b.append(mk('b', '', String(value)), mk('span', '', unit || ''));
  return b;
}
function meter(n, word) {
  const v = Math.max(0, Math.min(100, Math.round(Number(n) || 0))), box = mk('div', 'r8-bar'), head = mk('div', 'rhead');
  const bar = mk('div', 'mbar'), fill = mk('i', '');
  head.append(mk('span', 'k nw', String(word || '').slice(0, 60)), mk('span', 'k', v + ' %'));
  fill.style.width = v + '%';
  bar.setAttribute('role', 'meter'); bar.setAttribute('aria-valuemin', '0'); bar.setAttribute('aria-valuemax', '100');
  bar.setAttribute('aria-valuenow', String(v)); bar.setAttribute('aria-label', String(word || 'Share').slice(0, 60));
  bar.append(fill);
  box.append(head, bar);
  return box;
}
function thumb(photo, cls) { // a small copy of the photo for the card, on this page only
  const c = document.createElement('canvas');
  c.className = cls || 'r9-thumb';
  c.setAttribute('aria-hidden', 'true');
  const big = cls === 'r9-picc', w = big ? 480 : 208, h = big ? 360 : 156; // a card's photo is drawn sharp, a thumb small
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  if (g && photo && photo.width) {
    const s = Math.max(w / photo.width, h / photo.height);
    g.drawImage(photo, (w - photo.width * s) / 2, (h - photo.height * s) / 2, photo.width * s, photo.height * s);
  }
  return c;
}
function shot(photo, lead, rest) { // the photo it looked at, small, and what happens to it
  const row = mk('div', 'r9-shot'), p = mk('p', '');
  p.append(mk('b', '', lead), document.createTextNode(rest));
  row.append(thumb(photo), p);
  return row;
}
// the fixed view widgets a use case gives (big, line, tip, timer, bar, checklist), drawn plainly
function widgets(view, skip) {
  const out = [], no = new Set(skip || []);
  (Array.isArray(view) ? view : []).forEach((w) => {
    if (!w || no.has(w.kind)) return;
    if (w.kind === 'big' && Number.isFinite(w.n)) out.push(big('', w.n, String(w.word || '').slice(0, 40)));
    else if (w.kind === 'line' && typeof w.text === 'string') out.push(mk('p', 'sfine', w.text.slice(0, 200)));
    else if (w.kind === 'tip' && typeof w.text === 'string') out.push(mk('p', 'r8-lead', w.text.slice(0, 200)));
    else if (w.kind === 'timer' && Number.isFinite(w.s)) out.push(tiles([[Math.round(w.s / 60) + ' min', String(w.word || '').slice(0, 30)]]));
    else if (w.kind === 'bar' && Array.isArray(w.items)) w.items.slice(0, 8).forEach((x) => { if (x) out.push(meter(x.n, x.word)); });
    else if (w.kind === 'bar' && Number.isFinite(w.n)) out.push(meter(w.n, w.word));
  });
  return out;
}
const of = (view, kind) => (Array.isArray(view) ? view : []).filter((w) => w && w.kind === kind);
const firstText = (view, kinds) => { const w = (Array.isArray(view) ? view : []).find((x) => x && kinds.includes(x.kind) && typeof (x.text || x.why) === 'string'); return w ? String(w.text || w.why).slice(0, 200) : ''; };

// ---- the frame: the picker and a coach ------------------------------------------------------------------------------
function buildPicker(host) {
  const pick = mk('div', 'r9-pick');
  S.el.lead = mk('div', 'r9-lead');
  pick.append(promise(...WORDS.promise), S.el.lead);
  COACHES.forEach(([group, list], gi) => {
    const sec = mk('section', 'hp-sec r8-add'), h = mk('h3', 'hp-h', group);
    sec.id = 'r9-grp-' + gi;
    sec.append(h);
    list.forEach((c) => {
      const row = mk('div', 'hp-row r8-sess'), txt = mk('div', 'hp-txt'), b = mk('b', '', c.name), a = mk('div', 'hp-acts');
      if (c.tag) b.append(chip('', c.tag));
      txt.append(b, mk('small', '', c.what));
      const go = button(WORDS.start, '', () => open(c));
      go.setAttribute('aria-label', 'Start ' + c.name);
      go.dataset.coach = c.id;
      a.append(go);
      row.append(txt, a);
      sec.append(row);
    });
    pick.append(sec);
  });
  S.el.state = mk('p', 'snote');
  S.el.state.setAttribute('role', 'status');
  pick.append(S.el.state);
  host.append(pick);
  S.el.pick = pick;
  paintLead();
}
function paintLead() {
  const el = S.el && S.el.lead;
  if (!el) return;
  const t = S.today;
  if (!t || !t.n) { el.replaceChildren(mk('p', 'bnote', WORDS.first)); return; }
  const row = mk('div', 'r9-today'), open_ = button(WORDS.openHelpers, '', () => { if (window.JarvisDeck) window.JarvisDeck.open('helpers', { focus: true }); });
  row.append(mk('p', 'snote', WORDS.today(t.n, t.kcal)), open_);
  el.replaceChildren(row);
}
async function loadToday() { // today's meals for the lead line, and the plate guide if the server gives it
  if (!S.P || !S.P.signedIn() || !S.host || S.host.hidden) return; // nothing is asked while the pane is not shown
  try {
    const v = await api('/v1/kitchen/meals?days=1');
    const meals = Array.isArray(v && v.meals) ? v.meals : [];
    const kcal = meals.reduce((n, m) => n + (m.dishes || []).reduce((k, d) => k + (Number(d && d.values && d.values.kcal) || 0), 0), 0);
    S.today = { n: meals.length, kcal: Math.round(kcal), meals };
    S.reference = v && v.reference && typeof v.reference === 'object' ? v.reference : null;
  } catch (_) { S.today = null; }
  paintLead();
}
async function listing() {
  if (S.listing) return S.listing;
  const v = await api('/v1/coach/usecases');
  S.listing = new Map((v && Array.isArray(v.usecases) ? v.usecases : []).filter((u) => u && u.spot === 'kitchen').map((u) => [u.id, u]));
  return S.listing;
}
function full(on) {
  const panel = document.getElementById('p-camera');
  if (panel) panel.classList.toggle('r8-full', !!on);
}
async function open(c) { // a coach, from a Start tap (the camera may start inside it)
  if (S.coach || !S.P.signedIn()) return;
  S.coach = c;
  S.sid = sessionId();
  S.el.pick.hidden = true;
  S.el.coach.hidden = false;
  S.el.coach.replaceChildren();
  full(true);
  try {
    const part = await PARTS[c.part]();
    if (S.coach !== c) return;
    S.part = part.mount(S.el.coach, S.P, kit(c));
  } catch (e) {
    S.el.coach.replaceChildren(head(c.name).el, mk('p', 'snote', said(e)));
  }
}
function back() { // to the picker: the part stops (its camera and photo go), nothing is kept
  const c = S.coach;
  if (S.part) { try { S.part.stop(); } catch (_) {} }
  S.part = null; S.coach = null;
  forgetAll(); // the use cases' states (numbers only) go with the coach
  const k = cam(); if (k && k.live()) k.stop('panel');
  full(false);
  if (!S.el) return;
  S.el.coach.replaceChildren();
  S.el.coach.hidden = true;
  S.el.pick.hidden = false;
  loadToday();
  const go = c && S.el.pick.querySelector('button[data-coach="' + c.id + '"]');
  if (go) go.focus();
}
function head(title) { // a coach's head row: Back and its name; .r9-live while the camera is on (the chip's room)
  const el = mk('div', 'r9-head'), b = button(WORDS.back, 'r9-back', back), h = mk('h3', 'r9-title', title);
  b.prepend(icon('back'));
  el.append(b, h);
  return { el, live: (on) => el.classList.toggle('r9-live', !!on) };
}

// ---- the photo: the camera from a tap and one frame copied, or a photo he picks ---------------------------------------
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
async function pickPhoto() { // the system's picker (inside a tap); -> canvas | null
  const k = cam();
  if (!k) return null;
  const file = await k.photo();
  if (!file) return null;
  let bmp = null;
  try { bmp = await createImageBitmap(file); } catch (_) { throw new Error('This picture can\u2019t be read here. Try a JPEG or PNG.'); }
  const c = newPhoto(bmp, bmp.width, bmp.height);
  if (bmp.close) bmp.close();
  return c;
}
function stageEl() {
  const stage = mk('div', 'r9-stage'), corners = mk('div', 'r9-corners'), cap = mk('div', 'r9-cap'), words = mk('span', '');
  corners.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < 4; i += 1) corners.append(mk('i', ''));
  words.append(icon('eye'), document.createTextNode(WORDS.live));
  cap.append(words);
  stage.append(corners, cap);
  return stage;
}
// the camera's view inside its corners and the ways in. o: {hint, head, onPhoto(canvas), onType?, keepLive?}
// -> {el, stop(), view()}; with keepLive the camera stays on after a photo (the jar's live look uses view())
function shoot(o) {
  const el = mk('div', 'r9-shoot'), stage = stageEl(), st = mk('p', 'snote', WORDS.starting), ctl = mk('div', 'r9-ctl');
  st.setAttribute('role', 'status');
  let view = null, on = true, off = null;
  const stopCam = () => { if (off) off(); off = null; if (view && view.video) view.video.remove(); view = null; const k = cam(); if (k && k.live()) k.stop('panel'); if (o.head) o.head.live(false); };
  const take = iconButton('shutter', WORDS.take, 'primary', () => (view && cam() && cam().live() ? snap() : start()));
  const choose = iconButton('image', WORDS.choose, '', async () => {
    try { const p = await pickPhoto(); if (p && on) { stopCam(); o.onPhoto(p); } } catch (e) { st.textContent = said(e); }
  });
  ctl.append(take, choose);
  if (o.onType) ctl.append(button(WORDS.type, '', () => { stopCam(); o.onType(); }));
  el.append(stage, mk('p', 'r9-hint', o.hint || WORDS.ready), st, ctl);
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
      if (!on) { view = v; stopCam(); return; }
      view = v;
      v.video.className = 'cam-view r9-video';
      stage.prepend(v.video);
      st.textContent = o.ready || WORDS.ready;
      if (o.head) o.head.live(true);
      if (typeof k.onChange === 'function') off = k.onChange((d) => { if (d && !d.live && view) { stopCam(); st.textContent = 'The camera was switched off. Tap ' + WORDS.take + ' to start it again.'; } });
    } catch (e) {
      view = null;
      st.textContent = e && typeof e.code === 'string' && e.message ? String(e.message) : (said(e) === WORDS.failed ? WORDS.noCamera : said(e));
    }
  }
  start(); // inside the Start, Retake or coach tap that made this
  return { el, stop() { on = false; stopCam(); }, view: () => view };
}

// ---- looking, keeping, the paid check ---------------------------------------------------------------------------------
// one photo, one use case, once: -> {view, tally, error}. o.fresh (default true): a new photo, the use case's state
// cleared first; false: the same photo again (his picks, edits or Save ride in setup) or the next photo of a pair
// (trim's after, browning's later photos). o.tasks: fewer tasks than the registry's (a Confirm re-run: ['quality']).
// The state (numbers only) is cleared when the coach ends (back) or a new photo starts.
async function look(id, photo, setup, o) {
  const V = vis(), u = (await listing()).get(id), opts = o || {};
  if (!V || !u || !USES[id]) throw new Error(WORDS.failed);
  await USES[id]();
  if (opts.fresh !== false) V.reset(id);
  let error = null;
  const tasks = Array.isArray(opts.tasks) ? opts.tasks : Array.isArray(u.tasks) ? u.tasks : [];
  await V.still(tasks, photo, { uses: [id], setup: setup || undefined, onError: (e) => { error = error || e; } });
  const t = V.tally(id);
  return Object.freeze({ view: t.view, tally: t.tally, error });
}
// a look found something to show: a tally, or a list, bars or a number (A's tally comes only after Confirm)
function found(res) {
  if (!res) return false;
  if (res.tally && res.tally.refused !== true) return true;
  return (Array.isArray(res.view) ? res.view : []).some((w) => w && ((w.kind === 'checklist' && Array.isArray(w.items) && w.items.length) || w.kind === 'bar' || w.kind === 'big'));
}
function forgetAll() { const V = vis(); if (V) Object.keys(USES).forEach((id) => { try { V.reset(id); } catch (_) {} }); }
async function runTask(task, photo, opts) { // a task's own numbers for the pane (a fingerprint, a first colour): never kept here
  const V = vis();
  if (!V) throw new Error(WORDS.failed);
  const r = await V.run(task, photo, opts || {});
  return r && r.ok ? r.data : null;
}
function keep(id, tally) { // Confirm: the use case's tally only (counts, scores, shares); the server drops one that doesn't fit
  return api('/v1/coach/results', { method: 'POST', body: { use: id, session: S.sid, track: 0, who: 'me', tally } });
}
async function jpegOf(photo) { // the paid check's one photo, redrawn here: a JPEG of at most ASK_SIDE, no camera data
  const s = Math.min(1, ASK_SIDE / Math.max(photo.width, photo.height, 1)), c = newPhoto(photo, photo.width * s, photo.height * s);
  if (!c) return null;
  let jpeg = null;
  for (const q of [0.85, 0.7, 0.55]) {
    jpeg = await new Promise((done) => c.toBlob(done, 'image/jpeg', q));
    if (jpeg && jpeg.size <= ASK_MAX) break;
  }
  drop(c);
  return jpeg && jpeg.size <= ASK_MAX ? jpeg : null;
}
const door = () => (M && M.parts && M.parts.send && typeof M.parts.send.kitchen === 'function' ? M.parts.send : null);
async function sendOnce(kind, token, photo) { // POST /v1/kitchen/ask: the only time a photo leaves, on his tap
  // I1: through R7's one picture door (console-r7-send.js), so it is counted in "Pictures sent from this device today"
  const d = door(), jpeg = photo && photo.width ? await jpegOf(photo) : null;
  if (!d || !jpeg) throw new Error(WORDS.failed);
  const j = await d.kitchen(jpeg, { kind, token });
  const names = (Array.isArray(j && j.names) ? j.names : []).filter((x) => typeof x === 'string' && x.trim()).slice(0, 3).map((x) => x.trim().slice(0, 80));
  return Object.freeze({ names, words: j && typeof j.words === 'string' ? j.words.slice(0, 200) : '' });
}
// the optional paid check (D4): the price read first and shown; a confirm card; one send. -> the box element
function paid(kind, photoOf, onAnswer) {
  const box = mk('div', 'r9-ask'), note = mk('p', 'sfine', WORDS.askNote);
  box.hidden = true;
  if (window.JarvisBrainMode && window.JarvisBrainMode.get() === 'none') { box.append(mk('p', 'sfine', WORDS.noAi)); box.hidden = false; return box; }
  const load = () => api('/v1/kitchen/ask?kind=' + kind).then((p) => { // a fresh card: its words, price and one-use token
    if (!p || typeof p.rupees !== 'string' || !/^\d{1,5}(?:\.\d{1,2})?$/.test(p.rupees) || typeof p.token !== 'string' || !p.token) return;
    const b = iconButton('send', (kind === 'gasket' ? WORDS.askSeal : WORDS.askBtn)(p.rupees), '', () => box.replaceChildren(askCard(box, kind, p, photoOf, onAnswer, load)));
    box.replaceChildren(b, note);
    box.hidden = false;
  }).catch((e) => { if (e && e.status === 409) { box.replaceChildren(mk('p', 'sfine', said(e))); box.hidden = false; } }); // off or not built: not offered
  load();
  return box;
}
function askCard(box, kind, p, photoOf, onAnswer, reload) {
  const c = card(WORDS.askTitle, 'About ' + RUPEE + p.rupees, true), facts = mk('ul', 'r9-facts'), st = mk('p', 'snote');
  c.setAttribute('role', 'alertdialog');
  st.setAttribute('role', 'status');
  [...WORDS.askFacts(where()), WORDS.askCost(p.rupees)].forEach((t) => facts.append(mk('li', '', t)));
  if (door()) facts.append(mk('li', '', door().line())); // I1: the door's own count, as the mockup shows
  const send = button(WORDS.askSend(p.rupees), 'primary', async () => {
    send.disabled = true; cancel.disabled = true;
    st.textContent = WORDS.asking;
    try {
      const got = await sendOnce(kind, p.token, photoOf());
      box.replaceChildren(mk('p', 'sfine', got.names.length ? 'Claude\u2019s answer is a suggestion: pick it, or keep your own.' : (got.words || 'I couldn\u2019t tell.')));
      onAnswer(got);
    } catch (e) { st.textContent = said(e); cancel.disabled = false; }
  });
  const cancel = button(WORDS.cancel, '', () => { box.replaceChildren(); box.hidden = true; reload(); }); // a used card is never sent again
  c.append(facts);
  if (typeof p.words === 'string' && p.words) c.append(mk('p', 'sfine', p.words.slice(0, 300)));
  c.append(acts(send, cancel), st);
  setTimeout(() => send.focus(), 0);
  return c;
}
// "Can't read it": the cause next to the photo, numbered fixes, the ways on. o: {why, lead, cause, tips, photo, acts}
function cantRead(o) {
  const c = card(o.title || WORDS.cantRead, o.why || '', true), ol = mk('ol', 'r9-tips');
  c.setAttribute('role', 'status');
  if (o.photo && o.photo.width) c.append(shot(o.photo, o.lead, ' ' + (o.cause || '')));
  else c.append(mk('p', 'r8-lead', o.lead), ...(o.cause ? [mk('p', 'sfine', o.cause)] : []));
  (o.tips || []).forEach((t) => ol.append(mk('li', '', t)));
  c.append(ol, acts(...(o.acts || [])), mk('p', 'sfine', o.fine || WORDS.nothingKept));
  return c;
}
function speak(text) { // the jar's spoken answer: through S16, the one speak() (its own switch: the coach speaks)
  return SAFETY_VOICE().then((m) => m.speak(String(text).slice(0, 120), { voice: true })).catch(() => false);
}

// ---- a photo coach's flow: the photo, the look, then the part's "Is this right?" or "Can't read it" --------------------
// spec: {id, title, hint, setup?() -> data, check(res, photo, ctl) -> element, cant: {why, lead, cause, tips}, onType?(body, ctl),
//        ask?: 'dish' | 'gasket'} ; ctl: {retake(), done(lines, extra?), photo()}
function flow(host, spec) {
  const h = head(spec.title), body = mk('div', 'r9-body');
  host.replaceChildren(h.el, promise(WORDS.stays(where()), WORDS.staysWhy), body);
  let photo = null, cur = null, alive = true;
  const clear = () => { drop(photo); photo = null; };
  const again = (setup, o) => (photo ? look(spec.id, photo, setup, Object.assign({ fresh: false }, o || {})) : Promise.reject(new Error(WORDS.failed)));
  const ctl = Object.freeze({ retake, done, again, photo: () => photo, head: h, body });
  function take() {
    if (cur) cur.stop();
    cur = shoot({ hint: spec.hint, head: h, onPhoto: got, onType: spec.onType ? () => { clear(); spec.onType(body, ctl); } : null });
    body.replaceChildren(cur.el);
  }
  function retake() { clear(); take(); }
  async function got(p) {
    photo = p;
    const st = mk('p', 'snote', WORDS.looking);
    st.setAttribute('role', 'status');
    body.replaceChildren(st);
    let res = null;
    try { res = await look(spec.id, p, spec.setup ? await spec.setup() : undefined); } catch (e) { res = { view: [], tally: null, error: e }; }
    if (!alive || photo !== p) return;
    body.replaceChildren(...(found(res) ? [spec.check(res, p, ctl)] : cant(res, p)));
  }
  function cant(res, p) {
    const choose = iconButton('image', WORDS.choose, '', async () => { try { const q = await pickPhoto(); if (q && alive) { clear(); got(q); } } catch (_) {} });
    const ways = [button(WORDS.retake, 'primary', retake), spec.onType ? button(WORDS.type, '', () => { clear(); spec.onType(body, ctl); }) : null, choose];
    const cause = firstText(res.view, ['tip', 'paused']) || firstText(res.view, ['line']) || (res.error ? said(res.error) : spec.cant.cause);
    const out = [cantRead(Object.assign({}, spec.cant, { cause, photo: p, acts: ways }))];
    if (spec.ask) out.push(paid(spec.ask, () => photo, (got) => { if (spec.onAnswer) spec.onAnswer(got, body, ctl); }));
    return out;
  }
  function done(lines, extra) { // kept: the photo goes now; what was kept, in words
    clear();
    const c = card('Kept', 'Saved'), more = button('Another', 'primary', retake);
    (lines || []).forEach((t, i) => c.append(mk('p', i ? 'sfine' : 'r8-lead', t)));
    c.append(...(extra || []), acts(more, button(WORDS.back, '', back)));
    body.replaceChildren(c);
    more.focus();
  }
  take();
  return { stop() { alive = false; if (cur) cur.stop(); clear(); } };
}

// ---- the kit the two parts draw with, and the mode ---------------------------------------------------------------------
function kit(c) {
  return Object.freeze({ coach: c, mk, button, iconButton, icon, chip, card, acts, tiles, big, meter, thumb, shot, widgets, of,
    firstText, promise, head, flow, shoot, look, found, run: runTask, keep, api, paid, cantRead, speak, where, back, said, drop,
    listing, load: (id) => (USES[id] ? USES[id]() : Promise.reject(new Error(WORDS.failed))), pickPhoto, today: () => S.today, reference: () => S.reference, sid: () => S.sid, gasket: GASKET, vision: vis,
    camera: cam, BOX, RUPEE, WORDS });
}
// ---- R9.1 E (plan 4.9, the approved mockups' screen 1; a contract line in I0-SEAMS.md): the two-way choice at the top,
// "Kitchen camera" first (the section: CAMERA, no pixels) and "Photo coaches" (R9's picker and coaches, unchanged). A
// meal photo's ways in (Log a meal, "Jarvis, log my meal", Helpers' buttons) open Photo coaches; the phrases and
// Helpers' "Check the tiffin now" open the Kitchen camera. When this server has no kitchen camera (404 or 409), the
// section hands over to Photo coaches unless he chose a view himself.
function segTwo() {
  const seg = mk('div', 'seg two r91-seg');
  seg.setAttribute('role', 'radiogroup'); seg.setAttribute('aria-label', 'Kitchen');
  S.el.radios = {};
  [['camera', 'Kitchen camera'], ['photos', 'Photo coaches']].forEach(([id, text]) => {
    const r = mk('input', 'opt-in'), l = mk('label', 'seg-opt', text);
    r.type = 'radio'; r.name = 'r91-kitchen-view'; r.id = 'r91-view-' + id; l.htmlFor = r.id;
    r.addEventListener('change', () => { if (r.checked) view(id, true); });
    S.el.radios[id] = r; seg.append(r, l);
  });
  return seg;
}
function view(which, chosen) { // which: 'camera' | 'photos'
  if (!S.el || !S.el.radios) return;
  if (chosen) S.chosen = true;
  S.view = which === 'photos' ? 'photos' : 'camera';
  S.el.radios[S.view].checked = true;
  S.el.cam.hidden = S.view !== 'camera'; S.el.photos.hidden = S.view !== 'photos';
  if (S.view === 'photos') { if (S.cam) S.cam.stop(); loadToday(); return; }
  if (S.coach) back(); // one thing at a time: a photo coach's camera stops
  if (!S.host || S.host.hidden) return;
  const K = Object.freeze(Object.assign({}, kit(null), { signedIn: () => S.P.signedIn(), photos: () => { if (!S.chosen) view('photos'); } }));
  CAMERA().then((m) => { S.cam = m; if (S.view === 'camera' && !S.host.hidden) m.mount(S.el.cam, K); }).catch(() => S.el.cam.replaceChildren(mk('p', 'snote', WORDS.failed)));
}
function mount(host, P) {
  style();
  if (!host || !P) return;
  S.P = P;
  S.el = {};
  S.host = host;
  const root = mk('div', 'r9-kit kitchen-pane');
  S.el.cam = mk('div', 'r91-camhost');
  S.el.photos = mk('div', 'r91-photos');
  buildPicker(S.el.photos);
  S.el.coach = mk('div', 'r9-coach');
  S.el.coach.hidden = true;
  S.el.photos.append(S.el.coach);
  root.append(segTwo(), S.el.cam, S.el.photos);
  host.replaceChildren(root);
  document.addEventListener('jarvis:ready', () => { loadToday(); if (S.view === 'camera') view('camera'); });
  document.addEventListener('jarvis:kitchen-camera', () => view('camera', true));
  document.addEventListener('jarvis:kitchen-photos', () => view('photos', true));
  new MutationObserver(() => { if (!host.hidden) { loadToday(); if (S.view === 'camera') view('camera'); } }).observe(host, { attributes: true, attributeFilter: ['hidden'] }); // the tab shown
  view('camera');
}
function stop() { if (S.coach) back(); if (S.cam) S.cam.stop(); }
// ---- "Jarvis, log my meal" (plan section 5; I1): Camera -> Kitchen opened, Log a meal's Start focused; never the camera
const MEAL_WORDS = Object.freeze(['log my meal', 'log a meal', 'log my food']);
const MEAL_SAY = 'Camera, Kitchen is open, Sir. Tap Start on Log a meal when your plate is ready: the camera starts only then.';
function openMeal() { // as the ?do=kitchen launch and Helpers' Log a meal do: a pane opened, nothing started
  if (window.JarvisDeck) window.JarvisDeck.open('camera', { focus: true });
  const p = M && M.parts && M.parts.panel;
  if (p && typeof p.choose === 'function') p.choose('kitchen');
  view('photos', true); // R9.1 E: a meal is a photo coach
  const go = S.el && S.el.pick && !S.coach ? S.el.pick.querySelector('button[data-coach="dish"]') : null;
  if (go) setTimeout(() => go.focus(), 0);
}
function voiceMeal() {
  const C = window.JarvisVoiceCommands;
  if (!C || typeof C.register !== 'function' || typeof C.normalise !== 'function') return false;
  const heard = new Set(MEAL_WORDS.map((w) => C.normalise(w)));
  try { C.register('kitchen.meal', { match: (norm) => (heard.has(norm) ? {} : null), run: () => { openMeal(); return { say: MEAL_SAY }; } }); } catch (_) { /* registered already */ }
  return true;
}
if (!voiceMeal()) window.addEventListener('load', voiceMeal, { once: true });
function join() { const modes = window.JarvisCameraModes; return !!(modes && modes.register('kitchen', { mount, stop })); }
if (!join()) document.addEventListener('jarvis:camera-modes', join, { once: true });
export { USES, PARTS, GASKET, SAFETY_VOICE, CAMERA, COACHES, BOX, MEAL_WORDS };
