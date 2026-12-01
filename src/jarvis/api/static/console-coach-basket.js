// src/jarvis/api/static/console-coach-basket.js -- R9 builder D, row 251 (docs/plans/r9-kitchen.md v9.0.1 sections
// 2.1 and 4.7): the grocery basket's food-group mix. Use case `basket`: the tasks objects, text and code on ONE photo
// he takes (the Kitchen pane runs JarvisVision.still(['objects', 'text', 'code'], photo, {uses: ['basket'], setup}),
// ADR-65), plus a receipt's item lines. Each thing it finds becomes an item of his basket, mapped to a food group by
// the plate table's groups and the groceries key -- the same table, read the same way, as the server's
// jarvis.meals.groups (between the GROUPKEY, SYNONYMS and LABELS markers; tests/test_r9_d_coaches.py holds the two
// equal): the longest key phrase in the words, the last one among equals ("milk bread" is bread), its last word
// singular and the groceries key's synonyms applied ("Dahi" is curd). An item nothing in the key names counts as
// Other and asks him; a listed Other (sugar, tea, a sauce) does not ask. The shares are by count of items, or by weight
// when every ticked item says its grams (a scanned product's, or his). His ticks and group changes always win, and
// each is counted (`corrected`). Nothing is kept here: the pane keeps the tally only after his Confirm.
//   seen      a COCO food in the photo at a score of SEEN_MIN or more (the model knows few foods: banana, apple ...)
//   read      a line of words on a pack that holds a key phrase (fine print and ingredient lists are skipped)
//   barcode   a barcode of a product he scanned before (setup.products); an unknown barcode is no item
//   receipt   a line of a receipt (setup.items), known or not
//   added     an item he typed (an edit with a name)
// Setup (plain data on every Result, r.setup; each still() call's own):
//   items?    [string]                                  a receipt's item lines (GET /v1/kitchen/proposals, R11's mails)
//   products? [{barcode, name, group?, grams?}]          his scanned products (GET /v1/kitchen/products); group: GROUPS
//   edits?    [{key, ticked?, group?, grams?} | {name, ticked?, group?, grams?}]   his ticks and changes; a call that
//             carries `edits` replaces the earlier ones (an empty list undoes them); `key` is a checklist item's key
// For the pane (E): the state stays between still() calls until JarvisVision.reset('basket'). After the photo, read
// tally('basket'); when he ticks, unticks, changes a group or adds an item, call still() again on the SAME photo (held
// until Confirm, as the mockups say) with the same setup plus `edits` (any of the three tasks will do: the items it
// finds again are the same items), and read tally('basket') again. Retake: reset first. Confirm: keep the tally.
// View widgets: line {text}; bar {n, word, group} for each group with a share; checklist {items: [{text, ok, key, name,
// group, label, why, ask, ticked, grams}]} (ok: true counted, null asks him, false unticked); tip {text}.
// Tally: BasketTally (jarvis.coach.usecases): the six shares (whole per cents adding up to 100), items, corrected,
// from_receipt and the session's start and end; null when nothing is ticked. A use case, held to the guard
// (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing and keeps nothing; its
// words pass the kitchen's not-medical scan (jarvis.meals.words). ASCII only.
const GROUPS = Object.freeze(['veg_fruit', 'cereals', 'pulses_meat', 'milk_curd', 'fats', 'other']);
const UNKNOWN = 'other'; // an item nothing names counts as Other until he picks its group
const TASKS = Object.freeze(['objects', 'text', 'code']);
const NGRAM_MAX = /*NGRAM-BEGIN*/3/*NGRAM-END*/;
const TOKENS_MAX = /*TOKENS-BEGIN*/24/*TOKENS-END*/;
const ITEM_CHARS = 400;
const ITEMS_MAX = 60; // items in one basket (the tally allows 500)
const LINES_MAX = 60; // receipt lines read
const EDITS_MAX = 100;
const PRODUCTS_MAX = 300;
const NAME_MAX = 40;
const UNKNOWN_WORDS = 6;
const SEEN_MIN = 0.5; // a seen food is proposed from this score (he unticks a wrong one)
const TEXT_MIN = 0.3; // a read below this confidence proposes nothing
const UNSURE = 0.5; // a read that gives no confidence
const GRAMS_MAX = 5000;
const SHARE_TOTAL = 100;
const LABELS = new Map(Object.entries(/*LABELS-BEGIN*/{
  "veg_fruit": "Vegetables and fruit", "cereals": "Cereals and millets", "pulses_meat": "Pulses, egg, meat, fish",
  "milk_curd": "Milk and curd", "fats": "Nuts, seeds, fats, oils", "other": "Other"
}/*LABELS-END*/));
const SYNONYMS = new Map(Object.entries(/*SYNONYMS-BEGIN*/{
  "curd": "yogurt", "yoghurt": "yogurt", "dahi": "yogurt", "brinjal": "eggplant", "aubergine": "eggplant",
  "capsicum": "bell pepper", "lady finger": "okra", "ladyfinger": "okra", "bhindi": "okra", "coriander": "cilantro",
  "coriander leaf": "cilantro", "atta": "wheat flour", "maida": "all purpose flour", "chilli": "chili",
  "chilly": "chili"
}/*SYNONYMS-END*/));
const KEY = Object.freeze(/*GROUPKEY-BEGIN*/{
  "veg_fruit": [
    "amaranth", "amla", "apple", "arbi", "ash gourd", "aubergine", "avocado", "baby corn", "banana", "bean", "beet",
    "beetroot", "bell pepper", "berry", "bhindi", "bitter gourd", "bottle gourd", "brinjal", "broad bean",
    "broccoli", "cabbage", "capsicum", "carrot", "cauliflower", "celery", "cherry tomato", "chikoo", "chili",
    "chilli", "cilantro", "cluster bean", "colocasia", "coriander", "coriander leaves", "corn", "cucumber",
    "curry leaves", "custard apple", "drumstick", "eggplant", "elephant yam", "fenugreek leaves", "fig",
    "french bean", "fruit", "garlic", "ginger", "gooseberry", "gourd", "grape", "green chili", "green chilli",
    "green pea", "guava", "ivy gourd", "jackfruit", "jamun", "kale", "karela", "kiwi", "lady finger", "ladyfinger",
    "lauki", "leafy greens", "lemon", "lettuce", "lime", "litchi", "mango", "melon", "methi", "mint", "mosambi",
    "mushroom", "muskmelon", "okra", "onion", "orange", "palak", "papaya", "parwal", "pea", "peach", "pear",
    "pineapple", "plantain", "plum", "pomegranate", "potato", "pudina", "pumpkin", "radish", "raw banana",
    "raw mango", "ridge gourd", "salad", "sapota", "shallot", "small onion", "snake gourd", "spinach",
    "spring onion", "strawberry", "sweet corn", "sweet lime", "sweet potato", "tapioca", "tindora", "tomato",
    "turnip", "vegetable", "watermelon", "yam", "zucchini"
  ],
  "cereals": [
    "all purpose flour", "appam", "atta", "aval", "bajra", "barley", "basmati", "basmati rice", "boiled rice",
    "bread", "broken wheat", "brown rice", "bun", "cereal", "chapati", "chuda", "chura", "corn flakes", "corn flour",
    "cornflakes", "dalia", "dosa batter", "finger millet", "flattened rice", "flour", "foxtail millet", "idiyappam",
    "idli batter", "idli rava", "jowar", "kodo millet", "kulcha", "little millet", "macaroni", "maida", "maize",
    "matta rice", "millet", "muesli", "muri", "murmura", "naan", "noodle", "oat", "paratha", "pasta", "pav",
    "pearl millet", "poha", "puffed rice", "puttu podi", "quinoa", "ragi", "ragi flour", "rava", "raw rice",
    "red rice", "rice", "rice flour", "roti", "rusk", "semiya", "semolina", "sevai", "sona masoori", "sooji",
    "sorghum", "spaghetti", "suji", "vermicelli", "wheat", "wheat flour"
  ],
  "pulses_meat": [
    "anchovy", "arhar", "beef", "bengal gram", "besan", "black eyed pea", "black gram", "chana", "chana dal",
    "chicken", "chickpea", "cowpea", "crab", "dal", "dhal", "egg", "fish", "goat", "gram", "gram flour",
    "green gram", "horse gram", "kabuli chana", "kala chana", "keema", "kidney bean", "kulthi", "lamb", "lentil",
    "lobia", "mackerel", "masoor", "masoor dal", "meat", "mince", "moong", "moong dal", "moong sprout", "mung",
    "mutton", "pomfret", "pork", "prawn", "rajma", "red lentil", "salmon", "sardine", "sattu", "seer fish", "shrimp",
    "soy", "soya", "soya bean", "soya chunk", "soybean", "sprout", "squid", "tofu", "toor", "toor dal", "tuna",
    "tuvar", "urad", "urad dal"
  ],
  "milk_curd": [
    "butter milk", "buttermilk", "cheese", "chhena", "cottage cheese", "curd", "dahi", "full cream milk", "khoa",
    "khoya", "lassi", "milk", "milk powder", "paneer", "skimmed milk", "toned milk", "yoghurt", "yogurt"
  ],
  "fats": [
    "almond", "badam", "butter", "cashew", "chia seed", "coconut", "coconut milk", "coconut oil", "cooking oil",
    "copra", "cream", "desiccated coconut", "flax seed", "flaxseed", "fresh cream", "ghee", "gingelly oil",
    "grated coconut", "groundnut", "groundnut oil", "makhana", "malai", "mayonnaise", "melon seed", "mustard oil",
    "nut", "oil", "olive oil", "palm oil", "peanut", "peanut butter", "peanut oil", "pistachio", "posto",
    "pumpkin seed", "rice bran oil", "seed", "sesame", "sesame oil", "sesame seed", "sunflower oil",
    "sunflower seed", "til", "vanaspati", "walnut"
  ],
  "other": [
    "agarbatti", "asafoetida", "baking powder", "baking soda", "bay leaf", "bhujia", "biscuit", "black pepper",
    "brown sugar", "burger", "cake", "candle", "cardamom", "chili powder", "chilli powder", "chip", "chocolate",
    "cinnamon", "cleaner", "clove", "cocoa", "coconut water", "coffee", "coffee bean", "cola", "condensed milk",
    "cookie", "cookies", "coriander powder", "cumin", "cumin seed", "curry powder", "custard powder", "detergent",
    "dishwash", "donut", "doughnut", "elaichi", "fennel", "fennel seed", "fenugreek", "foil", "garam masala",
    "green tea", "gur", "hing", "honey", "hot dog", "ice cream", "incense", "jaggery", "jam", "jeera", "juice",
    "kasundi", "ketchup", "kokum", "masala", "mineral water", "mithai", "mixture", "mustard", "mustard seed",
    "namkeen", "papad", "pastry", "pepper", "pickle", "pizza", "popcorn", "rock salt", "salt", "sandwich", "sauce",
    "saunf", "shampoo", "soap", "soda", "soft drink", "spice", "squash", "sugar", "sweet", "syrup", "tamarind",
    "tea", "tissue", "toothpaste", "turmeric", "vinegar", "water", "yeast"
  ]
}/*GROUPKEY-END*/);
const UNITS = new Set(['g', 'gm', 'gms', 'kg', 'kgs', 'ml', 'l', 'ltr', 'litre', 'pc', 'pcs', 'piece', 'pieces', 'pack',
  'packs', 'pkt', 'x', 'dozen', 'doz', 'bunch', 'nos']);
