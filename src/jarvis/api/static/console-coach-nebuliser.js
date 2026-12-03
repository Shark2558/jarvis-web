// src/jarvis/api/static/console-coach-nebuliser.js -- R10 builder C, row 278 (docs/plans/r10-care.md v10.0.1 sections 2,
// 4.6, D10, 6.2; ROWS.md): the nebuliser's parts and where the mask sits. Use case `nebuliser`, the tasks pose measure
// (live pose at 5 a second, then one photo measured): "the cup", never "medicine"; "session", never "treatment"; never a
// dose. Fixed rules, no AI, numbers only.
// The engine tells a use case that asks for pose a photo task's Result only while it holds a body's state (R8: "a thing
// in view belongs to every body's session"), so the Care pane (builder D) opens the session on the person's face (a few
// pose looks in the oval) and keeps that state (no reset) until the session ends. Every call carries setup (ADR-56):
//   {step: 'open' | 'part' | 'mask', gate: 'live' | 'checklist' (GET /v1/care's mask_live), refs: the person's references (models.References:
//    {parts: [{part, shares: [13 in MEASURE_BANDS order], lab: [l, a, b]}], mask: [{look: 'on' | 'off', bands: 4 x
//    [l, a, b]}]}), ticks: {parts: [part...], joins: 0..3} (his ticks so far), who: 'me' | 'cp_...', name?: his words}
//   part   {part: 'cup' | 'mask' | 'tubing' | 'compressor', mode: 'bands' | 'mean', box: the corners, white_box?: the
//          plain surface}: the pane runs still(['measure']) twice on the part's photo (bands, then mean). It is "seen"
//          when its band shares are within SHARES_MAX (summed) and its mean within DE_MAX of its own signature (after
//          the plain surface's white balance), and nearer its own than any other part's, and the corners are not all one
//          colour (only the surface); else "not sure" (he retakes it
//          or ticks it: his tick always wins)
//   mask   {oval: {cx, cy, rx, ry} (0..1 of the frame), band?: 'forehead' | 'eyes' | 'nose_mouth' | 'chin', mode: 'mean',
//          box}: the live look's pose Results until the face fits the oval (the eyes in its upper part, the nose and the
//          mouth in its middle) and holds still for STILL_N looks (about 1 s at 5 a second); the view then says READY and
//          the pane takes one frame and runs still(['measure']) for each of the four bands (bandBox below: a Result whose
//          box is not the band's is not counted)
// The mask's rule: the forehead band gives the light (its shift from the person's own looks is taken out); the mask's
// own effect is the nose-and-mouth band's "mask on, right" look minus its "mask off" look; how much of that effect each
// of the nose-and-mouth and the eyes bands shows now (0 bare, 1 under the mask) gives: covers (the nose and mouth near
// "on", the eyes near "off"), low (the nose and mouth nearer "off"), high (the eyes nearer "on"), else not sure, which
// is also the answer for a mask too clear to tell from the face. Behind D10's gate: with gate 'checklist' the mask is a
// checklist he ticks, and the tally says so in both `mask` and `mode`.
// The tally (NebuliserTally): {started_at, ended_at, parts_seen, parts_ticked (ticked and not seen), joins, mask, mode},
// from his ticks as the last call carried them (the pane sets parts_ticked and joins again from his final ticks when
// they come after the camera's last call). Never a picture, a point, a box or a signature.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). View widgets: line {text},
// tip {text}, checklist {items: [{text, ok}]}, bar {n, word}.
// R10 I1 (the Workshop's decision; I0-SEAMS.md S1/S2): the parts never wait on a person. While the live mask check is
// shut (jarvis.coach.care.nebuliser.MASK_LIVE, held equal to this by tests/test_r10_i1_parts.py) the use case asks only
// `measure`, so a part's photo with nobody in it reaches it (R8 tells a pose-asking use case only through a body); the
// live pose path below waits behind LIVE for a re-tune (evals/r10's gate runs it with LIVE turned on in its own copy).
const LIVE = false;
const SHARES_MAX = 0.25; // a part's band shares within this of its signature (the sum of the differences)
const DE_MAX = 12; // and its mean colour within this Delta E
const ONE_COLOUR = 0.95; // a box this much one colour band shows no part (only the surface): never "seen"
const STILL_N = 5; // fitted looks in a row, still, before the photo (about 1 s at 5 a second)
const STILL_MAX = 0.015; // the nose moves at most this (the frame's height) over those looks
const VIS_MIN = 0.5;
const SEP_MIN = 6; // the mask's own effect (Delta E between the two looks) must be at least this, or it can't be told
const COVER_SEP = 15; // and at least this for "covers": a fainter mask can't show that the eyes are clear (never a
// "covers" that isn't)
const ON = 0.75; // the nose-and-mouth band shows at least this much of the mask's effect: covered
const LOW = 0.5; // and at most this much: the nose is out
const OFF = 0.2; // the eyes band changed by at most this share of the mask's effect: clear
const HIGH = 0.25; // and by at least this share: the mask reaches the eyes
const RESIDUAL_MAX = 0.6; // a band that looks like neither look (glare on a clear mask), as a share of the effect
const PARTS = Object.freeze(['cup', 'mask', 'tubing', 'compressor']);
const PART_NAMES = new Map([['cup', 'the cup'], ['mask', 'the mask (or mouthpiece)'], ['tubing', 'the tubing'],
  ['compressor', 'the compressor']]);
