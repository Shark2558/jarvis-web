// src/jarvis/api/static/console-coach-care-checks.js -- R10 builder D (docs/plans/r10-care.md v10.0.2 sections 4.3, 4.6,
// 4.8, 9 screens 3 to 6; seam S11; the approved mockups: r10-mockups thermometer.html and fall-survey.html, r10-mockups-b
// sleep-incline.html and nebuliser.html): the Care pane's checks, imported by console-coach-care.js (D's split so no file
// passes 800 lines; skin, the strictest, sits with the person's yes and history in console-coach-care-people.js).
//   thermo       the corners on the live picture; "Is this right? 37.8 degC" with Confirm, Correct and Retake; Correct
//                (typed, degC or degF); can't read, letters, not a body temperature; kept with the NHS's own lines (GET
//                /v1/care's sources, builder A's rows) and the person's last 10 as the BP card's line; a baby's age group
//                asked again and the NHS's urgent row FIRST, on the proposal and on the kept card
//   fall-survey  the room; up to 3 photos, each BLURRED (K.masked) before it is shown, the floor line and the path he
//                drags (or moves with the arrow keys); "Yes, a hazard" / "Not a hazard" on each finding; the CDC's
//                questions for the room (builder B's rows in GET /v1/care's sources) with each tip once ticked; kept
//   sleep-setup  day, second (10 s later) and night photos, blurred before they show; usable, or each reason with its fix
//   bed-incline  the tilt sensor (devicemotion, only after his tap on Zero or Measure, for console-coach-tilt.js's
//                SAMPLE_S seconds, never kept) or a side photo with four taps and the phone's level; inside, below or
//                above his clinician's range, or "isn't set" (never an angle of JARVIS's own)
//   nebuliser    the kit set up once (each part's colours as numbers), the parts shown, the joins ticked, the mask live in
//                an oval (pose at 5 a second, then four bands measured) or, when D10's gate says so (GET /v1/care
//                mask_live false), the checklist he ticks
// Each check starts the camera only from a tap, takes one frame and stops it; the photo (and every copy drawn on screen)
// is emptied on Confirm, Retake and Back; nothing is kept before Confirm, and never a picture, a point or a box.
//   mount(host, P, K) -> {stop()}   host: the pane's root; P: the Camera panel's builders; K: the Care pane's kit
export const NOT_BUILT = 'The care checks are not built yet.';
const BABY = Object.freeze(['baby_3_6m', 'baby_under_3m']);
const THERMO_BOX = Object.freeze({ x: 0.25, y: 0.3, w: 0.52, h: 0.42 });
const PART_BOX = Object.freeze({ x: 0.2, y: 0.08, w: 0.6, h: 0.84 });
const ROOMS = Object.freeze([['bedroom', 'Bedroom'], ['bathroom', 'Bathroom'], ['kitchen', 'Kitchen'], ['hall', 'Hall'], ['stairs', 'Stairs'], ['living_room', 'Living room'], ['other', 'Other']]);
const SHOTS = Object.freeze(['the doorway', 'the way through', 'the bed or the bath']);
const FLOOR = 0.55, PATH_W = 1 / 3;
const NEB = Object.freeze(['cup', 'mask', 'tubing', 'compressor']);
const PART_NAME = Object.freeze({ cup: 'The cup', mask: 'The mask (or mouthpiece)', tubing: 'The tubing', compressor: 'The compressor' });
const PART_WORD = Object.freeze({ cup: 'cup', mask: 'mask', tubing: 'tubing', compressor: 'compressor' });
const MASK = Object.freeze({ covers: ['ok', 'Covers', 'The mask covers the nose and mouth.'], low: ['amber', 'Low', 'The mask sits low: the nose isn\u2019t covered.'],
  high: ['amber', 'High', 'The mask sits high: it reaches the eyes.'], not_sure: ['amber', 'Not sure', ''] });
const OVAL = Object.freeze({ cx: 0.5, cy: 0.475, rx: 0.1625, ry: 0.35 }); // of the live picture (the mockup's 640 x 400 view)
const BANDS = Object.freeze([['Forehead', 0.0, 0.2], ['Eyes', 0.2, 0.4], ['Nose and mouth', 0.4, 0.75], ['Chin', 0.75, 1.0]]); // of the oval's height
const MEASURE_BANDS = Object.freeze(['green', 'light_green', 'yellow_green', 'yellow', 'orange', 'red', 'pink', 'purple', 'brown', 'dark', 'white', 'cream', 'other']);

export function mount(host, P, K) {
  if (!host || !K) return Object.freeze({ stop() {} });
  const st = { alive: true, stops: [], t0: K.unix() };
  st.on = (fn) => st.stops.push(fn);
  const draw = { 'thermo': thermo, 'fall-survey': survey, 'sleep-setup': sleep, 'bed-incline': incline, 'nebuliser': nebuliser }[K.check];
  if (draw) draw(host, K, st); else host.replaceChildren(K.head(K.CHECKS[K.check] ? K.CHECKS[K.check][2] : 'Care').el, K.mk('p', 'snote', NOT_BUILT));
  return Object.freeze({ stop() { st.alive = false; st.stops.splice(0).forEach((f) => { try { f(); } catch (_) {} }); wipe(host); } });
}
// every canvas a check drew (the photo's copies, the blurred ones) is emptied with it
function wipe(el) { if (el && el.querySelectorAll) el.querySelectorAll('canvas').forEach((c) => { c.width = 0; c.height = 0; }); }
function frame(host, K, o) {
  const h = K.head(o.title), body = K.mk('div', 'r10-body'), top = [h.el, K.promise()];
  if (o.inspect) { const p = K.mk('p', 'bnote r10-inspect'); p.append(K.icon('warn', 1.8), K.bold('', K.L.inspect[0], K.L.inspect[1].trim(), 'span')); top.push(p); }
  if (o.who) top.push(K.whoLine(K.who));
  if (o.first) top.push(K.bold('bnote r10-first', o.first[0], o.first[1]));
  host.replaceChildren(...top, body);
  return { h, body };
}
function looking(K) { const p = K.mk('p', 'snote', K.WORDS.looking); p.setAttribute('role', 'status'); return p; }
function shot(K, photo, lead, rest) { // the photo it looked at, small, and what happens to it
  const row = K.mk('div', 'r9-shot'), p = K.mk('p', '');
  p.append(K.mk('b', '', lead), document.createTextNode(rest || ''));
  row.append(K.thumb(photo), p);
  return row;
}
const named = (K, title) => title + ' \u00b7 ' + K.titleName(K.who);

