// src/jarvis/api/static/console-coach-kitchen-measure.js -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 4.6,
// 4.8; seam S11; the approved mockup measure-coaches.html on r9-mockups @ c2684ef): the Kitchen pane's second part,
// imported by console-coach-kitchen.js (E's split so no file passes 800 lines). A part of a PIXEL pane: it draws with the
// pane's kit K, may hand a photo to JarvisVision.still (K.look) or run `measure` once for a reference number (K.run: a
// level, a green area or a mean colour, numbers only, held in this page's memory while the coach is open), keeps
// NOTHING before Save and asks the server only through K.api.
//   mount(host, P, K) -> {stop()}   K.coach.id picks the coach:
//     fill      Fill level (row 250): his bottles (GET /v1/kitchen/products' containers); a one-time set-up (a photo
//               empty, a photo full: the lines `measure` finds in the corners' box; how much it holds and its name;
//               PUT /v1/kitchen/containers/{slot}); a reading in ml; his typed amount wins
//     ripeness  Ripeness (row 252): the fruit, an optional white-reference tap, the stage and the spots; colour only
//     trim      Trim yield (row 256): before and after on the same board; his two weights, when typed, beside it
//     browning  Browning (row 258): the first photo's colour (numbers, in memory), then each later photo's change
//     gasket    Door seal check (row 255): the guided paper test at four sides (console-coach-gasket.js, PURE), a dated
//               result per side and its trend; the optional paid look at one photo (D4, kind gasket)
// Words from the server are shown with textContent. ASCII source.
const FRUITS = Object.freeze([['banana', 'Banana'], ['mango', 'Mango'], ['tomato', 'Tomato'], ['papaya', 'Papaya'], ['guava', 'Guava']]);
const STAGES = Object.freeze([['unripe', 'Unripe'], ['ripe', 'Ripe'], ['very_ripe', 'Very ripe']]); // the registry's, kept
const STEPS = Object.freeze([['unripe', 'Unripe'], ['turning', 'Turning'], ['ripe', 'Ripe'], ['very_ripe', 'Very ripe'], ['past', 'Past ripe']]); // C's card
const STAGE_STEP = Object.freeze({ unripe: 1, ripe: 3, very_ripe: 4 });
const SIDES = Object.freeze([['top', 'Top'], ['bottom', 'Bottom'], ['hinge', 'Hinge side'], ['handle', 'Handle side']]);
const TENTHS = Object.freeze(Array.from({ length: 11 }, (_, i) => [String(i), String(i)]));
const SEAL = Object.freeze([['firm', 'Firm'], ['loose', 'Loose'], ['falls', 'Falls'], ['skipped', 'Skip']]);
const WORDS = Object.freeze({
  bottles: 'Your bottles', none: 'No bottle set up yet. Set one up once: a photo empty, a photo full and how much it holds.',
  setUp: 'Set up a bottle', read: 'Read it', setTitle: 'Set up a bottle', step: (n) => 'Step ' + n + ' of 3',
  empty: 'A photo of it empty', emptyWhy: 'Stand it by a plain wall, the whole bottle inside the corners.',
  fullStep: 'A photo of it full', fullWhy: 'Filled to the top, from the same spot.',
  holds: 'How much it holds', holdsWhy: 'Printed on the bottle or its label.', holdsMl: 'Holds (ml)', itsName: 'Its name',
  takeEmpty: 'Take the empty photo', takeFull: 'Take the full photo', saveBottle: 'Save this bottle', again: 'Start again',
  doneLine: (p) => 'Done. The line was found at ' + p + ' % of the box.', emptyDone: 'Done. It reads as empty.',
  sameSpot: 'Take each reading from the same spot: by the plain wall, at arm\u2019s length, the bottle upright.',
  fillHint: 'Stand the bottle where you set it up, the whole bottle inside the corners.',
  ofMl: (ml) => 'of ' + ml + ' ml', give: 'Looked at on this phone, against the two lines you set up.',
  typeMl: 'Or type the amount (ml): yours wins', fillKept: 'Kept: the bottle, the time and the amount. Never the photo.',
  cantFill: { why: 'No edges', lead: 'I can\u2019t read the level.', cause: 'The background is busy, or the bottle is not all in the photo.',
    tips: ['Stand it by the plain wall you used to set it up.', 'Fit the whole bottle, cap to base, inside the corners.', 'Hold the phone level with the middle of the bottle.'] },
  fruit: 'The fruit', whiteAsk: 'Tap something white in the photo (a plate or a sheet of paper) so the light is corrected, or skip.',
  skip: 'Skip', ripeHint: 'Put the fruit on a plain surface, inside the corners, in daylight if you can.',
  colourOnly: 'Colour only: taste may differ.', inDoubt: 'If in doubt, throw it out.',
  spots: 'Dark spots', stage: 'Step', seen: 'Seen',
  spotsWhy: 'Dark spots: the share of the skin that is dark or brown. Bruises, mould and cuts are not judged.',
  cantRipe: { why: 'Can\u2019t tell', lead: 'I can\u2019t judge this fruit\u2019s colour.', cause: 'The light is too dim or too yellow.',
    tips: ['Move to daylight or a white light.', 'Put a white plate or paper beside the fruit.', 'Fit only the fruit inside the corners.'] },
  before: 'Before', after: 'After', takeBefore: 'Take the before photo', takeAfter: 'Take the after photo',
  trimHint: 'Lay the bunch flat on the board, inside the corners.', trimAfterHint: 'Lay what you kept on the same board, from the same spot.',
  beforeG: 'Before (g), optional', afterG: 'After (g), optional', byWeight: (p) => 'By weight: kept ' + p + ' %.',
  trimFine: 'By leaf area in the two photos, on the same board. Weigh the bunch if you want grams.',
  cantTrim: { why: 'No greens', lead: 'I can\u2019t find the greens.', cause: 'The board is too busy, or the light is low.',
    tips: ['Use a plain board.', 'Spread the leaves out.', 'Take both photos from the same spot.'] },
  firstPhoto: 'The first photo, just after cutting', firstHint: 'Fit the cut sides inside the corners, in the same light each time.',
  firstKept: 'First photo read. Its colour is held as three numbers on this page until you leave Browning.',
  checkAgain: 'Check again', doneBtn: 'Done', since: (m) => Math.round(m) + ' min',
  brownFine: 'Scored from the colour of the cut sides against the first photo: 0 is fresh, 10 fully brown.',
  cantBrown: { why: 'Can\u2019t tell', lead: 'I can\u2019t read the cut sides.', cause: 'The light changed, or the fruit is not inside the corners.',
    tips: ['Use the same light as the first photo.', 'Fit the cut sides inside the corners.', 'Hold the phone at the same height.'] },
  sealLead: 'Close the door on a sheet of paper at each side, then pull it gently.', sealWhy: 'Firm: it holds. Loose: it slides out. Falls: it drops.',
  sealSave: 'Save the check', sealNotBuilt: 'The seal\u2019s rule isn\u2019t built yet, so nothing is kept.',
  technician: 'Two sides are loose: a technician should look at the door seal.', worse: (s) => 'Worse than before: ' + s + '.',
  sealPhoto: 'Take a photo of the seal', sealPhotoWhy: 'Optional: Claude can look at one photo of the rubber, if you ask.',
  noTears: 'JARVIS can\u2019t spot tears by itself; the paper test is the check.',
});
const nowS = () => Math.floor(Date.now() / 1000);
const pad = (n) => String(n).padStart(2, '0');
const hhmm = (d) => pad(d.getHours()) + ':' + pad(d.getMinutes());
const pct = (x) => Math.round(Math.max(0, Math.min(1, Number(x) || 0)) * 100);
const whole = (n) => Math.round(Math.max(0, Math.min(100, Number(n) || 0))); // I1: a tally's share is already a whole per cent (C's FillTally.level)

