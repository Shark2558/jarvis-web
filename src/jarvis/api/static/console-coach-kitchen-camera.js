// src/jarvis/api/static/console-coach-kitchen-camera.js -- R9.1 builder E (docs/plans/r9-1-kitchen-camera.md v9.1.2
// sections 4.7, 4.9, 6, D6-D8, D10-D12; built from the approved mockups on r9-1-mockups @ a89e52f, screens 1, 3, 4).
// Camera -> Kitchen -> Kitchen camera, a part of the Kitchen pane (console-coach-kitchen.js loads it: CAMERA; the pane's
// two-way choice "Kitchen camera" | "Photo coaches"). It takes NO pixels: the kitchen camera is read on the home laptop
// and only views (numbers and fixed words) reach this screen. What it holds, top to bottom:
//   the promise    its pictures stay on the home laptop
//   the camera     its row (a chip, a dot AND words: watching, seen when, off and why, the no-cloud check), Switch off
//   set-ups        the counts the laptop reports (never a region); they are marked on localhost:8098/kitchen
//   coaches        six rows, each its chip, one line and its own Check, Start or Stop (D6: each its own session); the
//                  fixed extra-warning line under Boil-over watch; Voice on / off (a safety line is said even off)
//   what they found  the tiffin's compartments and the lid's clips as drawn maps (his list's names, never a word from
//                  the laptop: a laptop line is shown only when it is one of the fixed kitchen words), the prep ticks,
//                  the batter's rise and its trend, Boil-over watch, Cooking steps (voice-guided unless the gate says)
//   the banner     the boil-over warning above every panel (role=alert, never closes by itself): said aloud through
//                  console-voice-safety.js even with Voice off, again every 20 s while it lasts, at most 3 times; the
//                  watchdog says "I can't see the pot now..." when no boil-over view came for 10 s (D7, D8)
// It asks /v1/kitchen/camera (GET; /live every 2 s while open and a coach runs; the session, answer and dismiss
// writes, each behind a tap or a local phrase), /v1/helpers/kitchen (his recipes' names and steps), /v1/coach/results
// (today's tallies) and /v1/camera/spots (Switch off), through JarvisMobile.api, never before sign-in. His words (list
// items, recipe steps) are shown with textContent and never obeyed. The screen stays awake while a pot is watched.
//   mount(host, K)   draws the section into host with the Kitchen pane's kit K (K.photos(): the pane's other view)
//   stop()           ends its polling, its screen wake lock and the banner
// ASCII source.
import { speak as sayLine } from './console-voice-safety.js';

const CSS = '/static/console-kitchen-camera.css';
const NOT_BUILT = 'The kitchen camera section is not built yet.';
const R = '/v1/kitchen/camera';
const ASKS = /^\/v1\/(?:kitchen\/camera(?:$|\/(?:live|sessions|answer|dismiss|plans\/[a-z0-9]{8,32})(?:$|\/[a-z-]+$))|helpers\/kitchen$|coach\/results\?days=1$|camera\/spots$)/;
const POLL_MS = 2000, TICK_MS = 1000, DOC_MS = 20000;
const LOST_S = 10, REPEAT_S = 20, REPEATS = 3, GRACE_S = 10; // D8 the watchdog; D7 the repeats
const USES = Object.freeze(['tiffin', 'latch', 'prep', 'batter', 'boil-over', 'cook-steps']);
const NAMES = Object.freeze({ tiffin: 'Tiffin check', latch: 'Lid clips', prep: 'Prep checklist', batter: 'Batter rise', 'boil-over': 'Boil-over watch', 'cook-steps': 'Cooking steps' });
const WHAT = Object.freeze({
  tiffin: 'Checks the packed tiffin against your packing list', latch: 'Says which of the lid\u2019s clips is still open',
  prep: 'Ticks a recipe\u2019s ingredients as their bowls fill', batter: 'The dosa or idli batter\u2019s rise in its marked jar, overnight',
  'boil-over': 'Watches the marked pot\u2019s rim for rising foam, and says so aloud', 'cook-steps': 'A saved recipe\u2019s steps, one at a time',
});
const KIND = Object.freeze({ tiffin: 'box', latch: 'box', prep: 'prep', batter: 'jar', 'boil-over': 'pot', 'cook-steps': 'pot' });
const CHECKS = Object.freeze(['tiffin', 'latch']);
// R10 (plan 7.4 item 2; Q4's default): the batter's target, his choice on its row, sent with Start (the server's
// BATTER_TARGET is 50..200; doubled, 100, when he picks nothing). The laptop says the words when it is reached.
const TARGETS = Object.freeze([[100, 'Doubled'], [50, '+50 %'], [150, '+150 %'], [200, '+200 %']]);
const targetOf = (choice) => { const n = Number(choice); return TARGETS.some(([t]) => t === n) ? n : 100; };
/** The extra a row's Start sends: the batter's target, else nothing. */
function startArgs(id, choice) { return id === 'batter' ? { target: targetOf(choice) } : null; }
const reachedLine = (n) => (n === 100 ? DOUBLED : 'Your batter is up ' + n + ' %: your target.'); // the laptop's own
// the kitchen camera's fixed words, as src/jarvis/coach/home/kitchen_words.py says them (a test holds the two equal)
const BOIL_OVER = 'Your pot may boil over. Check the stove.';
const LOST_POT = "I can't see the pot now. Please watch it yourself.";
const EXTRA = 'This is an extra warning only. It is not a fire or gas detector.';
const LID_ON = "Lid on: I can't see inside the pot.";
const NOT_BOILING = 'Not boiling over';
const DOUBLED = 'Your batter has doubled.';
const PUT_THE_BOX = 'Put the box on its spot.';
const VOICE_GUIDED = "Watching the pot isn't reliable enough yet, so I go step by step when you say 'Jarvis, next'.";
const NOT_PASSED = "The kitchen camera hasn't passed the no-cloud check yet.";
const LAPTOP_WORDS = Object.freeze([BOIL_OVER, LOST_POT, EXTRA, LID_ON, NOT_BOILING, DOUBLED, PUT_THE_BOX,
  'Please look at compartment {n}.', 'Please look at spot {n}.', 'Please look at clip {n}.', 'Compartment {n} looks empty.',
  VOICE_GUIDED, NOT_PASSED, 'Too small in the picture: bring the box closer or use the main stream.', 'Kitchen camera: watching',
  "I can't see it now."]);
const STUB = 'Not built yet.'; // I0's stub rules say this until G and H's arrive
const TEMPLATES = LAPTOP_WORDS.filter((w) => w.includes('{n}'))
  .map((w) => new RegExp('^' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace('\\{n\\}', '[1-8]') + '$'));
const NEXT = '\u201cJarvis, next\u201d';
const W = Object.freeze({
  promise: ['The kitchen camera\u2019s pictures stay on the home laptop.', 'It looks only while a coach runs, only inside the spots you marked, and records nothing. Counts, times and scores are kept, sealed.'],
  promisePhone: ['The kitchen camera\u2019s pictures stay on the home laptop.', 'This phone gets only words and numbers: what each coach found, and when.'],
  none: 'No kitchen camera yet.', noneWhy: ' These coaches need a camera fixed over the counter, read on the home laptop (about \u20b92,000, yours to buy).',
  noneSteps: ['Check it in Camera, Cameras, Check a camera: it must pass with its internet blocked.', 'Add it, spot Kitchen, then tap Allow the kitchen coaches.',
    'Mark your spots once on the home laptop, at localhost:8098/kitchen.'],
  setups: 'Marked on the home laptop\u2019s own page, localhost:8098/kitchen. Its still never leaves the laptop; only these counts come here.',
  noSetups: 'Nothing marked yet. Mark your spots once on the home laptop, at localhost:8098/kitchen.',
  foot: 'Each coach looks only in its own session: a check, or from Start until Stop or its end. \u201cJarvis, cameras off\u201d ends them all at once.',
  waits: 'Listed, never offered, until a kitchen camera is added: each waits for one.',
  failed: 'That didn\u2019t work. Please try again.', offline: 'Can\u2019t reach JARVIS. Check your connection.',
  aloud: 'Said aloud now, even with Voice off, and sent to your phone', aloudPhone: 'Said aloud on this phone, even with Voice off',
  never: 'JARVIS never controls the stove.', kept: 'Kept your answer.', noList: 'Make a packing list first: Helpers, Kitchen, Tiffin lists.',
  noRecipe: 'Save a recipe first: Helpers, Kitchen, Saved recipes.', notRunning: 'No cooking steps are running.',
});
const SETUP_FIRST = Object.freeze({ box: 'Mark a tiffin box on the home laptop first', prep: 'Mark your prep bowls on the home laptop first',
  pot: 'Mark a pot\u2019s rim on the home laptop first', jar: 'Mark a batter jar on the home laptop first' });