// ==== row 260: the thermometer ===========================================================================================
function thermo(host, K, st) {
  const { mk, fine, L } = K, who = K.who, f = frame(host, K, { title: named(K, 'Thermometer') }), body = f.body, unit = K.data().settings.unit;
  const S = { photo: null, cur: null, age: K.ageOf(who), prop: null, view: [] };
  const clear = () => { K.drop(S.photo); S.photo = null; wipe(body); };
  st.on(() => { if (S.cur) S.cur.stop(); clear(); });
  const baby = BABY.includes(K.ageOf(who));
  function take() {
    clear(); if (S.cur) S.cur.stop();
    S.cur = K.shoot({ hint: L.fit, head: f.h, corners: 'r10-wide', onPhoto: got, more: [K.button('Type it instead', '', () => { S.cur.stop(); typed(false); })] });
    body.replaceChildren(S.cur.el);
  }
  async function got(p) {
    S.photo = p; body.replaceChildren(looking(K));
    let res;
    try { res = await K.look('thermo', p, { box: THERMO_BOX, unit, age_group: S.age }); } catch (e) { res = { view: [], tally: null, error: e }; }
    if (!st.alive || S.photo !== p) return;
    S.view = res.view;
    if (res.tally && Number.isInteger(res.tally.temp_c10)) propose(res.tally); else cant(res);
  }
  const unitOf = (t) => (t.unit === 'F' ? 'F' : 'C');
  function temp(c10, u, small) {
    const box = mk('div', 'r10-temp'), b = mk('b', '', K.shownTemp(c10, u));
    b.append(mk('span', '', '\u00b0' + u));
    box.append(mk('span', 'k', K.titleName(who) + ' \u00b7 temperature'), b, mk('small', '', small));
    return box;
  }
  function urgentBox(lines) { const d = mk('div', 'bnote bad r8-bp-steps'); d.setAttribute('role', 'alert'); d.append(mk('h4', '', 'Read this first'), ...lines.map((t) => mk('p', '', t))); return d; }
  function bandTo(c, lines) { lines.band.forEach((t, i) => c.append(mk('p', i === lines.band.length - 1 && t === L.reading ? 'r10-doc' : 'r8-bp-cat', t))); }
  function ageSeg() {
    const fs = mk('fieldset', 'r10-fs r10-agenow'), lg = mk('legend', '');
    lg.append(mk('span', 'snote', K.titleName(who) + '\u2019s age group today '), mk('span', 'r10-soft', '(asked at each reading of a baby)'));
    fs.append(lg, K.seg({ name: K.titleName(who) + '\u2019s age group today', cls: 'r10-three', value: S.age,
      options: [['baby_under_3m', 'Under 3 months'], ['baby_3_6m', '3 to 6 months'], ['child', 'Child']], onPick: (v) => { S.age = v; propose(S.prop); } }));
    return fs;
  }
  function propose(t) {
    S.prop = t;
    const u = unitOf(t), lines = K.bandLines(t.temp_c10, S.age), urgent = lines.urgent.length > 0;
    const seen = u !== unit || K.texts(S.view, ['line', 'tip']).some((x) => /from the screen/i.test(x));
    const c = K.card('Thermometer reading', K.chip(urgent ? 'red' : '', urgent ? 'NHS urgent row' : 'Not kept yet'), 'r10-th' + (urgent ? ' r8-bp-alert' : ''));
    if (urgent) c.append(urgentBox(lines.urgent)); else c.append(shot(K, S.photo, 'Looked at on this phone.', ' Compare the number with the screen, then tap.'));
    c.append(mk('p', 'r8-lead r10-ask', L.right), temp(t.temp_c10, u, 'read by the camera \u00b7 \u00b0' + u + (seen ? ' from the screen' : '')));
    if (baby) c.append(ageSeg());
    bandTo(c, lines);
    const ok = K.button('Confirm', 'primary', () => confirm(Object.assign({}, t)));
    c.append(K.acts(ok, K.button('Correct', '', () => typed(true)), K.button('Retake', '', take)), fine('Nothing is kept until you confirm.'));
    body.replaceChildren(c); K.say(L.right + ' ' + K.shownTemp(t.temp_c10, u) + ' degrees ' + (u === 'F' ? 'Fahrenheit.' : 'Celsius.'));
    ok.focus();
  }
  function cant(res) {
    const n = (x) => String(x).replace(/\u2019/g, '\''), said = K.texts(res.view, ['tip', 'paused', 'line']), has = (line) => said.some((x) => n(x) === n(line)); // either apostrophe
    const kind = has(L.letters) ? 'letters' : has(L.body) ? 'body' : 'unread', cause = said.find((x) => ![L.letters, L.body, L.unread].map(n).includes(n(x)) && !/^Nothing/.test(x)) || (res.error ? K.said(res.error) : '');
    const c = K.card('Can\u2019t read this one', K.chip('amber', 'Can\u2019t read'), 'r8-warn r10-th', 'status');
    const typeIt = K.button('Type the number', kind === 'unread' ? 'primary' : '', () => typed(false)), re = K.button('Retake', kind === 'unread' ? '' : 'primary', take);
    const choose = K.iconButton('image', K.WORDS.choose, '', async () => { try { const q = await K.pickPhoto(); if (q && st.alive) { clear(); got(q); } } catch (e) { c.append(fine(K.said(e))); } });
    K.say(L[kind]); c.append(shot(K, S.photo, L[kind], cause ? ' ' + cause : ''), K.acts(...(kind === 'unread' ? [typeIt, re, choose] : [re, typeIt, choose])), fine('Nothing was kept from this photo.'));
    body.replaceChildren(c);
  }
  function typed(fromCamera) { // Correct (the camera's number) or Type it: his number, degC or degF
    if (!fromCamera) clear();
    let u = fromCamera && S.prop ? unitOf(S.prop) : unit;
    const c = K.card('Thermometer reading', K.chip('', 'Not kept yet'), 'r10-th'), inp = mk('input', 'minput'), err = mk('p', 'lerr');
    inp.type = 'text'; inp.inputMode = 'decimal'; inp.autocomplete = 'off'; inp.maxLength = 5; inp.id = 'r10-th-in';
    inp.value = fromCamera && S.prop ? K.shownTemp(S.prop.temp_c10, u) : '';
    err.id = 'r10-th-err'; err.setAttribute('role', 'alert'); inp.setAttribute('aria-describedby', err.id);
    const soft = () => (u === 'F' ? '(89.6 to 111.0 \u00b0F)' : '(32.0 to 43.9 \u00b0C)');
    const lab = K.field('Temperature', inp, soft()), grid = mk('div', 'r10-typed'), un = mk('div', 'r10-unit');
    const unitSeg = K.seg({ name: 'Unit', cls: 'two', value: u, options: [['C', '\u00b0C'], ['F', '\u00b0F']], onPick: (v) => { u = v; lab.querySelector('.r10-soft').textContent = soft(); } });
    unitSeg.id = 'r10-unitseg';
    un.append(mk('span', 'snote', 'Unit'), unitSeg);
    grid.append(lab, un);
    const ok = K.button('Confirm', 'primary', () => {
      const v = inp.value.trim().replace(',', '.'), n = Number(v);
      const c10 = !/^\d{2,3}(?:\.\d)?$/.test(v) ? NaN : u === 'F' ? Math.floor((Math.round(n * 10) - 320) * 5 / 9 + 0.5) : Math.round(n * 10);
      if (!(c10 >= 320 && c10 <= 439)) { err.textContent = L.body; inp.setAttribute('aria-invalid', 'true'); inp.focus(); return; }
      confirm({ temp_c10: c10, unit: u, read: 'typed', corrected: true, score: 0 });
    });
    c.append(mk('p', 'r8-lead r10-ask', fromCamera ? 'Change what the camera read.' : 'Type the number on the thermometer\u2019s screen.'), grid, err,
      fine((fromCamera && S.prop ? 'The camera saw \u00b0' + unitOf(S.prop) + ' on the screen. ' : '') + '\u00b0F readings are kept as \u00b0C and shown your way.'),
      K.acts(ok, K.button('Cancel', '', () => (fromCamera && S.prop && S.photo ? propose(S.prop) : take()))), fine('Nothing is kept until you confirm.'));
    body.replaceChildren(c);
    inp.focus();
  }
  async function confirm(t) {
    const tally = { started_at: st.t0, ended_at: Math.max(st.t0, K.unix()), temp_c10: t.temp_c10, unit: unitOf(t), read: t.read === 'typed' ? 'typed' : 'camera',
      corrected: t.corrected === true, score: Number.isInteger(t.score) ? t.score : 0 };
    const p = K.person(), wait = looking(K);
    wait.textContent = 'Keeping\u2026';
    clear(); body.replaceChildren(wait);
    try {
      if (p && baby && S.age !== p.age_group) await K.api('/v1/care/people/' + p.id, { method: 'PUT', body: { age_group: S.age } });
      const r = await K.keep('thermo', who, tally);
      if (st.alive) kept(tally, r && r.kept && r.kept.at ? r.kept.at : new Date().toISOString());
    } catch (e) { if (st.alive) { body.replaceChildren(K.card('Not kept', K.chip('amber', 'Not kept'), 'r8-warn'), fine(K.said(e)), K.acts(K.button('Retake', 'primary', take))); } }
  }
  async function kept(t, at) {
    const u = t.unit, lines = K.bandLines(t.temp_c10, S.age), c = K.card('Thermometer reading', K.chip('ok', 'Kept'), 'r10-th');
    if (lines.urgent.length) c.append(urgentBox(lines.urgent));
    c.append(mk('p', 'r8-lead r10-ask', K.possessive(who) + ' reading is kept.'), temp(t.temp_c10, u, K.today(at) + ' \u00b7 ' + (t.read === 'typed' ? 'typed by you' : 'read by the camera')));
    bandTo(c, lines);
    const trend = mk('div', 'r8-bp-trend r10-trend'), more = K.button('Read another', 'primary', take);
    c.append(trend, K.acts(more, K.button('Done', '', () => K.back())));
    body.replaceChildren(c);
    more.focus();
    try {
      const v = await K.api('/v1/care/readings?who=' + who + '&days=90');
      const rows = (Array.isArray(v && v.readings) ? v.readings : []).filter((r) => r && r.use === 'thermo' && r.tally && Number.isInteger(r.tally.temp_c10))
        .sort((a, b) => Date.parse(a.at) - Date.parse(b.at)).slice(-10).map((r) => ({ at: r.at, c10: r.tally.temp_c10, how: r.tally.read === 'typed' ? 'Typed' : 'Camera' }));
      if (st.alive && rows.length >= 2) paintTrend(K, trend, rows, u, who);
    } catch (_) { /* the reading is kept; the line waits for the next visit */ }
  }
  take();
}
function paintTrend(K, box, rows, u, who) {
  const { mk } = K, vals = rows.map((r) => r.c10), lo = Math.min(...vals), hi = Math.max(...vals), last = rows[rows.length - 1], end = K.today(last.at).startsWith('today') ? 'today' : K.short(last.at);
  const words = 'From ' + K.shownTemp(lo, u) + ' to ' + K.shownTemp(hi, u) + ' \u00b0' + u + ' between ' + K.short(rows[0].at) + ' and ' + end + (last.c10 === hi && lo !== hi ? '; ' + (end === 'today' ? 'today\u2019s' : 'the latest') + ' is the highest.' : '.');
  const table = mk('table', 'r8-bp-table'), thead = mk('thead', ''), tr = mk('tr', ''), tbody = mk('tbody', ''), det = mk('details', 'r8-bp-every');
  ['Date', '\u00b0' + u, 'How'].forEach((t) => { const th = mk('th', '', t); th.scope = 'col'; tr.append(th); });
  thead.append(tr);
  rows.slice().reverse().forEach((r) => { const row = mk('tr', ''); row.append(mk('td', '', K.dayTime(r.at)), mk('td', '', K.shownTemp(r.c10, u)), mk('td', '', r.how)); tbody.append(row); });
  table.append(thead, tbody);
  det.append(mk('summary', '', 'Every reading (' + rows.length + ')'), table);
  box.append(K.sub(K.possessive(who) + ' last ' + rows.length + ' readings'), K.fine(words, 'r10-sum'),
    K.tempChart(rows, { unit: u, label: K.possessive(who) + ' temperature: ' + rows.length + ' readings, ' + words + ' Every reading is listed below.' }), det);
}