// ---- shared pieces -------------------------------------------------------------------------------------------------------
function status(K) { const p = K.mk('p', 'snote'); p.setAttribute('role', 'status'); return p; }
function seg(K, name, opts, sel, cls) {
  const box = K.mk('div', 'seg ' + (cls || 'r9-five')), inputs = [];
  box.setAttribute('role', 'radiogroup');
  box.setAttribute('aria-label', name);
  opts.forEach(([v, text], i) => {
    const inp = K.mk('input', 'opt-in'), lab = K.mk('label', 'seg-opt', text);
    inp.type = 'radio'; inp.name = 'r9-' + name.toLowerCase().replace(/\W+/g, '-'); inp.value = v;
    inp.id = inp.name + '-' + i + '-' + Math.random().toString(36).slice(2, 6);
    inp.checked = i === sel;
    lab.htmlFor = inp.id;
    inputs.push(inp);
    box.append(inp, lab);
  });
  return { el: box, value: () => (inputs.find((x) => x.checked) || inputs[0]).value, inputs };
}
function numField(K, label, value, min, max) {
  const l = K.mk('label', 'hp-field'), i = K.mk('input', 'minput');
  i.type = 'number'; i.min = String(min); i.max = String(max); i.step = 'any'; i.inputMode = 'decimal';
  if (value !== undefined && value !== null) i.value = String(value);
  l.append(K.mk('span', 'snote', label), i);
  return { el: l, input: i, value: () => { const v = Number(i.value); return i.value !== '' && Number.isFinite(v) && v >= min && v <= max ? v : null; } };
}
function textField(K, label, value, max) {
  const l = K.mk('label', 'hp-field'), i = K.mk('input', 'minput');
  i.type = 'text'; i.autocomplete = 'off'; i.maxLength = max; i.value = value || '';
  l.append(K.mk('span', 'snote', label), i);
  return { el: l, input: i };
}
function scale(K, list, at) { // the stages as a row of words, the one now marked (and said: aria-current)
  const ul = K.mk('ul', 'r9-scale' + (list.length === 11 ? ' r9-ten' : ''));
  list.forEach(([v, text]) => { const li = K.mk('li', '', text); if (v === at) li.setAttribute('aria-current', 'true'); ul.append(li); });
  return ul;
}
function ends(K) { const p = K.mk('p', 'r9-ends'); p.append(K.mk('span', '', 'Fresh cut'), K.mk('span', '', 'Fully brown')); return p; }
function steps(K, list) { // [{title, why, done, extra}]
  const ol = K.mk('ol', 'r9-steps');
  list.forEach((s) => { const li = K.mk('li', s.done ? 'done' : ''); li.append(K.mk('b', '', s.title), K.mk('small', '', s.why), ...(s.extra || [])); ol.append(li); });
  return ol;
}
function pic(K, photo, caption) { // a photo it looked at, small, with its caption (a canvas on this page only)
  const f = K.mk('figure', 'r9-pic');
  f.append(K.thumb(photo, 'r9-picc'), K.mk('figcaption', '', caption));
  return f;
}
// one photo, then fn(photo) (the shoot view takes the body until the photo is taken)
function photoStep(K, body, h, hint, fn, back) {
  const cur = K.shoot({ hint, head: h, onPhoto: (p) => { cur.stop(); fn(p); } });
  body.replaceChildren(cur.el, K.acts(K.button('Back to the steps', '', () => { cur.stop(); back(); })));
  return cur;
}
async function measureOf(K, photo, setup) { // `measure` once, for a number the next photo is compared with
  try { return await K.run('measure', photo, { setup, box: setup.box }); } catch (_) { return null; }
}
function frame(K, title) { // the coach's head, its promise and its body
  const h = K.head(title), body = K.mk('div', 'r9-body');
  return { h, body, nodes: [h.el, K.promise(K.WORDS.stays(K.where()), K.WORDS.staysWhy), body] };
}
function failCard(K, words, cause, photo, ways) {
  return K.cantRead(Object.assign({}, words, { cause: cause || words.cause, photo, acts: ways }));
}
function looking(K, body) { const p = status(K); p.textContent = K.WORDS.looking; body.replaceChildren(p); }
function kept(K, body, lines, again, extra) { // after Save: what was kept, in words; the photos are gone
  const c = K.card('Kept', 'Saved'), more = K.button('Another', 'primary', again);
  lines.filter(Boolean).forEach((t, i) => c.append(K.mk('p', i ? 'sfine' : 'r8-lead', t)));
  if (extra) c.append(...extra);
  c.append(K.acts(more, K.button(K.WORDS.back, '', K.back)));
  body.replaceChildren(c);
  more.focus();
}
function span(t, started) {
  return { started_at: Number.isInteger(t && t.started_at) ? t.started_at : started, ended_at: nowS() };
}