const SIDES = ['', 'top', 'right', 'bottom', 'left'];
const EVENT_WORDS = Object.freeze({ added: 'a bowl added', stirring: 'stirring', boiling: 'boiling', lid_on: 'the lid on', lid_off: 'the lid off', none: '' });
const WIN = typeof window === 'undefined' ? null : window;
const M = () => (WIN && WIN.JarvisMobile) || null;
const S = { K: null, host: null, el: null, doc: null, off: '', views: new Map(), held: {}, tally: {}, recipes: new Map(), recipesAt: 0,
  timers: [], voice: true, gen: 0, busy: false, step: 0, ticks: new Set(), started: {}, pending: null, wake: null, fxWas: false,
  alarm: null, alarmAt: 0, sigs: {}, polling: false, liveOff: false, rise: [], pendingCheck: 0, lastAlarm: '', told: null };

// ---- pure: the words, the names, the guard (tests/test_r91_e_part.py runs these in Node) ------------------------------
/** A laptop line may be shown only when it is one of the fixed kitchen words: nothing else from the laptop is shown. */
function shown(text) { return typeof text === 'string' && (LAPTOP_WORDS.includes(text) || text === STUB || TEMPLATES.some((rx) => rx.test(text))); }
const hhmm = (s) => { const d = new Date(Number(s) * 1000); return isNaN(d) ? '' : String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); };
const nowS = () => Date.now() / 1000;
const arr = (x) => (Array.isArray(x) ? x : []);
const txt = (x, n) => String(x == null ? '' : x).slice(0, n || 80);
/** The view's checklist widgets as {id, state}: an item is a place's number (c1-c8, b1-b4, k1-k6, s1-s8), never a name. */
function items(view) {
  return arr(view).filter((w) => w && w.kind === 'checklist' && /^[cbks][1-8]$/.test(String(w.item || w.slot || '')))
    .map((w) => ({ id: String(w.item || w.slot), state: ['ok', 'warn', 'wait'].includes(w.state) ? w.state : 'wait' }));
}
function bigs(view) { return arr(view).filter((w) => w && w.kind === 'big' && Number.isFinite(Number(w.n ?? w.value))).map((w) => ({ n: Number(w.n ?? w.value), word: txt(w.word, 30).toLowerCase() })); }
const holds = (view, line) => arr(view).some((w) => w && (w.text === line || w.why === line));
/** A place's name from HIS list or recipe (cloud words), else its number: the laptop names nothing. */
function nameOf(id, ctx) {
  const m = /^([cbksi])([1-9]|1[0-2])$/.exec(String(id || ''));
  if (!m || Number(m[2]) > { c: 8, b: 4, k: 6, s: 8, i: 12 }[m[1]]) return '';
  const n = Number(m[2]), c = ctx || {};
  if (m[1] === 'c' || m[1] === 'b') {
    const it = arr(c.list && c.list.items).find((x) => (m[1] === 'c' ? x.compartment : x.beside) === n);
    return it ? txt(it.name, 40) : (m[1] === 'c' ? 'Compartment ' : 'Beside spot ') + n;
  }
  if (m[1] === 'k') return 'Clip ' + n;
  const ings = arr(c.recipe && c.recipe.ingredients), spots = arr(c.plan && c.plan.spots);
  const i = m[1] === 'i' ? n - 1 : spots.indexOf(n);
  return i >= 0 && ings[i] ? txt(ings[i].name, 40) : 'Bowl ' + n;
}
/** The boil-over guard: when to say the warning (now, then every REPEAT_S while it lasts, at most REPEATS times) and the
 *  watchdog (no new boil-over view for LOST_S). step(t, {running, at, urgent}) -> {banner, lost, count}. */
function guard(say) {
  let run = false, fresh = 0, lastAt = null, warn = null, lost = null, count = 0;
  const due = (e, t, line) => { if (e && !e.quiet && e.said < REPEATS && t >= e.next) { e.said += 1; e.next = t + REPEAT_S; say(line); } };
  const state = () => ({ banner: warn && !warn.hidden ? { since: warn.since, n: warn.n, over: warn.over } : null, lost: !!lost, count });
  return Object.freeze({
    step(t, b) {
      if (!b || !b.running) { run = false; lastAt = null; lost = null; if (warn) warn.over = true; return state(); }
      if (!run) { run = true; fresh = t + GRACE_S; lastAt = b.at; } // a view from before this screen saw it counts as none
      else if (b.at != null && b.at !== lastAt) { lastAt = b.at; fresh = t; }
      if (t - fresh > LOST_S) { if (!lost) lost = { since: t, said: 0, next: t }; due(lost, t, LOST_POT); } else lost = null;
      if (b.urgent && (!warn || warn.over)) { count += 1; warn = { since: t, said: 0, next: t, quiet: false, over: false, hidden: false, n: count }; }
      if (!b.urgent && warn) warn.over = true;
      if (warn && !warn.over) due(warn, t, BOIL_OVER);
      return state();
    },
    dismiss() { if (warn) { warn.quiet = true; warn.hidden = true; } return state(); },
    state,
  });
}
/** The coach row: [chip status, chip word, the one line, the act: Check | Start | Stop | '']. ctx: what the screen knows. */
function rowOf(id, ctx) {
  const c = ctx, cam = c.cam, s = c.sess[id], v = c.view[id] && c.view[id].view, held = c.held[id];
  if (!cam) return ['', 'Waits', WHAT[id], ''];
  if (cam.on === false) return ['', 'Off', 'The kitchen camera is switched off', ''];
  if (cam.passed === false) return ['amber', 'Not checked', NOT_PASSED, ''];
  if (cam.coach === false) return ['amber', 'Not allowed', 'Tap Allow the kitchen coaches in Camera, Cameras', ''];
  const set = arr(c.sets).filter((x) => x.kind === KIND[id] && (id !== 'latch' || x.clips > 0));
  if (!set.length) return ['', 'Not set up', SETUP_FIRST[KIND[id]], ''];
  if (id === 'tiffin' && !arr(c.lists).length && !s) return ['', 'No list', 'Make a packing list in Helpers, Kitchen, Tiffin lists', ''];
  const until = s ? ' \u00b7 running until ' + hhmm(s.until) : '';
  if (s && CHECKS.includes(id)) return ['', 'Checking', 'Looking now, three times\u2026', ''];
  if (s && id === 'boil-over') {
    if (c.alarm && c.alarm.banner && !c.alarm.banner.over) return ['red', 'Warning', hhmm(c.alarmAt || nowS()) + ' \u00b7 foam near the rim \u00b7 said aloud', 'Stop'];
    if (c.alarm && c.alarm.lost) return ['red', 'Can\u2019t see', 'No view of the pot for 10 s \u00b7 watch it yourself', 'Stop'];
    if (v && holds(v, LID_ON)) return ['', 'Lid on', LID_ON, 'Stop'];
    return ['ok', 'Calm', 'Pot ' + s.slot + until, 'Stop'];
  }
  if (s && id === 'prep') { const p = prepOf(c); return ['ok', p.seen + ' of ' + p.total, (p.title || 'Your recipe') + until, 'Stop']; }
  if (s && id === 'batter') { const b = bigs(v)[0], aim = targetOf(s.target); return ['ok', b ? signed(b.n) + ' %' : 'Started', 'Since ' + hhmm(s.started) + (aim === 100 ? '' : ' \u00b7 target +' + aim + ' %') + ' \u00b7 a check every 5 minutes', 'Stop']; }
  if (s && id === 'cook-steps') { const n = arr(c.cook && c.cook.steps).length; return ['ok', 'Step ' + Math.min(n, c.step + 1) + ' of ' + n, 'Say ' + NEXT + ' for the next step', 'Stop']; }
  if (held && id === 'tiffin') return tiffinRow(held, c);
  if (held && id === 'latch') return latchRow(held);
  const t = c.tally[id];
  if (t && CHECKS.includes(id)) return tallyRow(id, t);
  const box = set[0];
  const ready = {
    tiffin: () => { const l = arr(c.lists)[0]; return 'Box ' + l.box + ' \u00b7 your list \u201c' + txt(l.label || 'List ' + l.n, 40) + '\u201d: ' + arr(l.items).length + ' things'; },
    latch: () => 'Box ' + box.slot + ' \u00b7 ' + box.clips + (box.clips === 1 ? ' clip' : ' clips') + ' marked',
    prep: () => 'Pick a saved recipe; ' + box.parts + ' prep bowls marked',
    batter: () => 'Jar ' + box.slot + ' \u00b7 says when it has doubled' + (t && Number.isFinite(t.tally.rise) ? ' \u00b7 last ' + signed(t.tally.rise) + ' %' : ''),
    'boil-over': () => 'Pot ' + box.slot + '\u2019s rim marked \u00b7 watches for up to 2 hours',
    'cook-steps': () => 'Runs with Boil-over watch on the same pot',
  }[id]();
  return ['', id === 'cook-steps' && !(cam.visual === true) ? 'Voice-guided' : 'Ready', ready, CHECKS.includes(id) ? 'Check' : 'Start'];
}
const signed = (n) => (n > 0 ? '+' : '') + Math.round(n);
function tiffinRow(h, c) {
  const at = 'Checked ' + hhmm(h.at) + ' \u00b7 ', its = items(h.view);
  if (holds(h.view, PUT_THE_BOX)) return ['amber', 'Off its spot', at + 'put the box on its spot', 'Check'];
  const miss = its.filter((x) => x.state === 'warn'), wait = its.filter((x) => x.state === 'wait');
  if (wait.length) return ['amber', 'Please look', at + 'not sure about ' + nameOf(wait[0].id, c.ctxOf('tiffin')).toLowerCase(), 'Check'];
  if (miss.length) { const m = miss[0], n = /^c/.test(m.id) ? 'compartment ' + m.id.slice(1) + ', ' : 'beside spot ' + m.id.slice(1) + ', ';
    return ['amber', 'Missing ' + miss.length, at + n + nameOf(m.id, c.ctxOf('tiffin')).toLowerCase() + ', looks empty', 'Check']; }
  return ['ok', 'All there', at + 'every place holds something', 'Check'];
}
function latchRow(h) {
  const its = items(h.view).filter((x) => /^k/.test(x.id)), open = its.filter((x) => x.state === 'warn'), wait = its.filter((x) => x.state === 'wait');
  const at = 'Checked ' + hhmm(h.at) + ' \u00b7 ', side = (id) => (its.length === 4 ? ', on the ' + SIDES[Number(id.slice(1))] : '');
  if (wait.length) return ['amber', 'Please look', at + 'not sure about clip ' + wait[0].id.slice(1), 'Check'];
  if (open.length) return ['amber', (its.length - open.length) + ' of ' + its.length, at + 'clip ' + open[0].id.slice(1) + side(open[0].id) + ', is open', 'Check'];
  return ['ok', its.length + ' of ' + its.length, at + 'every clip is shut', 'Check'];
}
function tallyRow(id, r) {
  const t = r.tally || {}, at = 'Checked ' + hhmm(Date.parse(r.kept_at) / 1000);
  if (id === 'tiffin') return t.missing ? ['amber', 'Missing ' + t.missing, at, 'Check'] : t.unsure ? ['amber', 'Please look', at, 'Check'] : ['ok', 'All there', at, 'Check'];
  return t.open ? ['amber', (t.clips - t.open) + ' of ' + t.clips, at, 'Check'] : ['ok', t.clips + ' of ' + t.clips, at, 'Check'];
}
function prepOf(c) {
  const ings = arr(c.recipe && c.recipe.ingredients).slice(0, 12), spots = arr(c.plan && c.plan.spots), its = items(c.view.prep && c.view.prep.view);
  const rows = ings.map((g, i) => { const spot = spots[i] || 0, seen = spot ? its.some((x) => x.id === 's' + spot && x.state === 'ok') : false;
    return { i, name: txt(g.name, 40), spot, seen, ticked: c.ticks.has(i) }; });
  return { rows, total: rows.length, seen: rows.filter((r) => r.seen || r.ticked).length, title: c.recipe ? txt(c.recipe.title, 60) : '' };
}

