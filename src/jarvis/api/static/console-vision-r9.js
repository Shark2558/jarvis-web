// src/jarvis/api/static/console-vision-r9.js -- R9 I0 stub, R9 builder C's from then on (docs/plans/r9-kitchen.md 4.2,
// 4.6, seam S3; ADR-65). The body of the engine task whose shell console-vision.js registers before its seal:
//   measure  v1  plain arithmetic on one photo's pixels, no model file. opts.setup names the mode, opts.box the region
//                he tapped (x, y, w, h in 0..1 of the photo; the whole photo when none). Data, exactly one shape (the
//                server's jarvis.vision.results.MeasureData, console-vision.js CHECKS.measure):
//                  bands  {shares: [{band, share}]}   CIE Lab bands (D65) from kit.MEASURE_BANDS, each once, <= 16,
//                                                     summing to <= 1; `other` is every pixel no band took
//                  mean   {lab: {l, a, b}}            the region's mean colour (l 0..100, a and b -128..127)
//                  level  {level, sure}               a liquid line in the calibrated box, 0 (empty) .. 1 (full), and
//                                                     how sure (a blurred, dark or tilted photo is not sure)
//                  area   {area}                      the green (or marked) area's share of the region, 0..1
//                setup: {mode: 'bands' | 'mean' | 'level' | 'area', box?, bands?: [{band, l: [lo, hi], a: [lo, hi],
//                b: [lo, hi]}], white?: {l, a, b} (a white reference he tapped, to correct the light), ...}: plain data
//                the use case's pane hands still() (frozen; the use case reads the same setup on its Result).
// Imported on first use by console-vision.js (an ES module); called only from there, never by a use case. Each call
// gets the engine's own kit (KIT9): NOT_INSTALLED, NO_PICTURE, MEASURE_BANDS, look(frame, fn), qualityOf(src), clamp,
// drawn(src, side), sized(src, w, h). The pixels never leave this task: it returns numbers only. This file reads no
// camera, sends nothing, keeps no frame and stores nothing. ASCII source.
//
// I0: the stub says "not installed" (kit.NOT_INSTALLED) for every call, so the engine shows "Not installed on this
// server yet" and no coach ever receives a made-up measure. Builder C replaces the bodies below; the three exports, their
// arguments and what they return are the contract (a change needs a contract line in
// docs/plans/r9-integration/I0-SEAMS.md).

export const MODES = Object.freeze(['bands', 'mean', 'level', 'area']);

/** Ready the task (nothing to fetch: it is arithmetic). I0: not installed. */
export async function loadMeasure(kit) {
  throw new Error(kit && kit.NOT_INSTALLED ? kit.NOT_INSTALLED : 'not installed');
}

/** One photo -> {data, quality}: the measure of opts.setup's mode on opts.box. I0: not installed. */
export async function runMeasure(frame, opts, kit) {
  throw new Error(kit && kit.NOT_INSTALLED ? kit.NOT_INSTALLED : 'not installed');
}

/** The page left: nothing to let go at I0. */
export function unload() {}