// ==== row 261: the fall survey ============================================================================================
function survey(host, K, st) {
  const { mk, fine, L } = K, who = K.who, f = frame(host, K, { title: named(K, 'Fall hazards'), inspect: true }), body = f.body;
  const S = { room: 'bedroom', n: 0, orig: null, shown: null, cur: null, floor: FLOOR, path: 0.5, seen: [], said: [], finds: [], answers: {}, dim: '', ticks: new Set(), tally: null };
  const clear = () => { K.drop(S.orig); S.orig = null; S.shown = null; wipe(body); };
  st.on(() => { if (S.cur) S.cur.stop(); clear(); });
  const roomWord = () => (ROOMS.find(([v]) => v === S.room) || ['', 'Room'])[1];
  function roomScreen() {
    const s = K.sec('Which room?', 'r10-room', 'r10-room');
    s.append(K.seg({ name: 'Which room', cls: 'r10-rooms', value: S.room, options: ROOMS, onPick: (v) => { S.room = v; } }),
      K.steps([['The doorway', 'Stand in the doorway; the whole floor in the photo.'], ['The way through', 'Where ' + (who === 'me' ? 'you walk' : K.nameOf(who) + ' walks') + ' across the room.'], ['The bed or the bath', 'If it helps. Up to 3 photos a room.']]),
      fine(L.blurred, 'r10-blurred'));
    const ctl = mk('div', 'r9-ctl r10-one'), go = K.iconButton('shutter', K.WORDS.start, 'primary', () => shoot());
    go.setAttribute('aria-label', 'Start the camera for the ' + roomWord().toLowerCase());
    ctl.append(go, K.iconButton('image', K.WORDS.choose, '', async () => { try { const p = await K.pickPhoto(); if (p && st.alive) got(p); } catch (e) { s.append(fine(K.said(e))); } }));
    s.append(ctl);
    body.replaceChildren(s);
  }
  function shoot() { clear(); if (S.cur) S.cur.stop(); S.cur = K.shoot({ hint: 'Stand in ' + SHOTS[Math.min(S.n, 2)] + '; the whole floor in the photo.', head: f.h, onPhoto: got }); body.replaceChildren(S.cur.el); }
  const setup = () => ({ room: S.room, floor: S.floor, path: [S.path - PATH_W / 2, S.path + PATH_W / 2], photo: S.n });
  async function got(p) {
    clear(); S.orig = p; S.n = Math.min(3, S.n + 1); S.dim = ''; body.replaceChildren(looking(K));
    let res; // the rules see the photo first; the screen shows only its blurred copy
    try { res = await K.look('fall-survey', p, setup()); } catch (e) { res = { view: [], tally: null, error: e }; }
    const shown = await K.masked(p);
    if (!st.alive || S.orig !== p) { K.drop(shown); return; }
    S.shown = shown;
    found(res);
    photoScreen();
  }
  function found(res) {
    const items = K.of(res.view, 'checklist').flatMap((w) => (Array.isArray(w.items) ? w.items : [])).filter((i) => i && typeof i.text === 'string').slice(0, 9);
    const dots = (K.of(res.view, 'targets')[0] || {}).dots || []; // I1: B's marks, in the findings' order
    S.finds[S.n - 1] = items.map((i, k) => ({ key: S.n + '-' + k, text: i.text.slice(0, 80), why: typeof i.why === 'string' ? i.why.slice(0, 120) : '',
      x: dots[k] && Number.isFinite(dots[k].x) ? dots[k].x : null, y: dots[k] && Number.isFinite(dots[k].y) ? dots[k].y : null }));
    S.tally = res.tally;
    S.seen[S.n - 1] = res.tally && res.tally.seen ? res.tally.seen : { furniture: 0, floor: 0, pet: 0, dim: false };
  }
  async function relook() { // the floor line or the path moved: the same photo looked at again (its findings only)
    if (!S.orig) return;
    let res;
    try { res = await K.look('fall-survey', S.orig, setup()); } catch (e) { return; }
    if (!st.alive) return;
    found(res); paintFinds(); place();
  }
  const fig = mk('figure', 'r10-still'), marks = mk('div', 'r10-marks'), nums = mk('div', ''), finds = mk('div', ''), clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  fig.id = 'r10-still';
  const path = mk('span', 'r10-path'), floor = mk('div', 'r10-floor'), grab = mk('span', 'r10-grab');
  path.append(mk('span', 'r10-tag r10-pathtag', 'Path'));
  grab.append(K.icon('up', 1.8));
  floor.append(mk('span', 'r10-tag', 'Floor line'), grab);
  marks.append(path, floor, nums);
  function slider(el, label, min, max, get, set, across) { // dragged, or Tab to it and the arrow keys
    el.tabIndex = 0; el.setAttribute('role', 'slider'); el.setAttribute('aria-label', label);
    el.setAttribute('aria-valuemin', String(min)); el.setAttribute('aria-valuemax', String(max));
    el.addEventListener('keydown', (e) => {
      const d = { ArrowUp: -0.02, ArrowLeft: -0.02, ArrowDown: 0.02, ArrowRight: 0.02 }[e.key];
      if (d === undefined) return;
      e.preventDefault(); set(get() + d); place();
    });
    el.addEventListener('keyup', (e) => { if (String(e.key).startsWith('Arrow')) relook(); });
    el.addEventListener('pointerdown', (e) => {
      e.preventDefault(); el.setPointerCapture(e.pointerId);
      const move = (m) => { const r = fig.getBoundingClientRect(); set(across ? (m.clientX - r.left) / r.width : (m.clientY - r.top) / r.height); place(); };
      const up = () => { el.removeEventListener('pointermove', move); el.removeEventListener('pointerup', up); relook(); };
      el.addEventListener('pointermove', move); el.addEventListener('pointerup', up);
    });
  }
  slider(path, 'Path', 17, 83, () => S.path, (v) => { S.path = clamp(v, PATH_W / 2, 1 - PATH_W / 2); }, true);
  slider(grab, 'Floor line', 30, 90, () => S.floor, (v) => { S.floor = clamp(v, 0.3, 0.9); }, false);
  function place() { // the marks where they are now; the findings' numbers where the camera saw them
    Object.assign(path.style, { left: ((S.path - PATH_W / 2) * 100).toFixed(1) + '%', width: (PATH_W * 100).toFixed(1) + '%', top: (S.floor * 100).toFixed(1) + '%' });
    floor.style.top = (S.floor * 100).toFixed(1) + '%';
    path.setAttribute('aria-valuenow', String(Math.round(S.path * 100))); grab.setAttribute('aria-valuenow', String(Math.round(S.floor * 100)));
    nums.replaceChildren(...(S.finds[S.n - 1] || []).map((x, i) => { if (x.x === null) return null; const n = mk('span', 'r10-num', String(i + 1)); n.setAttribute('aria-hidden', 'true'); n.style.left = (x.x * 100).toFixed(1) + '%'; n.style.top = (x.y * 100).toFixed(1) + '%'; return n; }).filter(Boolean));
  }
  function answer(name, key, opts) {
    return K.seg({ name, cls: 'two r10-ans', value: S.answers[key] || '', options: opts || [['yes', 'Yes, a hazard'], ['not', 'Not a hazard']], onPick: (v) => { S.answers[key] = v; } });
  }
  function paintFinds() {
    const s = K.sec('What the camera can see in photo ' + S.n, 'r10-finds', 'r10-finds-sec'), ol = mk('ol', 'r10-finds'), list = S.finds[S.n - 1] || [];
    list.forEach((x, i) => {
      const li = mk('li', ''), head = mk('div', 'r10-fhead'), t = mk('span', ''), num = mk('span', 'r10-num', String(i + 1));
      num.setAttribute('aria-hidden', 'true');
      t.append(mk('b', '', x.text), ...(x.why ? [mk('small', '', x.why)] : []));
      head.append(num, t); li.append(head, answer('Photo ' + S.n + ', finding ' + (i + 1), x.key)); ol.append(li);
    });
    if ((S.seen[S.n - 1] || {}).dim) {
      const li = mk('li', ''), head = mk('div', 'r10-fhead'), t = mk('span', ''), q = mk('span', 'r10-num r10-q', '?');
      q.setAttribute('aria-hidden', 'true');
      t.append(mk('b', '', L.dim), mk('small', '', 'Phones brighten dim rooms, so I ask.'));
      head.append(q, t);
      li.append(head, K.seg({ name: 'Is the room this dark at night', cls: 'two r10-ans', value: S.dim, options: [['dark', 'Yes, this dark'], ['lighter', 'No, lighter']], onPick: (v) => { S.dim = v; } }));
      ol.append(li);
    }
    if (!ol.children.length) s.append(fine('The camera saw nothing in the way in this photo.'));
    else s.append(ol);
    const next = S.n < 3 ? K.button('Next photo', 'primary', () => settled(shoot, warn)) : null, warn = mk('p', 'lerr');
    warn.setAttribute('role', 'alert');
    s.append(warn, K.acts(next, K.button('Retake', '', () => { Object.keys(S.answers).filter((k) => k.startsWith(S.n + '-')).forEach((k) => delete S.answers[k]); S.n -= 1; shoot(); }), K.button('Tick the rest', next ? '' : 'primary', () => settled(ticksScreen, warn))));
    finds.replaceChildren(s);
  }
  async function settled(go, warn) { // I1: this photo's answers through B's rule (its counts, his "Not a hazard"s), once each is answered
    if (!S.orig) { go(); return; }
    const answers = (S.finds[S.n - 1] || []).map((x) => ({ yes: 'yes', not: 'no' })[S.answers[x.key]] || null), dark = { dark: 'yes', lighter: 'no' }[S.dim];
    let res = null; try { res = await K.look('fall-survey', S.orig, Object.assign(setup(), { answers, dark }), { fresh: false, tasks: ['quality'] }); } catch (e) { warn.textContent = K.said(e); return; }
    if (!st.alive) return;
    if (!res.tally) { warn.textContent = K.texts(res.view, ['line']).find((t) => t !== L.dim) || K.WORDS.failed; return; }
    S.seen[S.n - 1] = res.tally.seen; S.said[S.n - 1] = res.tally.said_not; go();
  }
  function photoScreen() {
    const cap = mk('figcaption', '', 'Photo ' + S.n + ' of 3 \u00b7 ' + SHOTS[S.n - 1]), out = [fig];
    if (S.shown) { S.shown.setAttribute('role', 'img'); S.shown.setAttribute('aria-label', 'Photo ' + S.n + ', blurred, on this phone only'); fig.replaceChildren(S.shown, cap, marks); place(); }
    else { fig.replaceChildren(cap); out.splice(0, 1, mk('p', 'bnote', K.WORDS.noBlur)); }
    out.push(fine(L.blurred, 'r10-blurred'), fine('Drag the floor line or the path\u2019s sides if they\u2019re wrong; Tab to one and use the arrow keys to move it.'), finds);
    paintFinds();
    body.replaceChildren(...out);
  }
  function questions() { // the CDC's own questions and tips for this room (builder B's rows, GET /v1/care's sources)
    return K.data().sources.filter((r) => r.use === 'fall-survey' && typeof r.question === 'string' && typeof r.id === 'string'
      && String(r.rooms || r.room || 'all').split(' ').some((x) => x === 'all' || x === S.room)).slice(0, 20);
  }
  function ticksScreen() {
    clear();
    const s = K.sec(roomWord() + ': what you tick', 'r10-ticks', 'r10-ticks'), list = mk('div', 'vlist'), qs = questions();
    s.append(mk('p', 'bnote r10-cant', L.cantSee));
    qs.forEach((q) => {
      const tip = mk('small', ''), t = K.tick('r10-q-' + q.id, q.question.slice(0, 200), '', S.ticks.has(q.id), (on) => { if (on) S.ticks.add(q.id); else S.ticks.delete(q.id); paintTip(on); });
      const paintTip = (on) => { tip.replaceChildren(...(on && q.tip ? [mk('span', 'r10-tip', 'CDC tip'), document.createTextNode(' ' + String(q.tip).slice(0, 300))] : [])); tip.hidden = !on; };
      t.el.querySelector('.vlab').append(tip); paintTip(S.ticks.has(q.id));
      t.el.append(mk('span', '')); list.append(t.el);
    });
    if (!qs.length) list.append(fine('The CDC\u2019s questions for this room aren\u2019t on this server yet.'));
    const save = K.button('Save', 'primary', () => keep(qs));
    s.append(list, fine(L.cdc, 'r10-src'), K.acts(save, K.button('Back to the photos', '', () => (S.n ? shoot() : roomScreen()))));
    body.replaceChildren(s);
  }
  async function keep(qs) {
    const sum = S.seen.slice(0, S.n).reduce((a, x) => ({ furniture: a.furniture + (x.furniture || 0), floor: a.floor + (x.floor || 0), pet: a.pet + (x.pet || 0), dim: a.dim || !!x.dim }), { furniture: 0, floor: 0, pet: 0, dim: false });
    const said = Object.values(S.answers), tally = { started_at: st.t0, ended_at: Math.max(st.t0, K.unix()), room: S.room, seen: sum,
      said_not: S.said.slice(0, S.n).reduce((a, x) => a + (x || 0), 0), ticks: [...S.ticks].filter((id) => /^[a-z][a-z0-9_]{1,31}$/.test(id)).slice(0, 40), photos: S.n };
    clear(); body.replaceChildren(looking(K));
    try { await K.keep('fall-survey', who, tally); } catch (e) { body.replaceChildren(fine(K.said(e)), K.acts(K.button('Back to the photos', 'primary', ticksScreen))); return; }
    if (st.alive) keptCard(tally, qs, said);
  }
  function keptCard(tally, qs, said) {
    const c = K.card(roomWord() + ' survey', K.chip('ok', 'Kept'));
    c.id = 'r10-fk';
    const rows = S.finds.flat().map((x) => { const a = S.answers[x.key]; return [a === 'not' ? 'ok' : a === 'yes' ? 'warn' : '', a === 'not' ? '\u2713' : a === 'yes' ? '\u25c6' : '\u00b7', x.text, x.why, a === 'yes' ? 'Yes, a hazard' : a === 'not' ? 'Not a hazard' : 'Not answered']; });
    if (tally.seen.dim) rows.push(['', '\u00b7', 'The photo looked dim', S.dim === 'lighter' ? 'Lighter at night, you said' : S.dim === 'dark' ? 'This dark at night, you said' : '', S.dim === 'dark' ? 'This dark' : S.dim ? 'Not this dark' : 'Not answered']);
    const tipOf = (q) => { if (!q.tip) return ''; const t = mk('span', ''); t.append(mk('span', 'r10-tip', 'CDC tip'), document.createTextNode(' ' + String(q.tip).slice(0, 300))); return t; };
    const ticked = qs.filter((q) => S.ticks.has(q.id)).map((q) => ['warn', '\u25c6', q.question.slice(0, 200), tipOf(q), 'Ticked']);
    const more = K.button('Another room', 'primary', () => { Object.assign(S, { n: 0, seen: [], finds: [], answers: {}, dim: '', ticks: new Set() }); st.t0 = K.unix(); roomScreen(); });
    c.append(mk('p', 'r8-lead', K.possessive(who) + ' ' + roomWord().toLowerCase() + ' survey is kept.'), fine('The photos are gone. Kept: the room, your answers and your ticks.'),
      K.tiles([[said.filter((a) => a === 'yes').length, 'hazards you confirmed'], [tally.said_not, 'not a hazard'], [tally.ticks.length, 'you ticked']]),
      K.sub('What the camera saw'), rows.length ? K.checks(rows) : fine('Nothing in the way.'), K.sub('What you ticked'), ticked.length ? K.checks(ticked) : fine('Nothing ticked.'),
      fine(L.cdc, 'r10-src'), K.acts(more, K.button('Done', '', () => K.back())));
    body.replaceChildren(c);
    more.focus();
  }
  roomScreen();
}

