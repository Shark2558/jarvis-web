// src/jarvis/api/static/console-coach-fridge.js -- R9 builder B, row 175 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.5, D12; ROWS.md: "A fridge photo lists the items."): the pantry from a fridge or shelf photo. Use case `fridge`:
// the tasks objects, text and code, once on one photo (the Kitchen pane runs JarvisVision.still(['objects', 'text',
// 'code'], photo, {uses: ['fridge'], setup})). It proposes what those tasks can find, each with how it was found, and
// nothing they can't:
//   - Read on the pack: the words on the packs, matched to his pantry names, the products he scanned and a starter
//     list of common pantry words from every part of India (the groceries key: any case, plurals, curd = dahi =
//     yogurt), the longest name first ("coconut oil", never "oil" and "coconut"); an ingredients list, a nutrition
//     table, the price and the weight lines are never read as items;
//   - Barcode: a code (with its GS1 check digit) of a product he scanned before (offline: an unknown code is said,
//     never looked up);
//   - Seen: the few foods the vendored COCO model knows (banana, apple, orange, broccoli, carrot) at a score of 0.5 or
//     more; a bottle, cup or bowl is never an item ("some packs weren't read");
//   - From your grocery receipt: item names R11's authenticated grocery mails offered (setup.receipts), unticked (D12).
// A best-before day printed on a pack is put with the item read just before it. What his pantry has already is said,
// not proposed. NOTHING is added to his pantry here: the pane adds only what he ticks, when he taps Add (R11's
// KitchenService.add through POST /v1/helpers/kitchen/pantry).
// Its setup (plain data on every Result, r.setup): {pantry: [name], products: [{barcode, name}], receipts: [name]}.
// Its view widgets: line, checklist ({items: [{text, ok: null}] (the first ten), proposals: [{name, how, why, sure,
// best_before}]}), tip. Its tally: FridgeTally (jarvis.coach.usecases): proposed, from_words, from_codes, from_objects,
// from_receipts, and ticked (0 here: the pane sets it to what he left ticked). A use case, held to the guard
// (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing, keeps nothing and reads
// no clock; its words pass the kitchen's not-medical scan (jarvis.meals.words).
const SEEN_SCORE = 0.5;
const PROPOSALS_MAX = 40;
const ITEMS_SHOWN = 10;
const NAME_MAX = 60;
const GRAM_MAX = 4; // the longest name, in words
const CODE_FORMATS = Object.freeze(['ean_13', 'ean_8', 'upc_a', 'itf']);
const SEEN = Object.freeze([['banana', 'Bananas'], ['apple', 'Apples'], ['orange', 'Oranges'], ['broccoli', 'Broccoli'],
  ['carrot', 'Carrots']]);
const CONTAINERS = Object.freeze(['bottle', 'cup']); // a pack whose label may face away (a bowl is not a pack)
const HOW = Object.freeze({ code: 'Barcode of a product you scanned', read: 'Read on the pack', seen: 'Seen: looks like ',
  receipt: 'From your grocery receipt' });