const FOODS = new Map([['banana', 'banana'], ['apple', 'apple'], ['orange', 'orange'], ['broccoli', 'broccoli'],
  ['carrot', 'carrot'], ['sandwich', 'sandwich'], ['hot_dog', 'hot dog'], ['pizza', 'pizza'], ['donut', 'donut'],
  ['cake', 'cake']]); // the vendored COCO model's foods
const FINE_PRINT = new RegExp(['ingredient', 'contains', 'allergen', 'nutrition', 'net\\s*w', 'net\\s*q', 'mrp',
  'best before', 'use by', 'expiry', 'mfd', 'mfg', 'manufactur', 'marketed', 'packed', 'batch', '\\blic\\b', 'fssai',
  'www', 'https?:', '@', 'customer', 'store in', 'per 100'].join('|'), 'i'); // a pack's small print, never an item
const WHY = new Map([['seen', 'seen'], ['read', 'read on the pack'], ['barcode', 'barcode of a product you scanned'],
  ['receipt', 'from your receipt'], ['added', 'added by you']]);
const WORDS = Object.freeze({
  none: 'Nothing to count yet: photograph your basket or a paper receipt.',
  unticked: 'Nothing ticked: tick what you bought to see the mix.',
  ticks: 'Untick anything that is not yours, or change its group: your ticks win.',
  which: 'which group?',
});