// ==== row 264: the sleep-study camera's set-up ==========================================================================
const SLEEP = Object.freeze([['day', 'day', 'Day photo', 'From where the sleep-study camera will stand, the room lit by day', 'Stand the phone where the sleep-study camera will stand, then take the photo.', 'Or choose a screenshot of the sleep-study camera\u2019s own app.'],
  ['second', 'second', 'Second day photo, 10 s after the first', 'Hold the phone where it is: this checks it stays steady', 'Hold the phone where it is, then take the second photo.', 'The camera not moved: 10 s after the first.'],
  ['night', 'night', 'Night photo', 'The room as dark as at night', 'Make the room as dark as at night, then take the photo.', 'The camera\u2019s grey night picture counts: the bed only has to stand out from the room.']]);
const REASONS = Object.freeze({ no_bed: ['day', 'No bed', 'The bed isn\u2019t in the photo: point the camera at the whole bed.'],
  bed_left: ['day', 'Cut off', 'The bed is cut off on the left: move the camera back or turn it left.'], bed_right: ['day', 'Cut off', 'The bed is cut off on the right: move the camera back or turn it right.'],
  bed_top: ['day', 'Cut off', 'The bed is cut off at the top: move the camera back or tilt it up.'], bed_bottom: ['day', 'Cut off', 'The bed is cut off at the bottom: move the camera back or tilt it down.'],
  person_out: ['day', 'Cut off', 'The person lying on the bed isn\u2019t fully in view: move the camera back.'], dark: ['day', 'Too dark', 'The day photo is too dark: open the curtains or turn on a light.'],
  night_unseen: ['night', 'Too dark', 'The bed isn\u2019t visible at night: it can\u2019t be told from the room. Turn on a dim night light or the camera\u2019s night view, then retake the night photo.'],
  moved: ['second', 'Moved', 'The camera moved between the two day photos: stand it firmly, then retake both.'], blurred: ['day', 'Blurred', 'The photo is blurred: hold the camera still, then retake.'] });