// ---- Fill level (row 250) --------------------------------------------------------------------------------------------------
function fill(host, K) {
  const F = { K, f: frame(K, K.coach.name), st: { containers: [], set: null, photos: [], started: nowS(), last: null } };
  host.replaceChildren(...F.f.nodes);
  fillHome(F);
  return Object.freeze({ stop() { fillForget(F); } });
}
function fillForget(F) { F.st.photos.forEach((p) => F.K.drop(p)); F.st.photos = []; }
async function fillHome(F) { // his bottles, or the set-up when he has none
  const { K, f, st } = F, setUp = () => fillSetUp(F), reading = (c) => fillReading(F, c);
  fillForget(F);
  looking(K, f.body);
  try { const v = await K.api('/v1/kitchen/products'); st.containers = Array.isArray(v && v.containers) ? v.containers : []; } catch (e) { f.body.replaceChildren(K.mk('p', 'snote', K.said(e))); return; }
  if (!st.containers.length) { setUp(); return; }
  const sec = K.mk('section', 'hp-sec');
  sec.append(K.mk('h3', 'hp-h', WORDS.bottles));
  st.containers.forEach((c) => {
    const row = K.mk('div', 'hp-row r8-sess'), txt = K.mk('div', 'hp-txt'), acts = K.mk('div', 'hp-acts'), b = K.button(WORDS.read, '', () => reading(c));
    b.setAttribute('aria-label', 'Read ' + String(c.name).slice(0, 40));
    txt.append(K.mk('b', '', String(c.name).slice(0, 40)), K.mk('small', '', Math.round(Number(c.ml) || 0) + ' ml'));
    acts.append(b);
    row.append(txt, acts);
    sec.append(row);
  });
  f.body.replaceChildren(sec, K.acts(K.button(WORDS.setUp, 'primary', setUp)), K.mk('p', 'sfine', WORDS.sameSpot));
}
function fillSetUp(F) { fillForget(F); F.st.set = { empty: null, full: null, ep: null, fp: null, ml: null, name: '' }; fillSetCard(F); }
function fillSetCard(F) { // the three steps: empty, full, how much it holds and its name
  const { K, f, st } = F, setCard = () => fillSetCard(F), setUp = () => fillSetUp(F), level = (p, which) => fillLevel(F, p, which);
  const s = st.set, n = s.empty === null ? 1 : s.full === null ? 2 : 3, c = K.card(WORDS.setTitle, WORDS.step(n));
  const ml = numField(K, WORDS.holdsMl, s.ml, 10, 5000), name = textField(K, WORDS.itsName, s.name, 40), two = K.mk('div', 'r9-two'), say = status(K);
  two.append(ml.el, name.el);
  if (s.ep || s.fp) { const pair = K.mk('div', 'r9-pair'); if (s.ep) pair.append(pic(K, s.ep, 'Empty')); if (s.fp) pair.append(pic(K, s.fp, 'Full')); c.append(pair); }
  const take = (which) => K.button(which === 'empty' ? WORDS.takeEmpty : WORDS.takeFull, 'primary', () => photoStep(K, f.body, f.h, WORDS.emptyWhy, (p) => level(p, which), setCard));
  c.append(steps(K, [
    { title: WORDS.empty, why: s.empty !== null ? (s.empty === 0 ? WORDS.emptyDone : WORDS.doneLine(pct(s.empty))) : WORDS.emptyWhy, done: s.empty !== null, extra: n === 1 ? [K.acts(take('empty'))] : [] },
    { title: WORDS.fullStep, why: s.full !== null ? WORDS.doneLine(pct(s.full)) : WORDS.fullWhy, done: s.full !== null, extra: n === 2 ? [K.acts(take('full'))] : [] },
    { title: WORDS.holds, why: WORDS.holdsWhy, done: false, extra: n === 3 ? [two] : [] }]));
  const save = K.button(WORDS.saveBottle, 'primary', () => fillSave(F, ml, name, say, save));
  save.disabled = n !== 3;
  c.append(K.acts(save, K.button(WORDS.again, '', setUp)), K.mk('p', 'sfine', WORDS.sameSpot), say);
  f.body.replaceChildren(c);
}
async function fillLevel(F, p, which) { // a set-up photo's line (C: an empty bottle shows none: its bottom)
  const { K, f, st } = F, setCard = () => fillSetCard(F), setUp = () => fillSetUp(F), level = (q, w) => fillLevel(F, q, w);
  st.photos.push(p);
  looking(K, f.body);
  const d = await measureOf(K, p, { mode: 'level', box: K.BOX });
  const sure = !!d && Number.isFinite(d.level) && Number(d.sure) >= 0.5;
  if (which === 'empty' && !sure) { st.set = Object.assign({}, st.set, { empty: 0, ep: p }); setCard(); return; } // C: an empty bottle shows no line: its bottom
  if (!sure) {
    f.body.replaceChildren(failCard(K, WORDS.cantFill, '', p, [K.button(K.WORDS.retake, 'primary', () => photoStep(K, f.body, f.h, WORDS.emptyWhy, (q) => level(q, which), setCard)), K.button(WORDS.again, '', setUp)]));
    return;
  }
  st.set = Object.assign({}, st.set, which === 'empty' ? { empty: d.level, ep: p } : { full: d.level, fp: p });
  setCard();
}
async function fillSave(F, ml, name, say, btn) { // PUT /v1/kitchen/containers/{slot}: a size, a box and two lines
  const { K, f, st } = F, home = () => fillHome(F), forget = () => fillForget(F);
  const s = st.set, size = ml.value(), words = name.input.value.trim();
  if (size === null || !words) { say.textContent = 'Type how much it holds (10 to 5,000 ml) and its name.'; return; }
  const used = new Set(st.containers.map((c) => c.slot)), slot = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].find((x) => !used.has(x));
  if (!slot) { say.textContent = 'Ten bottles are set up already. Remove one in Privacy first.'; return; }
  btn.disabled = true;
  try {
    await K.api('/v1/kitchen/containers/' + slot, { method: 'PUT', body: { name: words.slice(0, 40), ml: size, box: K.BOX, empty: s.empty, full: s.full } });
    forget();
    kept(K, f.body, ['Kept: ' + words.slice(0, 40) + ', ' + size + ' ml.', 'Only its size and the two lines are kept, never the photos.'], home);
  } catch (e) { say.textContent = K.said(e); btn.disabled = false; }
}
function fillReading(F, c) { // a reading of one bottle: the photo, the look, then the card or "I can't read the level"
  const { K, f, st } = F, home = () => fillHome(F), setUp = () => fillSetUp(F), reading = (x) => fillReading(F, x), readCard = (x, r, q) => fillReadCard(F, x, r, q);
  photoStep(K, f.body, f.h, WORDS.fillHint, async (p) => {
    st.photos.push(p);
    looking(K, f.body);
    let res = null;
    const setup = { mode: 'level', box: c.box || K.BOX, container: { slot: c.slot, ml: c.ml, empty: c.empty, full: c.full } };
    if (st.last && st.last.slot === c.slot) setup.last = { ml: st.last.ml };
    try { res = await K.look('fill', p, setup); } catch (e) { res = { view: [], tally: null, error: e }; }
    if (res.tally && res.tally.refused !== true) { readCard(c, res, p); return; } // a refused reading is never kept
    const cause = K.firstText(res.view, ['tip', 'paused', 'line']) || (res.error ? K.said(res.error) : '');
    f.body.replaceChildren(failCard(K, WORDS.cantFill, cause, p, [K.button(K.WORDS.retake, 'primary', () => reading(c)), K.button(WORDS.again, '', setUp)]));
  }, home);
}
// I1 (C's note 4, row 250): the drink since his last reading of this bottle, on his tick, into R8's water log with Undo
const GLASS_ML = 250, GLASSES_MAX = 8, UNDO_ID = /^wu_[0-9a-f]{12}$/; // C's glass: R8's water count counts glasses
function glassesSince(st, slot, ml) {
  return st.last && st.last.slot === slot ? Math.min(GLASSES_MAX, Math.max(0, Math.round((st.last.ml - ml) / GLASS_ML))) : 0;
}
const glassWords = (n) => n + (n === 1 ? ' glass' : ' glasses');
async function addGlasses(K, n) { // POST /v1/kitchen/water once a glass: {ids (for Undo), error}
  const ids = [];
  try {
    for (let i = 0; i < n; i += 1) { const v = await K.api('/v1/kitchen/water', { method: 'POST' }); if (v && UNDO_ID.test(String(v.undo))) ids.push(v.undo); }
    return { ids, error: null };
  } catch (e) { return { ids, error: e }; }
}
function undoGlasses(K, ids) { // the glasses just added, taken off again (once, within ten minutes)
  const say = status(K), b = K.button('Undo', '', async () => {
    b.disabled = true;
    try { for (const id of ids) await K.api('/v1/kitchen/water/' + id, { method: 'DELETE' }); say.textContent = 'Taken off your water count again.'; } catch (e) { say.textContent = K.said(e); }
  });
  b.setAttribute('aria-label', 'Undo: take the ' + glassWords(ids.length) + ' off your water count');
  return [K.acts(b), say];
}
function waterTick(K, st, c, typed, ml) { // "Add about n glasses to my water count": shown only when there is a drink since
  const row = K.mk('label', 'hp-field r9-water'), box = K.mk('input', ''), words = K.mk('span', 'snote');
  box.type = 'checkbox';
  const paint = () => { const n = glassesSince(st, c.slot, typed.value() === null ? ml : typed.value()); words.textContent = 'Add about ' + glassWords(n) + ' to my water count'; row.hidden = n < 1; };
  row.append(box, words);
  typed.input.addEventListener('input', paint);
  paint();
  return { el: row, on: () => box.checked && !row.hidden };
}
function fillReadCard(F, c, res, p) {
  const { K, f, st } = F, forget = () => fillForget(F), reading = (x) => fillReading(F, x);
  const t = res.tally, ml = Math.round(Number(t.ml) || 0), size = Math.round(Number(c.ml) || 0), card = K.card('Fill level', String(c.name).slice(0, 30));
  const read = K.mk('div', 'r9-read'), right = K.mk('div', ''), typed = numField(K, WORDS.typeMl, null, 0, size || 5000), say = status(K);
  right.append(K.big('About', ml, 'ml'), K.mk('p', 'sfine', WORDS.ofMl(size)), K.meter(whole(t.level), 'Left'), K.mk('p', 'sfine', WORDS.give));
  read.append(pic(K, p, 'Looked at'), right);
  const water = waterTick(K, st, c, typed, ml);
  let added = null; // the glasses are added once, even if keeping the reading has to be tried again
  card.append(read, K.tiles([[whole(t.level) + ' %', 'Left'], [Math.max(0, size - ml) + ' ml', 'Gone'], [hhmm(new Date()), 'Seen']]), typed.el, water.el);
  const save = K.button('Save', 'primary', async () => {
    const mine = typed.value(), amount = mine === null ? Number(t.ml) || 0 : mine;
    save.disabled = true;
    if (!added) added = water.on() ? await addGlasses(K, glassesSince(st, c.slot, amount)) : { ids: [], error: null }; // his tick only
    const tally = Object.assign({}, t, { container: c.slot, ml: amount, level: mine === null ? whole(t.level) : whole((100 * mine) / (size || 1)), corrected: mine !== null, logged: added.ids.length > 0, refused: false }, span(t, st.started));
    const told = added.ids.length ? 'Added ' + glassWords(added.ids.length) + ' to your water count.' : added.error ? K.said(added.error) : '';
    try { await K.keep('fill', tally); st.last = { slot: c.slot, ml: tally.ml }; forget(); kept(K, f.body, ['Kept: about ' + Math.round(tally.ml) + ' ml in ' + String(c.name).slice(0, 30) + '.', WORDS.fillKept, told], () => reading(c), added.ids.length ? undoGlasses(K, added.ids) : null); } catch (e) { say.textContent = K.said(e); save.disabled = false; }
  });
  card.append(K.acts(save, K.button(K.WORDS.retake, '', () => reading(c))), say);
  f.body.replaceChildren(card);
}

