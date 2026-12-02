// src/jarvis/api/static/console-coach-thermo.js -- R10 I0 stub, R10 builder A's from then on (docs/plans/r10-care.md
// sections 2 row 260, 4.6; seam S11): use case `thermo`, the tasks digits quality (still). The thermometer's screen
// inside his corners -> digits v2 -> a proposal (value, decimals, the unit seen) -> plausibility (D6); its tally
// ThermoTally.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). I0: it registers its id and tasks
// and says it is not built yet; it never reads, measures or suggests (never a made-up answer).
const NOT_BUILT = 'This care check is not built yet.';
JarvisVision.use({
  id: 'thermo', tasks: ['digits', 'quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