function sleep(host, K, st) {
  const { mk, fine, L } = K, who = K.who, f = frame(host, K, { title: 'Sleep-study camera', who: true, first: K.L.clinic }), body = f.body;
  const S = { at: 0, photos: {}, cur: null, retakes: 0, need: ['day', 'second', 'night'], first: 0 };
  const clear = () => { Object.values(S.photos).forEach((x) => { K.drop(x.orig); K.drop(x.shown); }); S.photos = {}; wipe(body); };
  st.on(() => { if (S.cur) S.cur.stop(); clear(); });
  const which = () => S.need[S.at];
  function thumbs(words, but) { // the photos taken (their blurred copies), each its caption and word
    const box = mk('div', 'r10-thumbs');
    SLEEP.forEach(([id, cap]) => { const x = S.photos[id]; if (!x || id === but) return; const fg = mk('figure', 'r9-pic r10-thumb'); fg.append(x.shown ? K.thumb(x.shown, 'r10-tcv') : mk('span', 'r10-tcv'), mk('figcaption', '', cap + (but ? ' \u00b7 ' + x.time : ''))); if (but || (words && words[id])) fg.append(mk('em', 'r10-tw', but ? '\u2713 Taken' : words[id])); box.append(fg); });
    return box;
  }
  function take() {
    const id = which(), row = SLEEP.find((r) => r[0] === id), n = SLEEP.indexOf(row) + 1;
    if (S.cur) S.cur.stop();
    S.cur = K.shoot({ hint: row[4], head: f.h, onPhoto: got });
    const done = SLEEP.filter(([x]) => S.photos[x] && x !== id).length ? [thumbs(null, id)] : [];
    body.replaceChildren(K.sub('Photo ' + n + ' of 3 \u00b7 ' + row[1]), S.cur.el, fine(row[5]), ...done,
      K.steps(SLEEP.map(([x, , t, s]) => [t, S.photos[x] && x !== id ? 'Taken ' + S.photos[x].time : s, x === id ? 'now' : S.photos[x] ? 'done' : ''])), fine(L.blurred));
  }
  async function got(p) {
    const id = which();
    const shown = await K.masked(p);
    if (!st.alive) { K.drop(p); K.drop(shown); return; }
    if (S.photos[id]) { K.drop(S.photos[id].orig); K.drop(S.photos[id].shown); }
    S.photos[id] = { orig: p, shown, time: new Date().toTimeString().slice(0, 8), s: K.unix() };
    S.at += 1;
    if (S.at < S.need.length) { take(); return; }
    judge();
  }
  async function judge() {
    body.replaceChildren(looking(K));
    let res = null;
    try {
      for (const [id] of SLEEP) { // I1: B's protocol (console-coach-sleepcam.js): shot, take, the pane's own pose, the cells
        const x = S.photos[id], shot = { day: 'day', second: 'day2', night: 'night' }[id], n = shot === 'night' ? 6 : 3, base = { shot, take: id + x.s };
        let person; if (shot === 'day') { const q = await K.run('pose', x.orig, {}); person = (q && (q.points || (q.bodies && q.bodies[0] && q.bodies[0].points))) || []; }
        res = await K.look('sleep-setup', x.orig, Object.assign({ person }, base), { fresh: shot === 'day', tasks: shot === 'day' ? ['objects', 'quality'] : ['quality'] });
        for (let i = 0; i < n * n; i += 1) res = await K.look('sleep-setup', x.orig, Object.assign({ key: (n === 3 ? 'c' : 'n') + i, mode: 'mean', box: { x: (i % n) / n, y: Math.floor(i / n) / n, w: 1 / n, h: 1 / n } }, base), { fresh: false, tasks: ['measure'] });
      }
    } catch (e) { res = { view: [], tally: null, error: e }; }
    if (!st.alive) return;
    const t = res && res.tally;
    if (!t || typeof t.usable !== 'boolean') { body.replaceChildren(K.card('Can\u2019t check this one', K.chip('amber', 'Can\u2019t read'), 'r8-warn', 'status'), fine(K.texts(res && res.view, ['tip', 'line'])[0] || (res && res.error ? K.said(res.error) : K.WORDS.failed)), K.acts(K.button('Retake the photos', 'primary', () => again(['day', 'second', 'night'])))); return; }
    verdict(Object.assign({}, t, { retakes: S.retakes }), res.view);
  }
  function again(need) { S.retakes += 1; S.need = need; S.at = 0; take(); }
  function verdict(t, view) {
    const name = who === 'me' ? 'you' : K.nameOf(who), reasons = Array.isArray(t.reasons) ? t.reasons.filter((r) => REASONS[r]) : [];
    if (t.usable) {
      const c = K.card(K.L.right, K.chip('ok', 'Usable'));
      c.id = 'r10-sleep';
      K.say('Usable.'); c.append(mk('p', 'r8-lead', 'Usable.'), fine('The bed and ' + name + (who === 'me' ? ', lying on it, are' : ', lying on it, are') + ' fully in view; lit by day, visible at night, steady and sharp.'), thumbs(),
        K.checks([['ok', '\u2713', 'The bed, fully in view', 'At least 3 % from every edge', 'Seen'], ['ok', '\u2713', cap(name) + ', lying on it', 'Head, hips and ankles inside the photo', 'Seen'],
          ['ok', '\u2713', 'Lit by day', '', 'Yes'], ['ok', '\u2713', 'Visible at night', 'The bed stands out from the room', 'Yes'], ['ok', '\u2713', 'Steady', '', 'Yes'], ['ok', '\u2713', 'Sharp', '', 'Yes']]),
        K.acts(confirmBtn(t, 'Confirm', 'Confirm: usable'), K.button('Retake', '', () => again(['day', 'second', 'night']))),
        fine('Confirm keeps \u201cusable\u201d, the night photo checked and ' + t.retakes + ' retakes. Never a picture, a box or a point.'));
      body.replaceChildren(c, fine(L.blurred)); return;
    }
    const fixes = K.texts(view, ['tip']), words = {};
    reasons.forEach((r) => { words[REASONS[r][0]] = '\u25c6 ' + REASONS[r][1]; });
    const c = K.card(K.L.right, K.chip('amber', reasons.length + ' to fix'), 'r8-warn');
    c.id = 'r10-sleep';
    const ok = [];
    if (!reasons.some((r) => r.startsWith('bed') || r === 'person_out' || r === 'no_bed')) ok.push(['ok', '\u2713', 'The bed and ' + name + ', in view', '', 'Seen']);
    else if (!reasons.includes('person_out')) ok.push(['ok', '\u2713', cap(name) + ', lying on it', '', 'Seen']);
    if (!reasons.includes('dark')) ok.push(['ok', '\u2713', 'Lit by day', '', 'Yes']);
    if (!reasons.includes('moved') && !reasons.includes('blurred')) ok.push(['ok', '\u2713', 'Steady and sharp', '', 'Yes']);
    const need = [...new Set(reasons.flatMap((r) => (REASONS[r][0] === 'night' ? ['night'] : ['day', 'second'])))];
    K.say('Not usable yet.'); c.append(mk('p', 'r8-lead', 'Not usable yet: ' + reasons.length + (reasons.length === 1 ? ' thing' : ' things') + ' to fix.'), thumbs(words),
      K.checks([...reasons.map((r, i) => ['warn', '\u25c6', fixes[i] || REASONS[r][2], '', 'Fix']), ...ok]),
      K.acts(K.button('Retake the photos', 'primary', () => again(SLEEP.map(([x]) => x).filter((x) => need.includes(x)))), confirmBtn(t, 'Keep as not usable', 'Keep as not usable')),
      fine('A retake asks only for the photos that need it. Retakes are counted.'));
    body.replaceChildren(c, fine(L.blurred));
  }
  function confirmBtn(t, words, label) {
    const b = K.button(words, words === 'Confirm' ? 'primary' : '', async () => {
      b.disabled = true;
      const tally = { started_at: st.t0, ended_at: Math.max(st.t0, K.unix()), usable: t.usable, reasons: t.usable ? [] : t.reasons, retakes: Math.min(S.retakes, 99), night: true };
      clear();
      try { await K.keep('sleep-setup', who, tally); if (st.alive) keptCard(K, body, 'Sleep-study set-up kept for ' + K.nameOf(who) + '.', [t.usable ? ['ok', '\u2713', 'The set-up', '', 'Usable'] : ['warn', '\u25c6', 'The set-up', (t.reasons || []).length + ' to fix', 'Not usable'], ['', '\u00b7', 'Retakes', '', String(tally.retakes)]]); } catch (e) { body.replaceChildren(fine(K.said(e))); }
    });
    b.setAttribute('aria-label', label);
    return b;
  }
  take();
}
const cap = (t) => String(t).charAt(0).toUpperCase() + String(t).slice(1);
function meter(K, label, now, max, word) { // a 0..max bar with its words (console-coach.css .r8-bar)
  const box = K.mk('div', 'r8-bar'), head = K.mk('div', 'rhead'), bar = K.mk('div', 'mbar'), fill = K.mk('i', '');
  head.append(K.mk('span', 'k nw', label), K.mk('span', 'k', word));
  bar.setAttribute('role', 'meter'); bar.setAttribute('aria-valuemin', '0'); bar.setAttribute('aria-valuemax', String(max)); bar.setAttribute('aria-valuenow', String(now)); bar.setAttribute('aria-label', label);
  fill.style.width = Math.round(now / max * 100) + '%';
  bar.append(fill); box.append(head, bar);
  return box;
}
function keptCard(K, body, lead, rows, more, again) {
  const c = K.card('Kept', K.chip('ok', 'Saved')), done = K.button('Back', '', () => K.back()), next = again ? K.button('Another check', 'primary', again) : null;
  c.id = 'r10-kept';
  c.append(K.mk('p', 'r8-lead', lead), K.checks(rows), ...(more || []), K.acts(next, done), K.fine('Kept as numbers and your ticks only. Never a picture.'));
  body.replaceChildren(c);
  (next || done).focus();
}

