// tests/fixtures/r8/aspect.mjs -- R8.1 review (aspect, must-fix 1; docs/plans/r8-integration/REVIEW-R81.md): the SAME
// scene seen through a frame k times as wide as it is high. The engine's points are 0..1 of EACH side, so through an
// upright phone's frame (k about 9/16) every x of a scene drawn in a square frame spreads about the centre by 1/k: a
// pose or hand point (and its z, which MediaPipe gives on x's scale), an object's box, and a mark he taps on the
// picture. A coach that scales x by the Result's `aspect` (console-coach-geom.js) measures the same body either way.
// Pure; synthetic data only, never a real person's.
export const PORTRAIT = 9 / 16;

const sx = (x, k) => 0.5 + (x - 0.5) / k;

/** One point seen through the frame k wide (a missing point stays missing). */
export function point(p, k) {
  if (!p || typeof p !== 'object' || k === 1) return p;
  return Object.assign({}, p, Number.isFinite(p.x) ? { x: sx(p.x, k) } : {}, Number.isFinite(p.z) ? { z: p.z / k } : {});
}

/** A task's data (pose points, bodies, hands, objects) seen through the frame k wide. */
export function data(d, k) {
  if (!d || typeof d !== 'object' || k === 1) return d;
  const out = Object.assign({}, d);
  if (Array.isArray(d.points)) out.points = d.points.map((p) => point(p, k));
  if (Array.isArray(d.bodies)) out.bodies = d.bodies.map((b) => Object.assign({}, b, { points: b.points.map((p) => point(p, k)) }));
  if (Array.isArray(d.hands)) out.hands = d.hands.map((h) => Object.assign({}, h, { points: h.points.map((p) => point(p, k)) }));
  if (Array.isArray(d.objects)) {
    out.objects = d.objects.map((o) => (o && o.box ? Object.assign({}, o, { box: Object.assign({}, o.box, { x: sx(o.box.x, k), w: o.box.w / k }) }) : o));
  }
  return out;
}

/** A setup's marks (agility: tapped on the picture) seen through the frame k wide; every other choice as it is. */
export function setup(s, k) {
  if (!s || typeof s !== 'object' || k === 1 || !Array.isArray(s.marks)) return s;
  return Object.assign({}, s, { marks: s.marks.map((m) => point(m, k)) });
}