// ---- talking to the server ----------------------------------------------------------------------------------------
function api(path, opts) {
  const m = M();
  if (!ASKS.test(String(path))) return Promise.reject(new Error(W.failed));
  return m ? m.api(path, opts) : Promise.reject(new Error('The console is still starting.'));
}
function said(e) {
  if (e && typeof e.status === 'number') return e.status < 500 && e.message ? txt(e.message, 200) : W.failed;
  if ((typeof navigator !== 'undefined' && navigator.onLine === false) || (e && e.name === 'TypeError')) return W.offline;
  return W.failed;
}
function speak(line) { return sayLine(String(line), { voice: S.voice }); } // the one speak(): a safety line even with Voice off
function setVoice(on) { S.voice = !!on; if (!S.voice && WIN && WIN.speechSynthesis) { try { WIN.speechSynthesis.cancel(); } catch (_) {} } }
async function loadDoc() {
  if (!S.el || !signedIn()) return;
  try { S.doc = await api(R); S.off = ''; } catch (e) {
    S.doc = null; S.off = said(e);
    if (e && (e.status === 404 || e.status === 409) && S.K && typeof S.K.photos === 'function') S.K.photos(); // off here: R9's view, unless he chose
  }
  if (S.doc && S.pending) { const p = S.pending; S.pending = null; act(p); }
  paint();
  if (running().length) pollLive(); // the views at once, not 2 s later
}
async function loadExtras() { // his recipes (names, steps) and today's tallies: cloud words and numbers only
  if (!S.el || !signedIn()) return;
  const [h, r] = await Promise.all([api('/v1/helpers/kitchen').catch(() => null), api('/v1/coach/results?days=1').catch(() => null)]);
  if (h) S.recipes = new Map(arr(h.recipes).filter((x) => x && typeof x.id === 'string').map((x) => [x.id, recipeOf(x)]));
  S.tally = {};
  arr(r && r.results).filter((x) => x && USES.includes(x.use) && x.tally).forEach((x) => {
    const old = S.tally[x.use]; if (!old || Date.parse(x.kept_at) > Date.parse(old.kept_at)) S.tally[x.use] = x; });
  S.rise = arr(r && r.results).filter((x) => x && x.use === 'batter' && x.tally && Number.isFinite(x.tally.rise)).map((x) => ({ t: Date.parse(x.kept_at) / 1000, n: x.tally.rise }));
  paint();
}
async function pollLive() {
  if (!S.el || S.polling || S.liveOff || !signedIn() || !(running().length || S.pendingCheck)) return;
  S.polling = true;
  try {
    const v = await api(R + '/live');
    const got = nowS(), fresh = new Map();
    arr(v && v.views).forEach((x) => { if (x && USES.includes(x.use) && Array.isArray(x.view)) { const old = fresh.get(x.use); if (!old || Number(x.at) > old.at) fresh.set(x.use, { at: Number(x.at) || got, view: x.view }); } });
    fresh.forEach((x, use) => {
      const old = S.views.get(use);
      if (old && old.at === x.at) return;
      if (CHECKS.includes(use) && x.at < ((S.started[use] || {}).from || 0) - 5) return; // a view of the check before this one
      if (!CHECKS.includes(use) && !ofThisSession(x.at, running().find((r) => r.use === use) || null)) return; // R9.1 I1: a live coach's: its session's
      S.views.set(use, x); heard(use, x, old);
      if (CHECKS.includes(use) && (items(x.view).length || holds(x.view, PUT_THE_BOX))) S.held[use] = Object.assign({}, x, S.started[use] || {});
    });
    if (S.pendingCheck && S.pendingCheck < got - 30) S.pendingCheck = 0;
  } catch (e) { if (e && e.status === 501) S.liveOff = true; } finally { S.polling = false; }
  paint();
}
function heard(use, x, old) { // a new view: the lines said with Voice on (the safety lines go through the guard)
  if (use === 'boil-over' && holds(x.view, LID_ON) && !(old && holds(old.view, LID_ON))) speak(LID_ON);
  const line = use === 'batter' ? reachedLine(targetOf((running().find((s) => s.use === 'batter') || {}).target)) : '';
  if (line && holds(x.view, line) && !(old && holds(old.view, line))) speak(line);
  if (use === 'cook-steps') { const at = stepAfter(S.step, stepIn(x.view), old ? stepIn(old.view) : null); if (at !== null) { S.step = at; sayStep(); } }
  if (use === 'batter') { const b = bigs(x.view)[0]; if (b) S.rise = (S.rise || []).concat([{ t: x.at, n: b.n }]).slice(-400); }
}
/** R9.1 I1: the laptop's step (a `big` whose word holds "step", 1-based) moves the screen only FORWARD and only when it
 *  rose since its last view, so the laptop's refresh never undoes his "Jarvis, next" (or "back"). The new 0-based step, or null. */
/** R9.1 I1: a recipe row of Helpers' kitchen (R11's: `ingredients` is a count; `names` and `steps` are his words) as the
 *  screen reads it: `ingredients` [{name}] and `steps`. */
function recipeOf(x) {
  const ings = Array.isArray(x.ingredients) ? x.ingredients : arr(x.names).map((name) => ({ name: txt(name, 40) }));
  return Object.assign({}, x, { ingredients: ings, steps: arr(x.steps) });
}
/** R9.1 I1: "Watching" only when D11's gate passed AND this recipe has a step the camera can see (cook_steps.py goes
 *  voice-guided otherwise, and its view says so). */
const SEEN_EVENTS = Object.freeze(['added', 'stirring', 'boiling', 'lid_on', 'lid_off']);
function visualFor(cam, tag) { return !!(cam && cam.visual === true && tag && arr(tag.events).some((e) => SEEN_EVENTS.includes(e))); }
/** R9.1 I1: a live coach's laptop view counts only while its session runs and only from its start (HomeLive keeps a
 *  coach's last view a while: a batter started again at once must not draw the last session's rise). */
