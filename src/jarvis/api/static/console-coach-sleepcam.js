// src/jarvis/api/static/console-coach-sleepcam.js -- R10 I0 stub, R10 builder B's from then on (docs/plans/r10-care.md
// sections 2 row 264, 4.6; seam S11): use case `sleep-setup`, the tasks objects pose quality measure (still). A day, a
// night and a second day photo from the camera's spot: usable or each reason with its fix (D8); its tally
// SleepSetupTally.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). I0: it registers its id and tasks
// and says it is not built yet; it never reads, measures or suggests (never a made-up answer).
const NOT_BUILT = 'This care check is not built yet.';
JarvisVision.use({
  id: 'sleep-setup', tasks: ['objects', 'pose', 'quality', 'measure'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