// ---- the key: the server's jarvis.meals.groups, read the same way ---------------------------------------------------
function singular(w) { // jarvis.groceries.items._singular
  if (w.length > 4 && w.endsWith('ies')) return w.slice(0, -3) + 'y';
  if (w.length > 4 && w.endsWith('oes')) return w.slice(0, -2);
  if (w.length > 4 && /(?:ches|shes|sses|xes)$/.test(w)) return w.slice(0, -2);
  if (w.length > 3 && w.endsWith('s') && !/(?:ss|us|is)$/.test(w)) return w.slice(0, -1);
  return w;
}
function phraseKey(words) { // jarvis.groceries.items.norm_key on clean words
  if (!words.length) return '';
  const phrase = words.slice(0, -1).concat([singular(words.at(-1))]).join(' ');
  return SYNONYMS.get(phrase) || phrase;
}
const tokensOf = (text) => String(text).slice(0, ITEM_CHARS).toLowerCase().replace(/[^a-z]+/g, ' ').trim().split(' ')
  .filter(Boolean).slice(0, TOKENS_MAX);
const INDEX = Object.entries(KEY).reduce((index, [group, phrases]) => {
  phrases.forEach((p) => { const k = phraseKey(p.split(' ')); if (!index.has(k)) index.set(k, group); });
  return index;
}, new Map());
function match(text) { // the longest key phrase, the last among equals; null: nothing names it
  const words = tokensOf(text);
  for (let size = Math.min(NGRAM_MAX, words.length); size > 0; size -= 1) {
    for (let from = words.length - size; from >= 0; from -= 1) {
      const key = phraseKey(words.slice(from, from + size));
      if (INDEX.has(key)) return { key, group: INDEX.get(key), words: words.slice(from, from + size) };
    }
  }
  return null;
}