// ==== row 273: the bed incline ===========================================================================================
function incline(host, K, st) {
  const { mk, fine, L } = K, who = K.who, p = K.setup(), clin = p && p.clinician ? p.clinician : null; // I1: Me's range too
  const f = frame(host, K, { title: 'Bed incline', who: true, first: L.angleOnly }), body = f.body;
  const S = { way: 'sensor', zero: null, zeroWas: null, tilt: null, photo: null, shown: null, taps: [], roll: null, cur: null, live: null };
  const clear = () => { K.drop(S.photo); K.drop(S.shown); S.photo = null; S.shown = null; S.taps = []; wipe(body); }; // v10.0.1 (G120): its blurred copy too
  st.on(() => { if (S.cur) S.cur.stop(); listen(null); clear(); });
  const insideOf = (d10) => (!clin ? 'none' : d10 < clin.from * 10 ? 'below' : d10 > clin.to * 10 ? 'above' : 'yes');
  const clinLine = () => (clin ? [fine(K.possessive(who) + ' clinician set ' + clin.from + '\u2013' + clin.to + '\u00b0 (Care, Settings).')] : []);
  const ways = () => K.seg({ name: 'How to measure', cls: 'two r10-ways', value: S.way, options: [['sensor', 'Phone on the bed'], ['photo', 'Side photo']], onPick: (v) => { S.way = v; clear(); if (S.cur) S.cur.stop(); (v === 'photo' ? photoWay : sensorWay)(); } });
  let handler = null;
  function listen(fn) { if (handler) window.removeEventListener('devicemotion', handler); handler = fn; if (fn) window.addEventListener('devicemotion', fn); }
  async function sample(onLive) { // devicemotion's gravity for SAMPLE_S seconds, only after his tap; never kept
    const T = S.tilt || (S.tilt = await K.tilt()), D = window.DeviceMotionEvent;
    if (D && typeof D.requestPermission === 'function') { try { if ((await D.requestPermission()) !== 'granted') return { none: true }; } catch (_) { return { none: true }; } }
    const got = [], t0 = Date.now();
    return new Promise((done) => {
      const end = () => { listen(null); clearInterval(tick); done({ samples: got, T }); };
      listen((e) => { const g = e && e.accelerationIncludingGravity; if (g && [g.x, g.y, g.z].every(Number.isFinite)) got.push({ x: g.x, y: g.y, z: g.z, t: Date.now() - t0 }); });
      const tick = setInterval(() => {
        if (!st.alive) { end(); return; }
        const s = (Date.now() - t0) / 1000;
        if (s >= 1 && !got.length) { listen(null); clearInterval(tick); done({ none: true }); return; }
        onLive(Math.min(s, T.SAMPLE_S), got.length ? T.angleOf(got.slice(-30)) : null, T.SAMPLE_S);
        if (s >= T.SAMPLE_S) end();
      }, 100);
    });
  }
  function sensorWay(msg) {
    const zeroed = S.zero !== null, live = mk('div', ''), btn = K.button(zeroed ? 'Measure' : 'Zero', 'primary', () => go(btn)), ctl = mk('div', 'r9-ctl r10-one');
    ctl.append(btn);
    const said = mk('p', 'snote', msg || ''); said.setAttribute('role', 'status');
    body.replaceChildren(ways(), ...clinLine(), K.bedGuide(zeroed, zeroed ? 32 : 0), live,
      K.steps([['Zero', zeroed ? 'Zeroed: the mattress tilts ' + (S.zeroDeg / 10).toFixed(1) + '\u00b0, taken out' : 'Lay the phone flat on the mattress (or the floor), tap Zero, hold still for 2 s', zeroed ? 'done' : 'now'],
        ['Measure', 'Lay it flat along the backrest, tap Measure, hold still for 2 s', zeroed ? 'now' : '']]), ctl, said,
      fine('The tilt sensor is read only after your tap, for 2 s, and never kept: only the angle is.'));
    async function go(b) {
      b.disabled = true; b.textContent = zeroed ? 'Measuring\u2026' : 'Zeroing\u2026';
      const got = await sample((s, a, of) => { live.replaceChildren(...(zeroed && a !== null ? [(() => { const r = mk('div', 'r10-live'); r.setAttribute('role', 'status'); r.append(K.big(Math.round(Math.max(0, a - S.zeroDeg) / 10) + '\u00b0', 'backrest, live'), K.chip('amber', 'Hold still')); return r; })()] : []), meter(K, 'Still for ' + of + ' s', s.toFixed(1), of, s.toFixed(1) + ' of ' + of + ' s')); });
      if (!st.alive) return;
      if (got.none) { S.way = 'photo'; photoWay('This phone has no tilt sensor JARVIS can read here, so use the side photo.'); return; }
      const a = got.T.angleOf(got.samples), g = got.T.gravityOf(got.samples); // I1: B's between() takes gravity, not angles
      if (a === null || g === null) { sensorWay('Hold still: the phone moved. Tap ' + (zeroed ? 'Measure' : 'Zero') + ' again.'); return; }
      if (!zeroed) { S.zero = g; S.zeroDeg = a; sensorWay(); return; }
      const d10 = got.T.between(S.zero, g);
      if (!Number.isFinite(d10)) { sensorWay(K.WORDS.failed); return; }
      result({ angle_d10: Math.max(0, Math.min(900, Math.round(d10))), way: 'sensor', zeroed: true, inside: insideOf(d10) }, (S.zeroDeg / 10).toFixed(1));
    }
  }
  function result(t, zeroWords) {
    const deg = Math.round(t.angle_d10 / 10), inside = t.inside, warn = inside === 'below' || inside === 'above';
    const chipOf = { yes: ['ok', 'Inside'], below: ['amber', 'Below'], above: ['amber', 'Above'], none: ['', 'Not set'] }[inside];
    const c = K.card(L.right, K.chip(chipOf[0], chipOf[1]), warn ? 'r8-warn' : '');
    c.id = 'r10-incl';
    const v = mk('p', 'r10-verdict' + (inside === 'yes' ? ' ok' : warn ? ' warn' : ''));
    v.append(K.icon(inside === 'yes' ? 'check' : warn ? 'warn' : 'wait', 1.8), mk('span', '', inside === 'none' ? L.noAngle : L.range({ yes: 'Inside', below: 'Below', above: 'Above' }[inside], clin.from, clin.to)));
    const ok = K.button('Confirm', 'primary', async () => {
      ok.disabled = true;
      const tally = { started_at: st.t0, ended_at: Math.max(st.t0, K.unix()), angle_d10: t.angle_d10, way: t.way, zeroed: t.zeroed === true, inside };
      clear();
      try { await K.keep('bed-incline', who, tally); if (st.alive) keptCard(K, body, 'Bed incline kept for ' + K.nameOf(who) + ': about ' + deg + '\u00b0.', [[inside === 'yes' ? 'ok' : warn ? 'warn' : '', inside === 'yes' ? '\u2713' : '\u00b7', 'Backrest', t.way === 'photo' ? 'Side photo' : 'Phone on the bed', chipOf[1]]]); } catch (e) { ok.disabled = false; c.append(fine(K.said(e))); }
    });
    ok.setAttribute('aria-label', 'Confirm: about ' + deg + ' degrees');
    K.say('Backrest: about ' + deg + ' degrees.'); c.append(K.big(deg + '\u00b0', 'backrest'), mk('p', 'r8-lead', 'Backrest: about ' + deg + '\u00b0.'), ...K.gauge(deg, clin), v);
    const keepWord = inside === 'none' ? 'the angle and the way' : 'the angle, the way and \u201c' + chipOf[1].toLowerCase() + '\u201d';
    if (t.way === 'sensor') {
      c.append(K.tiles([[zeroWords + '\u00b0', 'Zero taken out'], ['Phone', 'On the bed'], ['2 s', 'Held still']]), K.acts(ok, K.button('Measure again', '', () => { S.zero = null; sensorWay(); })));
      if (inside === 'none') c.append(K.acts(K.button('Type the clinician\u2019s angle in Settings', '', () => { K.back(false); setTimeout(() => K.open('settings', { angle: true }), 0); })));
      c.append(fine('Confirm keeps ' + keepWord + '. Nothing else.'));
      body.replaceChildren(c);
    } else {
      c.append(K.acts(ok, K.button('Retake', '', () => photoWay())), fine('Measured by the photo\u2019s four taps. Confirm keeps ' + keepWord + '.'));
      body.append(c);
    }
    ok.focus();
  }
  function photoWay(msg) { // side on, the phone upright: its level from the same sensor, then four taps on the photo
    clear();
    if (S.cur) S.cur.stop();
    S.cur = K.shoot({ hint: 'Stand side on to the bed, the phone upright, then take the photo.', head: f.h, onPhoto: got, status: msg });
    let roll = null;
    listen((e) => { const g = e && e.accelerationIncludingGravity; if (g && Number.isFinite(g.x) && Number.isFinite(g.y)) roll = Math.round(Math.atan2(g.x, g.y) * 1800 / Math.PI); });
    async function got(ph) { // v10.0.1 (G120): the photo is blurred BEFORE it shows, as the survey's and the sleep set-up's
      listen(null); S.roll = roll; S.photo = ph; S.taps = [];
      body.replaceChildren(ways(), looking(K));
      const shown = await K.masked(ph);
      if (!st.alive || S.photo !== ph) { K.drop(shown); return; }
      if (!shown) { // fail closed: never shown, so it can't be tapped; the phone on the bed needs no photo
        K.drop(ph); S.photo = null;
        body.replaceChildren(ways(), mk('p', 'bnote', 'Faces couldn\u2019t be blurred on this device, so the side photo isn\u2019t shown or measured. Use the phone on the bed, or retake.'), K.acts(K.button('Retake', 'primary', () => photoWay())));
        return;
      }
      S.shown = shown; taps();
    }
    body.replaceChildren(ways(), S.cur.el);
  }
  function taps() {
    const stage = K.stageEl({ cap: 'Photo \u00b7 on this phone only' }), cv = K.thumb(S.shown, 'r10-tapc'), marks = mk('div', 'r10-marks'); // only the blurred copy is drawn
    stage.classList.add('r10-photo');
    cv.width = S.shown.width; cv.height = S.shown.height; cv.getContext('2d').drawImage(S.shown, 0, 0);
    cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', 'The side photo, blurred: tap the backrest twice, then the bed\u2019s flat part twice');
    stage.prepend(cv); stage.append(marks);
    const say = mk('p', 'r9-hint', ['Tap the backrest: its lower end.', 'Tap the backrest again, higher up.', 'Tap the bed\u2019s flat part.', 'Tap the bed\u2019s flat part again.'][0]);
    const lvl = mk('p', 'r10-level'), span = mk('span', '');
    const tilted = S.roll === null ? null : Math.abs(S.roll) > 50;
    span.append(mk('b', '', S.roll === null ? 'Level not read.' : 'Level when taken: ' + (Math.abs(S.roll) / 10).toFixed(1) + '\u00b0.'), document.createTextNode(' The phone was upright; a photo tilted past 5\u00b0 is refused.'));
    lvl.append(K.icon(tilted ? 'warn' : 'check', 1.8), span);
    stage.addEventListener('pointerdown', async (e) => {
      if (S.taps.length >= 4 || e.target.closest('button')) return;
      const r = cv.getBoundingClientRect();
      S.taps.push({ x: Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)), y: Math.min(1, Math.max(0, (e.clientY - r.top) / r.height)) });
      paint();
      if (S.taps.length === 4) measure();
    });
    function paint() {
      const NS = K.sv('svg', { class: 'r10-lines', viewBox: '0 0 100 100', preserveAspectRatio: 'none' });
      [[0, 1], [2, 3]].forEach(([a, b]) => { if (S.taps[b]) NS.append(K.sv('line', { x1: S.taps[a].x * 100, y1: S.taps[a].y * 100, x2: S.taps[b].x * 100, y2: S.taps[b].y * 100 })); });
      const tags = [[0, 'Backrest \u00b7 1 and 2', -14], [2, 'Bed \u00b7 3 and 4', 8]].filter(([i]) => S.taps[i]).map(([i, w, dy]) => { // above the backrest, below the bed
        const pair = S.taps.slice(i, i + 2), e = mk('em', 'r10-tag r10-free', w);
        e.style.left = Math.min(55, Math.min(...pair.map((t) => t.x)) * 100) + '%'; e.style.top = Math.max(2, Math.min(90, (dy < 0 ? Math.min(...pair.map((t) => t.y)) : Math.max(...pair.map((t) => t.y))) * 100 + dy)) + '%'; return e; });
      marks.replaceChildren(NS, ...S.taps.map((t, i) => { const s = mk('span', 'r10-spot' + (i === S.taps.length - 1 ? ' now' : '')); s.style.left = (t.x * 100) + '%'; s.style.top = (t.y * 100) + '%'; s.append(mk('i', 'r10-badge', String(i + 1))); return s; }), ...tags);
      say.textContent = S.taps.length < 4 ? ['Tap the backrest: its lower end.', 'Tap the backrest again, higher up.', 'Tap the bed\u2019s flat part.', 'Tap the bed\u2019s flat part again.'][S.taps.length] : K.WORDS.looking;
    }
    async function measure() {
      let res;
      try { res = await K.look('bed-incline', S.photo, { way: 'photo', taps: S.taps.slice(), level: S.roll === null ? 0 : Math.abs(S.roll) / 10, clinician: clin ? { bed_from: clin.from, bed_to: clin.to } : null }); } catch (e) { res = { view: [], tally: null, error: e }; } // I1: B's setup
      if (!st.alive) return;
      const t = res.tally;
      say.remove();
      if (!t || !Number.isInteger(t.angle_d10)) { body.append(K.card('Can\u2019t read this one', K.chip('amber', 'Can\u2019t read'), 'r8-warn', 'status'), fine(K.texts(res.view, ['tip', 'line'])[0] || (res.error ? K.said(res.error) : K.WORDS.failed)), K.acts(K.button('Retake', 'primary', () => photoWay()))); return; }
      result({ angle_d10: t.angle_d10, way: 'photo', zeroed: false, inside: insideOf(t.angle_d10) });
    }
    body.replaceChildren(ways(), stage, say, lvl, fine(L.blurred, 'r10-blurred'));
  }
  sensorWay();
}