// ---- Ripeness (row 252) ----------------------------------------------------------------------------------------------------
function tapCanvas(photo) { // the photo, whole, to tap a white spot on (this page only)
  const c = document.createElement('canvas'), s = Math.min(1, 720 / Math.max(photo.width, 1));
  c.width = Math.max(1, Math.round(photo.width * s)); c.height = Math.max(1, Math.round(photo.height * s));
  c.className = 'r9-tapc';
  const g = c.getContext('2d');
  if (g) g.drawImage(photo, 0, 0, c.width, c.height);
  return c;
}
function ripeness(host, K) {
  const f = frame(K, K.coach.name), fruit = seg(K, WORDS.fruit, FRUITS, 0), st = { photo: null, started: nowS() };
  host.replaceChildren(...f.nodes);
  const forget = () => { K.drop(st.photo); st.photo = null; };
  function shootIt() {
    forget();
    const box = K.mk('div', 'r9-fruit');
    box.append(K.mk('h3', 'hp-h', WORDS.fruit), fruit.el);
    const cur = K.shoot({ hint: WORDS.ripeHint, head: f.h, onPhoto: (p) => { cur.stop(); st.photo = p; white(p); } });
    f.body.replaceChildren(box, cur.el);
  }
  function white(p) {
    const c = tapCanvas(p);
    c.setAttribute('role', 'img');
    c.setAttribute('aria-label', 'The photo: tap something white');
    c.addEventListener('click', (ev) => {
      const r = c.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height;
      const at = (v) => Math.max(0, Math.min(0.94, v - 0.03));
      K.drop(c);
      run(p, { x: at(x), y: at(y), w: 0.06, h: 0.06 });
    });
    f.body.replaceChildren(K.mk('p', 'r8-lead', WORDS.whiteAsk), c, K.acts(K.button(WORDS.skip, '', () => { K.drop(c); run(p, null); })));
  }
  async function run(p, whiteBox) {
    looking(K, f.body);
    const setup = { mode: 'bands', fruit: fruit.value(), box: K.BOX };
    if (whiteBox) setup.white_box = whiteBox;
    let res = null;
    try { res = await K.look('ripeness', p, setup); } catch (e) { res = { view: [], tally: null, error: e }; }
    if (!res.tally) {
      const cause = K.firstText(res.view, ['tip', 'paused']) || K.firstText(res.view, ['line']) || (res.error ? K.said(res.error) : '');
      f.body.replaceChildren(failCard(K, WORDS.cantRipe, cause, p, [K.button(K.WORDS.retake, 'primary', shootIt)]));
      return;
    }
    ripeCard(K, f, st, res, p, !!whiteBox, shootIt);
  }
  shootIt();
  return Object.freeze({ stop() { forget(); } });
}
function ripeCard(K, f, st, res, p, whiteRef, shootIt) { // C's five steps on the card (the registry keeps three stages); dark spots only
  const t = res.tally, big = K.of(res.view, 'big')[0], n = big && Number.isInteger(big.n) && big.n >= 1 && big.n <= 5 ? big.n : STAGE_STEP[t.stage] || 0;
  const name = n ? STEPS[n - 1][1] : 'Not sure', say = status(K);
  const c = K.card('Ripeness', name);
  c.append(pic(K, p, 'Looked at on this ' + K.where()), K.mk('p', 'r8-lead', K.firstText(res.view, ['line']) || name), scale(K, STEPS, n ? STEPS[n - 1][0] : ''),
    K.tiles([[Math.round(Number(t.spots) || 0) + ' %', WORDS.spots], [n + ' of 5', WORDS.stage], [hhmm(new Date()), WORDS.seen]]),
    K.mk('p', 'sfine', WORDS.spotsWhy), K.mk('p', 'sfine', WORDS.colourOnly + ' ' + WORDS.inDoubt));
  const save = K.button('Save', 'primary', async () => {
    save.disabled = true;
    try { await K.keep('ripeness', Object.assign({}, t, { white_ref: whiteRef }, span(t, st.started))); K.drop(st.photo); st.photo = null; kept(K, f.body, ['Kept: ' + name.toLowerCase() + ', ' + Math.round(Number(t.spots) || 0) + ' % spots.', WORDS.colourOnly], shootIt); } catch (e) { say.textContent = K.said(e); save.disabled = false; }
  });
  c.append(K.acts(save, K.button(K.WORDS.retake, '', shootIt)), say);
  f.body.replaceChildren(c);
}