// ---- items: plain, frozen; found from one Result or the receipt ---------------------------------------------------
const isGroup = (g) => typeof g === 'string' && GROUPS.includes(g);
const isObj = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
const capital = (s) => (s ? s.charAt(0).toUpperCase() + s.slice(1) : s);
function clean(s) { // one short line of his (or a pack's) words: data, never instructions
  if (typeof s !== 'string') return '';
  const plain = s.replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/\d{12,}/g, ' '); // never a long number
  return plain.replace(/\s+/g, ' ').trim().slice(0, NAME_MAX);
}
function gramsOf(v) { return typeof v === 'number' && Number.isFinite(v) && v > 0 && v <= GRAMS_MAX ? v : null; }
function item(key, name, group, why, more) {
  return Object.freeze(Object.assign({ key, name, group, why, ask: false, grams: null, receipt: false }, more || {}));
}
function unknownKey(text) { // an item nothing names: its own words (no units), so the same line is one item
  const rest = tokensOf(text).filter((w) => !UNITS.has(w)).slice(0, UNKNOWN_WORDS);
  return rest.length ? '?' + phraseKey(rest) : '';
}
function named(text, why, more) { // a line he or a receipt gave: known, or Other that asks him
  const name = clean(text), m = match(name);
  if (m) return item(m.key, name, m.group, why, more);
  const key = unknownKey(name);
  return key ? item(key, name, UNKNOWN, why, Object.assign({ ask: true }, more || {})) : null;
}
function fromObjects(data) {
  const list = Array.isArray(data.objects) ? data.objects : [];
  const sure = list.filter((o) => isObj(o) && FOODS.has(o.label) && typeof o.score === 'number' && o.score >= SEEN_MIN);
  return sure.map((o) => {
    const name = FOODS.get(o.label), m = match(name);
    return m ? item(m.key, capital(name), m.group, 'seen') : null;
  });
}
function fromText(data) {
  const conf = typeof data.confidence === 'number' ? data.confidence : UNSURE;
  if (typeof data.text !== 'string' || conf < TEXT_MIN) return [];
  const lines = data.text.split(/\n+/).filter((line) => !FINE_PRINT.test(line) && (line.match(/,/g) || []).length < 2);
  return lines.map((line) => { // only what the key names: a pack's other words are not proposed
    const m = match(line);
    return m ? item(m.key, capital(m.words.join(' ')), m.group, 'read') : null;
  });
}
function productsOf(setup) {
  const list = Array.isArray(setup.products) ? setup.products.slice(0, PRODUCTS_MAX) : [];
  const usable = list.filter((p) => isObj(p) && typeof p.barcode === 'string' && clean(p.name));
  return new Map(usable.map((p) => [p.barcode, p]));
}
function fromCodes(data, setup) {
  const products = productsOf(setup), list = Array.isArray(data.codes) ? data.codes : [];
  return list.filter((c) => isObj(c) && products.has(c.value)).map((c) => {
    const p = products.get(c.value), mine = isGroup(p.group);
    const found = named(p.name, 'barcode', { grams: gramsOf(p.grams) });
    if (!found) return null;
    return mine ? Object.freeze(Object.assign({}, found, { group: p.group, ask: false })) : found;
  });
}
function fromReceipt(lines) {
  if (!Array.isArray(lines)) return [];
  return lines.slice(0, LINES_MAX).map((line) => named(line, 'receipt', { receipt: true }));
}
function fromResult(r, setup) {
  if (!r.ok || !isObj(r.data)) return [];
  if (r.task === 'objects') return fromObjects(r.data);
  if (r.task === 'text') return fromText(r.data);
  return fromCodes(r.data, setup);
}
function addAll(found, more) { // the same key is one item: the first reason stays, grams and the receipt join it
  return more.filter(Boolean).reduce((list, it) => {
    const at = list.findIndex((x) => x.key === it.key);
    if (at < 0) return list.length < ITEMS_MAX ? Object.freeze(list.concat([it])) : list;
    const old = list.at(at);
    const joined = Object.freeze(Object.assign({}, old, {
      grams: old.grams || it.grams, receipt: old.receipt || it.receipt }));
    return Object.freeze(list.map((x, i) => (i === at ? joined : x)));
  }, found);
}

