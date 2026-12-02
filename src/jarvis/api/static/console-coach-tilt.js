// src/jarvis/api/static/console-coach-tilt.js -- R10 builder B, row 273 (docs/plans/r10-care.md v10.0.1 sections 2,
// 4.6, 4.8, D9, 6.2; seam S11): the bed incline's tilt rule, the SENSOR way. PURE (held to the use-case guard, `export`
// aside: tests/r7_jsguard.py pure_problems): numbers in, numbers and fixed words out; no page, network, storage, camera,
// sensor or engine, and it keeps nothing. The Care pane reads `devicemotion` (accelerationIncludingGravity, about 60
// samples a second for SAMPLE_S seconds, only after his tap on Zero or Measure) and hands the samples here; only the
// angle is kept (the photo way is the use case console-coach-incline.js).
//   SAMPLE_S, STILL_SPREAD        2 s of samples a reading takes; m/s2: a wobble above it is "Hold still", never a reading
//   SAMPLES_MIN                   30: fewer samples than that is not a reading
//   gravityOf(samples) -> {x, y, z} | null   the mean gravity the phone felt, null while it moves (the samples' spread,
//                                 the root of the three axes' variances, over STILL_SPREAD), with too few samples, or
//                                 when it is not gravity alone (G_RANGE)
//   angleOf(samples) -> tenths of a degree | null   the screen's tilt from level, acos(|z| / |g|) (the live angle)
//   between(zero, back) -> tenths of a degree | null   zero and back are gravityOf's: the angle between the phone flat on
//                                 the mattress (or the floor) and the phone flat along the backrest, so the floor's or the
//                                 mattress's own tilt is taken out whichever way it leans; a phone laid face down is
//                                 folded back (never past 90 degrees). No zero: the backrest's own tilt from level
//   insideOf(angle10, clinician) -> 'yes' | 'below' | 'above' | 'none'   against the range HIS CLINICIAN set
//                                 ({bed_from, bed_to}, whole degrees); 'none' with no range: JARVIS never suggests one
//   reading({zero, back, clinician, started_at, ended_at}) -> {view, tally} | null   the sensor way's card: the view's
//                                 widgets (the console's renderer kinds) and the tally to keep (BedInclineTally: angle_d10,
//                                 way 'sensor', zeroed, inside, the session's start and end); null without a back reading
//   WORDS                         the fixed lines (jarvis.coach.care.words, word for word: a test holds them equal)
// Every answer is a frozen copy; nothing given is changed.
export const SAMPLE_S = 2;
export const STILL_SPREAD = 0.3;
export const SAMPLES_MIN = 30;
export const G_RANGE = Object.freeze([7.8, 11.8]); // m/s2: a phone lying still feels gravity alone (9.81)
export const NOT_BUILT = 'The bed incline is not built yet.'; // I0's line, no longer said: kept for the seam's tests
const DEG = 180 / Math.PI;
const ANGLE_MAX = 900; // tenths: a backrest stands at most upright
export const WORDS = Object.freeze({
  angleOnly: 'This measures the angle only. Your clinician decides the angle.',
  noAngle: "Your clinician's angle isn't set. JARVIS never suggests one.",
  inside: 'Inside the {lo}\u2013{hi}\u00b0 your clinician set.',
  below: 'Below the {lo}\u2013{hi}\u00b0 your clinician set.',
  above: 'Above the {lo}\u2013{hi}\u00b0 your clinician set.',
  backrest: 'Backrest: about {n}\u00b0.',
  hold: 'Hold still.',
  place: 'Lay the phone the same way both times: flat, its top toward the head of the bed.',
  zeroed: 'Zeroed: the mattress tilts {n}\u00b0, taken out.',
  noZero: 'Not zeroed: the floor\u2019s own tilt is in this angle. Tap Zero with the phone flat on the mattress first.',
});

