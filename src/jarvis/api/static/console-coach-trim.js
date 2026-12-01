// src/jarvis/api/static/console-coach-trim.js -- R9 builder C, row 256 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.6; ROWS.md): the leafy vegetable trimming yield. Use case `trim`, the task measure (mode area), two photos on his
// taps from the same spot on the same board (the Kitchen pane: JarvisVision.still(['measure'], photo, {uses: ['trim'],
// setup}) for each). Its setup (plain data on every Result, r.setup): {mode: 'area', box, step: 'before' | 'after',
// target?, board?, before_g?, after_g?}: the box he fitted the board in (the board's size, from his first photo; the
// same box for the second), which photo this is (without `step`: the first is before, the next after), and, when he
// typed them, the bunch's two weights in grams. The kept share is the leaves' area after over before (any leaf colour:
// green, or red amaranth; measure counts what is far from the board's colour); his weights, when typed, are shown
// beside the camera's figure and kept with it (TrimTally.before_g, after_g), so the two can be compared over his
// sessions (the row's weight correlation). If he types the weights after the photos, the pane puts them in the tally
// it keeps. A dark or blurred photo, a board with no leaves, or more leaves after than before keeps nothing. A use case,
// held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing and
// keeps nothing; its words pass the kitchen's not-medical scan (jarvis.meals.words). View widgets: big {n, word}, line
// {text}, tip {text}; its tally: TrimTally (jarvis.coach.usecases).
const LIGHT_MIN = 0.2; // the camera panel's "It looks too dark."
const SHARP_MIN = 0.08; // and its "It looks blurred."
const LEAVES_MIN = 0.02; // a board with less than this share of leaves has no bunch on it
const MORE_MAX = 1.1; // the second photo may show at most this much of the first's leaf area (the light, a leaf turned)
const GRAMS_MAX = 5000;
const WORDS = Object.freeze({
  take: 'Lay the whole bunch on the board, fit the board in the box and take a photo.',
  next: 'Now trim it, take the trimmings off the board, and take the second photo from the same spot.',
  none: "I can't find leaves on the board: lay the bunch on it, fit the board in the box and retake it.",
  more: 'The second photo shows more leaves than the first: take both photos from the same spot, on the same board.',
  dark: 'It looks too dark: turn a light on and retake it.',
  blurred: 'It looks blurred: hold the phone still and retake it.',
  cant: "I can't read this photo. Retake it.",
  how: 'By leaf area in the two photos, on the same board. Weigh the bunch if you want grams.',
  board: '% of the board is leaves',
  kept: '% of the bunch kept',
  trimmed: '% trimmed',
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const grams = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(1));
function issueOf(r) {
  const q = r.quality;
  if (!q || !num(q.light, 0, 1) || q.light < LIGHT_MIN) return WORDS.dark;
  if (!num(q.sharp, 0, 1) || q.sharp < SHARP_MIN) return WORDS.blurred;
  return r.ok && r.data && num(r.data.area, 0, 1) ? '' : WORDS.cant;
}
function weightsOf(setup, prev) { // his two weights, when both are typed (0 < before, 0 <= after)
  const ok = setup && num(setup.before_g, 0, GRAMS_MAX) && setup.before_g > 0 && num(setup.after_g, 0, GRAMS_MAX);
  return ok ? Object.freeze({ before: setup.before_g, after: setup.after_g }) : prev;
}

function onResult(r, state) {
  if (!r || r.task !== 'measure') return state;
  const at = Number.isInteger(r.at) ? r.at : 0, setup = r.setup && typeof r.setup === 'object' ? r.setup : {};
  const base = state || { began: at, at, before: null, after: null, weights: null };
  const s = Object.assign({}, base, { at: Math.max(base.at, at), weights: weightsOf(setup, base.weights), issue: issueOf(r) });
  if (s.issue) return s; // a photo that can't be read changes no area
  const step = setup.step === 'before' || setup.step === 'after' ? setup.step : (s.before === null ? 'before' : 'after');
  return step === 'before' ? Object.assign(s, { before: r.data.area, after: null }) : Object.assign(s, { after: r.data.area });
}

function byScale(w) {
  if (!w) return [];
  const kept = Math.round((100 * w.after) / w.before);
  return [{ kind: 'line', text: `By the scale: kept ${kept} % (${grams(w.after)} g of ${grams(w.before)} g).` }];
}

function summary(s) {
  if (!s) return { view: [{ kind: 'tip', text: WORDS.take }], tally: null };
  if (s.issue) return { view: [{ kind: 'line', text: s.issue }], tally: null };
  if (s.before === null) return { view: [{ kind: 'tip', text: WORDS.take }], tally: null };
  if (s.before < LEAVES_MIN) return { view: [{ kind: 'line', text: WORDS.none }], tally: null };
  const before = Math.round(s.before * 100);
  if (s.after === null) return { view: [{ kind: 'big', n: before, word: WORDS.board }, { kind: 'line', text: WORDS.next }], tally: null };
  if (s.after > s.before * MORE_MAX) return { view: [{ kind: 'line', text: WORDS.more }], tally: null };
  const kept = Math.min(100, Math.round((100 * s.after) / s.before));
  const view = [
    { kind: 'big', n: kept, word: WORDS.kept },
    { kind: 'line', text: `Kept ${kept} % of the bunch.` },
    { kind: 'big', n: 100 - kept, word: WORDS.trimmed },
    ...byScale(s.weights),
    { kind: 'tip', text: WORDS.how },
  ];
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), before_area: before, after_area: Math.round(s.after * 100),
    kept, before_g: s.weights ? s.weights.before : null, after_g: s.weights ? s.weights.after : null };
  return { view, tally };
}

JarvisVision.use({ id: 'trim', tasks: ['measure'], onResult, summary });
