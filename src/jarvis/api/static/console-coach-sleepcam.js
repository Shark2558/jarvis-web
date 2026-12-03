// src/jarvis/api/static/console-coach-sleepcam.js -- R10 builder B, row 264 (docs/plans/r10-care.md v10.0.1 sections 2,
// 4.6, D8, 6.2; seam S11; S1's contract line: the tasks objects quality measure, still). From where the sleep-study camera
// will stand (or screenshots of its own app): a day photo, a second day photo 10 s later, and a night photo (the room as
// dark as at night; the camera's grey infrared picture counts). Usable when:
//   the bed     its box (objects: 'bed', score >= 0.4, the surest) at least 3 % from every edge, else cut off there
//   the person  a lying person's head, hips and ankles (visibility >= 0.5) inside the photo; nobody lying there: the bed
//               alone is judged, and the card says so
//   by day      light >= 0.25 and sharpness >= 0.1 (the day photo's quality)
//   at night    the night photo's bed (its small cells mostly on the day photo's bed box) differs from the room around
//               it (the cells off it) by Delta E >= 6
//   steady      at most 2 of the 9 cells changed by Delta E > 4 between the two day photos
// Each failure is a fixed reason (usecases.SleepReason) with its fix. A new photo of a shot already taken is a retake,
// counted. Its setup (plain data on each Result, r.setup), as the pane hands it:
//   {shot: 'day' | 'day2' | 'night', take: the pane's own id for each photo it takes (every call for one photo carries
//    the same; a new id for a shot already taken is a retake), person?: [33 points {x, y, visibility}] (day only: the pane's OWN pose run on the
//    day photo, JarvisVision.run('pose'), never kept; none or [] when nobody lies there), key?: 'c0'..'c8' and box? (a
//    measure's cell: still(['measure'], photo, {setup: {shot, take, key, mode: 'mean', box: CELL}}), skip?: true (with shot
//    'night': he has no night photo; never usable then)}
// The day cells, row by row: cell i is {x: (i % 3) / 3, y: floor(i / 3) / 3, w: 1/3, h: 1/3}. For each photo the pane calls
// still(['objects', 'quality']) (the day photo; the others ['quality']), then one still(['measure']) per cell: the day
// photos' nine cells 'c0'..'c8' (3 x 3: the steadiness), the night photo's 36 small cells 'n0'..'n35' (6 x 6: cell i is
// {x: (i % 6) / 6, y: floor(i / 6) / 6, w: 1/6, h: 1/6}, so the bed is told from the room around it, not from a cell
// half bed and half floor).
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.setups and words, word for word: a test
// holds them equal). View widgets: big {n, word}, line {text}, tip {text}; its tally SleepSetupTally {usable, reasons,
// retakes, night, the session's start and end}: never a picture, a box or a point.
const SCORE = 0.4;
const EDGE = 0.03;
const SEEN = 0.5;
const LIGHT_MIN = 0.25;
const SHARP_MIN = 0.1;
const NIGHT_DE = 6;
const CELL_DE = 4;
const MOVED_MAX = 2; // cells that may change in 10 s
const BED_CELL = 0.5; // of a cell on the bed: a bed cell; under ...
const ROOM_CELL = 0.1; // ... this: a cell of the room around it
const BODY = Object.freeze([0, 23, 24, 27, 28]); // the head (nose), the hips, the ankles
const SHOTS = Object.freeze(['day', 'day2', 'night']);
const KEYS = Object.freeze(['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8']);
const NIGHT_KEYS = Object.freeze(Array.from({ length: 36 }, (_, i) => 'n' + i));
const REASONS = Object.freeze(['no_bed', 'bed_left', 'bed_right', 'bed_top', 'bed_bottom', 'person_out', 'dark', 'night_unseen',
  'moved', 'blurred']);
