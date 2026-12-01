// src/jarvis/api/static/console-coach-kitchen-meal.js -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 4.4,
// 4.5, 4.7, 4.8; seam S11; the approved mockups camera-kitchen.html, meals-plate.html, pantry-photo.html): the Kitchen
// pane's first part, imported by console-coach-kitchen.js (E's split so no file passes 800 lines). A part of a PIXEL
// pane: it draws with the pane's kit K (K.flow: the photo, JarvisVision.still, "Can't read it"), keeps NOTHING before
// Confirm and asks the server only through K.api.
//   mount(host, P, K) -> {stop()}   K.coach.id picks the coach:
//     dish     Log a meal (row 241): the top 5 from his own meals (the use case's checklist), or "Name this dish"; the
//              portion; Confirm keeps the meal (POST /v1/kitchen/meals), teaches the photo's fingerprint to its dish (PUT
//              /v1/kitchen/dishes: 1,280 numbers, never the photo) and keeps the tally; Correct (type it), Retake; "Ask
//              Claude about this dish" after its price card (D4): its names are suggestions he picks
//     plate    Plate check (row 245): his plate's five food groups as sliders beside ICMR-NIN's guide (the source named)
//     label    Scan a label (row 242): the fields read, each fixed by one tap and typing; Confirm keeps the product
//     fridge   Fridge or pantry photo (row 175): what was seen, read or found by barcode, to tick; receipts' lines too
//     basket   Basket mix (row 251): the food-group mix; his ticks and group changes win
//     jar      What's in this jar? (row 253): a live look that says the label's words aloud; a big Stop; keeps nothing
// Pure helpers (exported, tested in Node): slotOf, rebalance, dishTally, keyOf, labelBody, sharesOf; plateCard (Helpers ->
// Kitchen draws the same plate). Words from a packet, a jar or the server are shown with textContent. ASCII source.
export const PORTIONS = Object.freeze([['Half', 0.5], ['Usual', 1], ['Large', 1.5], ['Double', 2]]);
export const SLOTS = Object.freeze([['breakfast', 'Breakfast'], ['lunch', 'Lunch'], ['snack', 'Snack'], ['dinner', 'Dinner']]);
const SHORT = Object.freeze({ veg_fruit: 'Veg, fruit', cereals: 'Cereals', pulses_meat: 'Pulses, meat', milk_curd: 'Milk, curd', fats: 'Fats, oils' }); // the basket's menu
export const GROUPS = Object.freeze([['veg_fruit', 'Vegetables and fruit', 'veg'], ['cereals', 'Cereals and millets', 'cer'],
  ['pulses_meat', 'Pulses, egg, meat, fish', 'pro'], ['milk_curd', 'Milk and curd', 'dai'], ['fats', 'Nuts, seeds, fats, oils', 'fat']]);
const LABEL_UNITS = Object.freeze({ energy: 'kcal', protein: 'g', carbohydrate: 'g', sugars: 'g', added_sugars: 'g', fat: 'g', saturated: 'g',
  trans: 'g', sodium: 'mg', cholesterol: 'mg' }); // B's row ids; a product's keys are built from them
export function keyOf(row) { return Object.prototype.hasOwnProperty.call(LABEL_UNITS, row) ? row + '_' + LABEL_UNITS[row] : ''; }
const USDA = 'US reference values (USDA FoodData Central); Indian recipes differ.';
const WORDS = Object.freeze({
  dishHint: 'Hold the phone above the plate and fit the whole plate inside the corners.',
  plateHint: 'Hold the phone straight above the plate, the whole plate inside the corners.',
  labelHint: 'Hold the nutrition table flat and steady, inside the corners, with no glare.',
  fridgeHint: 'Open the fridge or the shelf and fit one shelf inside the corners.',
  basketHint: 'Lay the basket\u2019s things out, labels up, inside the corners.',
  check: 'Is this right?', looked: (w) => 'Looked at on this ' + w + '.',
  dropped: ' The photo is dropped when you confirm. Only the dish, the portion and the numbers are kept.',
  ownFirst: 'The dish \u00b7 your own meals first', nameThis: 'Name this dish', typeName: 'The dish, in your words',
  portion: 'Portion', which: 'Which meal', aboutHead: 'About, for this portion',
  aboutFine: 'A rough guide from the dish and the portion, not a measurement.',
  confirm: 'Confirm', correct: 'Correct', retake: 'Retake', save: 'Save', reset: 'Back to the photo\u2019s',
  needName: 'Name this dish first: pick one above or type it.', saving: 'Keeping it\u2026',
  claude: 'Suggested by Claude \u00b7 check it', fromLib: (n) => (n === 1 ? 'You logged it once' : 'You logged it ' + n + ' times'),
  cantDish: { why: 'Can\u2019t tell', lead: 'I can\u2019t make out the dish.', cause: 'The photo is too dark or the plate is not all in it.',
    tips: ['Switch on the kitchen light, or move nearer a window.', 'Hold the phone straight above the plate.', 'Fit the whole plate inside the corners.'] },
  cantLabel: { why: 'Can\u2019t read', lead: 'I can\u2019t read this label.', cause: 'Too much glare, or the table is curved.',
    tips: ['Tilt the pack away from the light.', 'Hold it flat and steady.', 'Fit only the nutrition table inside the corners.'] },
  cantShelf: { why: 'Nothing read', lead: 'I can\u2019t make out this shelf.', cause: 'The packs shine too much, or the shelf is dark.',
    tips: ['Switch on the fridge light or a room light.', 'Turn the packs so their labels face you.', 'Take one shelf at a time.'] },
  cantBasket: { why: 'Nothing read', lead: 'I can\u2019t make out the basket.', cause: 'The things overlap, or their labels face away.',
    tips: ['Spread the things out on a table.', 'Turn the labels up.', 'Take half the basket at a time.'] },
  cantPlate: { why: 'Can\u2019t tell', lead: 'I can\u2019t split this plate.', cause: 'The plate is not all in the photo, or the light is low.',
    tips: ['Hold the phone straight above the plate.', 'Fit the whole plate inside the corners.', 'Use a white plate or paper under it if you can.'] },
  plateLead: 'Your plate\u2019s shares by weight, as the photo shows them.',
  plateFine: 'Move a slider if the photo got it wrong; the others move so the five add up to 100 %.',
  guideKey: 'the guide\u2019s share', yourKey: 'Your share is the slider',
  guideOff: 'The guide\u2019s shares are not on this server yet, so nothing is compared.',
  plateSource: 'Compared with \u201cMy Plate for the Day\u201d (ICMR-National Institute of Nutrition, Dietary Guidelines for Indians, 2024).',
  plateDay: ' A whole day\u2019s food by raw weight: a direction for the day, not a rule for one plate.',
  plateNot: 'A picture of your plate, never medical advice.',
  labelName: 'Its name', labelBarcode: (b) => 'Barcode ' + b, noBarcode: 'No barcode read', edit: 'Edit', unsure: 'Check this one',
  labelFine: 'Per 100 g (or ml) and per serve are kept apart. Fix any number with Edit before you confirm.',
  found: (n) => n + ' found', add: (n) => 'Add ' + n + ' to the pantry',
  fridgeFine: 'Each row says how it was found: seen in the picture, read on the pack, or by its barcode. Nothing is added until you tap Add; the photo is dropped then.',
  how: { objects: 'Seen', text: 'Read', code: 'Barcode', receipt: 'Receipt' },
  basketFine: 'Your ticks and the group you pick win. Shares are by count.', other: 'Other',
  jarLead: 'Hold the jar\u2019s label up to the camera. JARVIS says what it reads.',
  jarNothing: 'Nothing is kept: the words are said here and forgotten.', jarStop: 'Stop looking',
  jarVoice: 'Say \u201cJarvis, stop looking\u201d to end it.', jarStopped: 'Stopped. Nothing was kept.', jarAgain: 'Look again',
  cantRead: 'I can\u2019t read it.',
});
const pad = (n) => String(n).padStart(2, '0');
const hhmm = (d) => pad(d.getHours()) + ':' + pad(d.getMinutes());
const nowS = () => Math.floor(Date.now() / 1000);

