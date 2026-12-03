// src/jarvis/api/static/console-coach-fallsurvey.js -- R10 builder B, row 261 (docs/plans/r10-care.md v10.0.1 sections
// 2, 4.3, 4.6, D7, 6.2; seam S11): use case `fall-survey`, the tasks objects quality (still). Up to 3 photos of a room
// (the doorway, the way through, the bed or the bath). The camera's part, from the objects it knows (R13's COCO labels:
// never a rug, a cord, a wet floor, a step or a handrail):
//   furniture in the way  a chair, couch, dining table, bed, potted plant or bench (score >= 0.4) standing on the floor
//                         (its box's bottom below the floor line) across at least 30 % of the path's width
//   on the floor          a book, backpack, handbag, suitcase, bottle, cup, sports ball, teddy bear or umbrella (score
//                         >= 0.4), its box's bottom on the floor and its height under a quarter of the photo
//   a pet in the way      a cat or dog (score >= 0.4) on the floor, the middle of its box's bottom inside the path
//   dim                   quality.light < 0.25, ASKED as a question (phones brighten dim rooms: never a finding alone)
// The floor is the photo below a line he can drag (55 % down by default); the path is the floor's middle third, also
// draggable. Each finding gets his "Yes, a hazard" or "Not a hazard"; the CDC's questions for the room the camera can't
// answer are his ticks (the console shows them from GET /v1/care's checklist, never a copy here; only their ids ride
// back). "This is not a safety inspection." on every view. Its setup (plain data on each Result, r.setup):
//   {room: 'bedroom' | 'bathroom' | 'kitchen' | 'hall' | 'stairs' | 'living_room' | 'other', shot: 1..3 (this photo),
//    floor?: 0..1, path?: [from, to] (0..1 of the width), answers?: ['yes' | 'no' | null ...] (this photo's findings,
//    in the view's order), dark?: 'yes' | 'no' (this photo's dim question), ticks?: [checklist id ...]}
// A new photo (its objects) replaces that photo's findings; his answers and ticks ride on a re-run of the same photo
// (still(['quality'], photo, {uses, setup}) with the same `shot`). The tally is offered only once every finding
// and every dim question is answered.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words: the fixed lines word for word, a test
// holds them equal). View widgets: checklist {items: [{text, ok}]} (ok: true "Yes, a hazard", false "Not a hazard", null
// not answered yet), targets {lit, dots: [{x, y}]} (the findings' marks, in the same order), line {text}, tip {text}; its
// tally FallSurveyTally {room, seen: {furniture, floor, pet, dim}, said_not, ticks, photos, the session's start and end}:
// never a box, a point or the photo.
const SCORE = 0.4;
const PATH_SHARE = 0.3; // of the path's width a piece of furniture blocks
const LOW = 0.25; // a thing on the floor is under a quarter of the photo high
const DIM = 0.25; // quality.light under it: the dim question
const FLOOR = 0.55;
const PATH = Object.freeze([1 / 3, 2 / 3]);
const PHOTOS_MAX = 3;
const SHOWN_MAX = 8; // findings shown for one photo (the checklist's room)
const TICKS_MAX = 40;
const CHECK_ID = /^[a-z][a-z0-9_]{1,31}$/;
const ROOMS = Object.freeze(['bedroom', 'bathroom', 'kitchen', 'hall', 'stairs', 'living_room', 'other']);
const FURNITURE = Object.freeze([['chair', 'a chair'], ['couch', 'a sofa'], ['dining_table', 'a table'], ['bed', 'a bed'],
  ['potted_plant', 'a plant'], ['bench', 'a bench']]);
const THINGS = Object.freeze([['book', 'a book'], ['backpack', 'a bag'], ['handbag', 'a bag'], ['suitcase', 'a suitcase'],
  ['bottle', 'a bottle'], ['cup', 'a cup'], ['sports_ball', 'a ball'], ['teddy_bear', 'a toy'], ['umbrella', 'an umbrella']]);
const PETS = Object.freeze([['cat', 'a cat'], ['dog', 'a dog']]);
const WORDS = Object.freeze({
  notInspection: 'This is not a safety inspection. It points out what the camera can see; you decide what to change.',
  cantSee: "I can't see rugs, cords or wires, wet floors, loose steps or handrails: please tick those yourself.",
  dim: 'The photo looks dim: is the room this dark at night?',
  furniture: 'Furniture in the way: {thing} covers part of the path.',
  floor: 'Something on the floor: {thing} on the floor.',
  pet: 'A pet in the way: {thing} on the path.',
  nothing: 'Nothing in the way that the camera can see in this photo.',
  answer: 'Answer each one: Yes, a hazard or Not a hazard.',
  room: 'Choose the room first.',
});

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const isBox = (b) => !!b && typeof b === 'object' && num(b.x, 0, 1) && num(b.y, 0, 1) && num(b.w, 0, 1) && num(b.h, 0, 1);
const nameIn = (list, label) => (list.find((x) => x[0] === label) || [])[1] || '';
const fill = (text, thing) => text.replace('{thing}', thing);

function lines(setup) { // the floor line and the path, his or the defaults
  const floor = num(setup.floor, 0.05, 0.95) ? setup.floor : FLOOR;
  const p = Array.isArray(setup.path) && setup.path.length === 2 && num(setup.path[0], 0, 1) && num(setup.path[1], 0, 1)
    && setup.path[1] - setup.path[0] >= 0.05 ? setup.path : PATH;
  return { floor, x0: p[0], x1: p[1] };
}

