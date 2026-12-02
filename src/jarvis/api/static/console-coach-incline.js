// src/jarvis/api/static/console-coach-incline.js -- R10 builder B, row 273 (docs/plans/r10-care.md v10.0.1 sections 2,
// 4.6, D9, 6.2; seam S11): use case `bed-incline`, the task quality (still), the PHOTO way (the sensor way, the first
// one, is the pure rule console-coach-tilt.js, which the Care pane calls itself). A photo of the bed from the side, the
// phone upright; the pane hands his four taps and the phone's tilt from upright when it was taken (from the same tilt
// sensor) in `setup`; the Result brings the photo's aspect (width / height, ADR-55: x is scaled by it, so an upright
// photo's angles are true). Its setup (plain data on the Result, r.setup):
//   {way: 'photo', taps: [{x, y} x 4] (0..1 of the photo: two on the backrest, then two on the bed's flat part),
//    level: degrees from upright (refused past LEVEL_MAX), clinician: {bed_from, bed_to} | null (whole degrees: only HIS
//    CLINICIAN's range; JARVIS never suggests one)}
// The angle is the one between the two lines, 0..90 degrees, in tenths. Against his clinician's range: inside, below or
// above; with none: "Your clinician's angle isn't set. JARVIS never suggests one." (inside 'none'). A dark photo, taps
// that don't make two lines, or a phone tilted past 5 degrees is a retake, never an angle.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words: the fixed lines word for word, a test
// holds them equal). View widgets: big {n, word}, line {text}, tip {text}; its tally BedInclineTally {angle_d10, way
// 'photo', zeroed false, inside, the session's start and end}: never a tap, a point or the photo.
const LEVEL_MAX = 5; // degrees from upright (plan 4.6: refused past 5)
const LIGHT_MIN = 0.2; // the camera panel's "It looks too dark."
const DEG = 180 / Math.PI;
const WORDS = Object.freeze({
  angleOnly: 'This measures the angle only. Your clinician decides the angle.',
  noAngle: "Your clinician's angle isn't set. JARVIS never suggests one.",
  inside: 'Inside the {lo}\u2013{hi}\u00b0 your clinician set.',
  below: 'Below the {lo}\u2013{hi}\u00b0 your clinician set.',
  above: 'Above the {lo}\u2013{hi}\u00b0 your clinician set.',
  backrest: 'Backrest: about {n}\u00b0.',
  level: 'Level when taken: {n}\u00b0.',
  tilted: 'The phone was tilted {n}\u00b0 from upright: hold it upright, side on to the bed, and retake. A photo tilted past 5\u00b0 is refused.',
  taps: 'Tap two points on the backrest, then two on the bed\u2019s flat part.',
  dark: 'It looks too dark to see the bed: turn a light on and retake.',
  how: 'Measured by the photo\u2019s four taps.',
});

const num = (v) => typeof v === 'number' && Number.isFinite(v);
const pt = (p) => !!p && typeof p === 'object' && num(p.x) && num(p.y) && p.x >= 0 && p.x <= 1 && p.y >= 0 && p.y <= 1;
const fill = (text, o) => Object.entries(o).reduce((t, [k, v]) => t.replace('{' + k + '}', String(v)), text);
const rangeOf = (c) => (c && Number.isInteger(c.bed_from) && Number.isInteger(c.bed_to) && c.bed_from >= 0 && c.bed_to <= 90
  && c.bed_from < c.bed_to ? { lo: c.bed_from, hi: c.bed_to } : null);
function insideOf(angle10, r) {
  if (!r) return 'none';
  return angle10 < r.lo * 10 ? 'below' : angle10 > r.hi * 10 ? 'above' : 'yes';
}

function angleOf(taps, aspect) { // tenths of a degree between the two lines, or null when they aren't two lines
  if (!Array.isArray(taps) || taps.length !== 4 || !taps.every(pt)) return null;
  const k = num(aspect) && aspect > 0 ? aspect : 1;
  const v = (a, b) => [(b.x - a.x) * k, b.y - a.y];
  const p = v(taps[0], taps[1]), q = v(taps[2], taps[3]), lp = Math.hypot(...p), lq = Math.hypot(...q);
  if (lp < 0.03 || lq < 0.03) return null; // two taps on top of each other: no line
  const cos = Math.abs(p[0] * q[0] + p[1] * q[1]) / (lp * lq);
  return Math.round(Math.acos(Math.min(1, cos)) * DEG * 10);
}

function onResult(r, state) {
  if (!r || r.task !== 'quality') return state;
  const at = Number.isInteger(r.at) ? r.at : 0, setup = r.setup && typeof r.setup === 'object' ? r.setup : {};
  const s = { began: state && Number.isInteger(state.began) ? Math.min(state.began, at) : at, at, angle: null, issue: '', level: null,
    range: rangeOf(setup.clinician) };
  const q = r.ok ? r.data : null;
  if (!q || !num(q.light) || q.light < LIGHT_MIN) return Object.assign(s, { issue: WORDS.dark });
  if (!num(setup.level) || Math.abs(setup.level) > LEVEL_MAX) {
    return Object.assign(s, { issue: fill(WORDS.tilted, { n: num(setup.level) ? Math.round(Math.abs(setup.level) * 10) / 10 : '?' }) });
  }
  const angle = angleOf(setup.taps, r.aspect);
  if (angle === null) return Object.assign(s, { issue: WORDS.taps });
  return Object.assign(s, { angle, level: Math.round(Math.abs(setup.level) * 10) / 10 });
}

function summary(s) {
  if (!s) return { view: [{ kind: 'tip', text: WORDS.angleOnly }], tally: null };
  if (s.angle === null) return { view: [{ kind: 'line', text: s.issue || WORDS.taps }, { kind: 'tip', text: WORDS.angleOnly }], tally: null };
  const deg = Math.round(s.angle / 10), inside = insideOf(s.angle, s.range);
  const verdict = s.range ? fill(inside === 'yes' ? WORDS.inside : inside === 'below' ? WORDS.below : WORDS.above, s.range) : WORDS.noAngle;
  const view = [
    { kind: 'big', n: deg, word: 'backrest' },
    { kind: 'line', text: fill(WORDS.backrest, { n: deg }) },
    { kind: inside === 'yes' || inside === 'none' ? 'line' : 'tip', text: verdict },
    { kind: 'line', text: fill(WORDS.level, { n: s.level }) },
    { kind: 'line', text: WORDS.how },
    { kind: 'tip', text: WORDS.angleOnly },
  ];
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), angle_d10: s.angle, way: 'photo', zeroed: false, inside };
  return { view, tally };
}

JarvisVision.use({ id: 'bed-incline', tasks: ['quality'], onResult, summary });