// ---- pure helpers -----------------------------------------------------------------------------------------------------
export function slotOf(hour) { return hour < 11 ? 'breakfast' : hour < 16 ? 'lunch' : hour < 19 ? 'snack' : 'dinner'; }
export function rebalance(shares, group, value) { // whole per cents that add up to 100; the moved one keeps its value
  const ids = GROUPS.map(([g]) => g), v = Math.max(0, Math.min(100, Math.round(Number(value) || 0)));
  const others = ids.filter((g) => g !== group), rest = 100 - v;
  const base = others.map((g) => Math.max(0, Number(shares && shares[g]) || 0)), sum = base.reduce((a, b) => a + b, 0);
  const raw = others.map((g, i) => (sum > 0 ? (base[i] / sum) * rest : rest / others.length));
  const out = raw.map(Math.floor);
  let left = rest - out.reduce((a, b) => a + b, 0);
  raw.map((x, i) => [x - Math.floor(x), i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => { if (left > 0) { out[i] += 1; left -= 1; } });
  const next = { [group]: v };
  others.forEach((g, i) => { next[g] = out[i]; });
  return Object.freeze(next);
}
// what he did on the card becomes the dish tally's counts (merged over the use case's own); a: {picked, typed, listed, taps, asked}
export function dishTally(base, a, span) {
  const b = base && typeof base === 'object' ? base : {}, picked = Number.isInteger(a.picked) ? a.picked : -1;
  const fromList = picked >= 0 && !a.typed;
  return Object.freeze(Object.assign({}, b, {
    started_at: Number.isInteger(b.started_at) ? b.started_at : span[0], ended_at: Math.max(span[1], Number.isInteger(b.started_at) ? b.started_at : span[0]),
    dishes: 1, first_right: fromList && picked === 0 ? 1 : 0, in_top5: fromList && picked < 5 ? 1 : 0,
    corrected: a.typed || picked > 0 ? 1 : 0, named: a.typed && !a.listed ? 1 : 0,
    taps: Math.max(0, Math.min(100, a.taps | 0)), asked: !!a.asked,
  }));
}
// the label coach's product ({per, serve, per_100, per_serve, barcode}) with his edits ({row: {'100': n, serve: n}}) and
// his name -> the body of PUT /v1/kitchen/products (Product's fields only; numbers only, a blank edit leaves the read)
export function labelBody(product, edits, name) {
  const p = product && typeof product === 'object' ? product : {}, col = (side, which) => {
    const out = {};
    Object.entries(p[side] && typeof p[side] === 'object' ? p[side] : {}).forEach(([k, v]) => { if (Number.isFinite(Number(v)) && v !== null) out[k] = Number(v); });
    Object.entries(edits || {}).forEach(([row, e]) => { const k = keyOf(row), v = e && e[which]; if (k && v !== undefined && v !== '' && Number.isFinite(Number(v)) && Number(v) >= 0) out[k] = Number(v); });
    return out;
  };
  const body = { name: String(name || '').trim().slice(0, 80), per: p.per === 'ml' ? 'ml' : 'g', per_100: col('per_100', '100') };
  if (/^[0-9]{8,14}$/.test(String(p.barcode || ''))) body.barcode = String(p.barcode);
  if (Number(p.serve) > 0) body.serve = Number(p.serve);
  const serve = col('per_serve', 'serve');
  if (Object.keys(serve).length) body.per_serve = serve;
  return Object.freeze(body);
}
function guidePct(ref) { // the server's guide shares ({group: 0..1 or per cent}) as whole per cents, or null
  const s = ref && ref.shares && typeof ref.shares === 'object' ? ref.shares : null;
  if (!s) return null;
  const out = {};
  for (const [g] of GROUPS) { const v = Number(s[g]); if (!Number.isFinite(v)) return null; out[g] = Math.round(v <= 1 ? v * 100 : v); }
  return out;
}

// ---- the plate card (also Helpers -> Kitchen's): sliders beside the guide, the source named ---------------------------
// o: {mk, shares, guide? (per cents) | reference? ({shares}), chip, lead, onSettle?(edits)} -> {el, acts, value(), edits(),
// edited(), set(shares), reset()}. A slider moved: the others move so the five add up to 100 at once (rebalance); when he
// lets go, onSettle(edits) may ask the plate coach again (A's rule: the groups he set keep his numbers).
export function plateCard(o) {
  const mk = o.mk, sec = mk('section', 'vt-card r8-card r9-plate'), headRow = mk('div', 'rhead'), h = mk('h3', 'k nw', 'Plate balance');
  const guide = o.guide || guidePct(o.reference), start = Object.freeze(Object.assign({}, o.shares));
  h.id = 'r9-plate-h-' + Math.random().toString(36).slice(2, 8);
  sec.setAttribute('aria-labelledby', h.id);
  headRow.append(h);
  if (o.chip) headRow.append(mk('span', 'vt-chip', o.chip));
  sec.append(headRow, mk('p', 'r8-lead', o.lead || WORDS.plateLead));
  const box = mk('div', 'r9-shares'), rows = {};
  let now = Object.assign({}, start), edits = {};
  const settle = () => { if (o.onSettle) o.onSettle(Object.assign({}, edits)); };
  GROUPS.forEach(([g, name, sw]) => {
    rows[g] = shareRow(mk, g, name, sw, guide ? guide[g] : null, (v) => { now = rebalance(now, g, v); edits = Object.assign({}, edits, { [g]: now[g] }); paint(); }, settle);
    box.append(rows[g].el);
  });
  function paint() { GROUPS.forEach(([g]) => rows[g].set(now[g] || 0)); }
  sec.append(box);
  if (guide) { const key = mk('p', 'r9-key'), a = mk('span', ''); a.append(mk('i', ''), document.createTextNode(WORDS.guideKey)); key.append(a, mk('span', '', WORDS.yourKey)); sec.append(key); }
  sec.append(mk('p', 'sfine', WORDS.plateFine));
  const src = mk('p', 'r9-src');
  if (guide) { src.append(mk('b', '', WORDS.plateSource)); src.append(document.createTextNode(WORDS.plateDay)); } else src.textContent = WORDS.guideOff;
  sec.append(src, mk('p', 'sfine', WORDS.plateNot));
  const actsEl = mk('div', 'sacts');
  sec.append(actsEl);
  paint();
  return { el: sec, acts: actsEl, value: () => Object.freeze(Object.assign({}, now)), edits: () => Object.freeze(Object.assign({}, edits)),
    edited: () => Object.keys(edits).length > 0, set(shares) { now = Object.assign({}, now, shares); paint(); },
    reset() { now = Object.assign({}, start); edits = {}; paint(); settle(); } };
}
function shareRow(mk, g, name, sw, guide, onMove, onSettle) {
  const el = mk('div', 'r9-share'), lab = mk('label', 'r9-sl'), num = mk('b', ''), range = mk('input', 'vrange'), wrap = mk('div', 'r9-range');
  range.type = 'range'; range.min = '0'; range.max = '100'; range.step = '1'; range.id = 'r9-sh-' + g + '-' + Math.random().toString(36).slice(2, 6);
  lab.htmlFor = range.id;
  lab.append(mk('i', 'r9-sw ' + sw), mk('span', '', name), num);
  lab.firstChild.setAttribute('aria-hidden', 'true');
  wrap.append(range);
  if (guide !== null) { const mark = mk('i', 'r9-mark'); mark.setAttribute('aria-hidden', 'true'); mark.style.left = 'calc(8px + (100% - 16px) * ' + (guide / 100) + ')'; wrap.append(mark); }
  range.addEventListener('input', () => onMove(Number(range.value)));
  range.addEventListener('change', () => { if (onSettle) onSettle(); });
  el.append(lab, wrap);
  return { el, set(v) {
    range.value = String(v);
    num.replaceChildren(document.createTextNode(v + ' %'));
    if (guide !== null) num.append(mk('em', '', ' \u00b7 guide ' + guide + ' %'));
    range.setAttribute('aria-valuetext', v + ' percent' + (guide !== null ? '; the guide says ' + guide + ' percent' : ''));
  } };
}

// ---- small pieces on the kit -------------------------------------------------------------------------------------------
function fieldset(K, legend, ...kids) {
  const fs = K.mk('fieldset', 'r9-fs'), lg = K.mk('legend', 'hp-h', legend);
  fs.append(lg, ...kids);
  return fs;
}
function option(K, type, name, title, sub, right, on) { // a .vopt row (the Voice panel's look; the input then its label, as .seg does)
  const id = 'r9-o-' + name + '-' + Math.random().toString(36).slice(2, 8), row = K.mk('div', 'vopt'), inp = K.mk('input', 'vin');
  const lab = K.mk('label', 'vlab');
  inp.type = type; inp.name = name; inp.id = id; inp.checked = !!on;
  lab.htmlFor = id;
  lab.append(K.mk('b', '', String(title).slice(0, 120)));
  if (sub) lab.append(K.mk('small', '', String(sub).slice(0, 160)));
  row.append(inp, lab, right || K.mk('span', ''));
  return { row, inp };
}
function seg(K, name, opts, sel) { // the console's segmented choice (.seg, .opt-in + .seg-opt)
  const box = K.mk('div', 'seg r9-four'), inputs = [];
  box.setAttribute('role', 'radiogroup');
  box.setAttribute('aria-label', name);
  opts.forEach(([text], i) => {
    const inp = K.mk('input', 'opt-in'), lab = K.mk('label', 'seg-opt', text);
    inp.type = 'radio'; inp.name = 'r9-' + name.toLowerCase().replace(/\W+/g, '-'); inp.id = inp.name + '-' + i + '-' + Math.random().toString(36).slice(2, 6);
    inp.checked = i === sel;
    lab.htmlFor = inp.id;
    inputs.push(inp);
    box.append(inp, lab);
  });
  return { el: box, index: () => Math.max(0, inputs.findIndex((x) => x.checked)) };
}
function input(K, label, value, max) {
  const l = K.mk('label', 'hp-field'), i = K.mk('input', 'minput');
  i.type = 'text'; i.autocomplete = 'off'; i.maxLength = max || 80; i.value = value || '';
  l.append(K.mk('span', 'snote', label), i);
  return { el: l, input: i };
}
function status(K) { const p = K.mk('p', 'snote'); p.setAttribute('role', 'status'); return p; }
function items(view, K) { const c = K.of(view, 'checklist')[0]; return c && Array.isArray(c.items) ? c.items.filter((x) => x && typeof x.text === 'string').slice(0, 30) : []; }
function nutrLine(v) {
  if (!v || typeof v !== 'object') return '';
  const r = (x) => Math.round(Number(x) || 0);
  return 'About ' + r(v.kcal) + '\u00a0kcal \u00b7 protein ' + r(v.protein) + '\u00a0g \u00b7 carbs ' + r(v.carbohydrate) + '\u00a0g \u00b7 fat ' + r(v.fat) + '\u00a0g';
}

// ---- Log a meal (row 241) ----------------------------------------------------------------------------------------------
function dish(host, K) {
  const st = { library: null, started: nowS(), names: [] };
  async function setup() {
    if (!st.library) {
      try {
        const v = await K.api('/v1/kitchen/dishes');
        const pages = Array.isArray(v && v.pages) ? v.pages : [];
        st.library = pages.flatMap((p) => (Array.isArray(p.dishes) ? p.dishes : [])).filter((d) => d && typeof d.name === 'string')
          .map((d) => ({ name: d.name, prints: Array.isArray(d.prints) ? d.prints : [] }));
      } catch (_) { st.library = []; }
      st.names = st.library.map((d) => d.name);
    }
    return { library: st.library };
  }
  return K.flow(host, { id: 'dish', title: K.coach.name, hint: WORDS.dishHint, setup, ask: 'dish', cant: WORDS.cantDish,
    check: (res, photo, ctl) => dishCard(K, res, photo, ctl, st),
    onType: (body, ctl) => body.replaceChildren(dishCard(K, { view: [], tally: null }, null, ctl, st)),
    onAnswer: (got, body, ctl) => body.replaceChildren(dishCard(K, { view: [], tally: null, claude: got.names }, ctl.photo(), ctl, st)) });
}
// the dish's choices: Claude's names (if he asked), then his own meals' five; or "Name this dish" with the starter list
function dishChoices(K, res, st) {
  const list = items(res.view, K), naming = K.firstText(res.view, ['tip']) === WORDS.nameThis || !list.length;
  const top = (res.claude || []).map((n) => ({ text: n, sub: WORDS.claude })).concat(naming ? [] : list).slice(0, 8);
  const names = [...new Set([...(naming ? list.map((x) => x.text) : []), ...(st.names || [])])].slice(0, 400);
  return { top, names, naming: naming && !top.length };
}
function dishCard(K, res, photo, ctl, st) {
  const at = new Date(), c = K.card(WORDS.check, SLOTS.find(([s]) => s === slotOf(at.getHours()))[1] + ' \u00b7 ' + hhmm(at));
  const ch = dishChoices(K, res, st), a = { picked: ch.top.length ? 0 : -1, typed: !ch.top.length, listed: ch.top.length, taps: 0, asked: !!(st.asked || res.claude) };
  st.asked = a.asked;
  c.classList.add('r9-check');
  c.addEventListener('click', () => { a.taps += 1; });
  if (photo) c.append(K.shot(photo, WORDS.looked(K.where()), WORDS.dropped));
  const name = input(K, WORDS.typeName, '', 80), list = K.mk('datalist', '');
  list.id = 'r9-dish-names-' + Math.random().toString(36).slice(2, 8);
  ch.names.forEach((n) => { const o = K.mk('option', ''); o.value = n; list.append(o); });
  name.input.setAttribute('list', list.id);
  name.el.hidden = ch.top.length > 0;
  const radios = ch.top.map((it, i) => option(K, 'radio', 'r9-dish', it.text, it.sub || it.why || '', null, i === 0));
  radios.forEach((r, i) => r.inp.addEventListener('change', () => { if (r.inp.checked) { a.picked = i; a.typed = false; name.el.hidden = true; } }));
  const vlist = K.mk('div', 'vlist');
  vlist.append(...radios.map((r) => r.row));
  const line = K.firstText(res.view, ['line']);
  c.append(ch.top.length ? fieldset(K, WORDS.ownFirst, vlist) : K.mk('p', 'r8-lead', WORDS.nameThis), ...(line ? [K.mk('p', 'sfine', line)] : []), name.el, list);
  const portion = seg(K, WORDS.portion, PORTIONS, 1), slot = K.mk('select', 'minput'), slotField = K.mk('label', 'hp-field');
  SLOTS.forEach(([v, t]) => { const o = K.mk('option', '', t); o.value = v; slot.append(o); });
  slot.value = slotOf(at.getHours());
  slotField.append(K.mk('span', 'snote', WORDS.which), slot);
  slotField.hidden = true;
  c.append(fieldset(K, WORDS.portion, portion.el), slotField, src(K, WORDS.aboutFine));
  const say = status(K);
  const confirm = K.button(WORDS.confirm, 'primary', () => keepMeal(K, { a, name, top: ch.top, portion, slot, say, st, photo, res, ctl, confirm }));
  const correct = K.button(WORDS.correct, '', () => { a.typed = true; name.el.hidden = false; slotField.hidden = false; name.input.focus(); });
  c.append(K.acts(confirm, correct, K.button(WORDS.retake, '', ctl.retake)), say);
  const out = K.mk('div', '');
  out.append(c);
  if (photo && !res.claude) out.append(K.paid('dish', () => ctl.photo(), (got) => ctl.body.replaceChildren(dishCard(K, Object.assign({}, res, { claude: got.names }), ctl.photo(), ctl, st))));
  return out;
}
function src(K, more) { const p = K.mk('p', 'r9-src'); p.append(K.mk('b', '', USDA)); if (more) p.append(document.createTextNode(' ' + more)); return p; }
async function keepMeal(K, o) { // Confirm: the meal (the server works out its values), the fingerprint, then the tally
  const typed = o.a.typed && o.name.input.value.trim(), pick = o.top[o.a.picked];
  const dishName = String(typed || (pick ? pick.text : '')).trim().slice(0, 80);
  if (!dishName) { o.say.textContent = WORDS.needName; o.name.el.hidden = false; o.name.input.focus(); return; }
  o.a.typed = !!typed;
  o.confirm.disabled = true;
  o.say.textContent = WORDS.saving;
  const portion = PORTIONS[o.portion.index()][1];
  let meal = null;
  try {
    const v = await K.api('/v1/kitchen/meals', { body: { confirmed: true, at: new Date().toISOString(), slot: o.slot.value, dishes: [{ name: dishName, portion }] } });
    meal = v && v.meal;
  } catch (e) { o.say.textContent = K.said(e); o.confirm.disabled = false; return; } // nothing kept
  await learn(K, o.photo, dishName);
  let tally = null;
  if (o.photo) { // A's rule: the dish's tally comes only from his picks, on the same photo
    try { tally = (await o.ctl.again({ library: o.st.library || [], picks: [dishName], taps: Math.min(100, o.a.taps), asked: o.a.asked }, { tasks: ['quality'] })).tally; } catch (_) { tally = null; }
  }
  try { await K.keep('dish', tally || dishTally(o.res.tally, o.a, [o.st.started, nowS()])); } catch (_) { /* the meal is kept; a dropped tally is never repaired */ }
  o.st.library = null; // I1: the next photo reads the pages again, with the print just learned (A: learned, then suggested)
  const d = meal && Array.isArray(meal.dishes) ? meal.dishes[0] : null;
  o.ctl.done(['Kept: ' + dishName + ', ' + PORTIONS[o.portion.index()][0].toLowerCase() + ' portion.', d && d.values ? nutrLine(d.values) : 'No numbers are known for this dish yet.'], [src(K, '')]);
}
async function learn(K, photo, name) { // the photo's fingerprint joins its dish: 1,280 numbers, never the photo
  if (!photo || !photo.width) return;
  try {
    const data = await K.run('embed', photo);
    if (!data || typeof data.v !== 'string') return;
    await K.api('/v1/kitchen/dishes', { method: 'PUT', body: { name, print: { v: data.v, model: data.model } } });
  } catch (_) { /* not learned this time: the meal is kept */ }
}

// ---- Plate check (row 245) ---------------------------------------------------------------------------------------------
function plate(host, K) {
  const st = { started: nowS() };
  const dishes = () => { const m = (K.today() && K.today().meals) || [], last = m[0]; return last && Array.isArray(last.dishes) ? last.dishes.map((d) => ({ name: d.name, portion: Number(d.portion) || 1 })) : []; };
  const setupOf = (extra) => Object.assign({ mode: 'bands', box: K.BOX, dishes: dishes() }, extra || {});
  return K.flow(host, { id: 'plate', title: K.coach.name, hint: WORDS.plateHint, setup: () => setupOf(), cant: WORDS.cantPlate,
    check: (res, photo, ctl) => plateCheck(K, res, photo, ctl, st, setupOf) });
}
export function sharesOf(view, tally) { // the five bars ({n, group, guide}) as whole per cents, and the guide's
  const bars = (Array.isArray(view) ? view : []).filter((w) => w && w.kind === 'bar' && GROUPS.some(([g]) => g === w.group));
  const shares = {}, guide = {};
  GROUPS.forEach(([g]) => {
    const b = bars.find((w) => w.group === g);
    shares[g] = Math.max(0, Math.min(100, Math.round(Number(b ? b.n : tally && tally[g]) || 0)));
    if (b && Number.isFinite(Number(b.guide))) guide[g] = Math.round(Number(b.guide));
  });
  return { shares, guide: Object.keys(guide).length === GROUPS.length ? guide : null };
}
function plateCheck(K, res, photo, ctl, st, setupOf) {
  const at = new Date(), got = sharesOf(res.view, res.tally), say = status(K);
  const card = plateCard({ mk: K.mk, shares: got.shares, guide: got.guide, reference: K.reference(), chip: SLOTS.find(([s]) => s === slotOf(at.getHours()))[1] + ' \u00b7 ' + hhmm(at),
    lead: K.firstText(res.view, ['tip', 'line']),
    onSettle: async (edits) => { try { const r = await ctl.again(setupOf({ edits })); card.set(sharesOf(r.view, r.tally).shares); } catch (_) { /* his numbers stay */ } } });
  const save = K.button(WORDS.save, 'primary', async () => {
    save.disabled = true;
    let tally = null;
    try { tally = (await ctl.again(setupOf({ edits: card.edits(), saved: true }))).tally; } catch (_) { tally = null; }
    tally = tally || Object.assign({ started_at: st.started, ended_at: nowS(), unlisted: 0 }, card.value(), { edited: card.edited() });
    try { await K.keep('plate', tally); ctl.done(['Kept: your plate\u2019s split.', 'It shows in Helpers, Kitchen.']); } catch (e) { say.textContent = K.said(e); save.disabled = false; }
  });
  card.acts.append(save, K.button(WORDS.reset, '', () => card.reset()), K.button(WORDS.retake, '', ctl.retake));
  card.el.append(say);
  card.el.insertBefore(K.shot(photo, WORDS.looked(K.where()), ' The photo is dropped when you save.'), card.el.children[1]);
  return card.el;
}

// ---- Scan a label (row 242) --------------------------------------------------------------------------------------------
function label(host, K) {
  const started = nowS();
  let products = null;
  async function setup() {
    if (!products) { try { const v = await K.api('/v1/kitchen/products'); products = (Array.isArray(v && v.products) ? v.products : []).filter((p) => p && p.barcode).map((p) => ({ barcode: p.barcode, name: p.name })); } catch (_) { products = []; } }
    return { products };
  }
  return K.flow(host, { id: 'label', title: K.coach.name, hint: WORDS.labelHint, setup, cant: WORDS.cantLabel,
    check: (res, photo, ctl) => labelCard(K, res, photo, ctl, started, products || []) });
}
function labelCard(K, res, photo, ctl, started, products) {
  const cl = K.of(res.view, 'checklist')[0] || {}, rows = items(res.view, K), product = cl.product && typeof cl.product === 'object' ? cl.product : {};
  const code = /^[0-9]{8,14}$/.test(String(product.barcode || '')) ? String(product.barcode) : '', known = products.find((p) => p.barcode === code);
  const c = K.card(WORDS.check, code ? WORDS.labelBarcode(code) : WORDS.noBarcode), edits = {};
  c.classList.add('r9-check');
  c.append(K.shot(photo, WORDS.looked(K.where()), ' The photo is dropped when you confirm. Only the numbers and the name are kept.'));
  const name = input(K, WORDS.labelName, known ? known.name : '', 80), list = K.mk('div', 'r9-fields'), line = K.firstText(res.view, ['line']);
  rows.forEach((it) => list.append(fieldRow(K, it, product, edits)));
  c.append(...(line ? [K.mk('p', 'snote', line)] : []), list, name.el, K.mk('p', 'sfine', WORDS.labelFine));
  const say = status(K);
  const confirm = K.button(WORDS.confirm, 'primary', async () => {
    const body = labelBody(product, edits, name.input.value);
    if (!body.name) { say.textContent = 'Type its name first.'; name.input.focus(); return; }
    confirm.disabled = true;
    try {
      await K.api('/v1/kitchen/products', { method: 'PUT', body });
      const t = res.tally || {};
      await K.keep('label', Object.assign({}, t, { fields_corrected: Math.min(20, Object.keys(edits).length), kept: true,
        started_at: Number.isInteger(t.started_at) ? t.started_at : started, ended_at: nowS() })).catch(() => null);
      ctl.done(['Kept: ' + body.name + '.', 'Its numbers are found again by its barcode next time.']);
    } catch (e) { say.textContent = K.said(e); confirm.disabled = false; }
  });
  const correct = K.button(WORDS.correct, '', () => { const b = list.querySelector('button'); if (b) b.click(); else name.input.focus(); });
  c.append(K.acts(confirm, correct, K.button(WORDS.retake, '', ctl.retake)), say);
  return c;
}
function fieldRow(K, it, product, edits) { // one row read: its words, and Edit (one tap, then typing) for each column
  const row = K.mk('div', 'hp-row r8-sess'), txt = K.mk('div', 'hp-txt'), b = K.mk('b', '', it.text.slice(0, 120)), acts = K.mk('div', 'hp-acts'), key = keyOf(it.row);
  if (it.ok !== true) b.append(K.chip('amber', WORDS.unsure));
  txt.append(b);
  if (key) {
    const edit = K.button(WORDS.edit, '', () => {
      const two = K.mk('div', 'r9-two');
      [['100', 'per_100', 'Per 100 ' + (product.per === 'ml' ? 'ml' : 'g')], ['serve', 'per_serve', 'Per serve']].forEach(([col, side, words]) => {
        const l = K.mk('label', 'hp-field'), f = K.mk('input', 'minput'), was = product[side] && Number(product[side][key]);
        f.type = 'number'; f.min = '0'; f.step = 'any'; f.value = Number.isFinite(was) ? String(was) : '';
        f.addEventListener('input', () => { edits[it.row] = Object.assign({}, edits[it.row], { [col]: f.value }); });
        l.append(K.mk('span', 'snote', words), f);
        f.setAttribute('aria-label', String(it.text).split(':')[0].slice(0, 40) + ', ' + words.toLowerCase());
        two.append(l);
      });
      txt.append(two);
      edit.remove();
      const first = two.querySelector('input'); if (first) first.focus();
    });
    edit.setAttribute('aria-label', 'Edit ' + String(it.text).split(':')[0].slice(0, 60));
    acts.append(edit);
  }
  row.append(txt, acts);
  return row;
}

// ---- Fridge or pantry photo (row 175) ----------------------------------------------------------------------------------
function fridge(host, K) {
  const started = nowS(), st = { data: null };
  async function setup() { // B's: his pantry's names, his products, and the receipts' item names (offered unticked, D12)
    if (!st.data) {
      const [kitchen, prods, props] = await Promise.all([K.api('/v1/helpers/kitchen').catch(() => null),
        K.api('/v1/kitchen/products').catch(() => null), K.api('/v1/kitchen/proposals').catch(() => null)]);
      st.data = { pantry: (Array.isArray(kitchen && kitchen.pantry) ? kitchen.pantry : []).filter((x) => typeof x === 'string'),
        products: (Array.isArray(prods && prods.products) ? prods.products : []).filter((p) => p && p.barcode).map((p) => ({ barcode: p.barcode, name: p.name })),
        receipts: (Array.isArray(props && props.proposals) ? props.proposals : []).filter((p) => p && typeof p.name === 'string').map((p) => p.name).slice(0, 20) };
    }
    return st.data;
  }
  return K.flow(host, { id: 'fridge', title: K.coach.name, hint: WORDS.fridgeHint, setup, cant: WORDS.cantShelf,
    check: (res, photo, ctl) => fridgeCard(K, res, photo, ctl, started) });
}
export function howOf(how) { const h = String(how || '').toLowerCase(); return /receipt/.test(h) ? 'receipt' : /code/.test(h) ? 'code' : /read|text|word/.test(h) ? 'text' : 'objects'; }
function fridgeCard(K, res, photo, ctl, started) {
  const cl = K.of(res.view, 'checklist')[0] || {};
  const all = (Array.isArray(cl.proposals) && cl.proposals.length ? cl.proposals.map((p) => ({ text: String(p.name || ''), why: p.why, from: howOf(p.how), sure: p.sure !== false, best_before: p.best_before }))
    : items(res.view, K).map((it) => ({ text: it.text, why: it.why || it.sub, from: howOf(it.how || it.from), sure: it.ok !== false, best_before: it.best_before }))).filter((x) => x.text).slice(0, 30);
  const c = K.card(WORDS.check, WORDS.found(all.length)), vlist = K.mk('div', 'vlist r9-ticks'), line = K.firstText(res.view, ['line']);
  c.classList.add('r9-check');
  c.append(K.shot(photo, WORDS.looked(K.where()), ' Tick what to add. The photo is dropped when you add.'));
  const rows = all.map((it, i) => option(K, 'checkbox', 'r9-tick', (i + 1) + '. ' + it.text, it.why || '', K.chip('', WORDS.how[it.from]), it.sure && it.from !== 'receipt'));
  vlist.append(...rows.map((r) => r.row));
  const say = status(K);
  const add = K.button('', 'primary', () => addTicked(K, { all, rows, say, add, res, ctl, started }));
  const count = () => { add.textContent = WORDS.add(rows.filter((r) => r.inp.checked).length); };
  rows.forEach((r) => r.inp.addEventListener('change', count));
  count();
  c.append(...(line ? [K.mk('p', 'snote', line)] : []), vlist, K.acts(add, K.button(WORDS.retake, '', ctl.retake)), K.mk('p', 'sfine', WORDS.fridgeFine), say);
  return c;
}
async function addTicked(K, o) { // Add: only what he left ticked; a best-before day read on a pack goes with it
  const on = o.all.filter((_, i) => o.rows[i].inp.checked);
  if (!on.length) { o.say.textContent = 'Tick at least one thing to add.'; return; }
  o.add.disabled = true;
  try { await K.api('/v1/helpers/kitchen/pantry', { method: 'POST', body: { add: on.map((x) => x.text.slice(0, 60)) } }); } catch (e) { o.say.textContent = K.said(e); o.add.disabled = false; return; }
  for (const x of on.filter((y) => /^\d{4}-\d{2}-\d{2}$/.test(String(y.best_before || '')))) {
    try { await K.api('/v1/kitchen/stock', { method: 'PUT', body: { name: x.text.slice(0, 60), best_before: x.best_before } }); } catch (_) { /* the item is added; its date can be set in Helpers */ }
  }
  const t = o.res.tally || {}, n = (f) => o.all.filter((x) => x.from === f).length;
  const tally = Object.assign({ proposed: Math.min(o.all.length, 200), from_words: n('text'), from_codes: n('code'), from_objects: n('objects'), from_receipts: n('receipt') }, t,
    { ticked: on.length, started_at: Number.isInteger(t.started_at) ? t.started_at : o.started, ended_at: nowS() });
  await K.keep('fridge', tally).catch(() => null);
  o.ctl.done(['Added ' + on.length + ' to your pantry.', 'They show in Helpers, Kitchen, Pantry. Set a level or a best-before date there.']);
}

// ---- Basket mix (row 251) ----------------------------------------------------------------------------------------------
function basket(host, K) {
  return K.flow(host, { id: 'basket', title: K.coach.name, hint: WORDS.basketHint, setup: () => ({}), cant: WORDS.cantBasket,
    check: (res, photo, ctl) => basketCard(K, res, photo, ctl) });
}
// D's rule: each tick or group he changes goes back to the coach on the same photo (setup.edits); its answer is drawn
function basketCard(K, res, photo, ctl) {
  const c = K.card('Your basket', items(res.view, K).length + ' items'), bars = K.mk('div', 'r9-bars'), vlist = K.mk('div', 'vlist r9-ticks'), say = status(K);
  const edits = new Map();
  let cur = res;
  c.classList.add('r9-check');
  c.append(K.shot(photo, WORDS.looked(K.where()), ' The photo is dropped when you save.'), bars);
  async function change(key, part) {
    edits.set(key, Object.assign({}, edits.get(key) || { key }, part));
    try { cur = await ctl.again({ edits: [...edits.values()] }); paint(); } catch (e) { say.textContent = K.said(e); }
  }
  function paint() {
    bars.replaceChildren(...K.widgets(K.of(cur.view, 'bar')));
    vlist.replaceChildren(...items(cur.view, K).map((it) => basketRow(K, it, change)));
  }
  paint();
  const save = K.button(WORDS.save, 'primary', async () => {
    if (!cur.tally) { say.textContent = 'Tick at least one thing to keep the mix.'; return; }
    save.disabled = true;
    try { await K.keep('basket', cur.tally); ctl.done(['Kept: your basket\u2019s mix by food group.', 'Only the shares and the counts are kept.']); } catch (e) { say.textContent = K.said(e); save.disabled = false; }
  });
  c.append(vlist, K.mk('p', 'sfine', WORDS.basketFine), K.acts(save, K.button(WORDS.retake, '', ctl.retake)), say);
  return c;
}
function basketRow(K, it, change) {
  const key = String(it.key || it.name || it.text).slice(0, 80), name = String(it.name || it.text).slice(0, 80);
  const sel = K.mk('select', 'minput r9-group');
  [...GROUPS.map(([g]) => [g, SHORT[g]]), ['other', WORDS.other]].forEach(([g, label]) => { const o = K.mk('option', '', label); o.value = g; sel.append(o); });
  sel.value = GROUPS.some(([g]) => g === it.group) ? it.group : 'other';
  sel.setAttribute('aria-label', 'Food group of ' + name.slice(0, 60));
  sel.addEventListener('change', () => change(key, { group: sel.value }));
  const r = option(K, 'checkbox', 'r9-bk', name, it.why || (it.ask ? 'Which group is it? Pick one.' : ''), sel, it.ticked !== false && it.ok !== false);
  r.inp.addEventListener('change', () => change(key, { ticked: r.inp.checked }));
  return r.row;
}

// ---- What's in this jar? (row 253): a live look, said aloud, kept nowhere ----------------------------------------------
function jar(host, K) {
  const h = K.head(K.coach.name), stage = K.mk('div', 'r9-stage r9-jarstage'), words = K.mk('p', 'r9-say'), note = status(K), more = K.mk('div', 'r9-more');
  words.setAttribute('role', 'status');
  words.setAttribute('aria-live', 'assertive');
  const run = { look: null, view: null, tick: 0, last: null, off: null, on: true };
  const stopBtn = K.button(WORDS.jarStop, 'danger r9-stop', () => { if (run.look || run.view) halt(WORDS.jarStopped); else { run.last = null; words.textContent = ''; go(); } });
  host.replaceChildren(h.el, K.promise('Nothing is kept.', 'The words are said here and forgotten; the picture stays on this ' + K.where() + '.'),
    K.mk('p', 'sfine', WORDS.jarLead), stage, words, more, note, K.acts(stopBtn), K.mk('p', 'sfine', WORDS.jarVoice));
  function halt(why) {
    clearInterval(run.tick);
    if (run.off) run.off();
    run.off = null;
    if (run.look) run.look.end();
    run.look = null;
    const V = K.vision(); if (V) V.reset('jar');
    if (run.view && run.view.video) run.view.video.remove();
    run.view = null;
    const k = K.camera(); if (k && k.live()) k.stop('panel');
    h.live(false);
    if (!run.on) return;
    note.textContent = why || WORDS.jarStopped;
    stopBtn.textContent = WORDS.jarAgain;
    stopBtn.className = 'btn sact primary r9-stop';
  }
  async function go() {
    const k = K.camera(), V = K.vision();
    if (!k || !V) { note.textContent = K.WORDS.noCamera; return; }
    note.textContent = K.WORDS.starting;
    try {
      const started = k.start({ facing: 'environment' }); // inside the tap
      const [list, view] = await Promise.all([K.listing(), started, K.load('jar')]);
      run.view = view;
      if (!run.on) { halt(''); return; }
      view.video.className = 'cam-view r9-video';
      stage.prepend(view.video);
      h.live(true);
      const u = list.get('jar');
      run.look = V.live(u && Array.isArray(u.tasks) ? u.tasks : ['text', 'objects'], { uses: ['jar'], rate: Math.min(2, Number(u && u.rate) || 2), onError: (e) => halt(K.said(e)) });
      if (typeof k.onChange === 'function') run.off = k.onChange((d) => { if (d && !d.live) halt(WORDS.jarStopped); });
      run.tick = setInterval(() => jarPaint(K, run, words, more), 500);
      note.textContent = '';
      stopBtn.textContent = WORDS.jarStop;
      stopBtn.className = 'btn sact danger r9-stop';
    } catch (e) { halt(e && typeof e.code === 'string' && e.message ? String(e.message) : K.said(e)); }
  }
  go();
  return Object.freeze({ stop() { run.on = false; halt(''); } });
}
function jarPaint(K, run, words, more) { // D's rule: the line marked `say` is said each time its n changes; the rest is for the screen
  const V = K.vision(), t = V ? V.tally('jar') : null, view = t ? t.view : [];
  const line = view.find((w) => w && w.kind === 'line' && w.say === true && typeof w.text === 'string');
  more.replaceChildren(...K.widgets(view.filter((w) => w !== line), []));
  if (!line || line.n === run.last) return;
  run.last = line.n;
  words.textContent = line.text.slice(0, 120);
  K.speak(line.text);
}

// ---- the part ----------------------------------------------------------------------------------------------------------
const COACH = Object.freeze({ dish, plate, label, fridge, basket, jar });
export function mount(host, P, K) {
  const fn = K && K.coach ? COACH[K.coach.id] : null;
  if (!host || !fn) return Object.freeze({ stop() {} });
  return fn(host, K);
}