// ---- Trim yield (row 256) --------------------------------------------------------------------------------------------------
function trim(host, K) {
  const f = frame(K, K.coach.name), st = { before: null, bp: null, ap: null, started: nowS() };
  host.replaceChildren(...f.nodes);
  const forget = () => { K.drop(st.bp); K.drop(st.ap); st.bp = null; st.ap = null; };
  function stepsCard() {
    const c = K.card('Trim yield', st.before === null ? 'Before' : 'After');
    if (st.bp) { const pair = K.mk('div', 'r9-pair'); pair.append(pic(K, st.bp, WORDS.before)); c.append(pair); }
    const take = st.before === null
      ? K.button(WORDS.takeBefore, 'primary', () => photoStep(K, f.body, f.h, WORDS.trimHint, before, stepsCard))
      : K.button(WORDS.takeAfter, 'primary', () => photoStep(K, f.body, f.h, WORDS.trimAfterHint, after, stepsCard));
    c.append(steps(K, [{ title: WORDS.before, why: st.before === null ? WORDS.trimHint : 'Done.', done: st.before !== null },
      { title: WORDS.after, why: WORDS.trimAfterHint, done: false }]), K.acts(take), K.mk('p', 'sfine', WORDS.trimFine));
    f.body.replaceChildren(c);
  }
  async function before(p) {
    looking(K, f.body);
    let res = null;
    try { res = await K.look('trim', p, { mode: 'area', box: K.BOX, step: 'before' }); } catch (e) { res = { view: [], tally: null, error: e }; }
    const bad = K.of(res.view, 'tip').length && !K.of(res.view, 'big').length && !K.of(res.view, 'line').some((w) => /before/i.test(String(w.text)));
    if (res.error || bad) { f.body.replaceChildren(failCard(K, WORDS.cantTrim, K.firstText(res.view, ['tip', 'line']) || (res.error ? K.said(res.error) : ''), p, [K.button(K.WORDS.retake, 'primary', () => { K.drop(p); stepsCard(); })])); return; }
    st.before = true; st.bp = p;
    stepsCard();
  }
  async function after(p) {
    looking(K, f.body);
    st.ap = p;
    let res = null;
    try { res = await K.look('trim', p, { mode: 'area', box: K.BOX, step: 'after' }, { fresh: false }); } catch (e) { res = { view: [], tally: null, error: e }; }
    if (!res.tally) {
      const cause = K.firstText(res.view, ['tip', 'paused', 'line']) || (res.error ? K.said(res.error) : '');
      f.body.replaceChildren(failCard(K, WORDS.cantTrim, cause, p, [K.button(K.WORDS.retake, 'primary', () => photoStep(K, f.body, f.h, WORDS.trimAfterHint, after, stepsCard))]));
      return;
    }
    trimCard(K, f, st, res, forget, stepsCard);
  }
  stepsCard();
  return Object.freeze({ stop() { forget(); } });
}
function trimCard(K, f, st, res, forget, stepsCard) {
  const t = res.tally, keptPct = Math.round(Number(t.kept) || 0), c = K.card('Trim yield', 'Kept ' + keptPct + ' %'), pair = K.mk('div', 'r9-pair');
  const bg = numField(K, WORDS.beforeG, null, 1, 5000), ag = numField(K, WORDS.afterG, null, 0, 5000), two = K.mk('div', 'r9-two'), w = K.mk('p', 'sfine'), say = status(K);
  pair.append(pic(K, st.bp, WORDS.before), pic(K, st.ap, WORDS.after));
  two.append(bg.el, ag.el);
  const weigh = () => { const b = bg.value(), a = ag.value(); w.textContent = b && a !== null && a <= b ? WORDS.byWeight(Math.round((a / b) * 100)) : ''; };
  [bg, ag].forEach((x) => x.input.addEventListener('input', weigh));
  c.append(pair, K.mk('p', 'r8-lead', K.firstText(res.view, ['line']) || 'Kept ' + keptPct + ' % of the bunch.'), K.meter(keptPct, 'Kept'),
    K.tiles([[keptPct + ' %', 'Kept'], [Math.max(0, 100 - keptPct) + ' %', 'Trimmed']]), two, w, K.mk('p', 'sfine', WORDS.trimFine));
  const save = K.button('Save', 'primary', async () => {
    save.disabled = true;
    const tally = Object.assign({}, t, { before_g: bg.value(), after_g: ag.value() }, span(t, st.started));
    try { await K.keep('trim', tally); forget(); st.before = null; kept(K, f.body, ['Kept: ' + keptPct + ' % of the bunch.', w.textContent], stepsCard); } catch (e) { say.textContent = K.said(e); save.disabled = false; }
  });
  c.append(K.acts(save, K.button(K.WORDS.retake, '', () => { forget(); st.before = null; stepsCard(); })), say);
  f.body.replaceChildren(c);
}

