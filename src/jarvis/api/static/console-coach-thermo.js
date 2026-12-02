// src/jarvis/api/static/console-coach-thermo.js -- R10 builder A, row 260 (docs/plans/r10-care.md v10.0.1 sections 2,
// 4.6, D6, D12, 6.2; seam S11): the thermometer reading. Use case `thermo`, the tasks digits and quality, one photo on his
// tap (the Care pane: JarvisVision.still(['digits', 'quality'], photo, {uses: ['thermo'], setup})). Its setup (plain data
// on every Result, r.setup): {box, unit, age_group, bands}: the corners he fitted the screen into (digits reads inside
// them), the unit he set once ('C' or 'F', for a screen that shows none), the person's age group ('adult' for him; a
// baby's is asked again at each reading) and the NHS rows the server gave (GET /v1/care's sources with use 'thermo':
// {ages, from_c10, urgent, line}: the page's own words, never this file's).
// The rule (the same as jarvis.coach.care.thermo.read, held equal by tests): one line read surely (0.8) with one decimal
// point; its unit from the screen's own C or F, else his; a body temperature only from 32.0 to 43.9 C (89.6 to 111.0 F),
// kept as tenths of a C; a screen of letters (the reader's line {value: 0, score: 0}) or a doubt refused in the plan's
// words. A proposal shows the NHS's urgent row first for a baby, "Is this right?", the number, how it was read, the band
// line with its source and "Talk to your doctor about this reading." (none below 38 C); its tally (ThermoTally) is what
// the pane sends on Confirm. Correct (a typed number) is the pane's: read 'typed', corrected, score 0.
// A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the care scan (jarvis.coach.care.words). View widgets: big {n, word}, line
// {text}, tip {text}, each with a `role` for the pane (ask, reading, how, urgent, band, talk, refused).
const READ_MIN = 0.8, DECIMALS = 1;
const BODY_C10 = [320, 439], BODY_F10 = [896, 1110]; // 32.0 to 43.9 C, 89.6 to 111.0 F (D6)
const AGES = ['adult', 'child', 'baby_3_6m', 'baby_under_3m'];
const WORDS = Object.freeze({
  fit: "Fit the thermometer's screen inside the corners, flat and steady.",
  right: 'Is this right?',
  cant: "I can't read that screen. Please type the number, or hold it steady and retake.",
  letters: 'The screen shows letters, not a number. Measure again, then retake.',
  notBody: "That doesn't look like a body temperature. Check the screen, then retake or type it.",
  talk: 'Talk to your doctor about this reading.',
  screen: ' from the screen',
  setting: ' as you set it',
  camera: 'read by the camera \u00b7 ',
});
const degOf = (unit) => (unit === 'F' ? '\u00b0F' : '\u00b0C');

const num = (v, lo, hi) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const int = (v, lo, hi) => Number.isInteger(v) && v >= lo && v <= hi;
function lineOf(l) { // a digits line as [value, score, dp, unit], or null when it isn't one
  if (!l || typeof l !== 'object' || !int(l.value, 0, 9999) || !num(l.score, 0, 1)) return null;
  const dp = l.dp === undefined ? 0 : l.dp, unit = l.unit === undefined ? '' : l.unit;
  return int(dp, 0, 2) && ['', 'C', 'F'].includes(unit) ? [l.value, l.score, dp, unit] : null;
}
function c10Of(value, dp, unit) { // tenths of a C, or null: not one decimal, or not a body temperature
  if (dp !== DECIMALS) return null;
  if (unit === 'C') return int(value, BODY_C10[0], BODY_C10[1]) ? value : null;
  if (unit !== 'F' || !int(value, BODY_F10[0], BODY_F10[1])) return null;
  return Math.floor(((value - 320) * 5) / 9 + 0.5);
}
function rule(lines, his) { // {kind: 'reading' | 'cant_read' | 'letters' | 'not_body', c10, unit, shown, score, seen}
  const rows = Array.isArray(lines) ? lines.map(lineOf) : [null];
  if (!rows.length || rows.some((x) => x === null)) return { kind: 'cant_read' };
  const sure = rows.filter((x) => x[1] >= READ_MIN && x[2] === DECIMALS);
  if (!sure.length && rows.some((x) => x[0] === 0 && x[1] === 0 && x[2] === 0 && x[3] === '')) return { kind: 'letters' };
  if (sure.length !== 1) return { kind: 'cant_read' };
  const [value, score, dp, seenUnit] = sure[0], unit = seenUnit || (his === 'F' ? 'F' : 'C');
  const c10 = c10Of(value, dp, unit), shown = Math.floor(value / 10) + '.' + (value % 10);
  const out = { c10, unit, shown, score: Math.floor(score * 100 + 0.5), seen: seenUnit ? 'screen' : 'setting' };
  return Object.assign(out, { kind: c10 === null ? 'not_body' : 'reading' });
}
function bandsFor(setup, c10) { // the NHS's own lines for this reading and age group (urgent rows first), from setup.bands
  const age = setup && AGES.includes(setup.age_group) ? setup.age_group : 'adult';
  const rows = setup && Array.isArray(setup.bands) ? setup.bands : [];
  const hit = rows.filter((b) => b && typeof b.line === 'string' && b.line && Number(b.from_c10) <= c10
    && String(b.ages || '').split(' ').includes(age));
  const urgent = hit.filter((b) => b.urgent === 'yes').map((b) => b.line), band = hit.filter((b) => b.urgent === 'no').map((b) => b.line);
  return { urgent, band: band.length ? [...band, WORDS.talk] : [] };
}

function onResult(r, state) {
  if (!r || (r.task !== 'digits' && r.task !== 'quality')) return state;
  const at = Number.isInteger(r.at) ? r.at : 0;
  const base = state || { began: at, at, lines: null, setup: null };
  const s = Object.assign({}, base, { at: Math.max(base.at, at), setup: r.setup && typeof r.setup === 'object' ? r.setup : null });
  if (r.task === 'quality') return s;
  return Object.assign(s, { lines: r.ok && r.data && Array.isArray(r.data.lines) ? r.data.lines : [] }); // a new photo
}

function summary(s) {
  if (!s || s.lines === null) return { view: [{ kind: 'tip', text: WORDS.fit }], tally: null };
  const his = s.setup && s.setup.unit === 'F' ? 'F' : 'C', got = rule(s.lines, his);
  if (got.kind !== 'reading') {
    const text = got.kind === 'letters' ? WORDS.letters : got.kind === 'not_body' ? WORDS.notBody : WORDS.cant;
    return { view: [{ kind: 'line', role: 'refused', text }], tally: null };
  }
  const lines = bandsFor(s.setup, got.c10), deg = degOf(got.unit);
  const view = [
    ...lines.urgent.map((text) => ({ kind: 'line', role: 'urgent', text })),
    { kind: 'line', role: 'ask', text: WORDS.right },
    { kind: 'big', role: 'reading', n: Number(got.shown), word: deg },
    { kind: 'tip', role: 'how', text: WORDS.camera + deg + (got.seen === 'screen' ? WORDS.screen : WORDS.setting) },
    ...lines.band.map((text) => ({ kind: 'line', role: text === WORDS.talk ? 'talk' : 'band', text })),
  ];
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), temp_c10: got.c10, unit: got.unit, read: 'camera',
    corrected: false, score: got.score };
  return { view, tally };
}

JarvisVision.use({ id: 'thermo', tasks: ['digits', 'quality'], onResult, summary });