const RANK = Object.freeze(['code', 'read', 'seen', 'receipt']);
// the starter list: a display name, then the other words packs print for it (the groceries key does plurals and case)
const VOCAB = Object.freeze([
  'Milk', 'Curd|yogurt|dahi|yoghurt', 'Paneer', 'Butter', 'Ghee', 'Cheese', 'Cream', 'Buttermilk|chaas|mor', 'Khoa|khoya',
  'Condensed milk', 'Milk powder', 'Ice cream', 'Eggs', 'Chicken', 'Fish', 'Mutton', 'Prawns', 'Bread', 'Pav', 'Buns',
  'Rusk', 'Biscuits', 'Cake', 'Rice', 'Basmati rice', 'Brown rice', 'Matta rice|kerala red rice', 'Ponni rice',
  'Wheat flour|atta|whole wheat atta|chakki atta', 'Maida|all purpose flour', 'Rava|sooji|suji|semolina|bombay rava',
  'Besan|gram flour', 'Rice flour', 'Ragi flour|ragi', 'Jowar flour|jowar', 'Bajra flour|bajra', 'Corn flour|cornflour',
  'Poha|aval|flattened rice', 'Puffed rice|murmura|muri|pori', 'Oats', 'Cornflakes|corn flakes', 'Muesli',
  'Vermicelli|semiya|sevai|seviyan', 'Noodles', 'Pasta', 'Sabudana|sago|javvarisi', 'Idli rava', 'Puttu podi|puttu powder',
  'Idli batter', 'Dosa batter|idli dosa batter', 'Appam batter', 'Toor dal|arhar dal|tuvar dal', 'Moong dal', 'Chana dal',
  'Urad dal', 'Masoor dal', 'Rajma|kidney beans', 'Chickpeas|kabuli chana|chole', 'Kala chana|black chana',
  'Green gram|whole moong', 'Lobia|black eyed peas', 'Soya chunks', 'Peanuts|groundnuts', 'Green peas|matar', 'Oil',
  'Coconut oil', 'Mustard oil|sarson oil', 'Sunflower oil', 'Groundnut oil|peanut oil', 'Sesame oil|gingelly oil|til oil',
  'Olive oil', 'Rice bran oil', 'Salt', 'Sugar', 'Jaggery|gur|vellam', 'Turmeric|haldi', 'Chilli powder|red chilli powder',
  'Coriander powder|dhania powder', 'Cumin|jeera', 'Mustard seeds|rai|kadugu', 'Garam masala', 'Sambar powder|sambar masala',
  'Rasam powder', 'Fish masala', 'Chicken masala', 'Pav bhaji masala', 'Black pepper|pepper', 'Cardamom|elaichi',
  'Cloves', 'Cinnamon', 'Fenugreek|methi seeds', 'Asafoetida|hing', 'Panch phoron|panch phoran', 'Poppy seeds|posto|khus khus',
  'Ajwain|carom seeds', 'Curry leaves', 'Tamarind|imli', 'Kokum', 'Tea', 'Green tea', 'Coffee', 'Filter coffee', 'Juice',
  'Ketchup|tomato ketchup', 'Jam', 'Honey', 'Pickle|achar', 'Papad|appalam|pappadam', 'Vinegar', 'Soy sauce',
  'Mayonnaise', 'Peanut butter', 'Chutney', 'Coconut milk', 'Onions', 'Tomatoes', 'Potatoes', 'Garlic', 'Ginger',
  'Green chillies', 'Coconut', 'Lemons', 'Bananas', 'Apples', 'Oranges', 'Carrots', 'Cabbage', 'Cauliflower',
  'Beans|french beans', 'Brinjal|eggplant|baingan', 'Okra|ladies finger|bhindi', 'Spinach|palak', 'Cucumber',
  'Capsicum|bell pepper', 'Drumsticks', 'Pumpkin', 'Bottle gourd|lauki', 'Bitter gourd|karela', 'Beetroot', 'Radish',
  'Mangoes', 'Papaya', 'Guava', 'Grapes', 'Pomegranate', 'Watermelon', 'Coriander leaves|cilantro', 'Mint|pudina',
  'Cashews|cashew nuts|kaju', 'Almonds|badam', 'Raisins|kishmish', 'Dates', 'Walnuts', 'Tofu', 'Soya milk', 'Mushrooms',
  'Sweet corn', 'Chocolate', 'Namkeen|mixture', 'Chips', 'Baking soda', 'Yeast',
]);
const SYN = new Map([['curd', 'yogurt'], ['yoghurt', 'yogurt'], ['dahi', 'yogurt'], ['brinjal', 'eggplant'],
  ['aubergine', 'eggplant'], ['capsicum', 'bell pepper'], ['lady finger', 'okra'], ['ladyfinger', 'okra'], ['bhindi', 'okra'],
  ['coriander', 'cilantro'], ['coriander leaf', 'cilantro'], ['atta', 'wheat flour'], ['maida', 'all purpose flour'],
  ['chilli', 'chili'], ['chilly', 'chili']]);
