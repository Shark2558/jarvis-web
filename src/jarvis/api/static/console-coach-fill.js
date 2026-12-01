// src/jarvis/api/static/console-coach-fill.js -- R9 builder C, row 250 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.6; ROWS.md): the known-container fill level. Use case `fill`, the tasks measure and quality, one photo on his tap
// (the Kitchen pane: JarvisVision.still(['measure', 'quality'], photo, {uses: ['fill'], setup})). Its setup (plain data
// on every Result, r.setup): {mode: 'level', box, container: {slot, ml, empty, full}, last?: {ml}}: the container he
// set up once (its box in the photo, its size in ml, and the level lines measure found on its empty and its full photo,
// 0 = the box's bottom .. 1 = its top; kept by the pane in PUT /v1/kitchen/containers/{slot}) and, when the pane has
// one, the amount at his last reading. A reading is the line measure finds between the two lines, as ml of the size,
// "about", give or take 7 %. A photo too dark or blurred (the camera panel's own limits), or whose line measure is not
// sure of (faint, blurred, or tilted more than 15 degrees: its `sure` is 0.5 at 15) says "I can't read the level."
// and is never guessed: a refused reading's tally has refused true and no amount. The drink since his last reading is
// offered as glasses (250 ml each) for R8's water count; the pane adds them on his Confirm (WaterLog, with Undo) and
// sets `logged`; his typed amount wins (the pane sets `ml`, `level` and `corrected`). A use case, held to the guard
// (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing and keeps nothing; its
// words pass the kitchen's not-medical scan (jarvis.meals.words). View widgets: big {n, word}, bar {n, word}, line
// {text}, tip {text}; its tally: FillTally (jarvis.coach.usecases).
const LIGHT_MIN = 0.2; // the camera panel's "It looks too dark."
const SHARP_MIN = 0.08; // and its "It looks blurred."
const SURE_MIN = 0.5; // measure's line: faint, blurred or tilted past 15 degrees is below it
const GIVE_OR_TAKE = 0.07; // of the container's size, rounded to 10 ml
const GLASS_ML = 250;
const SLOTS = 10, ML_MIN = 10, ML_MAX = 5000, LINES_APART = 0.05;
const WORDS = Object.freeze({
  cant: "I can't read the level.",
  dark: 'It looks too dark: turn a light on and retake it.',
  blurred: 'It looks blurred: hold the phone still and retake it.',
  line: "I can't find a clear, level line: the photo may be blurred or tilted. Hold the phone still and upright, with "
    + 'the whole container in the box, and retake it.',
  typed: 'Or type the amount: what you type wins.',
  setUp: 'Set this container up first: a photo of it empty, a photo of it full, and how much it holds.',
  take: 'Stand the container where you set it up and take a photo.',
  how: 'Looked at on this phone, against the two lines you set up.',
  kept: 'Kept: the container, the time and the amount. Never the photo.',
  fuller: 'Fuller than at the last reading: nothing is added to your water count.',
  ml: 'ml, about',
  left: '% left',
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const shown = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(1));
function containerOf(setup) {
  const c = setup && typeof setup === 'object' ? setup.container : null;
  if (!c || typeof c !== 'object') return null;
  const ok = Number.isInteger(c.slot) && c.slot >= 1 && c.slot <= SLOTS && num(c.ml, ML_MIN, ML_MAX)
    && num(c.empty, 0, 1) && num(c.full, 0, 1) && c.full - c.empty >= LINES_APART;
  return ok ? Object.freeze({ slot: c.slot, ml: c.ml, empty: c.empty, full: c.full }) : null;
}
function lastOf(setup) {
  const l = setup && typeof setup === 'object' ? setup.last : null;
  return l && typeof l === 'object' && num(l.ml, 0, ML_MAX) ? l.ml : null;
}
const qualityOf = (q) => ({ light: num(q && q.light, 0, 1) ? q.light : 0, sharp: num(q && q.sharp, 0, 1) ? q.sharp : 0 });
const worse = (p, q) => ({ light: Math.min(p.light, q.light), sharp: Math.min(p.sharp, q.sharp) });

function onResult(r, state) {
  if (!r || (r.task !== 'measure' && r.task !== 'quality')) return state;
  const at = Number.isInteger(r.at) ? r.at : 0;
  const base = state || { began: at, at, read: null, q: null };
  const s = Object.assign({}, base, { at: Math.max(base.at, at), container: containerOf(r.setup), last: lastOf(r.setup) });
  const q = qualityOf(r.quality);
  if (r.task === 'quality') return Object.assign({}, s, { q: s.q ? worse(s.q, q) : q });
  const d = r.ok && r.data ? r.data : {};
  const read = num(d.level, 0, 1) && num(d.sure, 0, 1) ? { level: d.level, sure: d.sure } : { level: 0, sure: 0 };
  return Object.assign({}, s, { read, q }); // a new photo: its own reading and its own light and sharpness
}

function refusal(s) { // the stop rules: never a guessed level
  if (s.q.light < LIGHT_MIN) return WORDS.dark;
  if (s.q.sharp < SHARP_MIN) return WORDS.blurred;
  return s.read.sure < SURE_MIN ? WORDS.line : '';
}

function drink(s, ml) { // the drink since his last reading, as glasses for R8's water count
  if (s.last === null) return [];
  const gone = Math.round(s.last - ml);
  if (gone <= 0) return [{ kind: 'line', text: WORDS.fuller }];
  const glasses = Math.round(gone / GLASS_ML);
  const text = glasses
    ? `${gone} ml gone since the last reading: about ${glasses} ${glasses === 1 ? 'glass' : 'glasses'} for your water count.`
    : `${gone} ml gone since the last reading: under half a glass, so nothing is added to your water count.`;
  return [{ kind: 'line', text }];
}

function summary(s) {
  if (!s || !s.read) return { view: [{ kind: 'tip', text: WORDS.take }], tally: null };
  if (!s.container) return { view: [{ kind: 'line', text: WORDS.setUp }], tally: null };
  const c = s.container, base = { started_at: s.began, ended_at: Math.max(s.began, s.at), container: c.slot };
  const why = refusal(s);
  if (why) {
    const view = [{ kind: 'line', text: WORDS.cant }, { kind: 'tip', text: why }, { kind: 'tip', text: WORDS.typed }];
    return { view, tally: Object.assign(base, { ml: 0, level: 0, logged: false, corrected: false, refused: true }) };
  }
  const ml = Math.round(clamp((s.read.level - c.empty) / (c.full - c.empty), 0, 1) * c.ml), level = Math.round((100 * ml) / c.ml);
  const pm = Math.max(10, Math.round((c.ml * GIVE_OR_TAKE) / 10) * 10);
  const view = [
    { kind: 'big', n: ml, word: WORDS.ml },
    { kind: 'bar', n: level, word: WORDS.left },
    { kind: 'line', text: `About ${ml} ml of ${shown(c.ml)} ml, give or take ${pm} ml.` },
    ...drink(s, ml),
    { kind: 'tip', text: WORDS.how },
    { kind: 'tip', text: WORDS.kept },
  ];
  return { view, tally: Object.assign(base, { ml, level, logged: false, corrected: false, refused: false }) };
}

JarvisVision.use({ id: 'fill', tasks: ['measure', 'quality'], onResult, summary });
