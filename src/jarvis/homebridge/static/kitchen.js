// src/jarvis/homebridge/static/kitchen.js -- R9.1 builder F (docs/plans/r9-1-kitchen-camera.md 4.5, D3, D5; the approved
// mockup docs/plans/r9-1-mockups/ screen 2). The home laptop's own page for marking the kitchen camera's spots, once:
//   Tiffin box  the box's outline, its compartments (up to 8) and the spots beside it (up to 4), the box empty and open
//   Clips       a box round each clip (up to 6) on a still with every clip shut, then a second still with them open
//   Prep bowls  a box round each bowl (up to 8)
//   Pot         its rim box (and the whole pot), with the pot on its burner; an optional lid-on still
//   Batter jar  the jar's box and three lines: its inside bottom, the batter's top today, the jar's top
// The still comes from POST /kitchen/api/still as one JPEG and is drawn on a canvas on this screen only (it is never
// stored by this page, never sent anywhere); his marks go to PUT /kitchen/api/setups/<kind>/<slot> as numbers (0..1 of
// the picture) and the laptop measures them on its own copy, which it drops on save. Every write carries the session's
// CSRF token. textContent only; no remote anything; ASCII.
(function () {
  'use strict';
  const API = '/kitchen/api';
  const $ = (id) => document.getElementById(id);
  const TABS = [['box', 'Tiffin box'], ['clips', 'Clips'], ['prep', 'Prep bowls'], ['pot', 'Pot'], ['jar', 'Batter jar']];
  const SLOTS = { box: 5, clips: 5, prep: 1, pot: 3, jar: 3 };
  const KIND = { box: 'box', clips: 'box', prep: 'prep', pot: 'pot', jar: 'jar' }; // the laptop's kinds
  const TYPES = { // what a drag adds on each tab: [type, words, at most]
    box: [['outline', 'Box outline', 1], ['comp', 'Compartment', 8], ['beside', 'Spot beside', 4]],
    clips: [['clip', 'Clip', 6]],
    prep: [['spot', 'Prep bowl', 8]],
    pot: [['rim', 'Rim', 1], ['pot', 'Whole pot', 1]],
    jar: [['jar', 'The jar', 1], ['bottom', 'Bottom', 1], ['level', 'Start - today', 1], ['top', 'Top', 1]],
  };
  const LINES = new Set(['bottom', 'level', 'top']);
  const MIN_PX = 24; // D5: a clip smaller than this in the picture is refused
  const CLIP_PX = 48; // a click without a drag puts a clip box this big round the click
  const STEP = 0.005; // the arrow keys move a mark half a per cent of the picture
  const TOO_SMALL = 'Too small in the picture: bring the box closer or use the main stream.';
  const EXTRA = 'This is an extra warning only. It is not a fire or gas detector.';
  const S = { csrf: '', view: null, tab: 'box', slot: 1, type: 'outline', marks: [], still: false, at: '', stage: 'shut',
    busy: false, forget: false, saved: false };
  const canvas = $('canvas'), figure = $('still'), layer = $('marks');

  // ---- the page's look: Night or Day as the laptop is set; the clock ------------------------------------------------
  const dark = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  const surface = () => { document.documentElement.setAttribute('data-surface', dark && !dark.matches ? 'day' : 'night'); };
  surface();
  if (dark && dark.addEventListener) dark.addEventListener('change', surface);
  const two = (n) => String(n).padStart(2, '0');
  const tick = () => { const d = new Date(); $('clock').textContent = two(d.getHours()) + ':' + two(d.getMinutes()); };
  tick();
  setInterval(tick, 30000);

  // ---- talking to the laptop ------------------------------------------------------------------------------------------
  function note(text, kind) { const n = $('note'); n.textContent = text || ''; n.className = 'bnote' + (kind ? ' ' + kind : ''); }
  async function call(method, path, body) {
    const opt = { method, credentials: 'same-origin', cache: 'no-store', headers: { 'X-CSRF': S.csrf } };
    if (body !== undefined) { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
    const r = await fetch(API + path, opt);
    if (r.status === 401) { signedOut(); throw new Error('login'); }
    return r;
  }
  async function words(r) { try { const j = await r.json(); return (j && j.detail) || 'That did not work. Please try again.'; } catch (_) { return 'That did not work. Please try again.'; } }
  function signedOut() { S.csrf = ''; $('app').hidden = true; $('signout').hidden = true; $('login').hidden = false; dropPicture(); }
  async function load() {
    let r;
    try { r = await call('GET', '/setups'); } catch (_) { return; }
    if (!r.ok) { note(await words(r), 'bad'); return; }
    S.view = await r.json();
    if (S.view.csrf) S.csrf = S.view.csrf;
    $('login').hidden = true; $('app').hidden = false; $('signout').hidden = false;
    if (!S.view.camera) note('The kitchen camera is not set up on this laptop yet: run the home kit\u2019s update and give it the kitchen camera\u2019s address.', 'bad');
    else if (S.view.camera.still) note(S.view.camera.still, 'bad');
    if (!S.marks.length) S.marks = savedMarks();
    render();
  }
  $('login').addEventListener('submit', async (e) => {
    e.preventDefault();
    const r = await fetch(API + '/login', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: $('code').value }) });
    $('code').value = '';
    if (!r.ok) { note(await words(r), 'bad'); return; }
    S.csrf = (await r.json()).csrf; note('');
    load();
  });
  $('signout').addEventListener('click', async () => { try { await call('POST', '/logout'); } catch (_) {} signedOut(); });

  // ---- the still: drawn here only, dropped on save, Cancel or leaving ---------------------------------------------------
  function dropPicture() {
    const ctx = canvas.getContext('2d');
    if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height);
    S.still = false; S.at = '';
  }
  async function takeStill() {
    if (S.busy) return;
    S.busy = true; render();
    try {
      const r = await call('POST', '/still');
      if (!r.ok) { note(await words(r), 'bad'); return; }
      const bmp = await createImageBitmap(await r.blob());
      canvas.width = bmp.width; canvas.height = bmp.height;
      figure.style.aspectRatio = bmp.width + ' / ' + bmp.height;
      canvas.getContext('2d').drawImage(bmp, 0, 0);
      if (bmp.close) bmp.close();
      const d = new Date();
      S.still = true; S.at = two(d.getHours()) + ':' + two(d.getMinutes()); S.saved = false;
      note('');
    } catch (e) { if (e && e.message !== 'login') note('The still did not arrive. Please try again.', 'bad'); }
    finally { S.busy = false; render(); }
  }
  async function cancel() {
    try { await call('DELETE', '/still'); } catch (_) {}
    dropPicture(); S.marks = savedMarks(); render();
  }
  window.addEventListener('pagehide', () => {
    if (S.still && S.csrf) fetch(API + '/still', { method: 'DELETE', keepalive: true, credentials: 'same-origin', headers: { 'X-CSRF': S.csrf } });
  });

  // ---- his marks (0..1 of the picture) ----------------------------------------------------------------------------------
  const R4 = (v) => Math.round(Math.min(1, Math.max(0, v)) * 10000) / 10000;
  function setupOf() {
    const s = S.view && S.view.setups, kind = KIND[S.tab];
    const group = s ? { box: s.boxes, prep: s.prep, pot: s.pots, jar: s.jars }[kind] || [] : [];
    return group.find((g) => g.slot === S.slot) || null;
  }
  function savedMarks() {
    const g = setupOf(), out = [], b = (box, type) => out.push({ type, x: box.x, y: box.y, w: box.w, h: box.h, saved: true });
    if (!g) return out;
    if (S.tab === 'box') { b(g.outline.box, 'outline'); g.compartments.forEach((p) => b(p.box, 'comp')); g.beside.forEach((p) => b(p.box, 'beside')); }
    if (S.tab === 'clips') g.clips.forEach((c) => b(c.box, 'clip'));
    if (S.tab === 'prep') g.spots.forEach((p) => b(p.box, 'spot'));
    if (S.tab === 'pot') { b(g.rim.box, 'rim'); if (g.pot) b(g.pot, 'pot'); }
    if (S.tab === 'jar') { b(g.box, 'jar'); ['bottom', 'level', 'top'].forEach((t) => out.push({ type: t, y: g[t], saved: true })); }
    return out;
  }
  const count = (type) => S.marks.filter((m) => m.type === type).length;
  const many = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');
  const limit = (type) => (TYPES[S.tab].find((t) => t[0] === type) || [0, 0, 0])[2];
  function add(mark) {
    if (limit(mark.type) === 1) S.marks = S.marks.filter((m) => m.type !== mark.type);
    else if (count(mark.type) >= limit(mark.type)) { note('That is as many as I can keep for this one.', ''); return; }
    S.marks = S.marks.map((m) => Object.assign(m, { saved: false })).concat([mark]);
    const types = TYPES[S.tab], at = types.findIndex((t) => t[0] === mark.type);
    if (limit(mark.type) === 1 && types[at + 1]) S.type = types[at + 1][0]; // the next kind of mark
    render();
  }
  function small(m) { return !LINES.has(m.type) && (m.w * canvas.width < MIN_PX || m.h * canvas.height < MIN_PX); }
  function label(m, i) {
    const n = S.marks.filter((x, j) => x.type === m.type && j <= i).length;
    return { outline: ['B', 'Box ' + S.slot], comp: [String(n), ''], beside: ['S' + n, 'Beside'], clip: [String(n), 'Clip ' + n],
      spot: [String(n), 'Bowl ' + n], rim: ['', 'Rim - pot ' + S.slot], pot: ['P', 'Pot'], jar: ['J', 'Jar ' + S.slot],
      bottom: ['', 'Bottom'], level: ['', 'Start - today'], top: ['', 'Top'] }[m.type];
  }

  // ---- pointer: drag a box, click a line or a clip; drag a mark to move it --------------------------------------------
  let drag = null;
  const at = (e) => { const r = figure.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
  figure.addEventListener('pointerdown', (e) => {
    if (!S.still || e.button !== 0) return;
    const handle = e.target.closest ? e.target.closest('.k-badge, .k-tag, .k-line') : null; // a mark moves by its handle
    const [x, y] = at(e), hit = handle ? handle.closest('.k-mark') : null;
    drag = hit ? { move: Number(hit.getAttribute('data-i')), x, y, from: Object.assign({}, S.marks[Number(hit.getAttribute('data-i'))]) } : { x, y, nx: x, ny: y };
    figure.setPointerCapture(e.pointerId);
    e.preventDefault();
  });
  figure.addEventListener('pointermove', (e) => {
    if (!drag) return;
    const [x, y] = at(e);
    if (drag.move !== undefined) {
      const m = S.marks[drag.move], f = drag.from;
      if (LINES.has(m.type)) m.y = R4(f.y + y - drag.y);
      else { m.x = R4(Math.min(1 - f.w, f.x + x - drag.x)); m.y = R4(Math.min(1 - f.h, f.y + y - drag.y)); }
      m.saved = false; draw();
    } else { drag.nx = x; drag.ny = y; draw(); }
  });
  figure.addEventListener('pointerup', (e) => {
    if (!drag) return;
    const d = drag;
    drag = null;
    if (d.move !== undefined) { render(); return; }
    const [x, y] = at(e), w = Math.abs(x - d.x), h = Math.abs(y - d.y);
    if (LINES.has(S.type)) { add({ type: S.type, y: R4(y) }); return; }
    if (w < 0.01 && h < 0.01) { // a click: a clip gets a box round it; anything else wants a drag
      if (S.type !== 'clip') { note('Drag a box round it.', ''); draw(); return; }
      const cw = CLIP_PX / canvas.width, ch = CLIP_PX / canvas.height;
      add({ type: 'clip', x: R4(Math.min(1 - cw, Math.max(0, x - cw / 2))), y: R4(Math.min(1 - ch, Math.max(0, y - ch / 2))), w: R4(cw), h: R4(ch) });
      return;
    }
    add({ type: S.type, x: R4(Math.min(x, d.x)), y: R4(Math.min(y, d.y)), w: R4(w), h: R4(h) });
  });
  function key(e, i) {
    const m = S.marks[i];
    if (e.key === 'Delete' || e.key === 'Backspace') { S.marks.splice(i, 1); e.preventDefault(); render(); return; }
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (!d) return;
    e.preventDefault();
    if (LINES.has(m.type)) m.y = R4(m.y + d[1] * STEP);
    else if (e.shiftKey) { m.w = R4(Math.max(STEP, m.w + d[0] * STEP)); m.h = R4(Math.max(STEP, m.h + d[1] * STEP)); }
    else { m.x = R4(Math.min(1 - m.w, m.x + d[0] * STEP)); m.y = R4(Math.min(1 - m.h, m.y + d[1] * STEP)); }
    m.saved = false;
    render();
    const again = layer.querySelector('[data-i="' + i + '"]');
    if (again) again.focus();
  }

  // ---- drawing ------------------------------------------------------------------------------------------------------------
  const mk = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
  function pct(n, m) { n.style.left = (m.x * 100) + '%'; n.style.top = (m.y * 100) + '%'; n.style.width = (m.w * 100) + '%'; n.style.height = (m.h * 100) + '%'; }
  function draw() {
    layer.replaceChildren();
    S.marks.forEach((m, i) => {
      const [badge, tag] = label(m, i), n = mk('button', 'k-mark');
      n.type = 'button'; n.setAttribute('data-i', String(i));
      if (LINES.has(m.type)) {
        const jar = S.marks.find((x) => x.type === 'jar') || { x: 0.3, w: 0.4 };
        n.classList.add('k-line'); if (m.type === 'level') n.classList.add('start');
        n.style.left = (jar.x * 100) + '%'; n.style.width = (jar.w * 100) + '%'; n.style.top = (m.y * 100) + '%';
        n.setAttribute('aria-label', tag + ': ' + Math.round(m.y * 100) + ' % down the picture');
      } else {
        n.classList.add('k-box');
        if (m.type === 'outline') n.classList.add('outline');
        if (m.type === 'rim') { n.classList.add('rim'); for (let k = 0; k < 4; k += 1) n.append(mk('i')); }
        if (m.saved) n.classList.add('saved');
        if (m.type === 'clip' && small(m)) n.classList.add('small');
        pct(n, m);
        if (badge) n.append(mk('i', 'k-badge', badge));
        n.setAttribute('aria-label', (tag || 'Compartment ' + badge) + ': ' + Math.round(m.x * 100) + ' % across, ' + Math.round(m.y * 100) + ' % down');
      }
      if (tag) n.append(mk('em', 'k-tag', tag));
      n.addEventListener('keydown', (e) => key(e, i));
      layer.append(n);
    });
    if (drag && drag.move === undefined && !LINES.has(S.type)) {
      const g = mk('span', 'k-box'); pct(g, { x: Math.min(drag.x, drag.nx), y: Math.min(drag.y, drag.ny), w: Math.abs(drag.nx - drag.x), h: Math.abs(drag.ny - drag.y) });
      layer.append(g);
    }
    $('empty').hidden = S.still;
    $('caption').textContent = S.still ? 'Still - ' + S.at + ' - held in memory only' : (S.marks.length ? 'Your saved marks' : 'No still');
  }
  function steps(list) {
    const ol = mk('ol', 'r9-steps');
    list.forEach(([t, s, st]) => { const li = mk('li', st || ''); if (st === 'now') li.setAttribute('aria-current', 'step'); li.append(mk('b', '', t)); if (s) li.append(mk('small', '', s)); ol.append(li); });
    return ol;
  }
  function checks(rows) {
    const ul = mk('ul', 'r8-checks');
    rows.forEach(([name, sub, done]) => {
      const li = mk('li', done ? 'ok' : 'warn'), m = mk('span', 'r8-mark', done ? '\u2713' : '\u25c6'), t = mk('span', '', name);
      m.setAttribute('aria-hidden', 'true');
      if (sub) t.append(mk('small', '', sub));
      li.append(m, t, mk('em', '', done ? 'Marked' : 'Next'));
      ul.append(li);
    });
    return ul;
  }
  function button(text, cls, fn, disabled) { const b = mk('button', 'btn' + (cls ? ' ' + cls : ''), text); b.type = 'button'; b.disabled = !!disabled || S.busy; b.addEventListener('click', fn); return b; }
  function acts(...b) { const d = mk('div', 'sacts'); d.append(...b); return d; }
  function seg() {
    const d = mk('div', 'seg');
    d.setAttribute('role', 'group'); d.setAttribute('aria-label', 'What the next mark is');
    TYPES[S.tab].forEach(([t, w]) => { const b = mk('button', '', w); b.type = 'button'; b.setAttribute('aria-pressed', S.type === t ? 'true' : 'false'); b.addEventListener('click', () => { S.type = t; render(); }); d.append(b); });
    return d;
  }
  const g = () => setupOf();
  const has = (type) => count(type) > 0;
  function side() {
    const out = [], slotName = { box: 'Tiffin box', clips: 'Clips of box', prep: 'Prep bowls', pot: 'Pot', jar: 'Batter jar' }[S.tab];
    out.push(mk('h2', 'k-sh', S.tab === 'prep' ? slotName : slotName + ' ' + S.slot));
    if (SLOTS[S.tab] > 1) {
      const row = mk('div', 'k-slot'), sel = mk('select', 'minput'), lab = mk('label', '', 'Which one');
      sel.id = 'slot'; lab.htmlFor = 'slot';
      for (let n = 1; n <= SLOTS[S.tab]; n += 1) { const o = mk('option', '', (S.tab === 'pot' ? 'Pot ' : S.tab === 'jar' ? 'Jar ' : 'Box ') + n); o.value = String(n); o.selected = n === S.slot; sel.append(o); }
      sel.addEventListener('change', () => { S.slot = Number(sel.value); S.marks = savedMarks(); S.forget = false; render(); });
      row.append(lab, sel); out.push(row);
    }
    const now = (done) => (done ? 'done' : 'now');
    const st = S.still || S.marks.some((m) => !m.saved);
    if (S.tab === 'box') {
      out.push(steps([['Put the empty box on its spot, open', 'Mark the spot on the counter with tape', st ? 'done' : 'now'], ['Take a still', 'Held in memory only', S.still ? 'done' : ''],
        ['Drag round the box, then each compartment and each spot beside it', many(count('comp'), 'compartment') + ' and ' + many(count('beside'), 'spot') + ' beside', S.still ? 'now' : '']]),
      seg(), checks([['Box outline', 'On its counter spot', has('outline')], ['Compartments', count('comp') ? '1 to ' + count('comp') : 'Up to 8', has('comp')], ['Spots beside', 'For a spoon, a fork, a bottle or a fruit', has('beside')]]),
      mk('p', 'bnote', 'What goes where is your packing list, in JARVIS, Helpers, Kitchen, Tiffin lists. This page never sees its words: it keeps only the numbers.'));
    } else if (S.tab === 'clips') {
      const shut = S.stage === 'shut';
      out.push(steps([['Close the box, every clip shut', '', st || !shut ? 'done' : 'now'], ['Take a still and drag a box round each clip', many(count('clip'), 'clip'), shut ? now(false) : 'done'],
        ['Open every clip and take a second still', 'So I know open from shut on your box', shut ? '' : 'now']]),
      checks(S.marks.filter((m) => m.type === 'clip').map((m, i) => ['Clip ' + (i + 1), shut ? 'Shut still' : 'Open still next', true]).concat([['Every clip open', 'The second still', !shut && S.saved]])),
      mk('p', 'sfine', 'A clip too small in the picture is refused: bring the box closer, or use the camera\u2019s main stream.'));
    } else if (S.tab === 'prep') {
      out.push(steps([['Put your empty prep bowls on their spots', '', st ? 'done' : 'now'], ['Take a still', 'Held in memory only', S.still ? 'done' : ''], ['Drag a box round each bowl', 'Up to 8, in your recipe\u2019s order', S.still ? 'now' : '']]),
        checks([['Prep bowls', count('spot') + ' marked', has('spot')]]));
    } else if (S.tab === 'pot') {
      const lid = !!(g() && g().lid);
      out.push(steps([['Put the pot on its burner, lid off', '', st ? 'done' : 'now'], ['Drag a box round its rim', has('rim') ? 'Rim marked' : '', has('rim') ? 'done' : (S.still ? 'now' : '')],
        ['Optional: put the lid on and take a lid-on still', 'So I say \u201cLid on\u201d instead of guessing', lid ? 'done' : (g() ? 'now' : '')]]),
      seg(), checks([['Rim', 'Pot ' + S.slot, has('rim')], ['Whole pot', 'For the cooking steps', has('pot')], ['Lid-on still', 'Optional', lid]]),
      mk('p', 'bnote', EXTRA), mk('p', 'sfine', 'Keep the camera at least a metre from the flame. I watch the rim for rising foam; I never control the stove.'));
    } else {
      out.push(steps([['Put the jar on its spot', '', st ? 'done' : 'now'], ['Drag a box round the jar', '', has('jar') ? 'done' : ''], ['Click the inside bottom of the jar', '', has('bottom') ? 'done' : ''],
        ['Click the batter\u2019s top today', 'Start', has('level') ? 'done' : ''], ['Click the jar\u2019s top', '', has('top') ? 'done' : '']]),
      seg(), mk('p', 'sfine', 'The rise is the batter\u2019s top between Start and Top, checked every 5 minutes. Keep the jar on its spot. You choose when I tell you (+50 % to +200 %) when you start the batter coach in JARVIS.'));
    }
    out.push(actions());
    if (g()) {
      const f = button(S.forget ? 'Tap again to forget it' : 'Forget this one', '', () => { if (S.forget) forget(); else { S.forget = true; render(); } });
      out.push(acts(f));
    }
    return out;
  }
  function actions() {
    const take = (words) => button(words, S.still ? '' : 'primary', takeStill);
    const save = (words, fn, ok) => button(words, 'primary', fn, !ok);
    const c = S.still ? button('Cancel', '', cancel) : null;
    const list = [];
    if (S.tab === 'box') list.push(save('Save box ' + S.slot, () => put({ step: 'box', outline: box('outline'), compartments: boxes('comp'), beside: boxes('beside') }), S.still && has('outline')), take(S.still ? 'Take a new still' : 'Take a still'));
    if (S.tab === 'clips' && S.stage === 'shut') list.push(save('Save the shut clips', () => put({ step: 'clips', clips: boxes('clip') }, () => { S.stage = 'open'; }), S.still && has('clip')), take(S.still ? 'Take a new still' : 'Take a still'));
    if (S.tab === 'clips' && S.stage === 'open') list.push(S.still ? save('Save the open clips', () => put({ step: 'open' }, () => { S.stage = 'shut'; }), true) : take('Take the open still'));
    if (S.tab === 'prep') list.push(save('Save the prep bowls', () => put({ step: 'spots', spots: boxes('spot') }), S.still && has('spot')), take(S.still ? 'Take a new still' : 'Take a still'));
    if (S.tab === 'pot') {
      list.push(save('Save pot ' + S.slot, () => put(Object.assign({ step: 'rim', rim: box('rim') }, has('pot') ? { pot: box('pot') } : {})), S.still && has('rim')));
      list.push(g() && S.still && !S.marks.some((m) => !m.saved) ? save('Save the lid-on still', () => put({ step: 'lid' }), true) : take(g() ? 'Take a lid-on still' : 'Take a still'));
    }
    if (S.tab === 'jar') {
      const ok = ['jar', 'bottom', 'level', 'top'].every(has);
      list.push(save('Save jar ' + S.slot, () => put({ step: 'jar', box: box('jar'), bottom: line('bottom'), level: line('level'), top: line('top') }), ok), take(S.still ? 'Take a new still' : 'Take a still'));
    }
    if (c) list.push(c);
    return acts(...list);
  }
  const plainBox = (m) => ({ x: R4(m.x), y: R4(m.y), w: R4(Math.min(m.w, 1 - m.x)), h: R4(Math.min(m.h, 1 - m.y)) });
  const box = (type) => plainBox(S.marks.find((m) => m.type === type));
  const boxes = (type) => S.marks.filter((m) => m.type === type).map(plainBox);
  const line = (type) => R4(S.marks.find((m) => m.type === type).y);
  async function put(body, then) {
    if (S.busy) return;
    if (S.tab === 'clips' && body.step === 'clips' && S.marks.some((m) => m.type === 'clip' && small(m))) { note(TOO_SMALL, 'bad'); return; }
    S.busy = true; render();
    try {
      const r = await call('PUT', '/setups/' + KIND[S.tab] + '/' + S.slot, body);
      if (!r.ok) { note(await words(r), 'bad'); return; }
      const v = await r.json();
      S.view = Object.assign({}, S.view, v);
      dropPicture();
      if (then) then();
      S.saved = true; S.forget = false;
      S.marks = savedMarks();
      note('Saved on this laptop. The still is dropped.', 'ok');
    } catch (e) { if (e && e.message !== 'login') note('That did not work. Please try again.', 'bad'); }
    finally { S.busy = false; render(); }
  }
  async function forget() {
    S.busy = true;
    try {
      const r = await call('DELETE', '/setups/' + KIND[S.tab] + '/' + S.slot);
      if (r.ok) { S.view = Object.assign({}, S.view, await r.json()); S.marks = []; note('Forgotten on this laptop.', 'ok'); }
      else note(await words(r), 'bad');
    } catch (_) {}
    finally { S.busy = false; S.forget = false; render(); }
  }
  function tabs() {
    const box = $('tabs');
    box.replaceChildren(...TABS.map(([id, words]) => {
      const t = mk('button', 'hp-tab', words);
      t.type = 'button'; t.setAttribute('role', 'tab'); t.setAttribute('aria-selected', id === S.tab ? 'true' : 'false'); t.tabIndex = id === S.tab ? 0 : -1;
      t.addEventListener('click', () => { if (id === S.tab) return; S.tab = id; S.slot = 1; S.type = TYPES[id][0][0]; S.stage = 'shut'; S.forget = false; S.marks = savedMarks(); render(); });
      t.addEventListener('keydown', (e) => {
        const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
        if (!d) return;
        const i = (TABS.findIndex((x) => x[0] === S.tab) + d + TABS.length) % TABS.length;
        S.tab = TABS[i][0]; S.slot = 1; S.type = TYPES[S.tab][0][0]; S.stage = 'shut'; S.marks = savedMarks(); render();
        box.querySelector('[aria-selected="true"]').focus();
      });
      return t;
    }));
  }
  function render() {
    if (!S.view) return;
    tabs();
    $('side').replaceChildren(...side());
    draw();
  }
  load();
}());