function ofThisSession(at, session) { return !!session && !(Number(at) < Number(session.started) - 5); }
function stepIn(view) { const b = bigs(view).find((w) => w.word.includes('step')); return b ? b.n : null; }
function stepAfter(cur, now, before) {
  if (now === null || (before !== null && now <= before)) return null;
  const at = Math.max(0, now - 1);
  return at > cur ? at : null;
}
const running = () => arr(S.doc && S.doc.sessions).filter((s) => s && s.until > nowS());
const signedIn = () => !!(S.K && (typeof S.K.signedIn !== 'function' || S.K.signedIn()) && M());
function ctx() {
  const sess = {}, view = {};
  running().forEach((s) => { sess[s.use] = s; });
  USES.forEach((u) => { if (S.views.get(u)) view[u] = S.views.get(u); });
  const cam = S.doc && S.doc.camera && typeof S.doc.camera === 'object' ? S.doc.camera : null;
  const recipe = sess.prep ? S.recipes.get(sess.prep.recipe) || null : null, cook = sess['cook-steps'] ? S.recipes.get(sess['cook-steps'].recipe) || null : null;
  const c = { cam, sess, view, sets: cam ? arr(cam.setups) : [], lists: arr(S.doc && S.doc.lists), held: S.held, tally: S.tally, ticks: S.ticks, step: S.step,
    recipe, cook, plan: arr(S.doc && S.doc.plans).find((p) => p && recipe && p.recipe === recipe.id) || null, alarm: S.alarm, alarmAt: S.alarmAt };
  c.ctxOf = (use) => ({ list: arr(S.doc && S.doc.lists).find((l) => l.n === ((S.started[use] || {}).list_no || (sess[use] || {}).list_no)) || arr(S.doc && S.doc.lists)[0], recipe: c.recipe, plan: c.plan });
  return c;
}

// ---- acting: each behind his tap or a local phrase --------------------------------------------------------------------
async function write(path, method, body, done) {
  if (S.busy) return null;
  S.busy = true;
  try { const v = await api(path, { method, body }); if (done) note(done); return v || {}; } catch (e) { note(said(e), 'bad'); return null; } finally { S.busy = false; }
}
async function start(use, extra) {
  const c = ctx(), set = arr(c.sets).find((x) => x.kind === KIND[use] && (use !== 'latch' || x.clips > 0));
  if (!set) { note(SETUP_FIRST[KIND[use]] + '.'); return; }
  const body = Object.assign({ use, slot: set.slot }, extra || {});
  if (use === 'tiffin' && !body.list_no) { const l = arr(c.lists)[0]; if (!l) { note(W.noList); return; } body.list_no = l.n; body.slot = l.box; }
  if (use === 'prep' && body.recipe && !arr(S.doc && S.doc.plans).some((p) => p.recipe === body.recipe)) { // first time: bowls 1-8 in order
    const n = Math.min(8, arr((S.recipes.get(body.recipe) || {}).ingredients).length, set.parts || 8);
    if (!(await write(R + '/plans/' + body.recipe, 'PUT', { spots: Array.from({ length: n }, (_, i) => i + 1) }))) return;
  }
  if (CHECKS.includes(use)) { delete S.held[use]; S.views.delete(use); }
  if (use === 'cook-steps') S.step = 0;
  if (use === 'prep') S.ticks = new Set();
  const got = await write(R + '/sessions', 'POST', body, CHECKS.includes(use) ? 'Checking now.' : NAMES[use] + ' started.');
  if (got && CHECKS.includes(use)) { S.started[use] = { list_no: body.list_no || null, from: Number(got.session && got.session.started) || 0 }; S.pendingCheck = nowS(); }
  if (got) await loadDoc();
  pollLive();
}
async function stopUse(use) { if (await write(R + '/sessions/' + use, 'DELETE', undefined, NAMES[use] + ' stopped.')) { S.views.delete(use); await loadDoc(); loadExtras(); } }
async function answer(use, part, word, then) { if (await write(R + '/answer', 'POST', { use, part, answer: word }, W.kept) && then) { then(); paint(); } }
function tap(id, act) { // a row's own button
  if (act === 'Stop') return stopUse(id);
  if ((id === 'prep' || id === 'cook-steps') && act === 'Start') return pick(id);
  const choice = S.el && S.el.rows[id] && S.el.rows[id].target ? S.el.rows[id].target.value : undefined;
  return start(id, startArgs(id, choice));
}
function pick(id) { // a saved recipe for prep or cooking steps (his words, shown with textContent)
  const list = [...S.recipes.values()];
  if (!list.length) { note(W.noRecipe); return; }
  if (list.length === 1) { start(id, { recipe: list[0].id }); return; }
  const K = S.K, box = K.mk('div', 'r91-pick'), sel = K.mk('select', 'minput'), l = K.mk('label', 'hp-field');
  list.forEach((r) => { const o = K.mk('option', '', txt(r.title, 60)); o.value = r.id; sel.append(o); });
  l.append(K.mk('span', 'snote', 'Which recipe'), sel);
  const go = K.button('Start', 'primary', () => { box.remove(); start(id, { recipe: sel.value }); });
  go.setAttribute('aria-label', 'Start ' + NAMES[id]);
  box.append(l, acts(go, K.button('Cancel', '', () => box.remove())));
  const row = S.el.rows[id].row; row.after(box); sel.focus();
}
function move(d) { // cooking steps: Back / Next (his tap or "Jarvis, next")
  const r = ctx().cook, n = arr(r && r.steps).length;
  if (!n) return false;
  S.step = Math.max(0, Math.min(n - 1, S.step + d));
  sayStep(); paint();
  return true;
}
function sayStep() { const r = ctx().cook, st = arr(r && r.steps)[S.step]; if (st) speak(txt(st, 120)); }
/** R9.1 review: the Camera panel's header (console-camera-panel.js) says "Kitchen camera on" while it looks, told once a
 *  change; its "Off" is this device's own camera. */
function tellLooking(on) {
  if (S.told === on || typeof document === 'undefined') return;
  S.told = on;
  document.dispatchEvent(new CustomEvent('jarvis:kitchen-looking', { detail: { looking: on } }));
}
function openHere() { // Camera, Kitchen, Kitchen camera: opened first, as every phrase does
  if (WIN && WIN.JarvisDeck) WIN.JarvisDeck.open('camera', { focus: true });
  const m = M(), p = m && m.parts && m.parts.panel;
  if (p && typeof p.choose === 'function') p.choose('kitchen');
  if (typeof document !== 'undefined') document.dispatchEvent(new CustomEvent('jarvis:kitchen-camera'));
}
function act(what) { // a phrase's or Helpers' wish, once the section is open and the doc is read
  if (!S.el || !S.doc) { S.pending = what; return; }
  if (what === 'tiffin' || what === 'latch' || what === 'boil-over') start(what);
  else if (what === 'unwatch') stopUse('boil-over');
  else if (what && what.list_no) start('tiffin', { list_no: what.list_no });
}
const SAYS = Object.freeze({ tiffin: 'Checking the tiffin now, Sir.', latch: 'Checking the clips now, Sir.', 'boil-over': 'Watching the pot, Sir. ' + EXTRA, unwatch: 'Stopped watching the pot, Sir.' });
function phrases() {
  const C = WIN && WIN.JarvisVoiceCommands;
  if (!C || typeof C.register !== 'function' || typeof C.exact !== 'function') return false;
  const add = (id, run) => { const m = C.exact(id); try { C.register(id, { match: (norm, raw) => (norm === 'next' && !C.addressed(raw) ? null : m(norm)), run }); } catch (_) { /* registered already */ } };
  const opens = (what) => () => { openHere(); act(what); return { say: SAYS[what] }; };
  add('kitchen.tiffin', opens('tiffin')); add('kitchen.clips', opens('latch')); add('kitchen.watch', opens('boil-over')); add('kitchen.unwatch', opens('unwatch'));
  const nav = (d, say) => () => { openHere(); return { say: (d === 0 ? (sayStep(), !!ctx().sess['cook-steps']) : move(d)) ? say : W.notRunning }; };
  add('kitchen.next', nav(1, 'Next step.')); add('kitchen.back', nav(-1, 'Back a step.')); add('kitchen.repeat', nav(0, 'Again.'));
  return true;
}
if (WIN && typeof document !== 'undefined') {
  if (!phrases()) WIN.addEventListener('load', phrases, { once: true });
  document.addEventListener('jarvis:kitchen-camera-do', (e) => { if (e && e.detail) act(e.detail); }); // Helpers: "Check the tiffin now"
}
async function switchOff() { // the camera's own off switch (Camera, Cameras holds it too); no coach can look then
  const cam = ctx().cam, v = cam && cam.id ? await api('/v1/camera/spots').catch(() => null) : null;
  if (!v || !Array.isArray(v.cameras)) { note(W.failed, 'bad'); return; }
  const body = { rev: v.rev, all_off: !!v.all_off, rooms: arr(v.rooms), cameras: v.cameras.map((c) => (c.id === cam.id ? Object.assign({}, c, { on: false }) : c)) };
  if (await write('/v1/camera/spots', 'PUT', body, 'The kitchen camera is switched off.')) loadDoc();
}
function openCameras() { if (WIN.JarvisDeck) WIN.JarvisDeck.open('camera', { focus: true }); const p = M() && M().parts && M().parts.panel; if (p && typeof p.choose === 'function') p.choose('cameras'); }