const FIX = Object.freeze([
  ['no_bed', "I can't find the bed: point the camera at the whole bed, then retake."],
  ['bed_left', 'The bed is cut off on the left: move the camera back or turn it left.'],
  ['bed_right', 'The bed is cut off on the right: move the camera back or turn it right.'],
  ['bed_top', 'The bed is cut off at the top: move the camera back or tilt it up.'],
  ['bed_bottom', 'The bed is cut off at the bottom: move the camera back or tilt it down.'],
  ['person_out', 'Part of the person lying on the bed is out of view: move the camera back so their head and feet show.'],
  ['dark', 'The room is too dark by day: open the curtains or turn a light on, then retake.'],
  ['night_unseen', 'The bed isn\u2019t visible at night: it can\u2019t be told from the room. Turn on a dim night light or the camera\u2019s night view, then retake the night photo.'],
  ['moved', 'The picture moved between the two day photos: fix the camera so it can\u2019t shift, then retake both.'],
  ['blurred', 'The day photo is blurred: wipe the lens and hold the camera still, then retake.'],
]);
const WORDS = Object.freeze({
  clinicFirst: "Your sleep clinic's instructions come first. This checks only what the camera will see.",
  usable: 'Usable: the bed and the person lying on it are fully in view; lit by day, visible at night, steady and sharp.',
  nobody: 'Nobody was lying on the bed, so the bed alone was checked.',
  notUsable: 'Not usable yet: {n} {things} to fix.',
  takeDay: 'Take the day photo from where the sleep-study camera will stand.',
  takeDay2: 'Take the second day photo 10 seconds after the first, without moving the phone.',
  takeNight: 'Now make the room as dark as at night and take the night photo.',
  nightMissing: 'Not checked at night: without the night photo the set-up is not usable yet.',
  measuring: 'Measuring the photo\u2026',
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const isBox = (b) => !!b && typeof b === 'object' && num(b.x, 0, 1) && num(b.y, 0, 1) && num(b.w, 0, 1) && num(b.h, 0, 1);
const labOf = (v) => (!!v && typeof v === 'object' && num(v.l, 0, 100) && num(v.a, -128, 127) && num(v.b, -128, 127) ? { l: v.l, a: v.a, b: v.b } : null);
const deltaE = (p, q) => Math.hypot(p.l - q.l, p.a - q.a, p.b - q.b);
const fixOf = (reason) => (FIX.find((f) => f[0] === reason) || ['', ''])[1];
const nightBox = (i) => ({ x: (i % 6) / 6, y: Math.floor(i / 6) / 6, w: 1 / 6, h: 1 / 6 });
const keysOf = (shot) => (shot === 'night' ? NIGHT_KEYS : KEYS);
const fresh = (shot) => ({ shot, take: null, taken: false, skip: false, bed: null, objects: false, person: null, light: null, sharp: null, cells: keysOf(shot).map(() => null) });

function bedOf(objects) { // the surest bed the detector names, or null
  const beds = objects.filter((o) => o && o.label === 'bed' && isBox(o.box) && num(o.score, SCORE, 1));
  return beds.length ? beds.reduce((a, z) => (z.score > a.score ? z : a)).box : null;
}
function personOf(points) { // 'none' (nobody lying there), 'in' or 'out'
  if (!Array.isArray(points) || points.length !== 33) return 'none';
  const seen = points.filter((p) => p && num(p.visibility, SEEN, 1));
  if (seen.length < 8) return 'none';
  const body = BODY.map((i) => points.at(i));
  return body.every((p) => p && num(p.visibility, SEEN, 1) && num(p.x, 0, 1) && num(p.y, 0, 1)) ? 'in' : 'out';
}

function onResult(r, state) {
  if (!r || !['objects', 'quality', 'measure'].includes(r.task)) return state;
  const at = Number.isInteger(r.at) ? r.at : 0, setup = r.setup && typeof r.setup === 'object' ? r.setup : {};
  if (!SHOTS.includes(setup.shot)) return state;
  const take = typeof setup.take === 'string' || Number.isInteger(setup.take) ? String(setup.take).slice(0, 40) : null;
  const s = state ? Object.assign({}, state, { shots: state.shots.slice() }) : { began: at, at, retakes: 0, shots: [] };
  s.at = Math.max(s.at, at); s.began = Math.min(s.began, at);
  let p = Object.assign({}, s.shots.find((x) => x.shot === setup.shot) || fresh(setup.shot));
  if (setup.shot === 'night' && setup.skip === true) p = Object.assign(fresh('night'), { skip: true });
  else {
    if (take !== null && p.take !== null && p.take !== take) { // a new photo of this shot: a retake
      s.retakes = Math.min(500, s.retakes + 1);
      p = fresh(setup.shot);
    }
    if (take !== null) p.take = take;
    p.skip = false;
    if (r.task === 'quality') {
      p.taken = true;
      p.light = r.ok && num(r.data.light, 0, 1) ? r.data.light : null;
      p.sharp = r.ok && num(r.data.sharp, 0, 1) ? r.data.sharp : null;
      if (setup.shot === 'day') p.person = personOf(setup.person);
    } else if (r.task === 'objects' && setup.shot === 'day' && r.ok && Array.isArray(r.data.objects)) {
      p.bed = bedOf(r.data.objects); p.objects = true;
    } else if (r.task === 'measure' && keysOf(setup.shot).includes(setup.key)) {
      const i = keysOf(setup.shot).indexOf(setup.key), lab = r.ok ? labOf(r.data.lab) : null;
      p.cells = p.cells.map((c, j) => (j === i ? lab : c));
    }
  }
  s.shots = s.shots.filter((x) => x.shot !== setup.shot).concat([p]);
  return s;
}

const shotOf = (s, shot) => s.shots.find((x) => x.shot === shot) || null;
const full = (p) => !!p && p.taken && p.cells.every((c) => c !== null);
function meanOf(labs) {
  const n = labs.length;
  return { l: labs.reduce((t, c) => t + c.l, 0) / n, a: labs.reduce((t, c) => t + c.a, 0) / n, b: labs.reduce((t, c) => t + c.b, 0) / n };
}
function overlap(a, b) { // the share of a (a cell) that b (the bed) covers
  const w = Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)), h = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
  return (w * h) / (a.w * a.h);
}
function seenAtNight(bed, night) { // the bed's cells against the room's, on the night photo
  const shares = NIGHT_KEYS.map((_, i) => overlap(nightBox(i), bed));
  const onBed = night.cells.filter((_, i) => shares.at(i) >= BED_CELL);
  const around = night.cells.filter((_, i) => shares.at(i) <= ROOM_CELL);
  return onBed.length > 0 && around.length > 0 && deltaE(meanOf(onBed), meanOf(around)) >= NIGHT_DE;
}

