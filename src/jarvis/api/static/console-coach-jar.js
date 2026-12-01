// src/jarvis/api/static/console-coach-jar.js -- R9 builder D, row 253 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1
// and 4.7): the spoken "what's in this jar?" helper. Use case `jar`: the tasks text and objects in a LIVE look at 2 a
// second (the Kitchen pane runs JarvisVision.live(['text', 'objects'], {uses: ['jar'], rate: 2}) from his tap, with a
// big Stop; "Jarvis, stop looking" and "Jarvis, cameras off" end it). What it says, in this order:
//   - the label's main words, on the first read that scores READ_MIN or more ("The label says: Toor Dal."): the read's
//     confidence times the share of it that is clean words and numbers; at most WORDS_MAX words, from the first lines
//     that hold a word, with the small print (net weight, price, dates, licence, ingredients, addresses) skipped and
//     never the wake word "Jarvis" (a label must not speak to JARVIS's own voice input). It says what is WRITTEN,
//     never what is inside: a reused jar's label is still its label;
//   - with no label read, a thing in view scoring SEEN_MIN or more, as a look and never as fact ("I can't read a label.
//     It looks like a bottle."): a few foods and containers only, nothing about heat or a stove;
//   - after MISSES reads in a row with nothing clear (about 1.5 s at 2 a second), "I can't read it." and the old words
//     are forgotten, so a new, unreadable jar never gets the last jar's name. A low score is never said as a guess.
// The pane speaks the view's first line when it is marked `say` and its number `n` changes (the browser's own voice,
// Rs 0): the same words are said once, new words again. Nothing is kept: no tally, ever (the registry's `jar` keeps
// nothing). Every stop rule lives here, where an eval's broken-on-purpose control can switch it off (ADR-64).
// Setup: none. View widgets: line {text, say, n} (what to say); bar {n, word} (how clearly the last read read); tip
// {text} (how to hold the jar); line {text} (nothing is kept); tip {text} (how to stop). A use case, held to the
// guard (tests/r7_jsguard.py): Results in, a view out; it reads no pixels, sends nothing and keeps nothing; its words
// pass the kitchen's not-medical scan (jarvis.meals.words). ASCII only.
const READ_MIN = 0.6; // a read scoring below this is never said: "I can't read it."
const SEEN_MIN = 0.7; // a thing in view is named only from this score, and only as "It looks like"
const MISSES = 3; // reads in a row with nothing clear before "I can't read it."
const SEEN_FOR = 2; // objects Results a sure thing stays in mind
const UNSURE = 0.5; // a read that gives no confidence is never enough on its own
const WORDS_MAX = 6;
const TEXT_MAX = 2000;
const DIGITS_MAX = 0.3; // a line more digits than this is a number line (weight, price, date)
const FINE_PRINT = new RegExp(['ingredient', 'contains', 'allergen', 'nutrition', 'net\\s*w', 'net\\s*q', 'mrp',
  'best before', 'use by', 'expiry', 'mfd', 'mfg', 'manufactur', 'marketed', 'packed', 'batch', '\\blic\\b', 'fssai',
  'www', 'https?:', '@', 'customer', 'store in', 'per 100'].join('|'), 'i'); // the basket's own list
const THINGS = new Map([['banana', 'bananas'], ['apple', 'an apple'], ['orange', 'an orange'], ['broccoli', 'broccoli'],
  ['carrot', 'carrots'], ['sandwich', 'a sandwich'], ['hot_dog', 'a hot dog'], ['pizza', 'pizza'],
  ['donut', 'a doughnut'], ['cake', 'cake'], ['bottle', 'a bottle'], ['cup', 'a cup'], ['bowl', 'a bowl'],
  ['wine_glass', 'a glass']]); // what may be named from the COCO model, as a look