// ---- his edits: they always win, and each change is counted -------------------------------------------------------
function editOf(raw) {
  if (!isObj(raw)) return null;
  const key = typeof raw.key === 'string' ? raw.key.slice(0, 80) : '', name = clean(raw.name);
  if (!key && !name) return null;
  return Object.freeze(Object.assign({ key, name },
    typeof raw.ticked === 'boolean' ? { ticked: raw.ticked } : {},
    isGroup(raw.group) ? { group: raw.group } : {},
    gramsOf(raw.grams) !== null ? { grams: gramsOf(raw.grams) } : {}));
}
function editsOf(list) {
  return Object.freeze((Array.isArray(list) ? list.slice(0, EDITS_MAX) : []).map(editOf).filter(Boolean));
}
function changed(it, e) {
  return Object.freeze(Object.assign({}, it, {
    ticked: e.ticked === undefined ? it.ticked : e.ticked,
    group: e.group === undefined ? it.group : e.group,
    ask: it.ask && e.group === undefined,
    grams: e.grams === undefined ? it.grams : e.grams,
  }));
}
function applyOne(items, e) {
  const fresh = e.name ? named(e.name, 'added', { grams: e.grams === undefined ? null : e.grams }) : null;
  const key = e.key || (fresh ? fresh.key : '');
  const at = items.findIndex((it) => it.key === key);
  if (at >= 0) return items.map((it, i) => (i === at ? changed(it, e) : it));
  if (!fresh || items.length >= ITEMS_MAX) return items; // nothing to change, and nothing to add
  return items.concat([changed(Object.assign({}, fresh, { ticked: true, proposed: null }), e)]);
}
function applied(found, edits) {
  const proposed = found.map((it) => Object.freeze(Object.assign({}, it, {
    ticked: true, proposed: Object.freeze({ ticked: true, group: it.group }) })));
  return edits.reduce(applyOne, proposed);
}
const isCorrection = (it) => !it.proposed || it.proposed.ticked !== it.ticked || it.proposed.group !== it.group;