const NOT_ITEMS = /ingredient|contains|allergen|nutrition|per\s*100|energy|protein|\bmrp\b|net\s*w|best\s*before|use\s*by|\bexp\b|expiry|\bmfg\b|\bmfd\b|batch|fssai|manufactured|marketed|customer|www|@/;
const BEST = /(best\s*before|best\s*by|use\s*by|expiry|exp\b|exp\.|\bbb\b)/;
const MONTHS = Object.freeze(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']);
const MONTH_WORDS = Object.freeze(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']);
const WORDS = Object.freeze({
  how: 'Photograph a fridge shelf or a pantry rack: I list what I can see, read on the packs and find by barcode.',
  tick: ': tick what to add.', none: "I couldn't find anything I know in this photo: no words, barcodes or fruit I can name.",
  retake: 'Retake it closer, in good light, packs facing the camera; or type them.', already: 'In your pantry already: ',
  unread: "Some packs here weren't read: turn them to face the camera, or type them.",
  oneCode: "1 barcode isn't a product you scanned: scan its label to add it.",
  codes: " barcodes aren't products you scanned: scan their labels to add them.",
  nothing: 'Nothing is added to your pantry until you tick it and tap Add.',
  found: 'Found ', best: 'best before ', thing: ' thing', things: ' things',
});
const DOT = ' ' + String.fromCharCode(183) + ' '; // a middle dot, the console's separator

const fixChar = (c) => { const i = 'OoIlSB'.indexOf(c); return i < 0 ? c : '001158'.charAt(i); };
const clip = (s) => String(s).replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
const plural = (n, one, many) => String(n) + (n === 1 ? one : many);

function singular(w) { // the groceries key's rule (jarvis.groceries.items._singular)
  if (w.length > 4 && w.endsWith('ies')) return w.slice(0, -3) + 'y';
  if (w.length > 4 && w.endsWith('oes')) return w.slice(0, -2);
  if (w.length > 4 && /(ches|shes|sses|xes)$/.test(w)) return w.slice(0, -2);
  if (w.length > 3 && w.endsWith('s') && !/(ss|us|is)$/.test(w)) return w.slice(0, -1);
  return w;
}
function wordsOf(text) { return String(text).normalize('NFC').toLowerCase().replace(/-/g, ' ').split(/[^a-z0-9]+/).filter((w) => w); }
function keyOf(words) { // one name's key: every word singular, then the synonyms (curd = dahi = yogurt)
  const phrase = words.map(singular).join(' ');
  return SYN.get(phrase) || phrase;
}
const nameKey = (name) => keyOf(wordsOf(name));

function namesOf(setup) { // a word's key -> {key, name, from}: his pantry's, his products', the starter list's (first wins)
  const out = new Map();
  const add = (word, name, from) => {
    const k = nameKey(word);
    if (k && !out.has(k)) out.set(k, { key: nameKey(name), name: clip(name), from });
  };
  (setup.pantry || []).forEach((p) => { if (typeof p === 'string') add(p, p, 'pantry'); });
  (setup.products || []).forEach((p) => { if (p && typeof p.name === 'string') add(p.name, p.name, 'product'); });
  VOCAB.forEach((v) => { const all = v.split('|'); all.forEach((w) => add(w, all[0], 'vocab')); });
  return out;
}

function itemLines(lines) { // the lines that may name an item: never an ingredients list (and its next lines) or a label
  let inList = false;
  return lines.map((line, i) => {
    const low = line.toLowerCase(), commas = (line.match(/,/g) || []).length;
    const before = i > 0 ? lines.slice(i - 1, i)[0].trim() : '';
    if (/ingredient/.test(low)) inList = true;
    else if (inList && !(commas > 0 || before.endsWith(','))) inList = false;
    return inList || commas >= 2 || NOT_ITEMS.test(low) ? '' : line;
  });
}

function matchesIn(words, names) { // [{key, name, from}] in one line, the longest names first, each word used once
  const used = new Set(), found = [];
  for (let n = Math.min(GRAM_MAX, words.length); n >= 1; n -= 1) {
    for (let i = 0; i + n <= words.length; i += 1) {
      const idx = Array.from({ length: n }, (_, j) => i + j);
      if (idx.some((j) => used.has(j))) continue;
      const hit = names.get(keyOf(words.slice(i, i + n)));
      if (!hit) continue;
      idx.forEach((j) => used.add(j));
      found.push(Object.assign({ at: i }, hit));
    }
  }
  return found.sort((a, b) => a.at - b.at);
}

function leap(y) { return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0; }
function dayOf(y, m, d) { // 'YYYY-MM-DD' for a day in the calendar, else null (no clock is read)
  const year = y < 100 ? 2000 + y : y;
  const days = [31, leap(year) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (!(year >= 2000 && year <= 2099) || !(m >= 1 && m <= 12)) return null;
  const last = days.slice(m - 1, m)[0];
  const day = d === 0 ? last : d;
  if (!(day >= 1 && day <= last)) return null;
  return String(year) + '-' + String(m).padStart(2, '0') + '-' + String(day).padStart(2, '0');
}

function dateIn(text) { // the first day written in text: 03/12/2026, 3O.l2.26, 15 Jan 2027, 06/2027 (the month's end)
  const fixed = text.replace(/[0-9OoIlSB]+(?:[./-][0-9OoIlSB]+){1,2}/g, (t) => (/\d/.test(t) ? t.split('').map(fixChar).join('') : t));
  const full = /\b(\d{1,2})[./-](\d{1,2})[./-](\d{4}|\d{2})\b/.exec(fixed);
  if (full) return dayOf(Number(full[3]), Number(full[2]), Number(full[1]));
  const named = /\b(\d{1,2})\s*([a-z]{3})[a-z]*[\s.,-]*(\d{4}|\d{2})\b/i.exec(fixed);
  if (named && MONTHS.includes(named[2].toLowerCase())) return dayOf(Number(named[3]), MONTHS.indexOf(named[2].toLowerCase()) + 1, Number(named[1]));
  const month = /\b(\d{1,2})[./-](\d{4})\b/.exec(fixed) || /\b([a-z]{3})[a-z]*[\s.,-]*(\d{4})\b/i.exec(fixed);
  if (!month) return null;
  const m = /^\d+$/.test(month[1]) ? Number(month[1]) : MONTHS.indexOf(month[1].toLowerCase()) + 1;
  return m >= 1 ? dayOf(Number(month[2]), m, 0) : null;
}

function datesOf(lines) { // [{line, day}]: each best-before day printed, with its line
  const out = [];
  lines.forEach((line, i) => {
    const hit = BEST.exec(line.toLowerCase());
    const day = hit ? dateIn(line.slice(hit.index + hit[0].length)) : null;
    if (day) out.push({ line: i, day });
  });
  return out;
}

function readOf(text, names) { // [{key, name, from, line, best_before}] from the packs' words
  const lines = String(text || '').split('\n');
  const usable = itemLines(lines);
  const found = [];
  usable.forEach((line, i) => matchesIn(wordsOf(line), names).forEach((m) => found.push(Object.assign({ line: i, best_before: null }, m))));
  datesOf(lines).forEach((d) => { // a day goes with the nearest item read before it that has none yet
    const before = found.filter((f) => f.line <= d.line && !f.best_before);
    if (before.length) before.slice(-1)[0].best_before = d.day;
  });
  return found;
}

function gs1(d) {
  const body = d.slice(0, -1).split('').reverse();
  const sum = body.reduce((t, c, i) => t + Number(c) * (i % 2 ? 1 : 3), 0);
  return (10 - (sum % 10)) % 10 === Number(d.slice(-1));
}

function codesOf(codes, products) { // {found: [{key, name}], unknown: n}
  const good = (codes || []).filter((c) => c && CODE_FORMATS.includes(c.format) && /^(\d{8}|\d{12,14})$/.test(String(c.value)) && gs1(String(c.value)));
  const values = Array.from(new Set(good.map((c) => String(c.value))));
  const found = [];
  let unknown = 0;
  values.forEach((v) => {
    const p = (products || []).find((x) => x && x.barcode === v && typeof x.name === 'string');
    if (p) found.push({ key: nameKey(p.name), name: clip(p.name) }); else unknown += 1;
  });
  return { found, unknown };
}

function seenOf(things) { // {found: [{key, name, n}], containers: n}
  const sure = (things || []).filter((o) => o && typeof o.label === 'string' && o.score >= SEEN_SCORE);
  const found = SEEN.map(([label, name]) => ({ key: nameKey(name), name, n: sure.filter((o) => o.label === label).length }))
    .filter((x) => x.n > 0);
  return { found, containers: sure.filter((o) => CONTAINERS.includes(o.label)).length };
}

function proposalsOf(s) { // {list, already, unknown, containers, counts}
  const setup = s.setup, names = namesOf(setup);
  const pantry = new Map((setup.pantry || []).filter((p) => typeof p === 'string').map((p) => [nameKey(p), clip(p)]));
  const codes = codesOf(s.codes, setup.products), seen = seenOf(s.objects);
  const all = [].concat(
    codes.found.map((c) => ({ key: c.key, name: c.name, how: 'code', best_before: null })),
    readOf(s.text, names).map((r) => ({ key: r.key, name: r.name, how: 'read', best_before: r.best_before })),
    seen.found.map((x) => ({ key: x.key, name: x.name, how: 'seen', best_before: null })),
    (setup.receipts || []).filter((x) => typeof x === 'string' && x.trim()).map((x) => ({ key: nameKey(x), name: clip(x), how: 'receipt', best_before: null })));
  const list = [], already = [];
  all.sort((a, b) => RANK.indexOf(a.how) - RANK.indexOf(b.how)).forEach((p) => {
    const twin = list.find((x) => x.key === p.key);
    if (twin) { if (!twin.best_before && p.best_before) twin.best_before = p.best_before; return; }
    if (pantry.has(p.key)) { if (!already.includes(pantry.get(p.key))) already.push(pantry.get(p.key)); return; }
    list.push(Object.assign({}, p));
  });
  return { list: list.slice(0, PROPOSALS_MAX), already, unknown: codes.unknown, containers: seen.containers,
    read: !!String(s.text || '').trim() || codes.found.length > 0 };
}

function said(day) { const p = day.split('-').map(Number); return String(p[2]) + ' ' + MONTH_WORDS.slice(p[1] - 1, p[1])[0]; }
function whyOf(p) {
  const how = Object.entries(HOW).find((e) => e[0] === p.how);
  return (how ? how[1] : '') + (p.how === 'seen' ? p.name.toLowerCase() : '');
}
function itemOf(p) {
  const text = p.name + DOT + whyOf(p) + (p.best_before ? DOT + WORDS.best + said(p.best_before) : '');
  return { text: text.slice(0, 120), ok: null };
}

function viewOf(r) {
  const view = [];
  if (r.list.length) view.push({ kind: 'line', text: WORDS.found + plural(r.list.length, WORDS.thing, WORDS.things) + WORDS.tick });
  else view.push({ kind: 'tip', text: WORDS.none }, { kind: 'line', text: WORDS.retake });
  if (r.list.length) {
    view.push({ kind: 'checklist', items: r.list.slice(0, ITEMS_SHOWN).map(itemOf),
      proposals: r.list.map((p) => ({ name: p.name, how: p.how, why: whyOf(p), sure: p.how !== 'receipt', best_before: p.best_before })) });
  }
  if (r.already.length) view.push({ kind: 'line', text: WORDS.already + r.already.join(', ') + '.' });
  const packs = r.list.filter((p) => p.how === 'read' || p.how === 'code').length;
  if (r.containers > 0 && (!r.read || r.containers > packs)) view.push({ kind: 'tip', text: WORDS.unread });
  if (r.unknown) view.push({ kind: 'line', text: r.unknown === 1 ? WORDS.oneCode : String(r.unknown) + WORDS.codes });
  return view.concat([{ kind: 'line', text: WORDS.nothing }]);
}

function onResult(r, state) {
  if (!r || !r.ok || !r.data || !['objects', 'text', 'code'].includes(r.task)) return state;
  const at = Number.isInteger(r.at) ? r.at : 0;
  const s = Object.assign({ began: at, at, text: '', codes: [], objects: [], setup: { pantry: [], products: [], receipts: [] } }, state || {});
  const next = Object.assign({}, s, { at: Math.max(s.at, at) });
  if (r.setup && typeof r.setup === 'object') {
    const list = (x, n) => (Array.isArray(x) ? x.slice(0, n) : []);
    next.setup = { pantry: list(r.setup.pantry, 200), products: list(r.setup.products, 300), receipts: list(r.setup.receipts, 100) };
  }
  if (r.task === 'text') return Object.assign(next, { text: String(r.data.text || '').slice(0, 2000) });
  if (r.task === 'code') return Object.assign(next, { codes: next.codes.concat(Array.isArray(r.data.codes) ? r.data.codes.slice(0, 20) : []) });
  return Object.assign(next, { objects: next.objects.concat(Array.isArray(r.data.objects) ? r.data.objects.slice(0, 50) : []) });
}

function summary(s) {
  if (!s) return { view: [{ kind: 'line', text: WORDS.how }, { kind: 'line', text: WORDS.nothing }], tally: null };
  const r = proposalsOf(s);
  const n = (how) => Math.min(500, r.list.filter((p) => p.how === how).length);
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), proposed: Math.min(500, r.list.length), ticked: 0,
    from_words: n('read'), from_codes: n('code'), from_objects: n('seen'), from_receipts: n('receipt') };
  return { view: viewOf(r), tally };
}

JarvisVision.use({ id: 'fridge', tasks: ['objects', 'text', 'code'], onResult, summary });
