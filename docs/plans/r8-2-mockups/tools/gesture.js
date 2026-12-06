// docs/plans/r8-2-mockups/tools/gesture.js -- the R8.2 gesture screens' pieces for the three mockup pages, drawn with
// the console's own classes (the Camera panel's .hp-sec, .hp-h, .hp-row, .bopt/.btxt/.bsw, .r8-promise, .seg.two,
// label.hp-field, .tiles, .bnote, .btn.sact, the status pill .status and the "Camera on" chip; the Kitchen camera's
// Cooking steps card .vt-card.r8-card, .r91-step, .r9-say, .r9-steps; the Book player's .bk-* from book-read.css) and
// tools/r82-common.css. It follows the R8.2 plan (docs/plans/r8-2-gesture-control.md v8.2.1 on r8-2-plan): Gestures in
// Camera -> Cameras, off by default and on per device (D6), the eight gestures and the two-step wake (D3, D4), the
// chip's words (section 6.2), counts only on this device (D10), Hold time and Swap left and right (D11), the Book's
// Gestures button (D14). Fixed example data for Mon 7 Dec 2026, 19:40 IST, an evening at home. Mockups only: nothing
// here is product code. Needs tools/deck.js (window.R9) and tools/hands.js (window.R82H).
(function () {
  'use strict';
  const { icon, promise, btn, sw, esc } = window.R9;
  const H = window.R82H;

  const GESTURES = [
    ['wake', 'Wake', 'Open hand, hold still, then a fist', 'Listens for 8 s'],
    ['stop', 'Stop', 'Open hand, half a second', 'JARVIS stops talking; no wake needed'],
    ['yes', 'Yes', 'Thumb up', 'Answers JARVIS’s own question'],
    ['no', 'No', 'Thumb down', 'Answers it no'],
    ['next', 'Next', 'Swipe your hand left', 'Next step or page'],
    ['back', 'Back', 'Swipe your hand right', 'The step or page before'],
    ['up', 'Louder', 'Point up', 'JARVIS’s voice, one step'],
    ['down', 'Softer', 'Point down', 'One step softer'],
  ];
  const NEVER = 'A gesture never approves, pays, sends or deletes anything.';
  const seg = (name, opts, sel) => `<div class="seg two" role="radiogroup" aria-label="${name}">` + opts.map((o, i) =>
    `<input class="opt-in" type="radio" name="r82-${name.replace(/\W+/g, '')}" id="r82-${name.replace(/\W+/g, '')}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r82-${name.replace(/\W+/g, '')}-${i}">${o}</label>`).join('') + '</div>';
  const acts = (...b) => `<div class="sacts">${b.join('')}</div>`;
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;

  // ---- screen 1: Camera -> Cameras -> Gestures ------------------------------------------------------------------------
  /** The Camera panel's own "This device" section (console-camera-panel.js), above the Gestures card. */
  const thisDevice = () => '<section class="hp-sec"><h3 class="hp-h">This device</h3><div class="hp-row"><div class="hp-txt"><b>This device’s camera</b>' +
    '<small>Allowed. It starts only when you tap Start the camera, and stops when you leave.</small></div><div class="hp-acts">' + btn('Switch off') + '</div></div>' +
    '<label class="hp-field"><span class="snote">Camera to use</span><select class="minput"><option>Front camera</option></select></label></section>';
  function gestureList() {
    return '<ul class="r82-gx" aria-label="The eight gestures">' + GESTURES.map(([id, name, how, does]) =>
      `<li><span class="r82-gi">${H.glyph(id)}</span><span class="r82-gt"><b>${name}</b><small>${how}</small><small class="r82-does">${does}</small></span></li>`).join('') + '</ul>';
  }
  function gesturesCard(state) {
    const on = state !== 'off';
    const head = '<section class="hp-sec r8-add r82-sec" id="r82-gest"><h3 class="hp-h">Gestures</h3>' +
      promise('Off by default.', 'JARVIS looks only while Gesture mode is on, and only on this device. Pictures and hand points stay on this device and are never kept. Only counts are kept, in this browser.') +
      `<div class="bopt r82-switch"><div class="btxt"><span class="bl">Gestures on this device</span><small>${on ? 'On. Start gesture mode when you want to use them.' : 'Control JARVIS with your hand, in front of this camera. Uses the hand model JARVIS already has: ₹0.'}</small></div>${sw(on, 'Gestures on this device')}</div>`;
    if (!on) {
      return head + gestureList() + `<p class="bnote r82-never">${icon('check', 1.8)}<span>${NEVER}</span></p></section>`;
    }
    if (state === 'practice' || state === 'practice-none') return head + practice(state === 'practice') + '</section>';
    const start = acts(btn('Start gesture mode', 'primary'), btn('Practice')) +
      '<p class="sfine">The camera starts only from your tap. Gesture mode stops when you leave this page, say “Jarvis, cameras off” or show no hand for 10 minutes.</p>';
    const settings = '<h4 class="r8-sub-h" id="r82-set">Settings on this device</h4>' +
      `<div class="r82-field"><span class="snote">Hold time</span>${seg('Hold time', ['Normal', 'Longer'], 0)}<small class="sfine">Longer gives a slower or shakier hand more time: 1 second instead of 0.6.</small></div>` +
      `<div class="bopt"><div class="btxt"><span class="bl">Swap left and right</span><small>Off: move your hand to the left for Next, as on a phone’s screen.</small></div>${sw(false, 'Swap left and right')}</div>` +
      '<p class="sfine">Louder and softer change JARVIS’s voice only, not your device’s. The same choice is in Voice, On this device, Volume.</p>';
    const counts = '<h4 class="r8-sub-h" id="r82-counts">Today on this device</h4>' + tiles([['14', 'Worked'], ['3', 'Not now'], ['1', 'That was wrong']]) +
      '<p class="sfine">Counts only, by day, kept 30 days in this browser. Never a picture, a hand point or what a gesture did. Nothing is sent.</p>' + acts(btn('Clear'));
    return head + start + '<h4 class="r8-sub-h">The eight gestures</h4>' + gestureList() + settings + counts +
      `<p class="bnote r82-never">${icon('check', 1.8)}<span>${NEVER}</span></p></section>`;
  }
  function practice(seen) {
    const stage = `<div class="r82-prac" role="img" aria-label="${seen ? 'Practice: the hand points JARVIS sees, drawn as lines' : 'Practice: no hand seen'}">` +
      (seen ? H.skeleton('yes') : '') + `<span class="r82-prac-tag">${seen ? 'Thumb up' : 'No hand seen'}</span></div>`;
    const words = seen
      ? `<p class="r82-saw"><span class="r82-gi">${H.glyph('yes')}</span><span><b>Yes · thumb up</b><small>Seen for 0.6 s: this would answer a question. In Practice nothing happens.</small></span></p>`
      : '<p class="r82-saw none"><span><b>No hand seen.</b><small>Come closer, about an arm’s length from the camera.</small></span></p>';
    return '<p class="bnote r82-prac-note"><b>Practice: nothing happens, JARVIS only shows what it sees.</b></p>' + stage + words +
      acts(btn('Stop practice', 'primary')) + '<p class="sfine">The lines are drawn from the hand’s 21 points on this device and never kept.</p>';
  }

  // ---- screen 2: the gesture chip over the console --------------------------------------------------------------------
  // [pill class, pill words, the caption (or ''), ring: 0..1 or -1, a "That was wrong" link]
  const CHIP = {
    ready: ['status', 'Gestures · Ready', 'Show an open hand to wake gestures', -1, false],
    waking: ['status', 'Gestures · Hold still', 'Hold still…', 0.65, false],
    fist: ['status', 'Gestures · Now a fist', 'Now make a fist', 1, false],
    listening: ['status', 'Gestures · Listening', 'Listening for a gesture · 6 s', -1, false],
    stop: ['status', 'Gestures · Stop ✓', 'JARVIS stopped talking.', -1, true],
    next: ['status', 'Gestures · Next ✓', 'Next step.', -1, true],
    notnow: ['status', 'Gestures · Not now', 'Nothing to say yes to now.', -1, false],
    typing: ['status', 'Gestures · Paused', 'Paused while you type', -1, false],
    stopped: ['status alert', 'Gestures stopped', 'Gestures stopped: cameras off.', -1, false],
    pause: ['status', 'Gestures · Pause ✓', 'The narration is paused.', -1, true],
    bookready: ['status', 'Gestures · Listening', 'Open hand: pause. Swipe left: next page. Swipe right: back.', -1, false],
  };
  const RING = (k) => `<svg class="r82-ring" viewBox="0 0 24 24" aria-hidden="true"><circle class="t" cx="12" cy="12" r="10"/>` +
    (k > 0 ? `<circle class="f" cx="12" cy="12" r="10" stroke-dasharray="${(62.83 * k).toFixed(2)} 62.83" transform="rotate(-90 12 12)"/>` : '') + '</svg>';
  /** The gesture chip under "Camera on": the pill (a button: Stop) and its one-line caption (aria-live polite). */
  function gestChip(state, opts) {
    const c = CHIP[state] || CHIP.ready, o = opts || {};
    const glyph = state === 'fist' ? H.glyph('fist') : state === 'stopped' ? '' : H.glyph(state === 'next' ? 'next' : 'stop');
    const lead = c[3] >= 0 ? `<span class="r82-ico">${RING(c[3])}${glyph}</span>` : (glyph ? `<span class="r82-ico">${glyph}</span>` : '<i aria-hidden="true"></i>');
    const stopWord = state === 'stopped' ? '' : ' · Stop';
    const pill = `<button class="${c[0]} r82-chip" type="button" aria-label="${esc(c[1])}.${stopWord ? ' Stop gesture mode' : ''}">${lead}<span>${esc(c[1])}${stopWord}</span></button>`;
    const cap = c[2] ? `<p class="r82-cap" role="status" aria-live="polite"><span>${esc(c[2])}</span>${c[4] ? '<a href="#" class="r82-wrong">That was wrong</a>' : ''}</p>` : '';
    return `<div class="r82-gest${o.alone ? ' alone' : ''}${o.book ? ' book' : ''}">${pill}${cap}</div>`;
  }

  /** Chat while JARVIS answers (a spoken reply), or after a stop. */
  function conversation(state) {
    const rows = [['user', 'What’s on my calendar tomorrow?', '19:39'],
      ['jarvis', 'Tomorrow, Sir: the team stand-up at 9:30, a site visit at 2, and the dentist at 6. Shall I set a reminder an hour before the visit…', state === 'stop' ? 'Stopped by a gesture · 19:40' : 'Speaking · 19:40']];
    if (state === 'notnow') rows.push(['sys', 'Nothing to answer yes to: no question is open.']);
    return window.R9.thread(rows);
  }

  // the Kitchen camera's Cooking steps (R9.1's card, as built in console-coach-kitchen-camera.js:stepsCard)
  const STEP_LIST = [
    ['Heat the oil; add mustard seeds', 'Done 19:31', 'done'],
    ['Add onion, green chillies, ginger and curry leaves; fry 2 minutes', 'Done 19:35', 'done'],
    ['Add the carrot and beans; cook 3 minutes', 'Done 19:40', 'done'],
    ['Add 2 cups of water and salt; bring it to a boil', 'Now', 'now'],
    ['Pour in the rava slowly, stirring', '', ''],
    ['Cover; rest 2 minutes off the heat', '', ''],
  ];
  const card = (id, title, chipHtml, body) => `<section class="vt-card r8-card" id="${id}" aria-labelledby="${id}-h"><div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const steps = (list) => `<ol class="r9-steps">${list.map(([t, s, st]) => `<li class="${st === 'done' ? 'done' : st === 'now' ? 'r91-now' : ''}"${st === 'now' ? ' aria-current="step"' : ''}><b>${t}</b>${s ? `<small>${s}</small>` : ''}</li>`).join('')}</ol>`;
  function cookingSteps() {
    return '<div class="r9-kit kitchen-pane r91-kit"><section class="hp-sec r8-add r91-found"><h3 class="hp-h">What they found</h3>' +
      card('r91-steps', 'Cooking steps', '<span class="vt-chip">Voice-guided</span>',
        `<p class="r91-step"><b>Step 4 of 6</b> <span>· say “Jarvis, next” or swipe left</span></p><p class="r9-say">Add 2 cups of water and salt. Bring it to a boil.</p>` +
        `<div class="r91-ctl">${btn(icon('back') + 'Back')}${btn('Next' + icon('next'), 'primary')}</div>` + acts(btn(icon('speak') + 'Repeat the step')) +
        `<h4 class="r8-sub-h">Vegetable upma · 6 steps</h4>${steps(STEP_LIST)}`) + '</section></div>';
  }

  // ---- screen 3: the Book's chapter player (console-book-chapter-view.js's markup) --------------------------------------
  const BI = {
    prevp: '<path d="M5 4v12M15 4l-7 6 7 6"/>', prev: '<path d="m12.5 4-6 6 6 6"/>', next: '<path d="m7.5 4 6 6-6 6"/>', nextp: '<path d="M15 4v12M5 4l7 6-7 6"/>',
  };
  const bsvg = (d) => `<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const PLAY = '<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M6 4.2v11.6L15.5 10z"/></svg>';
  const PAUSE = '<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><rect x="5" y="4" width="3.4" height="12" rx="1"/><rect x="11.6" y="4" width="3.4" height="12" rx="1"/></svg>';
  const CLOSE = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="m5 5 10 10M15 5 5 15"/></svg>';
  const MENU = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3.5 6h13M3.5 10h13M3.5 14h13"/></svg>';
  const SEARCH = '<svg class="ic" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="9" r="5.5"/><path d="m13.2 13.2 3.8 3.8"/></svg>';
  /** A simple drawn stage (the flowchart the player draws: boxes and arrows, the one being told lit). */
  function flow() {
    const box = (x, y, w, t, cls) => `<g class="${cls || ''}"><rect x="${x}" y="${y}" width="${w}" height="34" rx="6"/><text x="${x + w / 2}" y="${y + 22}">${t}</text></g>`;
    return '<svg class="r82-flow" viewBox="0 0 520 300" role="img" aria-label="The chapter’s flowchart: the gesture’s way from the camera to a command">' +
      '<defs><marker id="r82a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="currentColor"/></marker></defs>' +
      '<g class="ln"><path d="M150 52h60" marker-end="url(#r82a)"/><path d="M330 52h40" marker-end="url(#r82a)"/><path d="M430 70v60" marker-end="url(#r82a)"/><path d="M370 150h-40" marker-end="url(#r82a)"/><path d="M210 150h-60" marker-end="url(#r82a)"/><path d="M90 170v50" marker-end="url(#r82a)"/></g>' +
      box(30, 35, 120, 'Your hand', 'done') + box(210, 35, 120, 'Hand points', 'done') + box(370, 35, 120, 'Shape or swipe', 'done') +
      box(370, 133, 120, 'The wake', 'now') + box(210, 133, 120, 'Closed list') + box(30, 133, 120, 'Command') + box(30, 222, 120, 'Chip and tone') + '</svg>';
  }
  function bookPlayer(state, phone) {
    const gOn = state !== 'button';
    const top = `<header class="bk-top">${phone ? `<button class="bk-btn icon" type="button" aria-label="Contents">${MENU}</button>` : ''}<div class="bk-brand"><span class="bk-word">JARVIS</span>${phone ? '' : '<span class="k bk-sub">Build book</span>'}</div>` +
      (phone ? '<span class="r82-fill"></span>' : `<div class="bk-search">${SEARCH}<input type="search" aria-label="Search the book" placeholder="Search the book"><span class="bk-kbd" aria-hidden="true">/</span></div>`) +
      `<div class="bk-tright">${phone ? '' : '<span class="bk-chip">R8.2 · v8.2.0</span><button class="bk-btn" type="button">Short tour</button>'}<button class="bk-btn icon" type="button" aria-label="Close the book">${CLOSE}</button></div></header>`;
    const said = state === 'paused' ? 'Paused · line 6 of 14' : 'How it works · line 6 of 14';
    const side = `<aside class="bk-side" aria-label="This chapter"><span class="k lp">Chapter · narrated</span><span class="k ph">Gestures chapter · page 2 of 4</span><h2 id="brPTitle">Gesture control</h2>` +
      `<p class="sub lp">4 pages · about 7 minutes · your browser’s voice, ₹0</p><p class="sub ph">${said}</p>` +
      '<ol class="bk-steps lp"><li class="done"><button class="step" type="button"><span class="no">1</span><span class="tt"><b>Gesture control</b><small>2 min</small></span></button></li>' +
      `<li class="now"><button class="step" type="button"><span class="no">2</span><span class="tt"><b>How a gesture is read</b><small>${said}</small></span></button></li>` +
      '<li><button class="step" type="button"><span class="no">3</span><span class="tt"><b>The closed list</b><small>2 min</small></span></button></li>' +
      '<li><button class="step" type="button"><span class="no">4</span><span class="tt"><b>Gestures card</b><small>1 min</small></span></button></li></ol></aside>';
    const cap = '<div class="bk-cap"><p aria-live="polite"><span class="w on">Before any command, JARVIS waits for the wake:</span> <span class="w">an open hand held still, then a fist.</span></p></div>';
    const playBtn = state === 'paused' ? `<button class="play" type="button" aria-label="Play (Space)">${PLAY}</button>` : `<button class="play" type="button" aria-label="Pause (Space)">${PAUSE}</button>`;
    const gBtn = `<button class="bk-btn r82-bkg" type="button" aria-pressed="${gOn}" aria-label="Gestures (control the player with your hand)"><span class="r82-gi">${H.glyph('stop')}</span><span>Gestures</span></button>`;
    const ctl = '<nav class="bk-ctl" aria-label="Chapter controls">' +
      `<div class="grp"><button class="bk-btn icon lp" type="button" aria-label="Previous page (Page Up)">${bsvg(BI.prevp)}</button><button class="bk-btn icon" type="button" aria-label="Previous line (Left arrow)">${bsvg(BI.prev)}</button></div>` +
      `<div class="grp main">${playBtn}</div>` +
      `<div class="grp"><button class="bk-btn icon" type="button" aria-label="Next line (Right arrow)">${bsvg(BI.next)}</button><button class="bk-btn icon lp" type="button" aria-label="Next page (Page Down)">${bsvg(BI.nextp)}</button></div>` +
      '<div class="bk-prog" role="progressbar" aria-label="Chapter progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="38"><div class="bk-segs" aria-hidden="true"><i class="done"></i><i class="now" style="--p:40%"></i><i></i><i></i></div><div class="bk-time"><span>2:40 / 7:05</span><span>Page 2 of 4</span></div></div>' +
      `<div class="grp">${gBtn}<button class="bk-btn" type="button" aria-pressed="true" aria-label="Captions (C)">CC</button><button class="bk-btn" type="button" aria-pressed="true" aria-label="Sound (M)">Sound</button><button class="bk-btn lp" type="button" aria-label="Speed 1×">1×</button><button class="bk-btn" type="button" aria-label="Stop and go back to reading (Esc)"><span class="lp">Stop · read</span><span class="ph">Stop</span></button></div></nav>`;
    const player = `<section class="bk-player" id="brPlayer" aria-label="Chapter player"><div class="bk-stage" id="brPStage"><div class="r82-stage">${flow()}</div></div>${side}${cap}${ctl}</section>`;
    const chips = gOn ? '<button class="status alert cam-chip" type="button" aria-label="Camera on. Stop the camera"><i aria-hidden="true"></i>Camera on · Stop</button>' +
      gestChip(state === 'paused' ? 'pause' : 'bookready', { book: true }) : '';
    return `<div class="bk-app" id="bookRead" data-state="ready" data-mode="player">${top}<div class="bk-body" hidden></div>${player}</div>${chips}`;
  }

  window.R82 = Object.freeze({ thisDevice, gesturesCard, gestChip, conversation, cookingSteps, bookPlayer, GESTURES });
}());
