// src/jarvis/api/static/console-coach-fallsurvey.js -- R10 I0 stub, R10 builder B's from then on (docs/plans/r10-care.md
// sections 2 row 261, 4.6; seam S11): use case `fall-survey`, the tasks objects quality (still). A room's photo:
// furniture in the way, things on the floor, a pet in the way, a dim photo asked as a question (D7); his ticks for the
// CDC's questions; its tally FallSurveyTally.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). I0: it registers its id and tasks
// and says it is not built yet; it never reads, measures or suggests (never a made-up answer).
const NOT_BUILT = 'This care check is not built yet.';
JarvisVision.use({
  id: 'fall-survey', tasks: ['objects', 'quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