// ---- drawing (the console's own classes; tests/test_r13_seams.py: no pixel API here) -------------------------------------
const NS = 'http://www.w3.org/2000/svg';
const ICONS = Object.freeze({ eye: 'M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z M10 7.8a2.2 2.2 0 1 0 0 4.4a2.2 2.2 0 1 0 0-4.4z', warn: 'M10 3 2.5 16.5h15z M10 8v4M10 14.2v.1',
  back: 'm12.5 4-6 6 6 6', next: 'm7.5 4 6 6-6 6', speak: 'M3.5 8v4h3l4 3.5v-11l-4 3.5z M13.5 7.2a4 4 0 0 1 0 5.6M15.6 5.2a7 7 0 0 1 0 9.6',
  mic: 'M10 2.6a2.6 2.6 0 0 0-2.6 2.6v4.6a2.6 2.6 0 0 0 5.2 0V5.2A2.6 2.6 0 0 0 10 2.6z M5 9.6a5 5 0 0 0 10 0M10 14.6v2.8M7.2 17.4h5.6' });
function icon(name) {
  const s = document.createElementNS(NS, 'svg');
  [['viewBox', '0 0 20 20'], ['fill', 'none'], ['stroke', 'currentColor'], ['stroke-width', '1.8'], ['stroke-linecap', 'round'], ['stroke-linejoin', 'round'], ['aria-hidden', 'true']].forEach(([k, v]) => s.setAttribute(k, v));
  ICONS[name].split(' M').forEach((d, i) => { const p = document.createElementNS(NS, 'path'); p.setAttribute('d', (i ? 'M' : '') + d); s.append(p); });
  return s;
}
const mk = (tag, cls, text) => S.K.mk(tag, cls, text);
function btn(text, cls, fn, label) { const b = S.K.button(text, cls, fn); if (label) b.setAttribute('aria-label', label); return b; }
function chip(status, word) { const c = mk('span', 'vt-chip', word); if (status) c.dataset.status = status; return c; }
function acts(...els) { const a = mk('div', 'sacts'); a.append(...els.filter(Boolean)); return a; }
function tiles(list) { const t = mk('div', 'tiles'); list.forEach(([v, k]) => { const x = mk('div', 'tile'); x.append(mk('b', '', String(v)), mk('span', '', k)); t.append(x); }); return t; }
function sec(id, title) { const s = mk('section', 'hp-sec r8-add'), h = mk('h3', 'hp-h', title); s.id = id; s.append(h); return { s, h }; }
function card(id, title, status, word, cls, role) {
  const c = mk('section', 'vt-card r8-card' + (cls ? ' ' + cls : '')), head = mk('div', 'rhead'), h = mk('h3', 'k nw', title);
  c.id = id; h.id = id + '-h'; c.setAttribute('aria-labelledby', h.id);
  if (role) c.setAttribute('role', role);
  head.append(h, chip(status, word)); c.append(head);
  return c;
}
const DRAWN = new Set([BOIL_OVER, LID_ON, DOUBLED, EXTRA, VOICE_GUIDED, PUT_THE_BOX, NOT_BOILING]);
function more(view) { // the laptop's own lines a card doesn't draw itself, when they are fixed kitchen words (else nothing)
  return arr(view).filter((w) => w && ['line', 'tip', 'paused'].includes(w.kind)).map((w) => w.text || w.why).filter((t) => shown(t) && !DRAWN.has(t)).slice(0, 3).map((t) => mk('p', 'sfine', t));
}
function extra() { const p = mk('p', 'bnote r91-extra'); p.append(icon('warn'), mk('b', '', EXTRA)); return p; }
function checks(rows) { // [cls, mark, name, small, word]: a mark AND a word on every line
  const ul = mk('ul', 'r8-checks');
  rows.forEach(([cls, mark, name, small, word]) => { const li = mk('li', cls), m = mk('span', 'r8-mark', mark), n = mk('span', '', name);
    m.setAttribute('aria-hidden', 'true'); if (small) n.append(mk('small', '', small)); li.append(m, n, mk('em', '', word)); ul.append(li); });
  return ul;
}
function note(text, kind) { if (!S.el) return; S.el.note.textContent = txt(text, 200); S.el.note.className = 'snote' + (kind === 'bad' ? ' bad' : ''); }
const phone = () => !!(WIN && WIN.matchMedia && WIN.matchMedia('(max-width: 899px)').matches);

function build(host) {
  const K = S.K, root = mk('div', 'r91-kit'), el = { rows: {} };
  const pr = phone() ? W.promisePhone : W.promise;
  el.promise = K.promise(pr[0], pr[1]);
  const cam = sec('r91-cam', 'Kitchen camera'); el.cam = mk('div', ''); cam.s.append(el.cam);
  const set = sec('r91-setups', 'Set-ups on the home laptop'); el.setups = set.s; el.progs = mk('ul', 'r8-progs'); el.setNote = mk('p', 'sfine', W.setups); set.s.append(el.progs, el.setNote);
  const co = sec('r91-coaches', 'Coaches'); co.s.classList.add('r91-coaches'); el.coachH = co.h; el.coaches = co.s;
  USES.forEach((id) => {
    const row = mk('div', 'hp-row r8-sess r91-coach'), t = mk('div', 'hp-txt'), b = mk('b', '', NAMES[id]), c = chip('', ''), line = mk('small', ''), a = mk('div', 'hp-acts');
    row.id = 'r91-row-' + id; b.append(c); t.append(b, line);
    const go = btn('Start', '', () => tap(id, go.dataset.act));
    const target = id === 'batter' ? mk('select', 'minput') : null; // R10 7.4: Doubled unless he picks another
    if (target) { TARGETS.forEach(([n, w]) => { const o = mk('option', '', w); o.value = String(n); target.append(o); }); target.setAttribute('aria-label', 'Batter rise target'); a.append(target); }
    a.append(go); row.append(t, a); co.s.append(row);
    el.rows[id] = { row, chip: c, line, go, acts: a, target };
    if (id === 'boil-over') co.s.append(extra());
  });
  el.foot = mk('p', 'sfine', W.foot);
  el.voice = btn('Voice on', '', () => { setVoice(!S.voice); paintVoice(); });
  el.footActs = acts(el.voice);
  co.s.append(el.foot, el.footActs);
  const fd = sec('r91-found', 'What they found'); fd.s.classList.add('r91-found'); el.found = fd.s; el.cards = {};
  el.note = mk('p', 'snote'); el.note.setAttribute('role', 'status');
  root.append(el.promise, cam.s, set.s, co.s, fd.s, el.note);
  host.replaceChildren(root);
  S.el = el;
  paintVoice();
}
function paintVoice() { const b = S.el && S.el.voice; if (!b) return; b.textContent = S.voice ? 'Voice on' : 'Voice off'; b.setAttribute('aria-pressed', S.voice ? 'true' : 'false'); }

function paintCamera(c) {
  const el = S.el, cam = c.cam;
  if (!cam) {
    tellLooking(false);
    const box = mk('div', 'bnote r91-none'), p = mk('p', ''), ol = mk('ol', 'r9-tips');
    p.append(mk('b', '', S.off && !S.doc ? S.off : W.none), document.createTextNode(S.off && !S.doc ? '' : W.noneWhy));
    W.noneSteps.forEach((t) => ol.append(mk('li', '', t)));
    box.append(p, ...(S.off && !S.doc ? [] : [ol, acts(btn('Open Cameras', 'primary', openCameras))]));
    el.cam.replaceChildren(box);
    return;
  }
  const looking = cam.looking === true || running().length > 0 && cam.on !== false && cam.passed !== false;
  tellLooking(looking);
  const row = mk('div', 'hp-row r8-cam'), t = mk('div', 'hp-txt'), b = mk('b', '', 'Kitchen camera'), a = mk('div', 'hp-acts');
  b.append(cam.on === false ? chip('', 'Off') : cam.passed === false ? chip('amber', 'Not checked') : looking ? chip('ok', 'Camera on') : chip('', 'Not looking'));
  const health = mk('span', 'r8-health'), dot = mk('i', 'dot' + (cam.on === false || cam.passed === false ? ' warn' : cam.seen_at ? ' ok' : ''));
  dot.setAttribute('aria-hidden', 'true');
  const n = running().length, fps = Number(cam.fps);
  const words = cam.on === false ? 'Switched off: no coach can look. Switch it on in Camera, Cameras.' : cam.passed === false ? NOT_PASSED
    : looking ? 'Watching for ' + n + (n === 1 ? ' coach' : ' coaches') + (fps > 0 ? ' \u00b7 ' + (Math.round(fps * 10) / 10) + ' frames a second' : '')
      : cam.seen_at ? 'Seen ' + hhmm(cam.seen_at) + ' \u00b7 its stream is closed until a coach starts' : 'Not seen yet: is the home laptop on?';
  health.append(dot, mk('span', '', words));
  t.append(b, mk('span', 'r8-sub', 'Through the home kit \u00b7 Kitchen spot \u00b7 ' + (cam.coach === false ? 'kitchen coaches not allowed yet' : 'kitchen coaches allowed')), health);
  if (typeof cam.why === 'string' && cam.why) t.append(mk('span', 'r8-sub', txt(cam.why, 200)));
  a.append(cam.on === false || cam.passed === false || cam.coach === false ? btn('Open Cameras', '', openCameras) : btn('Switch off', '', switchOff, 'Switch off the kitchen camera'));
  row.append(t, a);
  el.cam.replaceChildren(row);
}
function paintSetups(c) {
  const el = S.el;
  el.setups.hidden = !c.cam;
  const word = { box: (x) => [x.parts + (x.parts === 1 ? ' compartment' : ' compartments'), x.beside ? x.beside + ' beside' : '', x.clips ? x.clips + (x.clips === 1 ? ' clip' : ' clips') : ''],
    prep: (x) => [x.parts + (x.parts === 1 ? ' spot' : ' spots')], pot: (x) => ['its rim', x.lid ? 'a lid-on still' : ''], jar: () => ['3 marks'] };
  const name = { box: (x) => 'Tiffin box ' + x.slot, prep: () => 'Prep bowls', pot: (x) => 'Pot ' + x.slot, jar: (x) => 'Batter jar ' + x.slot };
  const rows = c.sets.filter((x) => x && word[x.kind]).map((x) => { const li = mk('li', ''), w = word[x.kind](x);
    if (x.small) w.push(x.small + ' too small: bring it closer');
    li.append(mk('span', '', name[x.kind](x)), mk('em', '', w.filter(Boolean).join(' \u00b7 '))); return li; });
  el.progs.replaceChildren(...rows);
  el.setNote.textContent = rows.length ? W.setups : W.noSetups;
}
function paintRows(c) {
  const el = S.el;
  el.coachH.textContent = c.cam ? 'Coaches' : 'Six coaches';
  el.foot.textContent = c.cam ? W.foot : W.waits;
  el.footActs.hidden = !c.cam;
  USES.forEach((id) => {
    const r = el.rows[id], [status, word, line, act] = rowOf(id, c);
    r.chip.textContent = word; if (status) r.chip.dataset.status = status; else delete r.chip.dataset.status;
    r.line.textContent = line;
    r.acts.hidden = !act; r.go.dataset.act = act; r.go.textContent = act || 'Start';
    r.go.setAttribute('aria-label', (act || 'Start') + ' ' + NAMES[id]); r.go.disabled = S.busy;
    if (r.target) r.target.hidden = act !== 'Start';
  });
}

