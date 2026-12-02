// src/jarvis/api/static/console-coach-incline.js -- R10 I0 stub, R10 builder B's from then on (docs/plans/r10-care.md
// sections 2 row 273, 4.6; seam S11): use case `bed-incline`, the tasks quality (still; the sensor way needs none). The
// photo way: his four taps and the phone's roll from setup; the sensor way's angle from console-coach-tilt.js (D9); its
// tally BedInclineTally.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). I0: it registers its id and tasks
// and says it is not built yet; it never reads, measures or suggests (never a made-up answer).
const NOT_BUILT = 'This care check is not built yet.';
JarvisVision.use({
  id: 'bed-incline', tasks: ['quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