// ---- Browning (row 258) ----------------------------------------------------------------------------------------------------
function browning(host, K) {
  const f = frame(K, K.coach.name), st = { first: null, at: 0, checks: [], started: nowS() };
  host.replaceChildren(...f.nodes);
  function intro() {
    const c = K.card('Browning', 'First photo');
    c.append(steps(K, [{ title: WORDS.firstPhoto, why: WORDS.firstHint, done: false }]),
      K.acts(K.button(K.WORDS.take, 'primary', () => photoStep(K, f.body, f.h, WORDS.firstHint, first, intro))), K.mk('p', 'sfine', WORDS.brownFine));
    f.body.replaceChildren(c);
  }
  async function first(p) {
    looking(K, f.body);
    let res = null;
    try { res = await K.look('browning', p, { mode: 'mean', box: K.BOX }); } catch (e) { res = { view: [], tally: null, error: e }; }
    K.drop(p);
    if (res.error || !K.of(res.view, 'big').length) { f.body.replaceChildren(failCard(K, WORDS.cantBrown, K.firstText(res.view, ['tip', 'line']) || (res.error ? K.said(res.error) : ''), null, [K.button(K.WORDS.retake, 'primary', intro)])); return; }
    st.first = true;
    st.at = nowS();
    st.checks = [{ at: new Date(), score: 0 }];
    const c = K.card('Browning', 'Cut at ' + hhmm(new Date()));
    c.append(K.mk('p', 'r8-lead', WORDS.firstKept), K.acts(K.button(WORDS.checkAgain, 'primary', again), K.button(WORDS.doneBtn, '', K.back)));
    f.body.replaceChildren(c);
  }
  function again() { photoStep(K, f.body, f.h, WORDS.firstHint, check, intro); }
  async function check(p) {
    looking(K, f.body);
    let res = null;
    try { res = await K.look('browning', p, { mode: 'mean', box: K.BOX }, { fresh: false }); } catch (e) { res = { view: [], tally: null, error: e }; }
    if (!res.tally) {
      const cause = K.firstText(res.view, ['tip', 'paused', 'line']) || (res.error ? K.said(res.error) : '');
      f.body.replaceChildren(failCard(K, WORDS.cantBrown, cause, p, [K.button(K.WORDS.retake, 'primary', again)]));
      return;
    }
    brownCard(K, f, st, res, p, again);
  }
  intro();
  return Object.freeze({ stop() { st.first = null; } });
}
function brownCard(K, f, st, res, p, again) {
  const t = res.tally, score = Math.round((Number(t.score) || 0) / 10), mins = Number(t.minutes) || 0, c = K.card('Browning', score + ' of 10'), say = status(K);
  st.checks = st.checks.concat([{ at: new Date(), score }]).slice(-12);
  const list = K.mk('ul', 'r8-progs');
  st.checks.forEach((x, i) => { const li = K.mk('li', ''); li.append(K.mk('span', '', hhmm(x.at) + (i ? '' : ' \u00b7 cut, first photo')), K.mk('em', '', x.score + ' of 10')); list.append(li); });
  c.append(pic(K, p, 'Looked at on this ' + K.where()), K.mk('p', 'r8-lead', K.firstText(res.view, ['line']) || 'Browning ' + score + ' of 10'), scale(K, TENTHS, String(score)),
    ends(K), K.tiles([[score + ' / 10', 'Score'], [WORDS.since(mins), 'Since cut'], [hhmm(new Date()), 'Seen']]), K.mk('h4', 'hp-h r8-sub-h', 'Since it was cut'), list, K.mk('p', 'sfine', WORDS.brownFine));
  const save = K.button('Save', 'primary', async () => {
    save.disabled = true;
    try { await K.keep('browning', Object.assign({}, t, span(t, st.started))); K.drop(p); kept(K, f.body, ['Kept: browning ' + score + ' of 100, ' + WORDS.since(mins) + ' after cutting.'], again); } catch (e) { say.textContent = K.said(e); save.disabled = false; }
  });
  c.append(K.acts(save, K.button(WORDS.checkAgain, '', () => { K.drop(p); again(); })), say);
  f.body.replaceChildren(c);
}

