// src/jarvis/api/static/console-coach-browning.js -- R9 builder C, row 258 (docs/plans/r9-kitchen.md v9.0.1 sections
// 2.1, 4.6; ROWS.md): the cut-fruit browning score. Use case `browning`, the task measure (mode mean), a photo on his
// tap right after cutting and more later from the same spot (the Kitchen pane: JarvisVision.still(['measure'], photo,
// {uses: ['browning'], setup}) for each; reset('browning') starts a new fruit). Its setup (plain data on every Result,
// r.setup): {mode: 'mean', box, white_box? | white?, first?: {l, a, b}, at?}: the box on the cut side, a white
// reference he tapped (measure corrects the light with it), and, after the page was reloaded, the first photo's colour
// and time (unix seconds) the pane held (measure's own `lab` for that photo), else the first photo of this session is
// the starting colour. Each later photo gives Delta E (CIE76) from the first colour, a score 0..100 (4 a unit of Delta
// E: 25 is fully brown), shown as 0..10, and the minutes since the first photo. The same pair of photos always gives
// the same score (plain arithmetic). A dark or blurred photo is not compared; without a white reference the score is
// "about". A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels,
// sends nothing and keeps nothing; its words pass the kitchen's not-medical scan (jarvis.meals.words). View widgets:
// big {n, word}, line {text}, tip {text}; its tally: BrowningTally (jarvis.coach.usecases).
const LIGHT_MIN = 0.2; // the camera panel's "It looks too dark."
const SHARP_MIN = 0.08; // and its "It looks blurred."
const SCORE_PER_DE = 4; // Delta E 25 from the first colour scores 100
const DAY_S = 86400; // a session is at most a day (the tally's span)
const PHOTOS_MAX = 500;
const WORDS = Object.freeze({
  take: 'Photograph the cut side right after cutting, then again later from the same spot and in the same light.',
  first: 'First photo: its colour is the starting point.',
  again: 'Check again in 15 minutes, from the same spot and in the same light.',
  how: 'Scored from the colour of the cut side against the first photo.',
  about: 'No white reference in the photos, so the score is about: take each one in the same light, or keep a white '
    + 'plate or paper in the photo.',
  dark: 'It looks too dark to compare: turn a light on and retake it.',
  blurred: 'It looks blurred: hold the phone still and retake it.',
  cant: "I can't read this photo. Retake it.",
  late: 'More than a day since the first photo: start again with a fresh cut.',
  since: 'min since the first photo',
  tenths: 'of 10',
});
const LEVELS = Object.freeze([[0, 'No browning yet'], [3, 'Light browning'], [6, 'Some browning'], [10, 'Strong browning']]);

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const isBox = (b) => !!b && typeof b === 'object' && [b.x, b.y, b.w, b.h].every((v) => num(v, 0, 1));
const labOf = (v) => (!!v && typeof v === 'object' && num(v.l, 0, 100) && num(v.a, -128, 127) && num(v.b, -128, 127)
  ? Object.freeze({ l: v.l, a: v.a, b: v.b }) : null);
const deltaE = (p, q) => Math.hypot(p.l - q.l, p.a - q.a, p.b - q.b);
const wordOf = (tenth) => LEVELS.find(([upTo]) => tenth <= upTo).at(1);
function issueOf(r) {
  const q = r.quality;
  if (!q || !num(q.light, 0, 1) || q.light < LIGHT_MIN) return WORDS.dark;
  if (!num(q.sharp, 0, 1) || q.sharp < SHARP_MIN) return WORDS.blurred;
  return labOf(r.ok && r.data ? r.data.lab : null) ? '' : WORDS.cant;
}
function handed(setup, at) { // the first colour and time the pane held, when it was reloaded
  const first = labOf(setup.first);
  if (!first) return null;
  const when = Number.isInteger(setup.at) && setup.at <= at && at - setup.at <= DAY_S ? setup.at : at;
  return { first, firstAt: when };
}

function fresh(setup, at) { // a new session: the first colour handed back by the pane, or none yet
  const start = { began: at, at, first: null, firstAt: at, last: null, lastAt: at, photos: 0, white: true };
  const given = handed(setup, at);
  return given ? Object.assign(start, given, { began: given.firstAt, photos: 1 }) : start;
}

function onResult(r, state) {
  if (!r || r.task !== 'measure') return state;
  const at = Number.isInteger(r.at) ? r.at : 0, setup = r.setup && typeof r.setup === 'object' ? r.setup : {};
  const white = isBox(setup.white_box) || !!labOf(setup.white);
  const s = Object.assign({}, state || fresh(setup, at), { issue: issueOf(r) });
  if (s.issue) return s; // a photo that can't be read is not compared
  const lab = labOf(r.data.lab);
  if (!s.first) return Object.assign(s, { first: lab, firstAt: at, began: at, at, photos: 1, white: s.white && white });
  if (at - s.firstAt > DAY_S) return Object.assign(s, { issue: WORDS.late });
  return Object.assign(s, { last: lab, lastAt: at, at: Math.max(s.at, at), began: Math.min(s.began, s.firstAt),
    photos: Math.min(PHOTOS_MAX, s.photos + 1), white: s.white && white });
}

function summary(s) {
  if (!s) return { view: [{ kind: 'tip', text: WORDS.take }], tally: null };
  if (!s.first) return { view: [{ kind: 'line', text: s.issue || WORDS.take }], tally: null };
  const de = s.last ? deltaE(s.first, s.last) : 0, score = Math.min(100, Math.round(de * SCORE_PER_DE));
  const tenth = Math.round(score / 10), minutes = s.last ? Math.min(1440, Math.round((s.lastAt - s.firstAt) / 6) / 10) : 0;
  const issue = s.issue ? [{ kind: 'line', text: s.issue }] : [];
  const tally = { started_at: s.firstAt, ended_at: Math.max(s.firstAt, s.last ? s.lastAt : s.firstAt),
    delta_e: Math.round(Math.min(150, de) * 10) / 10, score, minutes, photos: s.photos };
  if (!s.last) {
    const view = [...issue, { kind: 'line', text: WORDS.first }, { kind: 'big', n: 0, word: `${WORDS.tenths}: ${wordOf(0)}` },
      { kind: 'tip', text: WORDS.again }];
    return { view, tally };
  }
  const view = [
    ...issue,
    { kind: 'big', n: tenth, word: `${WORDS.tenths}: ${wordOf(tenth)}` },
    { kind: 'line', text: `${wordOf(tenth)}: ${tenth} of 10.` },
    { kind: 'big', n: Math.round(minutes), word: WORDS.since },
    { kind: 'line', text: WORDS.how },
    ...(s.white ? [] : [{ kind: 'tip', text: WORDS.about }]),
    { kind: 'tip', text: WORDS.again },
  ];
  return { view, tally };
}

JarvisVision.use({ id: 'browning', tasks: ['measure'], onResult, summary });