// ==== row 278: the nebuliser =============================================================================================
function nebuliser(host, K, st) {
  const { mk, fine, L } = K, who = K.who, p = K.setup(), d = K.data(); // I1: Me keeps a kit too (PUT people/me)
  let refs = p && p.references ? p.references : { parts: [], mask: [] }; const sig = (part) => (Array.isArray(refs.parts) ? refs.parts : []).find((x) => x && x.part === part) || null;
  const S = { cur: null, photo: null, seen: {}, ticked: {}, joins: [false, false, false], at: 0, sigs: [], stream: null };
  const clear = () => { K.drop(S.photo); S.photo = null; wipe(host); };
  st.on(() => { if (S.cur) S.cur.stop(); if (S.stream) S.stream.stop(); clear(); });
  let f = null;
  const screen = (title) => { f = frame(host, K, { title, who: true, first: L.nurse }); return f.body; };
  const stepH = (n, word) => K.sub('Step ' + n + ' of 3 \u00b7 ' + word);
  const canSet = !!p; let setUp = canSet && NEB.every((x) => sig(x)); // I1: a kit set up now is reviewed now
  function setup() { // once for each kit: each part alone in the corners, its colours kept as numbers
    const body = screen('Nebuliser \u00b7 set up the kit'), part = NEB[S.at];
    if (S.cur) S.cur.stop();
    S.cur = K.shoot({ hint: 'Put the ' + PART_WORD[part] + ' alone inside the corners, on a plain surface.', head: f.h, corners: '', onPhoto: async (ph) => {
      try {
        const box = PART_BOX, b = await K.run('measure', ph, { setup: { mode: 'bands', box }, box }), m = await K.run('measure', ph, { setup: { mode: 'mean', box }, box });
        K.drop(ph);
        if (!b || !m || !Array.isArray(b.shares) || !m.lab) throw new Error('no');
        const share = Object.fromEntries(b.shares.map((s) => [s.band, s.share]));
        S.sigs.push({ part, shares: MEASURE_BANDS.map((x) => Math.round((share[x] || 0) * 1000) / 1000), lab: [m.lab.l, m.lab.a, m.lab.b].map((v) => Math.round(v * 10) / 10) });
      } catch (e) { K.drop(ph); setup(); body.append(fine(K.said(e))); return; }
      S.at += 1;
      if (S.at < NEB.length) { setup(); return; }
      try { await K.api('/v1/care/people/' + p.id, { method: 'PUT', body: { references: { parts: S.sigs, mask: refs.mask || [] } } }); await K.reload(); } catch (e) { body.replaceChildren(fine(K.said(e))); return; }
      refs = { parts: S.sigs.slice(), mask: refs.mask || [] }; setUp = true;
      S.at = 0; part1();
    } });
    body.replaceChildren(K.sub('Once for each kit \u00b7 part ' + (S.at + 1) + ' of 4'), S.cur.el,
      K.checks(NEB.map((x, i) => (i < S.at ? ['ok', '\u2713', PART_NAME[x], '', 'Set up'] : i === S.at ? ['', '\u203a', PART_NAME[x], 'Alone in the corners', 'Now'] : ['', '\u00b7', PART_NAME[x], '', 'Next']))),
      fine('Each part is kept as numbers: its colours. Never the photo.'));
  }
  function partsList() { return K.checks(NEB.map((x) => (S.seen[x] ? ['ok', '\u2713', PART_NAME[x].replace(' (or mouthpiece)', ''), '', 'Seen'] : S.ticked[x] ? ['ok', '\u2713', PART_NAME[x].replace(' (or mouthpiece)', ''), 'You ticked it', 'Ticked'] : S.seen[x] === false ? ['warn', '?', PART_NAME[x].replace(' (or mouthpiece)', ''), 'Just now', 'Not sure'] : ['', '\u00b7', PART_NAME[x].replace(' (or mouthpiece)', ''), '', 'Next']))); }
  function part1(notSure) { // step 1: each part shown alone, recognised by its colours, or ticked (his tick always wins)
    const body = screen('Nebuliser \u00b7 session check'), part = NEB.find((x) => S.seen[x] === undefined && !S.ticked[x]);
    if (S.cur) S.cur.stop();
    if (!setUp) { // no set-up to read (Care's record didn't load; "Me" keeps a kit too since I1): the parts are his ticks
      const list = mk('div', 'vlist');
      NEB.forEach((x) => list.append(K.tick('r10-p-' + x, PART_NAME[x], '', S.ticked[x], (on) => { S.ticked[x] = on; }).el));
      const fs = mk('fieldset', 'r9-fs'); fs.append(mk('legend', 'hp-h', 'Tick each part you checked'), list);
      body.replaceChildren(stepH(1, 'Parts'), fs, fine('The kit\u2019s set-up couldn\u2019t be read just now, so the parts are your ticks.'), K.acts(K.button('Next: the joins', 'primary', joins)));
      return;
    }
    if (notSure) {
      const c = K.card(PART_NAME[notSure].replace(' (or mouthpiece)', ''), K.chip('amber', 'Not sure'), 'r8-warn', 'status');
      c.append(shot(K, S.photo, 'Not sure this is the ' + PART_WORD[notSure] + '.', ' It doesn\u2019t match the ' + PART_WORD[notSure] + ' you set up. Show it alone on the plain surface, or tick it yourself.'),
        K.acts(K.button('Retake', 'primary', () => { delete S.seen[notSure]; clear(); part1(); }), K.button('Tick it: it\u2019s the ' + PART_WORD[notSure], '', () => { S.ticked[notSure] = true; delete S.seen[notSure]; clear(); part1(); })));
      body.replaceChildren(stepH(1, 'Parts'), c, K.sub('The parts'), partsList(), fine('A part counts as seen when its colours match the ones you set up. Your tick always wins.'));
      return;
    }
    if (!part) { joins(); return; }
    S.cur = K.shoot({ hint: 'Show ' + PART_NAME[part].toLowerCase().replace(' (or mouthpiece)', '') + ' alone inside the corners, on the plain surface.', head: f.h, corners: '', onPhoto: async (ph) => {
      clear(); S.photo = ph; body.replaceChildren(looking(K));
      let res;
      const base = { step: 'part', part, gate: d.mask_live ? 'live' : 'checklist', refs, ticks: { parts: NEB.filter((x) => S.ticked[x]), joins: 0 }, who, box: PART_BOX }; // I1: C's protocol, no person needed
      try { for (const mode of ['bands', 'mean']) res = await K.look('nebuliser', ph, Object.assign({ mode }, base), { tasks: ['measure'], fresh: mode === 'bands' && !Object.keys(S.seen).length }); } catch (e) { res = { view: [], tally: null, error: e }; }
      if (!st.alive) return;
      const items = K.of(res.view, 'checklist').flatMap((w) => (Array.isArray(w.items) ? w.items : [])), mine = items.find((i) => i && typeof i.text === 'string' && i.text.startsWith(PART_NAME[part]));
      S.seen[part] = !!(mine && mine.ok === true);
      if (S.seen[part]) { clear(); part1(); } else part1(part);
    } });
    body.replaceChildren(stepH(1, 'Parts'), S.cur.el, K.sub('The parts'), partsList(), fine('A part counts as seen when its colours match the ones you set up. Your tick always wins.'));
  }
  function joins() { // step 2: the joins are his ticks (a drawn kit, never a photo)
    clear();
    const body = screen('Nebuliser \u00b7 session check'), fg = mk('figure', 'r9-pic r10-kitpic'), svg = K.sv('svg', { viewBox: '0 0 320 200', role: 'img', 'aria-label': 'The kit drawn: the compressor, the tubing, the cup and the mask, the three joins numbered' });
    svg.append(K.sv('rect', { class: 'k-part', x: 20, y: 110, width: 110, height: 70, rx: 8 }), K.sv('path', { class: 'k-tube', d: 'M130 160 C 180 170, 220 170, 240 140' }),
      K.sv('rect', { class: 'k-part', x: 225, y: 90, width: 40, height: 50, rx: 6 }), K.sv('path', { class: 'k-part', d: 'M222 40 h46 l10 40 h-66 z' }));
    [[245, 86, 1], [245, 144, 2], [132, 160, 3]].forEach(([x, y, n]) => { svg.append(K.sv('circle', { class: 'k-join', cx: x, cy: y, r: 11 }), K.sv('text', { x, y: y + 4, 'text-anchor': 'middle' }, String(n))); });
    fg.append(svg, mk('figcaption', '', 'The joins \u00b7 drawn, not a photo'));
    const list = mk('div', 'vlist');
    [['1 \u00b7 The cup to the mask', 'Pushed fully together'], ['2 \u00b7 The tubing to the cup', 'At the bottom of the cup'], ['3 \u00b7 The tubing to the compressor', 'At the compressor\u2019s port']]
      .forEach(([t, s], i) => list.append(K.tick('r10-j' + (i + 1), t, s, S.joins[i], (on) => { S.joins[i] = on; }).el));
    const fs = mk('fieldset', 'r9-fs'); fs.append(mk('legend', 'hp-h', 'Tick each join you checked'), list);
    body.replaceChildren(stepH(2, 'Joins'), fg, fs, fine('Your ticks: the camera doesn\u2019t check the joins.'), K.acts(K.button('Next: the mask', 'primary', mask)));
  }
  const looks = () => (Array.isArray(refs.mask) ? refs.mask : []);
  function mask() { // step 3: live only when D10's gate passed (mask_live) and her own two looks were taken; else the checklist
    if (!d.mask_live || !p) { checklist(); return; }
    live(looks().length === 2 ? null : looks().some((x) => x.look === 'off') ? 'on' : 'off');
  }
  function checklist() {
    clear();
    const body = screen('Nebuliser \u00b7 the mask'), list = mk('div', 'vlist'), t = {}, fb = mk('p', 'bnote r10-fallback');
    fb.append(K.icon('wait', 1.8), mk('span', '', L.fallback));
    [['covers', 'The mask covers the nose and mouth'], ['below', 'It sits below the eyes'], ['strap', 'The strap holds it in place']].forEach(([k, w]) => list.append(K.tick('r10-c-' + k, w, '', false, (on) => { t[k] = on; }).el));
    const fs = mk('fieldset', 'r9-fs'); fs.append(mk('legend', 'hp-h', 'Tick what you see, in a mirror or on ' + (who === 'me' ? 'yourself' : K.nameOf(who))), list);
    body.replaceChildren(stepH(3, 'The mask'), fb, fs, K.acts(K.button('Done', 'primary', () => keepIt('checklist', 'checklist')), K.button('Back to the joins', '', joins)), fine('Kept as your ticks. The camera stays off for this step.'));
  }
  const MASK_TOP = Object.freeze({ covers: 0.42, low: 0.56, high: 0.29, not_sure: 0.43 }); // where the drawn mask sits, of the picture's height
  function view(state, pts) { // the live picture with the oval, its four bands and the face points pose gives (no face drawn)
    const stage = K.stageEl({}), svg = K.sv('svg', { class: 'r10-ovl', viewBox: '0 0 640 400', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
    stage.classList.add('r10-maskview');
    svg.append(K.sv('ellipse', { class: 'm-oval' + (state === 'fit' ? '' : ' fit'), cx: OVAL.cx * 640, cy: OVAL.cy * 400, rx: OVAL.rx * 640, ry: OVAL.ry * 400 }));
    BANDS.slice(1).forEach(([, top]) => { const y = (OVAL.cy - OVAL.ry + top * 2 * OVAL.ry) * 400; svg.append(K.sv('line', { class: 'm-band', x1: 222, x2: 418, y1: y, y2: y })); });
    const g = K.sv('g', {}), tags = mk('div', 'r10-marks'), top = MASK_TOP[state];
    if (top !== undefined) svg.append(K.sv('path', { class: 'm-mask' + (state === 'not_sure' ? ' faint' : ''), d: 'M272 ' + Math.round(top * 400) + 'c18-14 78-14 96 0l18 62c4 24-24 36-66 36s-70-12-66-36z' }));
    (pts || []).forEach(([x, y]) => g.append(K.sv('circle', { class: 'm-pt', cx: x * 640, cy: y * 400, r: 7 })));
    svg.append(g);
    BANDS.forEach(([t, top, bot]) => { const e = mk('em', 'r10-tag r10-free band', t); e.style.left = '1.6%'; e.style.top = ((OVAL.cy - OVAL.ry + (top + bot) * OVAL.ry) * 100).toFixed(1) + '%'; tags.append(e); });
    stage.append(svg, tags);
    return { stage, pts: g };
  }
  function live(taking) { // pose at 5 a second until the face fits the oval and stays still 1 s; then one frame, four bands
    clear();
    const body = screen('Nebuliser \u00b7 the mask'), v = view('fit'), status = mk('div', 'r10-live'), meterBox = mk('div', '');
    status.setAttribute('role', 'status');
    const say = (kind, word, line) => status.replaceChildren(K.chip(kind, word), mk('p', 'r9-say r10-say', line));
    const name = who === 'me' ? 'your' : K.nameOf(who) + '\u2019s';
    if (S.cur) S.cur.stop();
    S.cur = K.shoot({ hint: taking ? 'Look ' + (taking === 'off' ? '1 of 2: the mask off' : '2 of 2: the mask on, sitting right') + '. Taken once, kept as numbers.' : '', head: f.h, onPhoto: (ph) => K.drop(ph), takeWords: 'Start the camera', stage: v.stage });
    const fit = 'Fit ' + name + ' face inside the oval: the eyes in its upper part, the nose and mouth in the middle.';
    say('', 'Face not in the oval', fit);
    body.replaceChildren(stepH(3, 'The mask'), S.cur.el, status, meterBox, fine('The camera looks 5 times a second, on this phone only.'));
    let still = 0, lastNose = null, busy = false;
    const watch = setInterval(() => {
      const k = K.camera(), V = K.vision();
      if (!st.alive) { clearInterval(watch); return; }
      if (!k || !k.live() || !V || S.stream) return;
      S.cur.el.querySelector('.r9-ctl').hidden = true; S.cur.status.hidden = true;
      S.stream = V.stream('pose', { frame: () => (k.live() ? k.frame() : null), rate: 5, onError: () => { S.stream = null; } }, async (r) => {
        const pts = r && r.ok && Array.isArray(r.data && r.data.points) ? r.data.points : [];
        S.pts = [0, 2, 5, 9, 10].filter((i) => pts[i]).map((i) => [pts[i].x, pts[i].y]); // on screen only, for the result's drawing
        v.pts.replaceChildren(...[0, 2, 5, 9, 10].filter((i) => pts[i]).map((i) => K.sv('circle', { class: 'm-pt', cx: pts[i].x * 640, cy: pts[i].y * 400, r: 7 })));
        const inBand = (pt, a, b) => pt && pt.visibility >= 0.5 && ((pt.x - OVAL.cx) / OVAL.rx) ** 2 + ((pt.y - OVAL.cy) / OVAL.ry) ** 2 <= 1 && pt.y >= OVAL.cy - OVAL.ry + a * 2 * OVAL.ry && pt.y <= OVAL.cy - OVAL.ry + b * 2 * OVAL.ry;
        const ok = inBand(pts[2], 0.15, 0.45) && inBand(pts[5], 0.15, 0.45) && inBand(pts[0], 0.35, 0.75) && inBand(pts[9], 0.4, 0.8) && inBand(pts[10], 0.4, 0.8);
        const moved = lastNose && pts[0] ? Math.hypot(pts[0].x - lastNose.x, pts[0].y - lastNose.y) : 1;
        lastNose = pts[0] || null;
        if (!ok) { still = 0; v.stage.querySelector('.m-oval').classList.remove('fit'); say('', 'Face not in the oval', fit); meterBox.replaceChildren(); return; }
        v.stage.querySelector('.m-oval').classList.add('fit');
        still = moved < 0.02 ? still + 0.2 : 0;
        say('', 'Hold still', 'Hold still for a second.');
        meterBox.replaceChildren(meter(K, 'Still for 1 s', Math.min(1, still).toFixed(1), 1, Math.min(1, still).toFixed(1) + ' of 1 s'));
        if (still < 1 || busy) return;
        busy = true;
        const fr = k.frame(), ph = fr ? K.newPhoto(fr, fr.width, fr.height) : null;
        if (S.stream) { S.stream.stop(); S.stream = null; }
        S.cur.stop(); clearInterval(watch);
        if (ph) await (taking ? takeLook(ph, taking) : judge(ph));
      });
    }, 200);
    st.on(() => clearInterval(watch));
  }
  const bandBox = (i) => ({ x: OVAL.cx - OVAL.rx, y: OVAL.cy - OVAL.ry + BANDS[i][1] * 2 * OVAL.ry, w: 2 * OVAL.rx, h: (BANDS[i][2] - BANDS[i][1]) * 2 * OVAL.ry });
  async function takeLook(ph, which) { // her own "mask off" or "mask on, right" look: four bands' mean colours, numbers only
    try {
      const bands = [];
      for (let i = 0; i < 4; i += 1) { const m = await K.run('measure', ph, { setup: { mode: 'mean', box: bandBox(i) }, box: bandBox(i) }); if (!m || !m.lab) throw new Error('no'); bands.push([m.lab.l, m.lab.a, m.lab.b].map((x) => Math.round(x * 10) / 10)); }
      K.drop(ph);
      const mask = [...looks().filter((x) => x.look !== which), { look: which, bands }];
      await K.api('/v1/care/people/' + p.id, { method: 'PUT', body: { references: { parts: refs.parts || [], mask } } });
      refs.mask = mask;
    } catch (e) { K.drop(ph); host.append(fine(K.said(e))); return; }
    if (st.alive) live(looks().length === 2 ? null : 'on');
  }
  async function judge(ph) {
    S.photo = ph;
    let res = null;
    try { for (let i = 0; i < 4; i += 1) res = await K.look('nebuliser', ph, { step: 'mask', mode: 'mean', band: i, box: bandBox(i), looks: looks() }, { tasks: ['measure'], fresh: i === 0 }); } catch (e) { res = { view: [], tally: null, error: e }; }
    clear();
    if (!st.alive) return;
    const t = res && res.tally, m = t && MASK[t.mask] ? t.mask : 'not_sure', [cs, cw, line] = MASK[m], body = screen('Nebuliser \u00b7 the mask'), kind = m === 'covers' ? 'ok' : 'warn';
    const c = K.card(L.right, K.chip(cs, cw), kind === 'warn' ? 'r8-warn' : ''), v = mk('p', 'r10-verdict ' + kind);
    c.id = 'r10-mask';
    v.append(K.icon(kind === 'ok' ? 'check' : 'warn', 1.8), mk('span', '', line || L.mirror));
    const rows = { covers: [['ok', '\u2713', 'Eyes', 'Nearer \u201cmask off\u201d: clear', 'Clear'], ['ok', '\u2713', 'Nose and mouth', 'Nearer \u201cmask on, right\u201d', 'Covered']],
      low: [['ok', '\u2713', 'Eyes', 'Clear', 'Clear'], ['warn', '\u25c6', 'Nose and mouth', 'Nearer \u201cmask off\u201d', 'Not covered']],
      high: [['warn', '\u25c6', 'Eyes', 'Nearer \u201cmask on, right\u201d', 'Covered'], ['ok', '\u2713', 'Nose and mouth', '', 'Covered']],
      not_sure: [['', '?', 'Eyes', 'Between the two looks', 'Not sure'], ['', '?', 'Nose and mouth', 'Between the two looks', 'Not sure']] }[m];
    const ok = K.button('Confirm', 'primary', () => keepIt(m, 'live'));
    ok.setAttribute('aria-label', 'Confirm: ' + cw);
    c.append(v, K.checks(rows), K.acts(ok, K.button('Check again', '', () => live(null))), fine('Compared with ' + (who === 'me' ? 'your' : K.nameOf(who) + '\u2019s') + ' own \u201cmask on, right\u201d and \u201cmask off\u201d looks, taken once.'));
    body.replaceChildren(stepH(3, 'The mask'), view(m, S.pts).stage, c);
  }
  async function keepIt(maskWord, mode) {
    const seen = NEB.filter((x) => S.seen[x]).length, ticked = Math.min(4 - seen, NEB.filter((x) => S.ticked[x] && !S.seen[x]).length), joined = S.joins.filter(Boolean).length;
    const tally = { started_at: st.t0, ended_at: Math.max(st.t0, K.unix()), parts_seen: seen, parts_ticked: ticked, joins: joined, mask: maskWord, mode };
    clear();
    const body = screen('Nebuliser \u00b7 session check');
    try { await K.keep('nebuliser', who, tally); } catch (e) { body.replaceChildren(fine(K.said(e)), K.acts(K.button('Back to the joins', 'primary', joins))); return; }
    if (!st.alive) return;
    const [cs, cw] = MASK[maskWord] || ['', 'Checklist'], at = new Date().toTimeString().slice(0, 5);
    keptCard(K, body, 'Session check kept for ' + (who === 'me' ? 'you' : K.nameOf(who)) + ', ' + at + '.', [['ok', '\u2713', 'Parts', seen + ' seen; ' + ticked + ' you ticked', seen + ' + ' + ticked],
      ['ok', '\u2713', 'Joins', joined === 3 ? 'All three ticked' : joined + ' ticked', joined + ' of 3'], [cs === 'ok' || mode === 'checklist' ? 'ok' : 'warn', '\u2713', 'The mask', mode === 'live' ? 'Checked live' : 'Your ticks', cw]],
    [K.tiles([[seen, 'Parts seen'], [ticked, 'You ticked'], [joined + ' of 3', 'Joins']])], () => { Object.assign(S, { seen: {}, ticked: {}, joins: [false, false, false] }); st.t0 = K.unix(); part1(); });
  }
  if (canSet && !setUp) setup(); else part1();
}
