// src/jarvis/api/static/console-coach-nebuliser.js -- R10 I0 stub, R10 builder C's from then on (docs/plans/r10-care.md
// sections 2 row 278, 4.6; seam S11): use case `nebuliser`, the tasks pose measure (live pose, then one measure photo).
// The parts by their signatures, the joins he ticks, the mask's four bands against his own looks, behind D10's gate;
// its tally NebuliserTally.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). I0: it registers its id and tasks
// and says it is not built yet; it never reads, measures or suggests (never a made-up answer).
const NOT_BUILT = 'This care check is not built yet.';
JarvisVision.use({
  id: 'nebuliser', tasks: ['pose', 'measure'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
