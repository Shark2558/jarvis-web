// docs/plans/r9-1-mockups/tools/kcam.js -- the R9.1 Kitchen camera's pieces for the four mockup pages, drawn with the
// console's own classes (the built R9 Kitchen pane's .r9-kit and console-kitchen.css; .hp-sec, .hp-row.r8-sess,
// .hp-row.r8-cam, .r8-health, .r8-progs, .vt-card.r8-card, .vt-chip, .tiles, .r8-big, .mbar, .r8-checks, .r9-steps,
// .vopt, .seg, .btn.sact, .bnote, .r8-promise, the BP card's urgent box .bnote.bad.r8-bp-steps and its chart
// .r8-bp-chart) and tools/r91-common.css. It follows the R9.1 plan (docs/plans/r9-1-kitchen-camera.md v9.1.1 on
// r9-1-plan): each coach its own session (Check or Start, Stop; D6), the set-ups marked on the home laptop's own page
// (D3), the tiffin lists in Helpers -> Kitchen, the boil-over warning spoken by the open screen and pushed to the phone
// (D7). Fixed example data for Wed 2 Dec 2026, 07:42 IST, a morning in his kitchen. Mockups only: nothing here is
// product code. Needs tools/deck.js (window.R9) and tools/pics.js (window.R9PIC).
(function () {
  'use strict';
  const { icon, promise, chip, btn } = window.R9;
  const PIC = window.R9PIC;
  const EXTRA = 'This is an extra warning only. It is not a fire or gas detector.';
  const SAID = 'Your pot may boil over. Check the stove.';
  const NEXT = '“Jarvis, next”';

  // ---- small builders ------------------------------------------------------------------------------------------
  const slug = (s) => s.replace(/\W+/g, '');
  const seg = (name, opts, sel, cls, id) => `<div class="seg${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''} role="radiogroup" aria-label="${name}">` +
    opts.map((o, i) => `<input class="opt-in" type="radio" name="r91-${slug(name)}" id="r91-${slug(name)}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r91-${slug(name)}-${i}">${o}</label>`).join('') + '</div>';
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;
  const big = (value, unit) => `<div class="r8-big"><b>${value}</b><span>${unit}</span></div>`;
  const card = (id, title, chipHtml, body, cls, role) => `<section class="vt-card r8-card${cls ? ' ' + cls : ''}" id="${id}" aria-labelledby="${id}-h"${role ? ` role="${role}"` : ''}>` +
    `<div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const checks = (rows) => `<ul class="r8-checks">${rows.map(([cls, mark, name, small, word]) => `<li class="${cls}"><span class="r8-mark" aria-hidden="true">${mark}</span>` +
    `<span>${name}${small ? `<small>${small}</small>` : ''}</span><em>${word}</em></li>`).join('')}</ul>`;
  const extra = () => `<p class="bnote r91-extra">${icon('warn', 1.8)}<b>${EXTRA}</b></p>`;
  const acts = (...b) => `<div class="sacts">${b.join('')}</div>`;
  const steps = (list, cls) => `<ol class="r9-steps${cls ? ' ' + cls : ''}">${list.map(([t, s, st]) => `<li class="${st === 'done' ? 'done' : st === 'now' ? 'r91-now' : ''}"${st === 'now' ? ' aria-current="step"' : ''}><b>${t}</b>${s ? `<small>${s}</small>` : ''}</li>`).join('')}</ol>`;

  /** The Kitchen pane's top: the built pane's root (.r9-kit) with R9.1's two-way choice, Kitchen camera first. */
  const pane = (inner) => `<div class="r9-kit kitchen-pane r91-kit">${seg('Kitchen', ['Kitchen camera', 'Photo coaches'], 0, 'two r91-seg', 'r91-seg')}${inner}</div>`;

  // ---- screen 1: the camera, its set-ups, the six coaches ---------------------------------------------------------------
  const camPromise = (where) => where === 'phone'
    ? promise('The kitchen camera’s pictures stay on the home laptop.', 'This phone gets only words and numbers: what each coach found, and when.')
    : promise('The kitchen camera’s pictures stay on the home laptop.', 'It looks only while a coach runs, only inside the spots you marked, and records nothing. Counts, times and scores are kept, sealed.');

  function cameraRow(live) {
    return `<div class="hp-row r8-cam"><div class="hp-txt"><b>Kitchen camera${live ? chip('ok', 'Camera on') : chip('', 'Not looking')}</b>` +
      '<span class="r8-sub">Through the home kit · Kitchen spot · kitchen coaches allowed</span>' +
      `<span class="r8-health"><i class="dot ok" aria-hidden="true"></i><span>${live ? 'Watching for 4 coaches · 2 frames a second' : 'Seen 07:20 · its stream is closed until a coach starts'}</span></span></div>` +
      `<div class="hp-acts">${btn('Switch off', '', ' aria-label="Switch off the kitchen camera"')}</div></div>`;
  }
  const setups = () => '<section class="hp-sec r8-add" id="r91-setups"><h3 class="hp-h">Set-ups on the home laptop</h3>' +
    '<ul class="r8-progs"><li><span>Tiffin box 1</span><em>4 compartments · 1 beside · 4 clips</em></li><li><span>Prep bowls</span><em>6 spots</em></li>' +
    '<li><span>Pot 1</span><em>its rim</em></li><li><span>Batter jar 1</span><em>3 marks</em></li></ul>' +
    '<p class="sfine">Marked on the home laptop’s own page, localhost:8098/kitchen. Its still never leaves the laptop; only these counts come here.</p></section>';
  const WHAT = {
    tiffin: 'Checks the packed tiffin against your packing list',
    latch: 'Says which of the lid’s clips is still open',
    prep: 'Ticks a recipe’s ingredients as their bowls fill',
    batter: 'The dosa or idli batter’s rise in its marked jar, overnight',
    'boil-over': 'Watches the marked pot’s rim for rising foam, and says so aloud',
    'cook-steps': 'A saved recipe’s steps, one at a time',
  };
  const NAMES = [['tiffin', 'Tiffin check'], ['latch', 'Lid clips'], ['prep', 'Prep checklist'], ['batter', 'Batter rise'], ['boil-over', 'Boil-over watch'], ['cook-steps', 'Cooking steps']];
  // [chip status, chip word, the one-line state, the button: Check | Start | Stop | '']
  const STATES = {
    none: Object.fromEntries(NAMES.map(([id]) => [id, ['', 'Waits', WHAT[id], '']])),
    ready: {
      tiffin: ['', 'Ready', 'Box 1 · your list “School tiffin”: 5 things', 'Check'],
      latch: ['', 'Ready', 'Box 1 · 4 clips marked', 'Check'],
      prep: ['', 'Ready', 'Pick a saved recipe; 6 prep bowls marked', 'Start'],
      batter: ['', 'Ready', 'Jar 1 · says when it has doubled · last +45 %, 28 Nov', 'Start'],
      'boil-over': ['', 'Ready', 'Pot 1’s rim marked · watches for up to 2 hours', 'Start'],
      'cook-steps': ['', 'Voice-guided', 'Runs with Boil-over watch on the same pot', 'Start'],
    },
    live: {
      tiffin: ['amber', 'Missing 1', 'Checked 07:31 · compartment 4, curd, looks empty', 'Check'],
      latch: ['amber', '3 of 4', 'Checked 07:33 · clip 2, on the right, is open', 'Check'],
      prep: ['ok', '5 of 7', 'Vegetable upma · running until 08:36', 'Stop'],
      batter: ['ok', '+38 %', 'Since 21:40 · a check every 5 minutes', 'Stop'],
      'boil-over': ['ok', 'Calm', 'Pot 1 · running until 09:28', 'Stop'],
      'cook-steps': ['ok', 'Step 3 of 6', 'Say ' + NEXT + ' when a step is done', 'Stop'],
    },
  };
  STATES.warn = Object.assign({}, STATES.live, { 'boil-over': ['red', 'Warning', '07:44 · foam near the rim · said aloud', 'Stop'] });
  STATES.unsure = Object.assign({}, STATES.live, { latch: ['amber', 'Please look', 'Checked 07:36 · not sure about clip 3', 'Check'] });
  function coaches(state) {
    const st = STATES[state];
    const rows = NAMES.map(([id, name]) => {
      const [cs, cw, line, act] = st[id];
      const b = act ? btn(act, act === 'Start' ? '' : act === 'Stop' ? '' : '', ` aria-label="${act} ${name}"`) : '';
      const row = `<div class="hp-row r8-sess r91-coach" id="r91-row-${id}"><div class="hp-txt"><b>${name}${chip(cs, cw)}</b><small>${line}</small></div>` +
        (b ? `<div class="hp-acts">${b}</div>` : '') + '</div>';
      return id === 'boil-over' ? row + extra() : row;
    }).join('');
    const foot = state === 'none' ? '<p class="sfine">Listed, never offered, until a kitchen camera is added: each waits for one.</p>'
      : '<p class="sfine">Each coach looks only in its own session: a check, or from Start until Stop or its end. “Jarvis, cameras off” ends them all at once.</p>';
    return `<section class="hp-sec r8-add r91-coaches" id="r91-coaches"><h3 class="hp-h">${state === 'none' ? 'Six coaches' : 'Coaches'}</h3>${rows}${foot}</section>`;
  }
  /** Camera -> Kitchen -> Kitchen camera. state: none | ready | live | unsure | warn; where: laptop | phone. */
  function kitchenCamera(state, where) {
    let top;
    if (state === 'none') {
      top = '<section class="hp-sec r8-add" id="r91-cam"><h3 class="hp-h">Kitchen camera</h3>' +
        '<div class="bnote r91-none"><p><b>No kitchen camera yet.</b> These coaches need a camera fixed over the counter, read on the home laptop (about ₹2,000, yours to buy).</p>' +
        '<ol class="r9-tips"><li>Check it in Camera, Cameras, Check a camera: it must pass with its internet blocked.</li>' +
        '<li>Add it, spot Kitchen, then tap Allow the kitchen coaches.</li><li>Mark your spots once on the home laptop, at localhost:8098/kitchen.</li></ol>' +
        acts(btn('Open Cameras', 'primary')) + '</div></section>';
    } else {
      top = `<section class="hp-sec r8-add" id="r91-cam"><h3 class="hp-h">Kitchen camera</h3>${cameraRow(state !== 'ready')}</section>${setups()}`;
    }
    const found = ['live', 'unsure', 'warn'].includes(state) ? results(state) : '';
    return pane(camPromise(where) + top + coaches(state) + found);
  }

  // ---- screen 3: what each coach found (words, numbers and drawn maps: never a picture) -----------------------------------
  function tiffinCard() {
    const cell = (n, name, ok, wide) => `<div class="r91-cell${ok ? '' : ' miss'}${wide ? ' wide' : ''}"><span class="r91-n">${n}</span><b>${name}</b><em>${ok ? '✓ Seen' : '◆ Looks empty'}</em></div>`;
    return card('r91-tiffin', 'Tiffin check', chip('amber', 'Missing 1'),
      '<p class="r8-lead">Missing: curd.</p><p class="sfine">Checked 07:31 against “School tiffin”: compartment 4 looks empty. It checks that each place holds something, not what it is.</p>' +
      `<div class="r91-map" role="img" aria-label="Box 1 from above: compartments 1 to 3 hold something, compartment 4 (curd) looks empty, the spoon is beside it">${cell(1, 'Rice', true)}${cell(2, 'Dal', true)}${cell(3, 'Cabbage thoran', true)}${cell(4, 'Curd', false)}${cell('B1', 'Spoon, beside', true, true)}</div>` +
      acts(btn('Confirm', 'primary', ' aria-label="Confirm: curd is missing"'), btn('It’s there')) +
      '<p class="sfine">Confirm keeps “1 missing”. It’s there keeps your answer instead.</p>', 'r8-warn');
  }
  function lidMap(states) { // states: {1: 'ok'|'open'|'unsure', ...}; positions: 1 top, 2 right, 3 bottom, 4 left
    const where = ['', 'Top', 'Right', 'Bottom', 'Left'], word = { ok: '✓ Shut', open: '◆ Open', unsure: '? Not sure' };
    const clip = (k) => `<span class="r91-clip c${k} ${states[k]}"><b>${k} · ${where[k]}</b><em>${word[states[k]]}</em></span>`;
    const label = [1, 2, 3, 4].map((k) => `clip ${k} ${where[k].toLowerCase()} ${word[states[k]].slice(2).toLowerCase()}`).join(', ');
    return `<div class="r91-lid" role="img" aria-label="The lid from above: ${label}"><i class="r91-lidbox" aria-hidden="true"></i>${[1, 2, 3, 4].map(clip).join('')}</div>`;
  }
  function latchCard(unsure) {
    if (unsure) {
      return card('r91-latch', 'Lid clips', chip('amber', 'Please look'),
        '<p class="r8-lead">Please look at clip 3.</p><p class="sfine">Checked 07:36. Steam on the lid hides the bottom clip, so I can’t tell; the other three are shut.</p>' +
        lidMap({ 1: 'ok', 2: 'ok', 3: 'unsure', 4: 'ok' }) +
        acts(btn('It’s shut', 'primary', ' aria-label="Clip 3 is shut"'), btn('It’s open', '', ' aria-label="Clip 3 is open"')) +
        '<p class="sfine">Asked because I wasn’t sure: I never guess a clip. Your answer is kept with this check.</p>', 'r8-warn', 'alert');
    }
    return card('r91-latch', 'Lid clips', chip('amber', '3 of 4'),
      '<p class="r8-lead">3 of 4 clips latched. Clip 2, on the right, is open.</p><p class="sfine">Checked 07:33, when you put the closed box on its spot.</p>' +
      lidMap({ 1: 'ok', 2: 'open', 3: 'ok', 4: 'ok' }) + acts(btn('Check again', 'primary'), btn('It’s shut')), 'r8-warn');
  }
  function prepCard() {
    return card('r91-prep', 'Prep checklist', chip('', 'Vegetable upma'),
      `${big('5 of 7', 'seen')}<div class="mbar" role="meter" aria-valuemin="0" aria-valuemax="7" aria-valuenow="5" aria-label="5 of 7 ingredients seen"><i style="width:71%"></i></div>` +
      checks([['ok', '✓', 'Rava', 'Bowl 1', 'Seen'], ['ok', '✓', 'Onion', 'Bowl 2', 'Seen'], ['ok', '✓', 'Green chillies', 'Bowl 3', 'Seen'], ['ok', '✓', 'Ginger', 'Bowl 4', 'Seen'],
        ['ok', '✓', 'Carrot and beans', 'Bowl 5', 'Seen'], ['ok', '✓', 'Mustard seeds', 'No bowl: you ticked it', 'You ticked'],
        ['warn', '◆', 'Curry leaves', 'Bowl 6 is still empty', 'Not yet']]) +
      tiles([['5', 'Seen'], ['1', 'You ticked'], ['6 min', 'So far']]) +
      acts(btn('Tick curry leaves'), btn('Done', 'primary')) + '<p class="sfine">Your ticks always win. The minutes it took are kept.</p>');
  }
  // the batter's rise every 30 minutes since 21:40 (percent of the height between "start" and "top"; checked every 5)
  const RISE = [0, 0, 1, 2, 4, 6, 9, 12, 15, 18, 21, 24, 27, 29, 31, 33, 34, 35, 36, 37, 38];
  function chart() {
    const W = 360, H = 150, L = 34, R = 10, T = 10, B = 24, max = 50;
    const x = (i) => L + (W - L - R) * i / (RISE.length - 1), y = (v) => T + (H - T - B) * (1 - v / max);
    const grid = [0, 25, 50].map((v) => `<line class="r8-bp-grid" x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/><text x="${L - 6}" y="${(y(v) + 3.5).toFixed(1)}" text-anchor="end">${v} %</text>`).join('');
    const xs = [[0, '21:40'], [4, '23:40'], [8, '01:40'], [12, '03:40'], [16, '05:40'], [20, '07:40']].map(([i, t]) => `<text x="${x(i).toFixed(1)}" y="${H - 6}" text-anchor="middle">${t}</text>`).join('');
    const pts = RISE.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
    return `<svg class="r8-bp-chart r91-chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="The batter's rise since 21:40, every half hour: 0 % to 38 %, slower since about 05:00">` +
      `${grid}${xs}<polyline class="r8-bp-line top" points="${pts}"/><circle class="r8-bp-dot top" cx="${x(20).toFixed(1)}" cy="${y(38).toFixed(1)}" r="4"/></svg>`;
  }
  function batterCard() {
    return card('r91-batter', 'Batter rise', chip('ok', 'Rising'),
      `${big('+38 %', 'since 21:40')}<p class="sfine">Of the jar’s marked height. Slower since 05:00: about 1 % an hour now. I’ll say when it has doubled.</p>` +
      `<h4 class="r8-sub-h">The rise over 10 hours</h4>${chart()}` +
      '<ul class="r8-bp-key"><li><i class="r8-bp-sw" aria-hidden="true"></i>Rise, every half hour (checked every 5 min)</li></ul>' +
      tiles([['+38 %', 'Rise'], ['46', 'Bubbles'], ['1 %', 'An hour now']]) +
      '<details class="r8-bp-every"><summary>Every reading</summary></details>' +
      '<p class="sfine">Your last batter rose 45 % (28 Nov). The same checks always give the same trend.</p>' + acts(btn('Stop', '', ' aria-label="Stop Batter rise"')));
  }
  function boilCard(warn) {
    if (warn) {
      return card('r91-boil', 'Boil-over watch', chip('red', 'Warning'),
        `<div class="bnote bad r8-bp-steps r91-urgent" role="alert"><h4>Boil-over warning · 07:44</h4><p>${SAID}</p></div>` +
        tiles([['07:44', 'Warned'], ['1', 'Warnings'], ['16 min', 'Watching']]) + acts(btn('Dismiss', 'primary'), btn('Not boiling over')) + extra());
    }
    return card('r91-boil', 'Boil-over watch', chip('ok', 'Calm'),
      '<p class="r8-lead">Calm. Watching pot 1 until 09:28.</p><p class="sfine">Foam at the rim: none. A warning is said aloud even with Voice off, and sent to your phone.</p>' +
      acts(btn('Keep watching · 1 hour more'), btn('Stop', '', ' aria-label="Stop Boil-over watch"')) + extra());
  }
  const STEP_LIST = [
    ['Heat the oil; add mustard seeds', 'Done 07:36', 'done'],
    ['Add onion, green chillies, ginger and curry leaves; fry 2 minutes', 'Done 07:39', 'done'],
    ['Add the carrot and beans; cook 3 minutes', 'Now', 'now'],
    ['Add 2 cups of water and salt; bring it to a boil', '', ''],
    ['Pour in the rava slowly, stirring', '', ''],
    ['Cover; rest 2 minutes off the heat', '', ''],
  ];
  function stepsCard() {
    return card('r91-steps', 'Cooking steps', chip('', 'Voice-guided'),
      `<p class="bnote r91-voice">${icon('mic', 1.8)}<span>Watching the pot isn’t reliable enough yet, so I go step by step when you say ${NEXT}.</span></p>` +
      `<p class="r91-step"><b>Step 3 of 6</b> <span>· say ${NEXT}</span></p><p class="r9-say">Add the carrot and beans. Cook 3 minutes.</p>` +
      `<div class="r91-ctl">${btn(icon('back') + 'Back')}${btn('Next' + icon('next'), 'primary')}</div>` +
      acts(btn(icon('speak') + 'Repeat the step')) +
      `<h4 class="r8-sub-h">Vegetable upma · 6 steps</h4>${steps(STEP_LIST)}` +
      '<p class="sfine">Boil-over watch runs with it, on the same pot. Steps are said aloud with Voice on; the boil-over warning even with Voice off.</p>');
  }
  /** What the coaches found, under the list: the warning first when there is one. state: live | unsure | warn. */
  function results(state) {
    const cards = [tiffinCard(), latchCard(state === 'unsure'), prepCard(), batterCard(), boilCard(state === 'warn'), stepsCard()];
    if (state === 'warn') cards.unshift(cards.splice(4, 1)[0]);
    return `<section class="hp-sec r8-add r91-found" id="r91-found"><h3 class="hp-h">What they found</h3>${cards.join('')}</section>`;
  }

  // ---- screen 4: the warning, above everything ------------------------------------------------------------------------
  /** The boil-over warning as a page-level banner (role=alert; never closes by itself). where: laptop | phone. */
  function alarm(where) {
    const aloud = where === 'phone' ? 'Said aloud on this phone, even with Voice off · pot 1.' : 'Said aloud now, even with Voice off, and sent to your phone · pot 1.';
    return `<section class="r91-alarm r91-${where}" role="alert" aria-labelledby="r91-al-h"><div class="r91-al-icon" aria-hidden="true">${icon('warn', 1.8)}</div>` +
      `<div class="r91-al-txt"><h2 class="r91-al-h" id="r91-al-h">Boil-over warning · 07:44</h2><p class="r91-al-said">“${SAID}”</p>` +
      `<p class="r91-al-aloud">${icon('speak', 1.8)}<span>${aloud}</span></p></div>` +
      `<div class="r91-al-act">${btn('Dismiss', 'primary', ' id="r91-dismiss"')}${btn('Not boiling over')}</div>` +
      `<p class="r91-al-extra"><b>${EXTRA}</b> JARVIS never controls the stove.</p></section>`;
  }

  // ---- screen 2: marking the spots once, on the home laptop's own page (plan D3), and the tiffin list (Helpers) ---------
  const KEYS = '<p class="sfine r91-keys">No mouse needed: Tab to a mark, move it with the arrow keys, resize a box with Shift and the arrows.</p>';
  /** marks: [{kind:'box'|'line'|'spot'|'rim', x, y, w, h, n, tag, cls}] in percent of the still */
  function still(pic, marks, cap) {
    const m = marks.map((k) => {
      const pos = `left:${k.x}%;top:${k.y}%` + (k.w != null ? `;width:${k.w}%` : '') + (k.h != null ? `;height:${k.h}%` : '');
      if (k.kind === 'box') return `<span class="r91-box${k.cls ? ' ' + k.cls : ''}" style="${pos}"><i class="r91-badge">${k.n}</i>${k.tag ? `<em class="r91-tag">${k.tag}</em>` : ''}</span>`;
      if (k.kind === 'rim') return `<span class="r91-rim" style="${pos}"><i></i><i></i><i></i><i></i><em class="r91-tag">${k.tag}</em></span>`;
      if (k.kind === 'line') return `<span class="r91-line${k.cls ? ' ' + k.cls : ''}" style="${pos}"><em class="r91-tag">${k.tag}</em></span>`;
      return `<span class="r91-spot${k.cls ? ' ' + k.cls : ''}" style="${pos}"><i class="r91-badge">${k.n}</i></span>`;
    }).join('');
    return `<figure class="r91-still" id="r91-still">${pic}<div class="r91-marks" aria-hidden="true">${m}</div><figcaption>${cap}</figcaption></figure>`;
  }
  const marked = (rows) => checks(rows.map(([name, small, done]) => [done ? 'ok' : 'warn', done ? '✓' : '◆', name, small, done ? 'Marked' : 'Next']));
  const SETUPS = {
    tiffin: {
      title: 'Tiffin box 1',
      pic: () => still(PIC.tiffin({ empty: true }), [
        { kind: 'box', x: 19, y: 19, w: 61.5, h: 66, n: 'B', tag: 'Box 1', cls: 'outline' },
        { kind: 'box', x: 22.2, y: 24.5, w: 26.3, h: 33.5, n: 1 }, { kind: 'box', x: 50.3, y: 24.5, w: 25.6, h: 26, n: 2 },
        { kind: 'box', x: 22.2, y: 60.5, w: 26.3, h: 19, n: 3 }, { kind: 'box', x: 50.3, y: 53, w: 25.6, h: 26.5, n: 4 },
        { kind: 'box', x: 2.5, y: 66, w: 15, h: 18, n: 'S1', tag: 'Beside' },
      ], 'Still · 07:20 · the box empty and open'),
      side: () => steps([['Put the empty box on its spot, open', 'Mark the spot on the counter with tape', 'done'], ['Take a still', '07:20, held in memory only', 'done'],
        ['Drag round the box, then each compartment and each spot beside it', '4 compartments and 1 spot beside', 'now']]) +
        marked([['Box outline', 'On its counter spot', true], ['Compartments 1 to 4', '', true], ['Beside spot 1', 'For a spoon or a bottle', true]]) +
        '<p class="bnote r91-note">What goes where is your packing list, in JARVIS, Helpers, Kitchen, Tiffin lists. This page never sees its words: it keeps only the numbers.</p>' +
        acts(btn('Save box 1', 'primary'), btn('Take a new still')),
    },
    lid: {
      title: 'Clips of box 1',
      pic: () => still(PIC.lid(), [
        { kind: 'spot', x: 50, y: 17.2, n: 1 }, { kind: 'spot', x: 76.4, y: 50, n: 2 },
        { kind: 'spot', x: 50, y: 82.8, n: 3 }, { kind: 'spot', x: 23.6, y: 50, n: 4, cls: 'now' },
      ], 'Still · 07:21 · every clip shut'),
      side: () => steps([['Close the box, every clip shut', '', 'done'], ['Take a still and click each clip', '4 clips: top, right, bottom, left', 'done'],
        ['Open every clip and take a second still', 'So I know open from shut on your box', 'now']]) +
        marked([['Clip 1 · top', 'Shut still', true], ['Clip 2 · right', 'Shut still', true], ['Clip 3 · bottom', 'Shut still', true], ['Clip 4 · left', 'Shut still', true], ['Every clip open', 'The second still', false]]) +
        acts(btn('Take the open still', 'primary'), btn('Save')) + '<p class="sfine">A clip too small in the picture is refused: bring the box closer, or use the camera’s main stream.</p>',
    },
    batter: {
      title: 'Batter jar 1',
      pic: () => still(PIC.jar(0.35), [
        { kind: 'line', x: 36, y: 25, w: 30, tag: 'Top', cls: 'top' }, { kind: 'line', x: 36, y: 61.5, w: 30, tag: 'Start · today', cls: 'now' },
        { kind: 'line', x: 36, y: 82, w: 30, tag: 'Bottom' },
      ], 'Still · 21:40 · the jar on its spot'),
      side: () => steps([['Put the jar on its spot', '', 'done'], ['Click the inside bottom of the jar', 'Bottom marked', 'done'], ['Click the batter’s top today', 'Start: 35 % of the jar', 'done'], ['Click the jar’s top', 'Top marked', 'done']]) +
        `<fieldset class="r9-fs"><legend class="hp-h">Tell me when it has risen</legend>${seg('Target', ['+50 %', '+100 %', '+150 %', '+200 %'], 1, 'r9-four')}</fieldset>` +
        '<p class="sfine">The rise is the batter’s top between Start and Top, checked every 5 minutes. Keep the jar on its spot.</p>' + acts(btn('Save jar 1', 'primary'), btn('Take a new still')),
    },
    pot: {
      title: 'Pot 1',
      pic: () => still(PIC.stove(), [{ kind: 'rim', x: 15.6, y: 33, w: 37.6, h: 32, tag: 'Rim · pot 1' }], 'Still · 07:22 · the pot on its burner'),
      side: () => steps([['Put the pot on its burner, lid off', '', 'done'], ['Drag a box round its rim', 'Rim marked', 'done'], ['Optional: put the lid on and take a lid-on still', 'So I say “Lid on” instead of guessing', 'now']]) +
        extra() + '<p class="sfine">Keep the camera at least a metre from the flame. I watch the rim for rising foam; I never control the stove.</p>' +
        acts(btn('Save pot 1', 'primary'), btn('Take a lid-on still')),
    },
  };
  const PAGE_TABS = [['tiffin', 'Tiffin box'], ['lid', 'Clips'], ['prep', 'Prep bowls'], ['pot', 'Pot'], ['batter', 'Batter jar']];
  /** Screen 2: the home laptop's own page, one kind of set-up (tiffin | lid | batter | pot). */
  function setupPage(kind) {
    const s = SETUPS[kind];
    const tabs = PAGE_TABS.map(([id, t]) => `<button class="hp-tab" type="button" role="tab" aria-selected="${id === kind}" tabindex="${id === kind ? 0 : -1}">${t}</button>`).join('');
    return '<div class="r9-kit r91-kit r91-page">' +
      promise('This still stays on this laptop.', 'It is held in memory while you mark it, never saved or sent anywhere, and dropped when you save. Only your marks are kept here, as numbers.') +
      `<div class="hp-tabs r91-ptabs" role="tablist" aria-label="Set-ups">${tabs}</div>` +
      `<div class="r91-cols"><div class="r91-colL">${s.pic()}${KEYS}</div><div class="r91-colR"><h3 class="r91-sh">${s.title}</h3>${s.side()}</div></div></div>`;
  }
  /** Screen 2, the list: Helpers -> Kitchen -> Tiffin lists (plan 4.9): what goes where, ticked once. */
  function tiffinList() {
    const sel = (what, n) => `<select class="minput" aria-label="Where ${what} goes">${['Not packed', 'Compartment 1', 'Compartment 2', 'Compartment 3', 'Compartment 4', 'Beside spot 1'].map((t, i) => `<option${i === n ? ' selected' : ''}>${t}</option>`).join('')}</select>`;
    const opt = (id, title, sub, n, on) => `<label class="vopt" for="${id}"><input class="vin" type="checkbox" id="${id}"${on ? ' checked' : ''}><span class="vlab"><b>${title}</b>${sub ? `<small>${sub}</small>` : ''}</span>${sel(title.toLowerCase(), n)}</label>`;
    return '<div class="hp-kitchen r91-kit">' +
      '<section class="hp-sec" id="r91-lists"><h3 class="hp-h">Tiffin lists</h3>' +
      '<div class="r91-listhead"><label class="hp-field"><span class="snote">List</span><input class="minput" type="text" value="School tiffin" autocomplete="off"></label>' +
      `<label class="hp-field"><span class="snote">Box</span><select class="minput"><option>Box 1</option></select></label></div>` +
      '<p class="sfine">Tick what goes in the box and where. Pick from the list or type your own words.</p>' +
      `<div class="vlist">${opt('r91-l1', 'Rice', 'From the list', 1, true)}${opt('r91-l2', 'Dal', 'From the list', 2, true)}${opt('r91-l3', 'Cabbage thoran', 'Your words', 3, true)}` +
      `${opt('r91-l4', 'Curd', 'From the list', 4, true)}${opt('r91-l5', 'Spoon', 'From the list · found by name too', 5, true)}${opt('r91-l6', 'Pickle', 'From the list', 0, false)}${opt('r91-l7', 'Water bottle', 'From the list', 0, false)}</div>` +
      '<label class="hp-field"><span class="snote">Add an item</span><input class="minput" type="text" placeholder="napkin, fruit, a sweet" autocomplete="off"></label>' +
      acts(btn('Save list', 'primary'), btn('Check the tiffin now')) +
      '<p class="sfine">Your words stay sealed in JARVIS. The home laptop gets only the numbers: which compartments to check.</p></section>' +
      '<section class="hp-sec"><h3 class="hp-h">Pantry</h3><p class="sfine hp-empty">9 items · 2 running low · 1 to use soon.</p></section></div>';
  }

  window.R9K = Object.freeze({ pane, kitchenCamera, results, tiffinCard, latchCard, prepCard, batterCard, boilCard, stepsCard, alarm, setupPage, tiffinList, EXTRA, SAID });
}());