// ---- what they found: words, numbers and drawn maps, never a picture -------------------------------------------------------
function tiffinCard(c, h) {
  const k = c.ctxOf('tiffin'), its = items(h.view), [status, word] = tiffinRow(h, c), list = k.list;
  const cd = card('r91-tiffin', 'Tiffin check', status, word, status === 'amber' ? 'r8-warn' : '');
  const miss = its.filter((x) => x.state === 'warn'), wait = its.filter((x) => x.state === 'wait'), off = holds(h.view, PUT_THE_BOX);
  const lead = off ? PUT_THE_BOX : wait.length ? 'Please look at ' + nameOf(wait[0].id, k).toLowerCase() + '.' : miss.length ? 'Missing: ' + miss.map((x) => nameOf(x.id, k).toLowerCase()).join(', ') + '.' : 'Every place holds something.';
  const why = miss.filter((x) => /^c/.test(x.id)).map((x) => 'compartment ' + x.id.slice(1) + ' looks empty').join('; ');
  cd.append(mk('p', 'r8-lead', lead), mk('p', 'sfine', 'Checked ' + hhmm(h.at) + (list ? ' against \u201c' + txt(list.label || 'List ' + list.n, 40) + '\u201d' : '') + (why ? ': ' + why + '.' : '.') + ' It checks that each place holds something, not what it is.'));
  if (!off && its.length) {
    const map = mk('div', 'r91-map'), say = [];
    map.setAttribute('role', 'img');
    its.forEach((x) => { const cell = mk('div', 'r91-cell' + (x.state === 'warn' ? ' miss' : x.state === 'wait' ? ' unsure' : '') + (/^b/.test(x.id) ? ' wide' : ''));
      const name = nameOf(x.id, k) + (/^b/.test(x.id) && list ? ', beside' : ''), w = x.state === 'ok' ? '\u2713 Seen' : x.state === 'warn' ? '\u25c6 Looks empty' : '? Not sure';
      cell.append(mk('span', 'r91-n', /^b/.test(x.id) ? 'B' + x.id.slice(1) : x.id.slice(1)), mk('b', '', name), mk('em', '', w)); map.append(cell); say.push(name + ': ' + w.slice(2).toLowerCase()); });
    map.setAttribute('aria-label', 'The box from above: ' + say.join(', '));
    cd.append(map);
  }
  const first = wait[0] || miss[0];
  if (first && !h.answered) {
    const done = (w) => () => { h.answered = w; };
    cd.append(wait.length ? acts(btn('It\u2019s there', 'primary', () => answer('tiffin', first.id, 'there', done('there'))), btn('It\u2019s missing', '', () => answer('tiffin', first.id, 'missing', done('missing'))))
      : acts(btn('Confirm', 'primary', () => answer('tiffin', first.id, 'missing', done('missing')), 'Confirm: ' + nameOf(first.id, k).toLowerCase() + ' is missing'), btn('It\u2019s there', '', () => answer('tiffin', first.id, 'there', done('there')))),
    mk('p', 'sfine', wait.length ? 'Asked because I wasn\u2019t sure: your answer is kept with this check.' : 'Confirm keeps \u201c' + miss.length + ' missing\u201d. It\u2019s there keeps your answer instead.'));
  } else if (h.answered) cd.append(mk('p', 'sfine', W.kept));
  return cd;
}
function latchCard(c, h) {
  const its = items(h.view).filter((x) => /^k/.test(x.id)), [status, word] = latchRow(h), four = its.length === 4;
  const open = its.filter((x) => x.state === 'warn'), wait = its.filter((x) => x.state === 'wait');
  const cd = card('r91-latch', 'Lid clips', status, word, status === 'amber' ? 'r8-warn' : '', wait.length ? 'alert' : '');
  const side = (x) => (four ? ', on the ' + SIDES[Number(x.id.slice(1))] : '');
  const lead = wait.length ? 'Please look at clip ' + wait[0].id.slice(1) + '.' : open.length ? (its.length - open.length) + ' of ' + its.length + ' clips latched. Clip ' + open[0].id.slice(1) + side(open[0]) + ', is open.' : 'All ' + its.length + ' clips latched.';
  cd.append(mk('p', 'r8-lead', lead), mk('p', 'sfine', 'Checked ' + hhmm(h.at) + (wait.length ? ': I can\u2019t tell; the others are as shown.' : ', when you put the closed box on its spot.')));
  const word2 = { ok: '\u2713 Shut', warn: '\u25c6 Open', wait: '? Not sure' }, cls = { ok: 'ok', warn: 'open', wait: 'unsure' };
  if (four) {
    const lid = mk('div', 'r91-lid'), box = mk('i', 'r91-lidbox');
    lid.setAttribute('role', 'img'); box.setAttribute('aria-hidden', 'true'); lid.append(box);
    its.forEach((x) => { const k = Number(x.id.slice(1)), s = mk('span', 'r91-clip c' + k + ' ' + cls[x.state]); s.append(mk('b', '', k + ' \u00b7 ' + SIDES[k]), mk('em', '', word2[x.state])); lid.append(s); });
    lid.setAttribute('aria-label', 'The lid from above: ' + its.map((x) => 'clip ' + x.id.slice(1) + ' ' + SIDES[Number(x.id.slice(1))] + ' ' + word2[x.state].slice(2).toLowerCase()).join(', '));
    cd.append(lid);
  } else cd.append(checks(its.map((x) => [x.state === 'ok' ? 'ok' : 'warn', x.state === 'ok' ? '\u2713' : '\u25c6', 'Clip ' + x.id.slice(1), '', word2[x.state].slice(2)])));
  const first = wait[0] || open[0];
  if (first && !h.answered) {
    const done = (w) => () => { h.answered = w; };
    cd.append(wait.length ? acts(btn('It\u2019s shut', 'primary', () => answer('latch', first.id, 'shut', done('shut')), 'Clip ' + first.id.slice(1) + ' is shut'), btn('It\u2019s open', '', () => answer('latch', first.id, 'open', done('open')), 'Clip ' + first.id.slice(1) + ' is open'))
      : acts(btn('Check again', 'primary', () => start('latch')), btn('It\u2019s shut', '', () => answer('latch', first.id, 'shut', done('shut')), 'Clip ' + first.id.slice(1) + ' is shut')));
    if (wait.length) cd.append(mk('p', 'sfine', 'Asked because I wasn\u2019t sure: I never guess a clip. Your answer is kept with this check.'));
  } else if (h.answered) cd.append(mk('p', 'sfine', W.kept));
  return cd;
}
function prepCard(c) {
  const p = prepOf(c), s = c.sess.prep, cd = card('r91-prep', 'Prep checklist', '', p.title || 'Your recipe');
  const big = mk('div', 'r8-big'), bar = mk('div', 'mbar'), fill = mk('i', '');
  big.append(mk('b', '', p.seen + ' of ' + p.total), mk('span', '', 'seen'));
  fill.style.width = (p.total ? Math.round(100 * p.seen / p.total) : 0) + '%';
  [['role', 'meter'], ['aria-valuemin', '0'], ['aria-valuemax', String(p.total)], ['aria-valuenow', String(p.seen)], ['aria-label', p.seen + ' of ' + p.total + ' ingredients seen']].forEach(([k, v]) => bar.setAttribute(k, v));
  bar.append(fill);
  cd.append(big, bar, ...more(c.view.prep && c.view.prep.view), checks(p.rows.map((r) => (r.seen ? ['ok', '\u2713', r.name, 'Bowl ' + r.spot, 'Seen'] : r.ticked ? ['ok', '\u2713', r.name, r.spot ? 'Bowl ' + r.spot : 'No bowl: you ticked it', 'You ticked']
    : ['warn', '\u25c6', r.name, r.spot ? 'Bowl ' + r.spot + ' is still empty' : 'No bowl: tick it when it\u2019s ready', 'Not yet']))));
  const mins = s ? Math.max(0, Math.round((nowS() - s.started) / 60)) : 0, next = p.rows.find((r) => !r.seen && !r.ticked);
  cd.append(tiles([[String(p.rows.filter((r) => r.seen).length), 'Seen'], [String(p.rows.filter((r) => r.ticked && !r.seen).length), 'You ticked'], [mins + ' min', 'So far']]));
  cd.append(acts(next ? btn('Tick ' + next.name.toLowerCase(), '', () => answer('prep', next.spot ? 's' + next.spot : 'i' + (next.i + 1), 'there', () => S.ticks.add(next.i))) : null,
    btn('Done', 'primary', () => stopUse('prep'))), mk('p', 'sfine', 'Your ticks always win. The minutes it took are kept.'));
  return cd;
}
function chart(points, since) {
  const Wd = 360, H = 150, L = 34, Rr = 10, T = 10, B = 24, end = Math.max(nowS(), ...points.map((p) => p.t)), span = Math.max(600, end - since);
  const max = Math.max(50, Math.ceil(Math.max(...points.map((p) => p.n), 0) / 25) * 25);
  const x = (t) => L + (Wd - L - Rr) * (t - since) / span, y = (v) => T + (H - T - B) * (1 - v / max);
  const s = document.createElementNS(NS, 'svg'), add = (tag, attrs, text) => { const e = document.createElementNS(NS, tag); Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, String(v))); if (text) e.textContent = text; s.append(e); return e; };
  s.setAttribute('viewBox', '0 0 ' + Wd + ' ' + H); s.setAttribute('class', 'r8-bp-chart r91-chart'); s.setAttribute('role', 'img');
  [0, max / 2, max].forEach((v) => { add('line', { class: 'r8-bp-grid', x1: L, x2: Wd - Rr, y1: y(v).toFixed(1), y2: y(v).toFixed(1) }); add('text', { x: L - 6, y: (y(v) + 3.5).toFixed(1), 'text-anchor': 'end' }, v + ' %'); });
  for (let i = 0; i <= 5; i += 1) { const t = since + span * i / 5; add('text', { x: x(t).toFixed(1), y: H - 6, 'text-anchor': 'middle' }, hhmm(t)); }
  const pts = points.map((p) => x(p.t).toFixed(1) + ',' + y(p.n).toFixed(1)).join(' '), last = points[points.length - 1];
  add('polyline', { class: 'r8-bp-line top', points: pts });
  add('circle', { class: 'r8-bp-dot top', cx: x(last.t).toFixed(1), cy: y(last.n).toFixed(1), r: 4 });
  s.setAttribute('aria-label', 'The batter\u2019s rise since ' + hhmm(since) + ': ' + signed(points[0].n) + ' % to ' + signed(last.n) + ' %');
  return s;
}
function batterCard(c) {
  const s = c.sess.batter, v = c.view.batter && c.view.batter.view, b = bigs(v), since = s ? s.started : (S.rise && S.rise[0] ? S.rise[0].t : nowS());
  const rise = b[0] ? b[0].n : (S.rise && S.rise.length ? S.rise[S.rise.length - 1].n : 0), bub = b.find((w) => w.word.includes('bubble')), hr = b.find((w) => w.word.includes('hour'));
  const aim = targetOf(s && s.target), line = reachedLine(aim), got = holds(v, line);
  const cd = card('r91-batter', 'Batter rise', s ? 'ok' : '', s ? (got ? (aim === 100 ? 'Doubled' : 'Target reached') : 'Rising') : 'Ended');
  const big = mk('div', 'r8-big'); big.append(mk('b', '', signed(rise) + ' %'), mk('span', '', 'since ' + hhmm(since)));
  cd.append(big, mk('p', 'sfine', 'Of the jar\u2019s marked height.' + (hr ? ' About ' + Math.round(hr.n) + ' % an hour now.' : '') + (got ? ' ' + line : aim === 100 ? ' I\u2019ll say when it has doubled.' : ' I\u2019ll say when it is up ' + aim + ' %.')), ...more(v));
  const pts = (S.rise || []).filter((p) => p.t >= since - 60).sort((a, z) => a.t - z.t);
  cd.append(mk('h4', 'r8-sub-h', 'The rise so far'));
  if (pts.length >= 2) {
    const key = mk('ul', 'r8-bp-key'), li = mk('li', ''), sw = mk('i', 'r8-bp-sw'), every = mk('details', 'r8-bp-every');
    sw.setAttribute('aria-hidden', 'true'); li.append(sw, document.createTextNode('Rise (checked every 5 min)')); key.append(li);
    every.append(mk('summary', '', 'Every reading'), checks(pts.slice(-48).map((p) => ['ok', '', hhmm(p.t), '', signed(p.n) + ' %'])));
    cd.append(chart(pts, since), key, every);
  } else cd.append(mk('p', 'sfine', 'The trend shows after two checks.'));
  cd.append(tiles([[signed(rise) + ' %', 'Rise'], [bub ? String(Math.round(bub.n)) : '\u2014', 'Bubbles'], [hr ? Math.round(hr.n) + ' %' : '\u2014', 'An hour now']]),
    mk('p', 'sfine', 'The same checks always give the same trend.'), acts(s ? btn('Stop', '', () => stopUse('batter'), 'Stop Batter rise') : null));
  return cd;
}
function boilCard(c) {
  const s = c.sess['boil-over'], a = c.alarm || {}, v = c.view['boil-over'] && c.view['boil-over'].view, warn = a.banner && !a.banner.over;
  if (warn) {
    const cd = card('r91-boil', 'Boil-over watch', 'red', 'Warning'), box = mk('div', 'bnote bad r8-bp-steps r91-urgent');
    box.setAttribute('role', 'alert'); box.append(mk('h4', '', 'Boil-over warning \u00b7 ' + hhmm(S.alarmAt)), mk('p', '', BOIL_OVER));
    cd.append(box, tiles([[hhmm(S.alarmAt), 'Warned'], [String(a.count), a.count === 1 ? 'Warning' : 'Warnings'], [Math.round((nowS() - s.started) / 60) + ' min', 'Watching']]),
      acts(btn('Dismiss', 'primary', dismiss), btn(NOT_BOILING, '', notBoiling)), extra());
    return cd;
  }
  const lost = a.lost, lid = holds(v, LID_ON), cd = card('r91-boil', 'Boil-over watch', lost ? 'red' : lid ? '' : 'ok', lost ? 'Can\u2019t see' : lid ? 'Lid on' : 'Calm');
  if (lost) { const box = mk('div', 'bnote bad r8-bp-steps r91-urgent'); box.setAttribute('role', 'alert'); box.append(mk('h4', '', 'No view of the pot'), mk('p', '', LOST_POT)); cd.append(box); }
  else cd.append(mk('p', 'r8-lead', lid ? LID_ON : 'Calm. Watching pot ' + s.slot + ' until ' + hhmm(s.until) + '.'), ...more(v));
  cd.append(mk('p', 'sfine', 'A warning is said aloud even with Voice off, and sent to your phone. Keep this screen open while the pot is on.'),
    acts(btn('Keep watching \u00b7 1 hour more', '', () => start('boil-over')), btn('Stop', '', () => stopUse('boil-over'), 'Stop Boil-over watch')), extra());
  return cd;
}
function stepsCard(c) {
  const r = c.cook, list = arr(r && r.steps), n = list.length, i = Math.min(S.step, Math.max(0, n - 1));
  const tag = arr(S.doc && S.doc.tags).find((t) => r && t.recipe === r.id), visual = visualFor(c.cam, tag);
  const cd = card('r91-steps', 'Cooking steps', '', visual ? 'Watching' : 'Voice-guided');
  if (!visual) { const p = mk('p', 'bnote r91-voice'); p.append(icon('mic'), mk('span', '', VOICE_GUIDED)); cd.append(p); }
  const st = mk('p', 'r91-step'); st.append(mk('b', '', 'Step ' + (i + 1) + ' of ' + n), document.createTextNode(' '), mk('span', '', '\u00b7 say ' + NEXT));
  const ctl = mk('div', 'r91-ctl'), back = btn('Back', '', () => move(-1), 'Back a step'), next = btn('Next', 'primary', () => move(1), 'Next step');
  back.prepend(icon('back')); next.append(icon('next')); ctl.append(back, next);
  const rep = btn('Repeat the step', '', () => sayStep()); rep.prepend(icon('speak'));
  const ol = mk('ol', 'r9-steps');
  list.forEach((t, k) => { const li = mk('li', k < i ? 'done' : k === i ? 'r91-now' : ''), ev = tag && tag.events[k] && EVENT_WORDS[tag.events[k]];
    if (k === i) li.setAttribute('aria-current', 'step');
    li.append(mk('b', '', txt(t, 200))); const sm = k < i ? 'Done' : k === i ? 'Now' : visual && ev ? 'Watches for ' + ev : ''; if (sm) li.append(mk('small', '', sm)); ol.append(li); });
  cd.append(st, mk('p', 'r9-say', txt(list[i], 200)), ...more(c.view['cook-steps'] && c.view['cook-steps'].view), ctl, acts(rep), mk('h4', 'r8-sub-h', (r ? txt(r.title, 60) : 'Your recipe') + ' \u00b7 ' + n + (n === 1 ? ' step' : ' steps')), ol,
    mk('p', 'sfine', 'Boil-over watch runs with it, on the same pot. Steps are said aloud with Voice on; the boil-over warning even with Voice off.'));
  return cd;
}
function paintFound(c) {
  const el = S.el, want = [];
  if (S.held.tiffin) want.push(['tiffin', () => tiffinCard(c, S.held.tiffin), S.held.tiffin]);
  if (S.held.latch) want.push(['latch', () => latchCard(c, S.held.latch), S.held.latch]);
  if (c.sess.prep) want.push(['prep', () => prepCard(c), [c.view.prep, [...S.ticks], c.recipe && c.recipe.id, Math.floor(nowS() / 60)]]);
  if (c.sess.batter || (S.rise && S.rise.length && c.tally.batter)) want.push(['batter', () => batterCard(c), [c.view.batter, (S.rise || []).length, !!c.sess.batter]]);
  if (c.sess['boil-over']) want.push(['boil-over', () => boilCard(c), [c.view['boil-over'] && c.view['boil-over'].view, c.alarm, Math.floor(nowS() / 60)]]);
  if (c.sess['cook-steps']) want.push(['cook-steps', () => stepsCard(c), [S.step, c.cook && c.cook.id, c.cam && c.cam.visual, arr(S.doc.tags).length]]);
  if (c.alarm && c.alarm.banner && !c.alarm.banner.over) { const k = want.findIndex((w) => w[0] === 'boil-over'); if (k > 0) want.unshift(want.splice(k, 1)[0]); }
  el.found.hidden = !want.length;
  const keep = [];
  want.forEach(([id, make, sig]) => {
    const key = JSON.stringify(sig);
    let node = el.cards[id];
    if (!node || S.sigs[id] !== key) {
      const had = node && node.contains(document.activeElement) ? document.activeElement.textContent : null;
      const fresh = make();
      if (node) node.replaceWith(fresh);
      node = el.cards[id] = fresh; S.sigs[id] = key;
      if (had) { const again = [...fresh.querySelectorAll('button')].find((b) => b.textContent === had); if (again) again.focus(); }
    }
    keep.push(node);
  });
  Object.keys(el.cards).forEach((id) => { if (!keep.includes(el.cards[id])) { el.cards[id].remove(); delete el.cards[id]; delete S.sigs[id]; } });
  keep.forEach((node, i) => { const at = el.found.children[i + 1]; if (at !== node) el.found.insertBefore(node, at || null); });
}

