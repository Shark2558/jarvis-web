// src/jarvis/api/static/console-coach-skin.js -- R10 builder C, row 265 (docs/plans/r10-care.md v10.0.1 sections 2,
// 4.6, D5, D11, 6.2; ROWS.md; ADR-77): skin tracking around a stoma, the strictest check in Care. Use case `skin`, the
// tasks measure quality (still), on one photo the Care pane holds only until it is measured, behind the passkey door
// (POST /v1/care/skin/open: the pane's, never this module's), for "me" or a person in Care with their agreement.
// The pane (builder D) runs JarvisVision.still(['measure'], photo, {uses: ['skin'], setup}) once for each of the 80
// small areas, with setup (plain data, ADR-56):
//   {mode: 'mean', box, white_box?, taps: {centre: {x, y}, edge: {x, y}}, cell: {d, k}}
//   taps    his two taps, 0..1 of the photo: the stoma's centre and a point on its edge (the radius r, made true by the
//           Result's own aspect: x times width / height)
//   cell    d 0..7, the direction (0 top, then clockwise: top right, right ... top left), and k 0..9, the distance
//           1.1 + 0.2 k radii from the centre
//   box     that small area: a square 0.15 r a side centred there, 0..1 of the photo (boxOf below; a Result whose box is
//           not the one its taps and cell give is not counted, so a pane that measured the wrong place shows nothing)
//   white_box   the plain white paper he tapped: measure corrects the light with it
// The rule (fixed, no AI): the reference is the median colour of the 16 areas at 2.7 and 2.9 r, the person's OWN skin
// further out (never a fixed colour, so it is the same on every skin tone); along each direction, counting out from the
// stoma without a break, an area is changed when its colour differs from the reference by Delta E >= DE_MIN with a
// redder a*; the reach is halfway between the furthest changed area and the next one out (1.0 r when none is), the colour change the mean Delta E of the
// changed areas inside the reaches (judge(): without the first ring and each direction's furthest area when others are
// there, tuned on the tuning seeds). A dark or blurred photo, taps too close together or an area outside the photo
// keeps nothing. The view shows the numbers (the pane draws the ring from the tally's eight reaches, never the photo).
// The tally is the measurement only, {started_at, ended_at, reach_d10 (8), change_d10, white}: the pane adds the
// reviewer's answer ({reviewer: person | nurse | owner, matches}) before Save, and the server keeps nothing without it
// (jarvis.coach.usecases SkinTally). Never a picture, a point, a box or a region.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). View widgets: big {n, word},
// line {text}, tip {text}, bar {n, word}.
const DE_MIN = 5; // Delta E from the person's own skin further out that counts as a change
const REDDER = 0; // and its a* above the reference's by more than this
// a photo too dark or blurred to measure; both low, so a darker skin is never refused for its own colour (the paper
// corrects the light) and a close photo of skin, which has little fine detail, is not called blurred
const LIGHT_MIN = 0.08;
const SHARP_MIN = 0.03;
const R_MIN = 0.03; // the stoma's radius, at least this share of the photo's height
const BOX_TOL = 0.003; // a Result's box within this of the one its taps and cell give
const DIRS = 8, STEPS = 10, FIRST = 1.1, STEP = 0.2, SIDE = 0.15, REF_FROM = 8; // 80 areas; 2.7 and 2.9 r: the reference
const NAMES = Object.freeze(['top', 'top right', 'right', 'bottom right', 'bottom', 'bottom left', 'left', 'top left']);
const WORDS = Object.freeze({
  take: 'Put a plain white paper beside the area, then take the photo as the stoma nurse shows you.',
  dark: "I can't measure the colours: it looks too dark. Turn a light on and retake it.",
  blurred: "I can't measure the colours: it looks blurred. Hold the phone still and retake it.",
  where: "Tap the stoma's centre, then its edge, with the whole area around it in the photo.",
  measuring: 'Measuring\u2026',
  areas: 'Small areas measured',
  change: 'Colour change',
  reach: "Furthest reach, times the stoma's radius",
  none: 'No colour change measured around the stoma.',
  paper: 'No white paper in the photo, so the colours are about. A plain white paper beside the area helps.',
  // the plan's fixed lines (6.2), equal to jarvis.coach.care.words (tests/test_r10_c_skin_module.py)
  gone: 'Numbers only: the photo is gone.',
  colourOnly: "This measures colour only. It can't tell why the skin changed. Show your stoma nurse any change that worries you.",
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const isObj = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
const pt = (p) => (isObj(p) && num(p.x, 0, 1) && num(p.y, 0, 1) ? Object.freeze({ x: p.x, y: p.y }) : null);
const isBox = (b) => isObj(b) && [b.x, b.y, b.w, b.h].every((v) => num(v, 0, 1));
const labOf = (d) => (isObj(d) && isObj(d.lab) && num(d.lab.l, 0, 100) && num(d.lab.a, -128, 127) && num(d.lab.b, -128, 127)
  ? Object.freeze([d.lab.l, d.lab.a, d.lab.b]) : null);
const dE = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
const median = (xs) => { const s = [...xs].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s.at(m) : (s.at(m - 1) + s.at(m)) / 2; };
const aspectOf = (r) => (num(r && r.aspect, 0.2, 5) ? r.aspect : null);

function tapsOf(t) {
  const centre = isObj(t) ? pt(t.centre) : null, edge = isObj(t) ? pt(t.edge) : null;
  return centre && edge ? Object.freeze({ centre, edge }) : null;
}
const samePt = (p, q) => p.x === q.x && p.y === q.y;
const sameTaps = (a, b) => !!a && !!b && samePt(a.centre, b.centre) && samePt(a.edge, b.edge);
const radius = (taps, aspect) => Math.hypot((taps.edge.x - taps.centre.x) * aspect, taps.edge.y - taps.centre.y);

/** The small area for direction d and distance step k, 0..1 of the photo, or null when it is not inside it. */
function boxOf(taps, aspect, d, k) {
  const r = radius(taps, aspect), rho = FIRST + STEP * k, t = ((d * 45 - 90) * Math.PI) / 180, s = SIDE * r;
  const x = (taps.centre.x * aspect + rho * r * Math.cos(t)) / aspect, y = taps.centre.y + rho * r * Math.sin(t);
  const box = { x: x - s / aspect / 2, y: y - s / 2, w: s / aspect, h: s };
  return box.x >= 0 && box.y >= 0 && box.x + box.w <= 1 && box.y + box.h <= 1 ? box : null;
}
function fits(taps, aspect) { // the radius is big enough and every one of the 80 areas is inside the photo
  if (!taps || !aspect || radius(taps, aspect) < R_MIN) return false;
  for (let d = 0; d < DIRS; d += 1) for (let k = 0; k < STEPS; k += 1) if (!boxOf(taps, aspect, d, k)) return false;
  return true;
}
const near = (u, v) => Math.abs(u - v) <= BOX_TOL;
const sameBox = (a, b) => isBox(b) && near(a.x, b.x) && near(a.y, b.y) && near(a.w, b.w) && near(a.h, b.h);
function cellOf(c) {
  return isObj(c) && Number.isInteger(c.d) && Number.isInteger(c.k) && c.d >= 0 && c.d < DIRS && c.k >= 0 && c.k < STEPS
    ? Object.freeze({ d: c.d, k: c.k }) : null;
}
function worst(q, r) {
  const light = num(r && r.light, 0, 1) ? r.light : 0, sharp = num(r && r.sharp, 0, 1) ? r.sharp : 0;
  return Object.freeze({ light: q ? Math.min(q.light, light) : light, sharp: q ? Math.min(q.sharp, sharp) : sharp });
}

function onResult(r, state) {
  if (!r || (r.task !== 'measure' && r.task !== 'quality')) return state;
  const setup = isObj(r.setup) ? r.setup : {}, at = Number.isInteger(r.at) ? r.at : 0;
  const taps = tapsOf(setup.taps), aspect = aspectOf(r);
  const base = state && sameTaps(state.taps, taps) && state.aspect === aspect ? state
    : Object.freeze({ began: at, at, taps, aspect, quality: null, cells: new Map(), white: true });
  const quality = worst(base.quality, r.task === 'quality' && r.ok ? r.data : r.quality);
  const next = Object.assign({}, base, { at: Math.max(base.at, at), quality });
  if (r.task !== 'measure') return Object.freeze(next);
  const cell = cellOf(setup.cell), lab = r.ok ? labOf(r.data) : null;
  const want = cell && taps && aspect ? boxOf(taps, aspect, cell.d, cell.k) : null;
  if (!lab || !want || !sameBox(want, setup.box)) return Object.freeze(next); // not the area its taps give: not counted
  const cells = new Map(base.cells).set(cell.d * STEPS + cell.k, lab); // a new map: the old state is never changed
  return Object.freeze(Object.assign(next, { cells, white: base.white && isBox(setup.white_box) }));
}

/** The eight reaches (in radii) and the colour change from the 80 areas' colours: the fixed rule. */
function judge(cells) {
  const at = (d, k) => cells.get(d * STEPS + k);
  const outer = [];
  for (let d = 0; d < DIRS; d += 1) for (let k = REF_FROM; k < STEPS; k += 1) outer.push(at(d, k));
  const ref = [0, 1, 2].map((i) => median(outer.map((c) => c.at(i))));
  const reach = [], inside = [], edge = [];
  for (let d = 0; d < DIRS; d += 1) {
    let far = -1;
    for (let k = 0; k < REF_FROM; k += 1) {
      const c = at(d, k);
      if (dE(c, ref) < DE_MIN || c[1] - ref[1] <= REDDER) break;
      far = k;
    }
    reach.push(far < 0 ? 10 : 12 + 2 * far); // halfway between the last changed area and the first one that isn't
    // the colour change: the areas wholly inside the reach. The first ring (1.1 r) may hold the stoma's own edge (a tap
    // is a little off) and the furthest changed area straddles the edge of the change, so both are left out when
    // others are there
    for (let k = 1; k < far; k += 1) inside.push(dE(at(d, k), ref));
    if (far >= 1) edge.push(dE(at(d, far), ref));
  }
  const counted = inside.length ? inside : edge;
  const change = counted.length ? counted.reduce((t, v) => t + v, 0) / counted.length : 0;
  return { reach, change };
}

function summary(s) {
  if (!s) return { view: [{ kind: 'tip', text: WORDS.take }], tally: null };
  if (s.quality && s.quality.light < LIGHT_MIN) return { view: [{ kind: 'line', text: WORDS.dark }], tally: null };
  if (s.quality && s.quality.sharp < SHARP_MIN) return { view: [{ kind: 'line', text: WORDS.blurred }], tally: null };
  if (!fits(s.taps, s.aspect)) return { view: [{ kind: 'line', text: WORDS.where }], tally: null };
  if (s.cells.size < DIRS * STEPS) {
    const n = Math.round((s.cells.size / (DIRS * STEPS)) * 100);
    return { view: [{ kind: 'line', text: WORDS.measuring }, { kind: 'bar', n, word: WORDS.areas }], tally: null };
  }
  const got = judge(s.cells), far = Math.max(...got.reach), change = Math.round(got.change * 10);
  const where = far > 10 ? `Where: ${NAMES.at(got.reach.indexOf(far))}.` : WORDS.none;
  const view = [
    { kind: 'big', n: change / 10, word: WORDS.change },
    { kind: 'big', n: far / 10, word: WORDS.reach },
    { kind: 'line', text: where },
    { kind: 'line', text: WORDS.gone },
    { kind: 'line', text: WORDS.colourOnly },
    ...(s.white ? [] : [{ kind: 'tip', text: WORDS.paper }]),
  ];
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), reach_d10: got.reach,
    change_d10: Math.min(1500, change), white: s.white };
  return { view, tally };
}

JarvisVision.use({ id: 'skin', tasks: ['measure', 'quality'], onResult, summary });