const num = (v) => typeof v === 'number' && Number.isFinite(v);
const vec = (v) => !!v && typeof v === 'object' && num(v.x) && num(v.y) && num(v.z);
const norm = (v) => Math.hypot(v.x, v.y, v.z);
const tenths = (rad) => Math.round(rad * DEG * 10);
const fill = (text, o) => Object.entries(o).reduce((t, [k, v]) => t.replace('{' + k + '}', String(v)), text);

export function gravityOf(samples) {
  const list = Array.isArray(samples) ? samples.filter(vec) : [];
  if (list.length < SAMPLES_MIN || list.length !== samples.length) return null;
  const n = list.length, mean = { x: 0, y: 0, z: 0 };
  list.forEach((s) => { mean.x += s.x / n; mean.y += s.y / n; mean.z += s.z / n; });
  const variance = list.reduce((t, s) => t + (s.x - mean.x) ** 2 + (s.y - mean.y) ** 2 + (s.z - mean.z) ** 2, 0) / n;
  const g = norm(mean);
  if (Math.sqrt(variance) > STILL_SPREAD || g < G_RANGE[0] || g > G_RANGE[1]) return null;
  return Object.freeze(mean);
}

const levelOf = (g) => tenths(Math.acos(Math.min(1, Math.abs(g.z) / norm(g))));

export function angleOf(samples) {
  const g = gravityOf(samples);
  return g ? levelOf(g) : null;
}

export function between(zero, back) {
  if (!vec(back) || !norm(back)) return null;
  if (!vec(zero) || !norm(zero)) return Math.min(ANGLE_MAX, levelOf(back)); // no zero: its own tilt from level
  const cos = (zero.x * back.x + zero.y * back.y + zero.z * back.z) / (norm(zero) * norm(back));
  const a = tenths(Math.acos(Math.max(-1, Math.min(1, cos))));
  return Math.min(ANGLE_MAX, a > ANGLE_MAX ? 1800 - a : a); // face down on one of them: folded back
}

const rangeOf = (c) => (c && Number.isInteger(c.bed_from) && Number.isInteger(c.bed_to) && c.bed_from >= 0 && c.bed_to <= 90
  && c.bed_from < c.bed_to ? { lo: c.bed_from, hi: c.bed_to } : null);

export function insideOf(angle10, clinician) {
  const r = rangeOf(clinician);
  if (!r || !num(angle10)) return 'none';
  return angle10 < r.lo * 10 ? 'below' : angle10 > r.hi * 10 ? 'above' : 'yes';
}

export function reading(o) {
  const g = o && typeof o === 'object' ? o : {};
  const angle = between(g.zero, g.back);
  if (angle === null) return null;
  const zeroed = vec(g.zero) && norm(g.zero) > 0, inside = insideOf(angle, g.clinician), r = rangeOf(g.clinician);
  const at0 = Number.isInteger(g.started_at) && g.started_at >= 0 ? g.started_at : 0;
  const at1 = Number.isInteger(g.ended_at) && g.ended_at >= at0 && g.ended_at - at0 <= 86400 ? g.ended_at : at0;
  const deg = Math.round(angle / 10);
  const verdict = r ? fill(inside === 'yes' ? WORDS.inside : inside === 'below' ? WORDS.below : WORDS.above, r) : WORDS.noAngle;
  const view = [
    { kind: 'big', n: deg, word: 'backrest' },
    { kind: 'line', text: fill(WORDS.backrest, { n: deg }) },
    { kind: inside === 'yes' || inside === 'none' ? 'line' : 'tip', text: verdict },
    zeroed ? { kind: 'line', text: fill(WORDS.zeroed, { n: Math.round(levelOf(g.zero)) / 10 }) } : { kind: 'tip', text: WORDS.noZero },
    { kind: 'tip', text: WORDS.angleOnly },
  ];
  const tally = { started_at: at0, ended_at: at1, angle_d10: angle, way: 'sensor', zeroed, inside };
  return Object.freeze({ view: Object.freeze(view.map((w) => Object.freeze(w))), tally: Object.freeze(tally) });
}