const WORD = /^[A-Za-z]+(?:['&.-][A-Za-z]+)*[.,:;!?]?$/;
const NUMBER = /^[0-9][0-9.,/:%-]*$/;
const AMOUNT = /^[0-9]+(?:[.,][0-9]+)?[A-Za-z]{1,3}$/;
const WAKE = /^jarvis$/i; // a label's words are data: spoken aloud, they never address JARVIS's own voice input
const WORDS = Object.freeze({
  says: 'The label says: ',
  looks: "I can't read a label. It looks like ",
  cant: "I can't read it.",
  looking: 'Looking for a label: hold it up to the camera.',
  hold: 'Hold the label flat to the camera, close and in good light.',
  clarity: 'How clearly it reads',
  kept: 'Nothing is kept: it only reads aloud.',
  ending: 'Tap Stop, or say "Jarvis, stop looking".',
});

// ---- one read: its score and its main words ---------------------------------------------------------------------
function scoreOf(text, confidence) { // the read's confidence times the share of it that is clean
  const parts = text.split(/\s+/).filter(Boolean);
  const all = parts.reduce((t, p) => t + p.length, 0);
  if (!all) return 0;
  const clean = parts.filter((p) => WORD.test(p) || NUMBER.test(p) || AMOUNT.test(p)).reduce((t, p) => t + p.length, 0);
  const sure = typeof confidence === 'number' && confidence >= 0 && confidence <= 1 ? confidence : UNSURE;
  return sure * (clean / all);
}
function tidy(word) { // "TOOR" -> "Toor"; "Unpolished" as it is
  return word.length > 1 && word === word.toUpperCase() ? word.charAt(0) + word.slice(1).toLowerCase() : word;
}
function lineWords(line) { // a line's words, or none when it is small print or a number line
  if (FINE_PRINT.test(line)) return [];
  const squeezed = line.replace(/\s+/g, '');
  const digits = (squeezed.match(/[0-9]/g) || []).length;
  if (!squeezed || digits / squeezed.length > DIGITS_MAX) return [];
  const words = line.split(/\s+/).map((p) => p.replace(/[.,:;!?]+$/, ''))
    .filter((p) => p.length > 1 && WORD.test(p) && !WAKE.test(p));
  return words.some((w) => /[A-Za-z]{3}/.test(w)) ? words.map(tidy) : [];
}
function mainWords(text) { // the first lines that hold a word, at most WORDS_MAX words
  const kept = [];
  let left = WORDS_MAX;
  for (const line of text.slice(0, TEXT_MAX).split(/\n+/)) {
    if (left <= 0) break;
    const words = lineWords(line).slice(0, left);
    if (words.length) { kept.push(words.join(' ')); left -= words.length; }
  }
  return kept.join(', ');
}
function readOf(r) {
  const d = r.ok && r.data && typeof r.data.text === 'string' ? r.data : null;
  if (!d) return { score: 0, words: '' };
  const score = scoreOf(d.text.slice(0, TEXT_MAX), d.confidence);
  return { score, words: score >= READ_MIN ? mainWords(d.text) : '' };
}
function thingOf(r) { // the surest nameable thing in view, or ''
  const list = r.ok && r.data && Array.isArray(r.data.objects) ? r.data.objects : [];
  const sure = list.filter((o) => !!o && THINGS.has(o.label) && typeof o.score === 'number' && o.score >= SEEN_MIN);
  const best = sure.reduce((b, o) => (!b || o.score > b.score ? o : b), null);
  return best ? THINGS.get(best.label) : '';
}

// ---- what to say now ---------------------------------------------------------------------------------------------
function lineOf(s) {
  if (s.words) return { text: WORDS.says + s.words + '.', say: true };
  if (s.thing && s.thingAge < SEEN_FOR) return { text: WORDS.looks + s.thing + '.', say: true };
  if (s.misses >= MISSES) return { text: WORDS.cant, say: true };
  return { text: WORDS.looking, say: false };
}
function afterText(s, r) {
  const read = readOf(r);
  if (read.words) return Object.assign({}, s, { words: read.words, misses: 0, score: read.score, reads: s.reads + 1 });
  const misses = s.misses + 1;
  const words = misses >= MISSES ? '' : s.words; // forgotten after MISSES: a new jar never gets the old name
  return Object.assign({}, s, { words, misses, score: read.score, reads: s.reads + 1 });
}
function afterObjects(s, r) {
  const thing = thingOf(r);
  return thing ? Object.assign({}, s, { thing, thingAge: 0 }) : Object.assign({}, s, { thingAge: s.thingAge + 1 });
}
const FIRST = Object.freeze({ words: '', misses: 0, reads: 0, score: 0, thing: '', thingAge: SEEN_FOR,
  line: WORDS.looking, say: false, n: 0 });

function onResult(r, state) {
  if (!r || (r.task !== 'text' && r.task !== 'objects')) return state;
  const s = state || FIRST;
  const next = r.task === 'text' ? afterText(s, r) : afterObjects(s, r);
  const now = lineOf(next);
  const fresh = now.say && now.text !== s.line;
  return Object.freeze(Object.assign({}, next, { line: now.text, say: now.say, n: s.n + (fresh ? 1 : 0) }));
}

function summary(s) {
  const st = s || FIRST;
  const view = [{ kind: 'line', text: st.line, say: st.say, n: st.n }];
  if (st.reads) view.push({ kind: 'bar', n: Math.round(st.score * 100), word: WORDS.clarity });
  if (!st.words) view.push({ kind: 'tip', text: WORDS.hold });
  view.push({ kind: 'line', text: WORDS.kept }, { kind: 'tip', text: WORDS.ending });
  return { view, tally: null }; // the jar keeps nothing
}

JarvisVision.use({ id: 'jar', tasks: ['text', 'objects'], onResult, summary });