function findingsOf(objects, at) { // the camera's findings in one photo: kind, its word, its mark (the box's middle)
  const found = [];
  objects.filter((o) => o && isBox(o.box) && num(o.score, SCORE, 1)).forEach((o) => {
    const b = o.box, bottom = b.y + b.h, onFloor = bottom >= at.floor;
    const mark = { x: Math.round((b.x + b.w / 2) * 1000) / 1000, y: Math.round((b.y + b.h / 2) * 1000) / 1000 };
    const across = Math.max(0, Math.min(b.x + b.w, at.x1) - Math.max(b.x, at.x0)) / (at.x1 - at.x0);
    const mid = b.x + b.w / 2;
    if (nameIn(FURNITURE, o.label) && onFloor && across >= PATH_SHARE) found.push({ kind: 'furniture', thing: nameIn(FURNITURE, o.label), mark });
    else if (nameIn(THINGS, o.label) && onFloor && b.h < LOW) found.push({ kind: 'floor', thing: nameIn(THINGS, o.label), mark });
    else if (nameIn(PETS, o.label) && onFloor && mid >= at.x0 && mid <= at.x1) found.push({ kind: 'pet', thing: nameIn(PETS, o.label), mark });
  });
  const order = ['furniture', 'floor', 'pet'];
  return found.sort((a, z) => order.indexOf(a.kind) - order.indexOf(z.kind) || a.mark.x - z.mark.x).slice(0, SHOWN_MAX);
}

const answerOf = (v) => (v === 'yes' || v === 'no' ? v : null);
function ticksOf(v) {
  if (!Array.isArray(v)) return null;
  const ok = v.filter((t) => typeof t === 'string' && CHECK_ID.test(t));
  return [...new Set(ok)].slice(0, TICKS_MAX);
}

function onResult(r, state) {
  if (!r || (r.task !== 'objects' && r.task !== 'quality')) return state;
  const at = Number.isInteger(r.at) ? r.at : 0, setup = r.setup && typeof r.setup === 'object' ? r.setup : {};
  const n = Number.isInteger(setup.shot) && setup.shot >= 1 && setup.shot <= PHOTOS_MAX ? setup.shot : 1;
  const s = state ? Object.assign({}, state, { photos: state.photos.slice() }) : { began: at, at, room: '', photos: [], ticks: [], now: n };
  s.at = Math.max(s.at, at); s.began = Math.min(s.began, at); s.now = n;
  if (ROOMS.includes(setup.room)) s.room = setup.room;
  const ticks = ticksOf(setup.ticks);
  if (ticks) s.ticks = ticks;
  const old = s.photos.find((p) => p.n === n) || { n, findings: null, dim: false, answers: [], dark: null };
  const p = Object.assign({}, old);
  if (r.task === 'objects' && r.ok && Array.isArray(r.data.objects)) { p.findings = findingsOf(r.data.objects, lines(setup)); p.answers = []; p.dark = null; }
  if (r.task === 'quality' && r.ok) p.dim = num(r.data.light, 0, 1) && r.data.light < DIM;
  if (Array.isArray(setup.answers)) p.answers = setup.answers.slice(0, SHOWN_MAX).map(answerOf);
  if (setup.dark === 'yes' || setup.dark === 'no') p.dark = setup.dark;
  s.photos = s.photos.filter((x) => x.n !== n).concat([p]).sort((a, z) => a.n - z.n);
  return s;
}

const wordOf = (f) => fill(f.kind === 'furniture' ? WORDS.furniture : f.kind === 'floor' ? WORDS.floor : WORDS.pet, f.thing);
const okOf = (a) => (a === 'yes' ? true : a === 'no' ? false : null);
const answered = (p) => (p.findings || []).every((_, i) => answerOf(p.answers.at(i)) !== null) && (!p.dim || p.dark !== null);

function tallyOf(s) {
  const looked = s.photos.filter((p) => p.findings !== null);
  if (!s.room || !looked.length || !looked.every(answered)) return null;
  const count = (kind) => looked.reduce((t, p) => t + p.findings.filter((f) => f.kind === kind).length, 0);
  const saidNot = looked.reduce((t, p) => t + p.findings.filter((_, i) => p.answers.at(i) === 'no').length + (p.dim && p.dark === 'no' ? 1 : 0), 0);
  return { started_at: s.began, ended_at: Math.max(s.began, s.at), room: s.room,
    seen: { furniture: count('furniture'), floor: count('floor'), pet: count('pet'), dim: looked.some((p) => p.dim) },
    said_not: saidNot, ticks: s.ticks.slice(), photos: looked.length };
}

function summary(s) {
  const last = { kind: 'tip', text: WORDS.notInspection };
  if (!s) return { view: [last], tally: null };
  const p = s.photos.find((x) => x.n === s.now) || { findings: null, dim: false, answers: [] };
  const found = p.findings || [];
  const view = [];
  if (!s.room) view.push({ kind: 'line', text: WORDS.room });
  if (found.length) {
    view.push({ kind: 'checklist', items: found.map((f, i) => ({ text: wordOf(f), ok: okOf(p.answers.at(i)) })) });
    view.push({ kind: 'targets', lit: -1, dots: found.map((f) => f.mark) });
    if (!answered(p)) view.push({ kind: 'line', text: WORDS.answer });
  } else if (p.findings) view.push({ kind: 'line', text: WORDS.nothing });
  if (p.dim) view.push({ kind: 'line', text: WORDS.dim });
  view.push({ kind: 'tip', text: WORDS.cantSee }, last);
  return { view, tally: tallyOf(s) };
}

JarvisVision.use({ id: 'fall-survey', tasks: ['objects', 'quality'], onResult, summary });