function reasonsOf(s) {
  const day = shotOf(s, 'day'), day2 = shotOf(s, 'day2'), night = shotOf(s, 'night'), out = [];
  const bed = day.bed;
  if (!bed) out.push('no_bed');
  else {
    if (bed.x < EDGE) out.push('bed_left');
    if (bed.x + bed.w > 1 - EDGE) out.push('bed_right');
    if (bed.y < EDGE) out.push('bed_top');
    if (bed.y + bed.h > 1 - EDGE) out.push('bed_bottom');
  }
  if (day.person === 'out') out.push('person_out');
  if (!num(day.light, LIGHT_MIN, 1)) out.push('dark');
  if (!bed || !full(night) || !seenAtNight(bed, night)) out.push('night_unseen');
  const changed = day.cells.filter((c, i) => deltaE(c, day2.cells.at(i)) > CELL_DE).length;
  if (changed > MOVED_MAX) out.push('moved');
  if (!num(day.sharp, SHARP_MIN, 1)) out.push('blurred');
  return { reasons: REASONS.filter((x) => out.includes(x)), changed };
}

function summary(s) {
  const last = { kind: 'tip', text: WORDS.clinicFirst };
  if (!s) return { view: [last], tally: null };
  const day = shotOf(s, 'day'), day2 = shotOf(s, 'day2'), night = shotOf(s, 'night');
  const waiting = (p) => p && p.taken && !full(p);
  if (!day || !day.taken) return { view: [{ kind: 'line', text: WORDS.takeDay }, last], tally: null };
  if (waiting(day) || waiting(day2) || (night && !night.skip && waiting(night))) return { view: [{ kind: 'line', text: WORDS.measuring }, last], tally: null };
  if (!day2 || !day2.taken) return { view: [{ kind: 'line', text: WORDS.takeDay2 }, last], tally: null };
  if (!night || (!night.taken && !night.skip)) return { view: [{ kind: 'line', text: WORDS.takeNight }, last], tally: null };
  const { reasons } = reasonsOf(s), usable = !reasons.length, checked = full(night);
  const view = [];
  if (usable) view.push({ kind: 'line', text: WORDS.usable });
  else {
    const n = reasons.length;
    view.push({ kind: 'big', n, word: 'to fix' }, { kind: 'line', text: WORDS.notUsable.replace('{n}', String(n)).replace('{things}', n === 1 ? 'thing' : 'things') });
    reasons.slice(0, 4).forEach((x) => view.push({ kind: 'tip', text: x === 'night_unseen' && !checked ? WORDS.nightMissing : fixOf(x) }));
  }
  if (day.person === 'none') view.push({ kind: 'line', text: WORDS.nobody });
  view.push(last);
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), usable, reasons, retakes: s.retakes, night: checked };
  return { view: view.slice(0, 8), tally };
}

JarvisVision.use({ id: 'sleep-setup', tasks: ['objects', 'quality', 'measure'], onResult, summary });