const BANDS = Object.freeze(['forehead', 'eyes', 'nose_mouth', 'chin']);
// each band in the oval's own units (u across, -1 left .. 1 right; v down, -1 top .. 1 bottom)
const BAND_AT = new Map([['forehead', [-0.35, -0.85, 0.7, 0.3]], ['eyes', [-0.6, -0.4, 1.2, 0.3]],
  ['nose_mouth', [-0.25, -0.05, 0.5, 0.4]], ['chin', [-0.3, 0.6, 0.6, 0.25]]]);
const ORDER = Object.freeze(['green', 'light_green', 'yellow_green', 'yellow', 'orange', 'red', 'pink', 'purple', 'brown',
  'dark', 'white', 'cream', 'other']); // the engine's MEASURE_BANDS (tests/test_r10_c_nebuliser.py holds them equal)
const BOX_TOL = 0.003;
const WORDS = Object.freeze({
  // the plan's fixed lines (6.2), equal to jarvis.coach.care.words (tests/test_r10_c_nebuliser.py)
  stepsFirst: "Your nurse's or the leaflet's steps come first. This checks the parts you show and where the mask sits.",
  mirror: 'Not sure: please check the mask in a mirror.',
  checklistOnly: "Checking the mask live isn't reliable enough yet, so this is a checklist you tick.",
  partsFine: 'A part counts as seen when its colours match the ones you set up. Your tick always wins.',
  notSetUp: "isn't set up yet: set up the kit once, or tick it.",
  notSure: "doesn't match the one you set up. Retake it, or tick it.",
  joins: "Your ticks: the camera doesn't check the joins.",
  still: 'Hold still for a second.',
  stillBar: 'Still for 1 s',
  ready: 'Hold still: taking the photo.',
  noLooks: 'Take the "mask on, right" and "mask off" looks once in Settings first, or tick the mask yourself.',
  covers: 'The mask covers the nose and mouth.',
  low: "The mask sits low: the nose isn't covered.",
  high: 'The mask sits high: it reaches the eyes.',
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const isObj = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
const isLab = (v) => Array.isArray(v) && v.length === 3 && num(v.at(0), 0, 100) && num(v.at(1), -128, 127) && num(v.at(2), -128, 127);
const labOf = (d) => (isObj(d) && isObj(d.lab) && isLab([d.lab.l, d.lab.a, d.lab.b]) ? Object.freeze([d.lab.l, d.lab.a, d.lab.b]) : null);
const dE = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
const sub = (p, q) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const isBox = (b) => isObj(b) && [b.x, b.y, b.w, b.h].every((v) => num(v, 0, 1));
const near = (u, v) => Math.abs(u - v) <= BOX_TOL;
const sameBox = (a, b) => isBox(b) && near(a.x, b.x) && near(a.y, b.y) && near(a.w, b.w) && near(a.h, b.h);
const point = (pts, i) => { const p = Array.isArray(pts) ? pts.at(i) : null; return isObj(p) && num(p.x, -1, 2) && num(p.y, -1, 2) && num(p.visibility, 0, 1) && p.visibility >= VIS_MIN ? p : null; };
const nameOf = (part) => PART_NAMES.get(part) || 'that part';
const cap = (text) => text.charAt(0).toUpperCase() + text.slice(1);

/** The shares of a measure Result as a vector in ORDER, or null. */
function sharesOf(d) {
  if (!isObj(d) || !Array.isArray(d.shares)) return null;
  const by = new Map(d.shares.filter((s) => isObj(s) && typeof s.band === 'string' && num(s.share, 0, 1)).map((s) => [s.band, s.share]));
  return Object.freeze(ORDER.map((band) => by.get(band) || 0));
}
function refsOf(setup) { // the person's references as numbers: part -> {shares, lab}; look -> 4 bands
  const refs = isObj(setup.refs) ? setup.refs : {}, parts = new Map(), looks = new Map();
  (Array.isArray(refs.parts) ? refs.parts : []).forEach((p) => {
    if (isObj(p) && PARTS.includes(p.part) && Array.isArray(p.shares) && p.shares.length === ORDER.length
      && p.shares.every((v) => num(v, 0, 1)) && isLab(p.lab)) parts.set(p.part, Object.freeze({ shares: p.shares, lab: p.lab }));
  });
  (Array.isArray(refs.mask) ? refs.mask : []).forEach((m) => {
    if (isObj(m) && (m.look === 'on' || m.look === 'off') && Array.isArray(m.bands) && m.bands.length === 4 && m.bands.every(isLab)) looks.set(m.look, m.bands);
  });
  return { parts, looks };
}
function ticksOf(setup) {
  const t = isObj(setup.ticks) ? setup.ticks : {};
  const parts = Array.isArray(t.parts) ? [...new Set(t.parts.filter((p) => PARTS.includes(p)))] : [];
  return Object.freeze({ parts: Object.freeze(parts), joins: Number.isInteger(t.joins) && t.joins >= 0 && t.joins <= 3 ? t.joins : 0 });
}
function ovalOf(o) {
  return isObj(o) && num(o.cx, 0, 1) && num(o.cy, 0, 1) && num(o.rx, 0.05, 0.5) && num(o.ry, 0.05, 0.5)
    ? Object.freeze({ cx: o.cx, cy: o.cy, rx: o.rx, ry: o.ry }) : null;
}

/** One band's box in the frame, 0..1 (the pane measures exactly this). */
function bandBox(oval, band) {
  const [u, v, w, h] = BAND_AT.get(band);
  return { x: oval.cx + u * oval.rx, y: oval.cy + v * oval.ry, w: w * oval.rx, h: h * oval.ry };
}

/** Where the face sits in the oval: fits (eyes up, nose and mouth in the middle, filling it) and the nose. */
function fitOf(points, oval, aspect) {
  const nose = point(points, 0), le = point(points, 2), re = point(points, 5), ml = point(points, 9), mr = point(points, 10);
  if (!oval || !nose || !le || !re || !ml || !mr) return { fits: false, nose: null };
  const u = (p) => (p.x - oval.cx) / oval.rx, v = (p) => (p.y - oval.cy) / oval.ry;
  const eyesV = (v(le) + v(re)) / 2, mouthV = (v(ml) + v(mr)) / 2, spread = Math.abs(u(le) - u(re));
  const inside = [nose, le, re, ml, mr].every((p) => u(p) ** 2 + v(p) ** 2 <= 1);
  const fits = inside && eyesV >= -0.5 && eyesV <= -0.05 && v(nose) >= -0.1 && v(nose) <= 0.3 && mouthV >= 0.15
    && mouthV <= 0.55 && Math.abs(u(nose)) <= 0.25 && spread >= 0.35 && spread <= 0.95;
  return { fits, nose: Object.freeze({ x: nose.x * aspect, y: nose.y }) };
}
function stillOf(noses) {
  if (noses.length < STILL_N) return false;
  const mx = noses.reduce((t, p) => t + p.x, 0) / noses.length, my = noses.reduce((t, p) => t + p.y, 0) / noses.length;
  return noses.every((p) => Math.hypot(p.x - mx, p.y - my) <= STILL_MAX);
}

function onPose(r, s, setup) {
  if (setup.step !== 'mask' || !r.ok) return s;
  const oval = ovalOf(setup.oval), aspect = num(r.aspect, 0.2, 5) ? r.aspect : 1;
  const got = fitOf(r.data && r.data.points, oval, aspect);
  const noses = got.fits ? Object.freeze([...s.noses, got.nose].slice(-STILL_N)) : Object.freeze([]);
  const ready = s.ready || (got.fits && stillOf(noses));
  return Object.assign({}, s, { noses, fits: got.fits, ready, oval: oval || s.oval });
}
function onPart(r, s, setup) {
  const part = PARTS.includes(setup.part) ? setup.part : null;
  if (!part || !r.ok) return s;
  const prev = s.shown.get(part) || {};
  const next = setup.mode === 'bands' ? { shares: sharesOf(r.data), lab: prev.lab || null }
    : setup.mode === 'mean' ? { shares: prev.shares || null, lab: labOf(r.data) } : null;
  if (!next) return s;
  return Object.assign({}, s, { shown: new Map(s.shown).set(part, Object.freeze(next)), last: part });
}
function onBand(r, s, setup) {
  const oval = ovalOf(setup.oval), band = BANDS.includes(setup.band) ? setup.band : null, lab = r.ok ? labOf(r.data) : null;
  if (!oval || !band || !lab || !sameBox(bandBox(oval, band), setup.box)) return s; // not the band its oval gives
  return Object.assign({}, s, { bands: new Map(s.bands).set(band, lab) });
}

function onResult(r, state) {
  if (!r || (r.task !== 'pose' && r.task !== 'measure')) return state;
  const setup = isObj(r.setup) ? r.setup : {}, at = Number.isInteger(r.at) ? r.at : 0;
  const base = state || { began: at, at, noses: Object.freeze([]), fits: false, ready: false, oval: null,
    shown: new Map(), last: null, bands: new Map() };
  const s = Object.assign({}, base, { at: Math.max(base.at, at), mode: setup.gate === 'live' ? 'live' : 'checklist', refs: refsOf(setup),
    ticks: ticksOf(setup), whose: setup.who === 'me' ? 'your' : typeof setup.name === 'string' && setup.name.trim()
      ? `${setup.name.trim().slice(0, 40)}'s` : 'the' });
  if (r.task === 'pose') return onPose(r, s, setup);
  if (setup.step === 'part') return onPart(r, s, setup);
  if (setup.step === 'mask') return onBand(r, s, setup);
  return s;
}

// ---- the rules --------------------------------------------------------------------------------------------------------
function partSeen(got, part, sigs) {
  const own = sigs.get(part);
  if (!own || !got || !got.shares || !got.lab) return null; // not set up, or not measured yet: null (waiting)
  const far = (sig) => got.shares.reduce((t, v, i) => t + Math.abs(v - sig.shares.at(i)), 0) / 2 + dE(got.lab, sig.lab) / (DE_MAX * 4);
  if (Math.max(...got.shares) >= ONE_COLOUR) return false; // only the surface: nothing to see
  const shareGap = got.shares.reduce((t, v, i) => t + Math.abs(v - own.shares.at(i)), 0);
  if (shareGap > SHARES_MAX || dE(got.lab, own.lab) > DE_MAX) return false;
  return [...sigs].every(([other, sig]) => other === part || far(sig) > far(own)); // nearer its own than any other's
}
/** covers | low | high | not_sure, from the four bands now and the person's two looks. */
function maskOf(bands, looks) {
  const on = looks.get('on'), off = looks.get('off');
  if (!on || !off || bands.size < 4) return null;
  const now = (b) => bands.get(b), at = (look, b) => look.at(BANDS.indexOf(b));
  const light = sub(now('forehead'), at(on, 'forehead').map((v, i) => (v + at(off, 'forehead').at(i)) / 2));
  const effect = sub(at(on, 'nose_mouth'), at(off, 'nose_mouth')), size = Math.sqrt(dot(effect, effect));
  if (size < SEP_MIN) return 'not_sure'; // a mask too clear for the camera to tell from the face
  const share = (b) => { // how much of the mask's effect the band shows now (0 bare .. 1 under the mask), and what is left
    const d = sub(sub(now(b), light), at(off, b)), t = dot(d, effect) / (size * size);
    const rest = Math.hypot(d[0] - t * effect[0], d[1] - t * effect[1], d[2] - t * effect[2]) / size;
    return { t, rest };
  };
  const n = share('nose_mouth'); // the eyes are clear in both looks: how far they moved from them, as a share of the effect
  const eyes = dE(sub(now('eyes'), light), at(on, 'eyes').map((v, i) => (v + at(off, 'eyes').at(i)) / 2)) / size;
  if (n.rest > RESIDUAL_MAX) return 'not_sure';
  if (eyes >= HIGH) return 'high';
  if (eyes > OFF) return 'not_sure';
  if (n.t >= ON) return size >= COVER_SEP ? 'covers' : 'not_sure';
  return n.t <= LOW ? 'low' : 'not_sure';
}

function partsList(s) {
  return { kind: 'checklist', items: PARTS.map((p) => {
    const ticked = s.ticks.parts.includes(p), seen = partSeen(s.shown.get(p), p, s.refs.parts);
    return { text: `${cap(nameOf(p))}: ${seen === true ? 'seen' : ticked ? 'you ticked it' : seen === false ? 'not sure' : 'not shown yet'}`,
      ok: seen === true || ticked ? true : seen === false ? false : null };
  }) };
}
function tallyOf(s, mask) {
  const seen = PARTS.filter((p) => partSeen(s.shown.get(p), p, s.refs.parts) === true);
  const ticked = s.ticks.parts.filter((p) => !seen.includes(p));
  return { started_at: s.began, ended_at: Math.max(s.began, s.at), parts_seen: seen.length, parts_ticked: ticked.length,
    joins: s.ticks.joins, mask: s.mode === 'live' ? mask : 'checklist', mode: s.mode };
}
const OUTCOME = new Map([['covers', WORDS.covers], ['low', WORDS.low], ['high', WORDS.high], ['not_sure', WORDS.mirror]]);

function summary(s) {
  const first = { kind: 'tip', text: WORDS.stepsFirst };
  if (!s) return { view: [first], tally: null };
  const view = [first];
  const last = s.last ? partSeen(s.shown.get(s.last), s.last, s.refs.parts) : null;
  if (s.mode !== 'live') {
    view.push({ kind: 'line', text: WORDS.checklistOnly }, partsList(s), { kind: 'tip', text: WORDS.partsFine });
    return { view, tally: tallyOf(s, 'checklist') };
  }
  const mask = maskOf(s.bands, s.refs.looks);
  if (mask) {
    const e = mask === 'high' ? 'covered' : mask === 'not_sure' ? 'not sure' : 'clear';
    const n = mask === 'low' ? 'not covered' : mask === 'not_sure' ? 'not sure' : 'covered';
    view.push({ kind: 'line', text: OUTCOME.get(mask) },
      { kind: 'checklist', items: [{ text: `Eyes: ${e}`, ok: mask === 'not_sure' ? null : mask !== 'high' },
        { text: `Nose and mouth: ${n}`, ok: mask === 'not_sure' ? null : mask !== 'low' }] },
      { kind: 'tip', text: `Compared with ${s.whose} own "mask on, right" and "mask off" looks, taken once.` });
    return { view, tally: tallyOf(s, mask) };
  }
  if (s.oval && !s.refs.looks.has('on')) view.push({ kind: 'line', text: WORDS.noLooks });
  else if (s.ready) view.push({ kind: 'line', text: WORDS.ready });
  else if (s.fits) view.push({ kind: 'line', text: WORDS.still }, { kind: 'bar', n: Math.round((s.noses.length / STILL_N) * 100), word: WORDS.stillBar });
  else if (s.oval) view.push({ kind: 'line', text: `Fit ${s.whose} face inside the oval: the eyes in its upper part, the nose and mouth in the middle.` });
  else {
    if (s.last && last === false) view.push({ kind: 'line', text: `Not sure this is ${nameOf(s.last)}: it ${WORDS.notSure}` });
    if (s.last && last === null && !s.refs.parts.has(s.last)) view.push({ kind: 'line', text: `${cap(nameOf(s.last))} ${WORDS.notSetUp}` });
    view.push(partsList(s), { kind: 'tip', text: WORDS.partsFine });
  }
  return { view, tally: null };
}

JarvisVision.use({ id: 'nebuliser', tasks: LIVE ? ['pose', 'measure'] : ['measure'], onResult, summary });
