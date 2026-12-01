// src/jarvis/api/static/console-coach-dish.js -- R9 builder A, row 241 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.4, D3; ADR-65, ADR-67): AI food recognition and meal logging. Use case `dish`: the tasks embed and quality, one
// photo on his tap (the Kitchen pane: JarvisVision.still(['embed', 'quality'], photo, {uses: ['dish'], setup})).
// What it does: the photo's fingerprint (embed: 1,280 numbers made on this phone, never the photo) is compared with
// the fingerprints of the meals he CONFIRMED before (his dish library, GET /v1/kitchen/dishes, read once a session):
// each dish scores its nearest fingerprint (cosine), and the five best at or above MATCH_MIN are suggested, the most
// likely first. A photo that matches nothing says "Name this dish" with the starter list, never a guess. A photo too
// dark, too bright or blurred says so (the photo's own light and sharpness) and suggests nothing. Learned only from
// his own confirmed meals, on the phone: his correction is kept as the dish (the pane's PUT /v1/kitchen/dishes) and the
// next suggestion reads it.
// Its setup (plain data on every Result, r.setup):
//   library  [{name, prints: [{v, model} | v]}]  his dishes and their fingerprints (the pages' dishes, flattened)
//   picks    [name, ...]                          his CONFIRMED dishes, first the one for this photo: set only on the
//                                                 pane's Confirm (still(['quality'], photo, {uses: ['dish'], setup}))
//   taps     0..100 (optional)                    his taps after the photo, counted by the pane
//   asked    true when he used the paid check ("Ask Claude about this dish")
// Its view widgets: line {text}; tip {text}; checklist {items: [{text, ok, prints}]} (the five, the first marked;
// or the starter list under "Name this dish"). Its tally: DishTally (jarvis.coach.usecases), ONLY after Confirm:
// nothing is kept before he confirms. A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a
// tally out; it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). Every rule (the match bar, the light and blur stops, Confirm) lives here (ADR-64). ASCII only.
const TOP_N = 5;
const MATCH_MIN = 0.6; // cosine; below it a dish is not suggested (no match: "Name this dish")
const LIGHT_MIN = 0.12; // the photo's mean light (0..1): darker cannot be read
const LIGHT_MAX = 0.95; // brighter is glare or a blown-out photo
const SHARP_MIN = 0.05; // the photo's sharpness (0..1): lower is blurred
const PICKS_MAX = 12;
const NAME_MAX = 60;
const TAPS_MAX = 100;
const WORDS = Object.freeze([
  'Name this dish',
  'Looked at on this phone. The photo is dropped when you confirm.',
  'From your own meals: the first is marked. Pick another, or correct it.',
  'Pick it from the list, or type it in your own words.',
  'Nothing is kept until you confirm.',
  "I can't make out the dish: the photo is too dark.",
  "I can't make out the dish: the photo is too bright.",
  "I can't make out the dish: the photo is blurred.",
  "I can't make out the dish from this photo.",
  'Switch on the kitchen light or move nearer a window, hold the phone straight above the plate, and fit the whole plate in.',
  'Nothing was kept from this photo. Retake it, choose a photo, or type the dish.',
  'Kept: your dishes, the portion and the rough numbers. Never the photo.',
]);
const [NAME_IT, LOOKED, SUGGEST, PICK_OR_TYPE, NOTHING_KEPT, TOO_DARK, TOO_BRIGHT, BLURRED, NOT_READ, FIXES, NOTHING_FROM,
  KEPT] = WORDS;
// The starter list's names (jarvis.meals.data.starter_dishes.json; tests/test_r9_a_meals.py keeps them equal)
const STARTER_NAMES = Object.freeze(/*STARTERS-BEGIN*/[
  "Aloo gobi", "Aloo paratha", "Aloo posto", "Aloo sabzi", "Appam", "Avial", "Baingan bharta", "Banana", "Bhakri",
  "Bhindi masala", "Buttermilk", "Chapati", "Chicken biryani", "Chicken curry", "Cholar dal", "Chole", "Curd",
  "Curd rice", "Dal", "Dal tadka", "Dalma", "Dhokla", "Dosa", "Egg curry", "Erissery", "Filter coffee",
  "Fish curry", "Fish fry", "Fruit bowl", "Green salad", "Idiyappam", "Idli", "Jeera rice", "Kadala curry",
  "Kadhi", "Khichdi", "Lemon rice", "Masala dosa", "Masoor dal", "Medu vada", "Misal pav", "Mixed vegetables",
  "Moong dal", "Moru curry", "Mutton curry", "Naan", "Olan", "Omelette", "Pakhala", "Pakora", "Palak paneer",
  "Paneer butter masala", "Papad", "Paratha", "Parotta", "Pav bhaji", "Payasam", "Poha", "Prawn curry", "Puri",
  "Puttu", "Ragi mudde", "Raita", "Rajma", "Rasam", "Rice", "Saga bhaja", "Sambar", "Samosa", "Santula", "Shukto",
  "Tea with milk", "Thepla", "Thoran", "Upma", "Uttapam", "Vegetable biryani", "Vegetable pulao", "Vegetable stew",
  "Ven pongal"
]/*STARTERS-END*/);

const key = (s) => String(s).split(/\s+/).filter(Boolean).join(' ').toLowerCase();
const nameOf = (s) => (typeof s === 'string' ? s.split(/\s+/).filter(Boolean).join(' ').slice(0, NAME_MAX) : '');
const atOf = (r) => (Number.isInteger(r && r.at) ? r.at : 0);

