// src/jarvis/api/static/console-coach-tilt.js -- R10 I0 stub, R10 builder B's from then on (docs/plans/r10-care.md
// sections 4.6, 4.8, D9; seam S11): the bed incline's tilt rule. PURE (held to the use-case guard, `export` aside:
// tests/r7_jsguard.py pure_problems): numbers in, numbers out; no page, network, storage, camera, sensor or engine, and
// it keeps nothing. The Care pane reads `devicemotion` (accelerationIncludingGravity, about 60 samples a second for
// SAMPLE_S seconds, only after his tap on Zero or Measure) and hands the samples here; only the angle is kept.
//   SAMPLE_S                     2 (seconds of samples a reading takes)
//   STILL_SPREAD                 0.3 (m/s2: a spread above it is "hold still", never a reading)
//   angleOf(samples) -> tenths of a degree | null   the screen's tilt from level, acos(|z| / |g|); null while it shakes
//   between(zero, back) -> tenths of a degree       the backrest's angle minus the zero's
// I0: the numbers are final; angleOf() and between() say "not built yet" (null), never a made-up angle.
export const SAMPLE_S = 2;
export const STILL_SPREAD = 0.3;
export const NOT_BUILT = 'The bed incline is not built yet.';

export function angleOf(samples) {
  return null;
}

export function between(zero, back) {
  return null;
}