// ---- Door seal check (row 255): the guided paper test --------------------------------------------------------------------
function gasket(host, K) {
  const f = frame(K, K.coach.name), st = { rule: null, history: [], photo: null, asked: false, started: nowS() };
  host.replaceChildren(f.h.el, K.promise('A guided check.', 'You test each side with a sheet of paper; only your four answers and the date are kept.'), f.body);
  const forget = () => { K.drop(st.photo); st.photo = null; };
  async function load() {
    looking(K, f.body);
    try { st.rule = await K.gasket(); } catch (_) { st.rule = null; }
    try { const v = await K.api('/v1/coach/results?days=365'); st.history = (Array.isArray(v && v.results) ? v.results : []).filter((r) => r && r.use === 'gasket' && r.tally).reverse(); } catch (_) { st.history = []; }
    card();
  }
  function card() {
    const c = K.card('Door seal check', new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })), say = status(K), picks = {};
    c.append(K.mk('p', 'r8-lead', WORDS.sealLead), K.mk('p', 'sfine', WORDS.sealWhy));
    SIDES.forEach(([side, name]) => { const s = seg(K, name, SEAL, -1, 'r9-four'), row = K.mk('div', 'r9-side'); row.append(K.mk('h4', 'hp-h r8-sub-h', name), s.el); picks[side] = s; c.append(row); });
    const save = K.button(WORDS.sealSave, 'primary', () => saveSeal(picks, say, save));
    c.append(K.acts(save), say, K.mk('p', 'sfine', WORDS.noTears));
    f.body.replaceChildren(c, ...sealHistory(K, st), photoBox());
  }
  function photoBox() {
    const sec = K.mk('section', 'hp-sec r9-sealpic'), go = K.button(WORDS.sealPhoto, '', () => photoStep(K, f.body, f.h, 'Fit the rubber seal inside the corners.', (p) => { forget(); st.photo = p; card(); }, card));
    sec.append(K.mk('p', 'sfine', WORDS.sealPhotoWhy));
    if (st.photo) sec.append(K.shot(st.photo, 'The seal\u2019s photo.', ' It stays here unless you ask Claude.'), K.paid('gasket', () => st.photo, (got) => { st.asked = true; sec.append(K.mk('p', 'snote', got.words || got.names.join(', '))); }));
    else sec.append(K.acts(go));
    return sec;
  }
  async function saveSeal(picks, say, btn) {
    const sides = {};
    for (const [s] of SIDES) { const v = picks[s].inputs.find((x) => x.checked); if (!v) { say.textContent = 'Pick firm, loose, falls or skip for every side.'; return; } sides[s] = v.value; }
    const r = st.rule && typeof st.rule.result === 'function' ? st.rule.result(sides) : null;
    if (!r) { say.textContent = WORDS.sealNotBuilt; return; }
    btn.disabled = true;
    try {
      await K.keep('gasket', Object.assign({}, r, { asked: st.asked }, span(null, st.started)));
      forget();
      kept(K, f.body, ['Kept: ' + SIDES.map(([s, n]) => n + ' ' + r[s]).join(', ') + '.', r.technician ? WORDS.technician : ''], load);
    } catch (e) { say.textContent = K.said(e); btn.disabled = false; }
  }
  load();
  return Object.freeze({ stop() { forget(); } });
}
function sealHistory(K, st) {
  if (!st.history.length) return [];
  const sec = K.mk('section', 'hp-sec'), list = K.mk('ul', 'r8-progs');
  sec.append(K.mk('h3', 'hp-h', 'Earlier checks'));
  st.history.slice(-6).forEach((r) => { const li = K.mk('li', ''), t = r.tally; li.append(K.mk('span', '', String(r.kept_at || '').slice(0, 10)), K.mk('em', '', SIDES.map(([s]) => t[s] || '-').join(' \u00b7 '))); list.append(li); });
  sec.append(list);
  const tr = st.rule && typeof st.rule.trend === 'function' ? st.rule.trend(st.history.map((r) => r.tally)) : null;
  if (tr && Array.isArray(tr.worse) && tr.worse.length) sec.append(K.mk('p', 'snote', WORDS.worse(tr.worse.join(', '))));
  return [sec];
}

// ---- the part ------------------------------------------------------------------------------------------------------------
const COACH = Object.freeze({ fill, ripeness, trim, browning, gasket });
export function mount(host, P, K) {
  const fn = K && K.coach ? COACH[K.coach.id] : null;
  if (!host || !fn) return Object.freeze({ stop() {} });
  return fn(host, K);
}
export { FRUITS, STAGES, SIDES, SEAL };
