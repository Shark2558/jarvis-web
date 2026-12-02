// src/jarvis/api/static/console-coach-skin.js -- R10 I0 stub, R10 builder C's from then on (docs/plans/r10-care.md
// sections 2 row 265, 4.6; seam S11): use case `skin`, the tasks measure quality (still). The strictest: after the
// passkey, a white paper and his two taps, 80 small boxes against the person's own skin further out (D11); its tally
// SkinTally.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). I0: it registers its id and tasks
// and says it is not built yet; it never reads, measures or suggests (never a made-up answer).
const NOT_BUILT = 'This care check is not built yet.';
JarvisVision.use({
  id: 'skin', tasks: ['measure', 'quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
