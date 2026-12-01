// src/jarvis/api/static/console-coach-ripe.js -- R9 builder C, row 252 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.6, 6.7; ROWS.md): ripeness and visible dark spots of Indian fruit, from colour only. Use case `ripeness`, the task
// measure (mode bands), one photo on his tap (the Kitchen pane: JarvisVision.still(['measure'], photo, {uses:
// ['ripeness'], setup})). Its setup (plain data on every Result, r.setup): {mode: 'bands', fruit, box, white_box? |
// white?}: the fruit he picked (banana, mango, tomato, papaya, guava: the registry's FRUIT; the list can grow), the box
// he fitted it in, and a white reference he tapped (a plate or paper in the photo; measure corrects the light with it).
// Each fruit weighs measure's colour bands from unripe (0) to ripe (1); the dark-spot share is the dark and brown bands'
// share of the fruit. Five steps (unripe, turning, ripe, very ripe, past ripe) are shown; the registry's three stages
// are kept (unripe and turning: unripe; very ripe and past ripe: very_ripe). Very ripe says "eat soon"; every card says
// "Colour only: taste may differ." and "If in doubt, throw it out." and never that a fruit is safe to eat. No bruise,
// mould or cut detection is claimed: only the skin's colour and its dark spots. Without a white reference the colours
// are "about". A dark or blurred photo, an unknown fruit, or a box with too little fruit in it keeps nothing. A use
// case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing
// and keeps nothing; its words pass the kitchen's not-medical scan (jarvis.meals.words). View widgets: line {text},
// big {n, word}, tip {text}; its tally: RipenessTally (jarvis.coach.usecases).
const LIGHT_MIN = 0.2; // the camera panel's "It looks too dark."
const SHARP_MIN = 0.08; // and its "It looks blurred."
const FRUIT_MIN = 0.25; // the fruit's colours (and its spots) fill at least this share of the box
const UNRIPE_MAX = 0.3; // the colour index (0 unripe .. 1 ripe) below which it is unripe
const RIPE_MIN = 0.65; // and from which it is ripe (turning between)
const SPOT_VERY = 0.1; // a ripe fruit with this share of dark spots is very ripe
const SPOT_PAST = 0.45; // and with this share, past ripe
const SPOTS = Object.freeze(['dark', 'brown']);
const FRUITS = new Map([ // each band's weight from unripe (0) to ripe (1); a band not listed is not the fruit's skin
  ['banana', new Map([['green', 0], ['light_green', 0.2], ['yellow_green', 0.5], ['yellow', 1], ['orange', 1], ['cream', 1]])],
  ['mango', new Map([['green', 0], ['light_green', 0.2], ['yellow_green', 0.4], ['yellow', 1], ['orange', 1], ['red', 1], ['pink', 1]])],
  ['tomato', new Map([['green', 0], ['light_green', 0], ['yellow_green', 0.2], ['yellow', 0.35], ['orange', 0.5], ['pink', 0.75], ['red', 1]])],
  ['papaya', new Map([['green', 0], ['light_green', 0.2], ['yellow_green', 0.45], ['yellow', 1], ['orange', 1]])],
  ['guava', new Map([['green', 0], ['light_green', 0.45], ['yellow_green', 0.8], ['yellow', 1], ['cream', 1]])],
]);
const STEPS = Object.freeze([
  Object.freeze({ stage: 'unripe', name: 'unripe', text: 'Not ripe yet: give it a few days.' }),
  Object.freeze({ stage: 'unripe', name: 'turning', text: 'Turning: ripe in a day or two.' }),
  Object.freeze({ stage: 'ripe', name: 'ripe', text: 'Ripe: eat in 1 to 2 days.' }),
  Object.freeze({ stage: 'very_ripe', name: 'very ripe', text: 'Very ripe: eat soon.' }),
  Object.freeze({ stage: 'very_ripe', name: 'past ripe', text: 'Mostly dark: past ripe by its colour.' }),
]);
const WORDS = Object.freeze({
  colourOnly: 'Colour only: taste may differ.',
  inDoubt: 'If in doubt, throw it out.',
  skin: "From the skin only: its colour and dark spots. It can't see inside the fruit.",
  about: 'No white reference in the photo, so these colours are about. A white plate or paper beside the fruit helps.',
  pick: 'Pick the fruit first: banana, mango, tomato, papaya or guava.',
  take: 'Fill the box with the fruit and take a photo, with a white plate or paper beside it if you can.',
  dark: "I can't read the colours: it looks too dark. Turn a light on and retake it.",
  blurred: "I can't read the colours: it looks blurred. Hold the phone still and retake it.",
  none: "I can't see the fruit: fill the box with it and retake it.",
  cant: "I can't read this photo. Retake it.",
  spots: '% of the skin with dark spots',
  steps: 'of 5',
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const isBox = (b) => !!b && typeof b === 'object' && [b.x, b.y, b.w, b.h].every((v) => num(v, 0, 1));
const isLab = (v) => !!v && typeof v === 'object' && [v.l, v.a, v.b].every((n) => typeof n === 'number' && Number.isFinite(n));
const whiteOf = (setup) => !!setup && (isBox(setup.white_box) || isLab(setup.white));
function sharesOf(r) { // [[band, share]...] from a measure Result, or null
  const shares = r.ok && r.data && Array.isArray(r.data.shares) ? r.data.shares : null;
  return shares ? Object.freeze(shares.filter((x) => x && typeof x.band === 'string' && num(x.share, 0, 1)).map((x) => [x.band, x.share])) : null;
}
function qualityIssue(q) {
  if (!q || !num(q.light, 0, 1) || q.light < LIGHT_MIN) return WORDS.dark;
  return !num(q.sharp, 0, 1) || q.sharp < SHARP_MIN ? WORDS.blurred : '';
}

function onResult(r, state) {
  if (!r || r.task !== 'measure') return state;
  const at = Number.isInteger(r.at) ? r.at : 0, setup = r.setup && typeof r.setup === 'object' ? r.setup : {};
  const base = state || { began: at, at };
  return Object.assign({}, base, { at: Math.max(base.at, at), fruit: typeof setup.fruit === 'string' ? setup.fruit : '',
    white: whiteOf(setup), shares: sharesOf(r), issue: qualityIssue(r.quality) });
}

/** The step (1..5) and the dark-spot share from the band shares, or null when too little of the box is the fruit. */
function judge(shares, weights) {
  const share = (band) => shares.filter(([b]) => b === band).reduce((t, [, v]) => t + v, 0);
  let colour = 0, ripe = 0;
  weights.forEach((w, band) => { const v = share(band); colour += v; ripe += v * w; });
  const spots = SPOTS.reduce((t, band) => t + share(band), 0), fruit = colour + spots;
  if (fruit < FRUIT_MIN) return null;
  const index = colour > 0 ? ripe / colour : 0, spotShare = spots / fruit;
  let step = 3;
  if (spotShare >= SPOT_PAST) step = 5;
  else if (index < UNRIPE_MAX) step = 1;
  else if (index < RIPE_MIN) step = 2;
  else if (spotShare >= SPOT_VERY) step = 4;
  return { step, spots: spotShare };
}

function summary(s) {
  if (!s) return { view: [{ kind: 'tip', text: WORDS.take }], tally: null };
  const weights = FRUITS.get(s.fruit);
  if (!weights) return { view: [{ kind: 'line', text: WORDS.pick }], tally: null };
  if (s.issue) return { view: [{ kind: 'line', text: s.issue }], tally: null };
  if (!s.shares) return { view: [{ kind: 'line', text: WORDS.cant }], tally: null };
  const got = judge(s.shares, weights);
  if (!got) return { view: [{ kind: 'line', text: WORDS.none }], tally: null };
  const step = STEPS.at(got.step - 1), spots = Math.round(got.spots * 100);
  const view = [
    { kind: 'line', text: `${step.text} Step ${got.step} of 5.` },
    { kind: 'big', n: got.step, word: `${WORDS.steps}: ${step.name}` },
    { kind: 'big', n: spots, word: WORDS.spots },
    { kind: 'line', text: WORDS.colourOnly },
    { kind: 'line', text: WORDS.skin },
    { kind: 'line', text: WORDS.inDoubt },
    ...(s.white ? [] : [{ kind: 'tip', text: WORDS.about }]),
  ];
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), fruit: s.fruit, stage: step.stage, spots, white_ref: s.white };
  return { view, tally };
}

JarvisVision.use({ id: 'ripeness', tasks: ['measure'], onResult, summary });