// ---- the banner, the guard's tick, the screen wake lock -------------------------------------------------------------------
function banner(show) {
  if (!show) { if (S.el && S.el.alarm && !S.el.alarm.hidden) { S.el.alarm.hidden = true; fx(false); } return; }
  if (!S.el.alarm) {
    const a = mk('section', 'r91-alarm'), ic = mk('div', 'r91-al-icon'), t = mk('div', 'r91-al-txt'), h = mk('h2', 'r91-al-h', ''), aloud = mk('p', 'r91-al-aloud'), act = mk('div', 'r91-al-act'), ex = mk('p', 'r91-al-extra');
    a.setAttribute('role', 'alert'); h.id = 'r91-al-h'; a.setAttribute('aria-labelledby', h.id); ic.setAttribute('aria-hidden', 'true'); ic.append(icon('warn'));
    S.el.alarmAloud = mk('span', ''); aloud.append(icon('speak'), S.el.alarmAloud);
    t.append(h, mk('p', 'r91-al-said', '\u201c' + BOIL_OVER + '\u201d'), aloud);
    const d = btn('Dismiss', 'primary', dismiss); d.id = 'r91-dismiss';
    act.append(d, btn(NOT_BOILING, '', notBoiling)); ex.append(mk('b', '', EXTRA), document.createTextNode(' ' + W.never));
    a.append(ic, t, act, ex); document.body.append(a);
    S.el.alarm = a; S.el.alarmH = h;
  }
  const pot = (running().find((s) => s.use === 'boil-over') || {}).slot;
  S.el.alarmH.textContent = 'Boil-over warning \u00b7 ' + hhmm(S.alarmAt);
  S.el.alarmAloud.textContent = (phone() ? W.aloudPhone : W.aloud) + (pot ? ' \u00b7 pot ' + pot + '.' : '.');
  if (S.el.alarm.hidden) { S.el.alarm.hidden = false; fx(true); }
}
function fx(on) { const F = WIN && WIN.JarvisFX; if (!F || typeof F.setAlert !== 'function') return; if (on) { S.fxWas = !!(F.state && F.state().alert); F.setAlert(true); } else F.setAlert(S.fxWas); }
function dismiss() { if (S.guard) S.alarm = S.guard.dismiss(); banner(false); paint(); }
async function notBoiling() { dismiss(); await write(R + '/dismiss', 'POST', { use: 'boil-over' }, 'Kept: not boiling over.'); }
function boilOf() { const s = running().find((x) => x.use === 'boil-over'), v = S.views.get('boil-over');
  return { running: !!s, at: v ? v.at : null, urgent: !!(s && v && holds(v.view, BOIL_OVER)) }; }