function bytesOf(v) { // a fingerprint's base64 -> its numbers (null when it isn't one)
  if (typeof v !== 'string' || !v.length) return null;
  try { return Uint8Array.from(atob(v), (c) => c.charCodeAt(0)); } catch (_) { return null; }
}
function cosine(a, b) {
  if (!a || !b || a.length !== b.length) return 0;
  let ab = 0, aa = 0, bb = 0;
  a.forEach((x, i) => { const y = b.at(i); ab += x * y; aa += x * x; bb += y * y; });
  return aa && bb ? ab / Math.sqrt(aa * bb) : 0;
}
function printsOf(dish, model) { // a dish's fingerprints of the same model as the photo's (never across models)
  const all = Array.isArray(dish && dish.prints) ? dish.prints : [];
  return all.map((p) => (typeof p === 'string' ? { v: p, model } : p))
    .filter((p) => p && p.model === model).map((p) => bytesOf(p.v)).filter((b) => b !== null);
}
/** The five dishes nearest the photo's fingerprint, each scored by its nearest print; none under MATCH_MIN. */
function suggest(query, library) {
  const q = bytesOf(query && query.v);
  if (!q || !Array.isArray(library)) return [];
  const scored = [];
  library.forEach((dish) => {
    const name = nameOf(dish && dish.name), prints = printsOf(dish, query.model);
    if (!name || !prints.length) return;
    const score = Math.max(...prints.map((p) => cosine(q, p)));
    if (score >= MATCH_MIN) scored.push({ name, score: Math.round(score * 1000) / 1000, prints: prints.length });
  });
  return scored.sort((a, b) => b.score - a.score || (a.name < b.name ? -1 : 1)).slice(0, TOP_N);
}

function qualityWhy(q) { // the photo's own light and sharpness: '' when it can be read
  if (!q || !Number.isFinite(q.light) || !Number.isFinite(q.sharp)) return '';
  if (q.light < LIGHT_MIN) return TOO_DARK;
  if (q.light > LIGHT_MAX) return TOO_BRIGHT;
  return q.sharp < SHARP_MIN ? BLURRED : '';
}
function confirmOf(setup) { // his Confirm, from the pane: the dishes he kept (never before he taps it)
  if (!setup || !Array.isArray(setup.picks)) return null;
  const picks = setup.picks.map(nameOf).filter(Boolean).slice(0, PICKS_MAX);
  if (!picks.length) return null;
  const taps = Number.isInteger(setup.taps) && setup.taps >= 0 ? Math.min(TAPS_MAX, setup.taps) : null;
  return { picks, taps, asked: setup.asked === true };
}

function onResult(r, state) {
  const at = atOf(r);
  const s = Object.assign({ began: at, at, query: null, ranked: null, quality: null, unread: false, confirm: null },
    state || {}, { at: Math.max((state && state.at) || 0, at) });
  if (!s.began) s.began = at;
  if (r && r.task === 'quality' && r.ok) s.quality = r.data;
  if (r && r.task === 'embed') {
    if (!s.quality && r.quality) s.quality = r.quality; // the photo's light and sharpness ride on every Result
    if (r.ok && typeof r.data.v === 'string') {
      s.query = { v: r.data.v, model: r.data.model };
      s.ranked = suggest(s.query, r.setup && r.setup.library);
      s.unread = false;
    } else { s.unread = true; }
  }
  const confirm = confirmOf(r && r.setup);
  if (confirm) s.confirm = confirm;
  return s;
}

function tallyOf(s) { // DishTally: what he confirmed against what was suggested (the edit rate, the taps)
  const c = s.confirm, ranked = s.ranked || [], first = c.picks[0];
  const hit = (p) => ranked.some((x) => key(x.name) === key(p));
  const firstRight = ranked.length && key(ranked[0].name) === key(first) ? 1 : 0;
  const corrected = ranked.length && !firstRight ? 1 : 0;
  const named = (ranked.length ? 0 : 1) + (c.picks.length - 1); // no suggestion to take, or a dish he added
  const own = 1 + (firstRight ? 0 : (hit(first) ? 1 : 2)) + 2 * (c.picks.length - 1); // Confirm, a pick, or typed
  return { started_at: s.began, ended_at: Math.max(s.began, s.at), dishes: c.picks.length, first_right: firstRight,
    in_top5: c.picks.filter(hit).length, corrected, named, taps: c.taps === null ? Math.min(TAPS_MAX, own) : c.taps,
    asked: c.asked };
}

function summary(s) {
  if (!s || (!s.query && !s.unread && !s.quality)) return { view: [{ kind: 'tip', text: NOTHING_KEPT }], tally: null };
  const tally = s.confirm && s.began ? tallyOf(s) : null;
  if (tally) return { view: [{ kind: 'line', text: KEPT }], tally };
  const why = qualityWhy(s.quality) || (s.unread ? NOT_READ : '');
  if (why) return { view: [{ kind: 'tip', text: why }, { kind: 'line', text: FIXES }, { kind: 'line', text: NOTHING_FROM }], tally: null };
  const ranked = s.ranked || [];
  if (!ranked.length) {
    const items = STARTER_NAMES.map((text) => ({ text, ok: null }));
    return { view: [{ kind: 'tip', text: NAME_IT }, { kind: 'checklist', items }, { kind: 'line', text: PICK_OR_TYPE },
      { kind: 'line', text: NOTHING_KEPT }], tally: null };
  }
  const items = ranked.map((x, i) => ({ text: x.name, ok: i === 0 ? true : null, prints: x.prints }));
  return { view: [{ kind: 'line', text: LOOKED }, { kind: 'checklist', items }, { kind: 'line', text: SUGGEST },
    { kind: 'line', text: NOTHING_KEPT }], tally: null };
}

JarvisVision.use({ id: 'dish', tasks: ['embed', 'quality'], onResult, summary });