// ---- the mix ------------------------------------------------------------------------------------------------------
function rounded(raw) { // whole per cents that add up to 100 (the largest remainders round up)
  const floors = raw.map((v) => Math.floor(v));
  const left = SHARE_TOTAL - floors.reduce((a, b) => a + b, 0);
  const byRest = raw.map((v, i) => [v - Math.floor(v), i]).sort((a, b) => b.at(0) - a.at(0) || a.at(1) - b.at(1));
  const order = byRest.map((x) => x.at(1));
  return floors.map((f, i) => f + (order.indexOf(i) < left ? 1 : 0));
}
function mix(counted) {
  const byWeight = counted.every((it) => it.grams !== null);
  const weight = (it) => (byWeight ? it.grams : 1);
  const total = counted.reduce((t, it) => t + weight(it), 0);
  const of = (g) => counted.filter((it) => it.group === g).reduce((t, it) => t + weight(it), 0);
  const raw = GROUPS.map((g) => (of(g) * SHARE_TOTAL) / total);
  return { byWeight, total, shares: rounded(raw) };
}
function checklist(items) {
  return { kind: 'checklist', items: items.map((it) => ({
    text: it.name + ': ' + (it.ask ? WORDS.which : LABELS.get(it.group)) + ' (' + WHY.get(it.why) + ')',
    ok: it.ticked ? (it.ask ? null : true) : false,
    key: it.key, name: it.name, group: it.group, label: LABELS.get(it.group), why: it.why, ask: it.ask,
    ticked: it.ticked, grams: it.grams,
  })) };
}
function tip(items) {
  const k = items.filter((it) => it.ask && it.ticked).length;
  if (!k) return { kind: 'tip', text: WORDS.ticks };
  const many = k === 1 ? 'item' : 'items';
  return { kind: 'tip', text: 'Pick a group for ' + k + ' ' + many + ' JARVIS does not know; until then '
    + (k === 1 ? 'it counts' : 'they count') + ' as Other.' };
}
function tallyOf(s, items, counted, m) {
  const shares = Object.fromEntries(GROUPS.map((g, i) => [g, m.shares.at(i)]));
  return Object.assign({ started_at: s.began, ended_at: Math.max(s.began, s.ended) }, shares, {
    items: counted.length,
    corrected: items.filter(isCorrection).length,
    from_receipt: counted.some((it) => it.receipt),
  });
}

function summary(s) {
  const items = s ? applied(s.found, s.edits) : [];
  if (!items.length) return { view: [{ kind: 'line', text: WORDS.none }], tally: null };
  const counted = items.filter((it) => it.ticked);
  if (!counted.length) {
    return { view: [{ kind: 'line', text: WORDS.unticked }, checklist(items), tip(items)], tally: null };
  }
  const m = mix(counted);
  const n = counted.length;
  const line = m.byWeight ? 'By weight: about ' + Math.round(m.total) + ' g.'
    : 'By count: ' + n + ' ' + (n === 1 ? 'item.' : 'items.');
  const bars = GROUPS.map((g, i) => ({ kind: 'bar', n: m.shares.at(i), word: LABELS.get(g), group: g }))
    .filter((b) => b.n > 0);
  const view = [{ kind: 'line', text: line }, ...bars, checklist(items)];
  return { view: view.length < 8 ? view.concat([tip(items)]) : view, tally: tallyOf(s, items, counted, m) };
}

function onResult(r, state) {
  if (!r || !TASKS.includes(r.task)) return state;
  const at = Number.isInteger(r.at) && r.at >= 0 ? r.at : 0;
  const setup = isObj(r.setup) ? r.setup : {};
  const s = state || { began: at, ended: at, found: Object.freeze([]), edits: Object.freeze([]) };
  const found = addAll(addAll(s.found, fromResult(r, setup)), fromReceipt(setup.items));
  const edits = setup.edits === undefined ? s.edits : editsOf(setup.edits);
  return Object.freeze({ began: Math.min(s.began, at), ended: Math.max(s.ended, at), found, edits });
}

JarvisVision.use({ id: 'basket', tasks: ['objects', 'text', 'code'], onResult, summary });