function tick() {
  if (!S.el) return;
  const before = S.alarm && S.alarm.banner;
  S.alarm = S.guard.step(nowS(), boilOf());
  if (S.alarm.banner && (!before || before.n !== S.alarm.banner.n)) S.alarmAt = (S.views.get('boil-over') || {}).at || nowS();
  banner(!!S.alarm.banner);
  awake(!!running().find((x) => x.use === 'boil-over' || x.use === 'cook-steps'));
  paintRows(ctx());
  const key = JSON.stringify(S.alarm);
  if (key !== S.lastAlarm) { S.lastAlarm = key; paint(); }
}
function awake(want) {
  const wl = typeof navigator !== 'undefined' && navigator.wakeLock;
  if (!want || !S.el) { if (S.wake) { S.wake.release().catch(() => {}); S.wake = null; } return; }
  if (!wl || typeof wl.request !== 'function' || S.wake || S.waking || document.hidden) return;
  S.waking = true;
  wl.request('screen').then((w) => { S.waking = false; if (S.el) S.wake = w; else w.release().catch(() => {}); w.addEventListener('release', () => { if (S.wake === w) S.wake = null; }); }, () => { S.waking = false; });
}
function paint() {
  if (!S.el) return;
  const c = ctx(), changed = (id, sig) => { const k = JSON.stringify(sig); if (S.sigs[id] === k) return false; S.sigs[id] = k; return true; };
  if (changed('_cam', [c.cam, S.off, !!S.doc, running().length, Math.floor(nowS() / 60)])) paintCamera(c);
  if (changed('_set', c.sets)) paintSetups(c);
  paintRows(c); paintFound(c);
}
function style() { if (document.querySelector('link[href="' + CSS + '"]')) return; const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = CSS; document.head.append(l); }
function mount(host, K) {
  if (S.el && S.host === host && host && host.contains(S.el.note)) return; // already drawn here and running
  stop();
  if (!host || !K) return;
  style();
  S.K = K; S.host = host; S.guard = guard(speak); S.alarm = S.guard.state(); S.liveOff = false;
  build(host);
  if (!signedIn()) { note('Sign in to see the kitchen camera.'); return; }
  loadDoc(); loadExtras();
  S.timers = [setInterval(pollLive, POLL_MS), setInterval(tick, TICK_MS), setInterval(loadDoc, DOC_MS)];
}
function stop() {
  S.timers.forEach((t) => clearInterval(t)); S.timers = [];
  awake(false); banner(false); tellLooking(false);
  if (S.el && S.el.alarm) S.el.alarm.remove();
  S.el = null; S.views = new Map(); S.sigs = {}; S.rise = []; S.pendingCheck = 0; S.lastAlarm = ''; // numbers only, dropped with the screen
}
export { CSS, NOT_BUILT, LAPTOP_WORDS, USES, NAMES, TARGETS, startArgs, guard, shown, nameOf, rowOf, items, speak, setVoice, stepAfter, visualFor, recipeOf, ofThisSession, tellLooking, mount, stop };
