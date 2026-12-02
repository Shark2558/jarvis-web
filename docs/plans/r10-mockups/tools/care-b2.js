// docs/plans/r10-mockups/tools/care-b2.js -- R10 mockup agent M2: screens 6 (the nebuliser, row 278, D10) and 7 (skin,
// row 265, D5 and D11), built from tools/care-b.js's pieces (window.R10C) in the console's own classes. The nebuliser
// says "the cup" and "session", never "medicine" or "treatment" (plan 12, item 4). The live mask view draws no face: only
// the oval, the face points pose gives (eyes, nose, mouth corners) and the mask as a simple shape, like R8's "body lines
// only". Skin shows NO photo on any result screen: only numbers and the ring drawn from them; its capture step shows a
// neutral placeholder (tools/pics-b.js). Fixed example data; mockups only: nothing here is product code.
(function () {
  'use strict';
  const { icon, chip, btn, esc } = window.R9;
  const PIC = window.R10PIC;
  const C = window.R10C;
  const { PEOPLE, seg, tiles, big, card, checks, acts, fine, meter, first, stage, ctl, check, marks } = C;

  // ======================================================================================================================
  // Screen 6: the nebuliser
  // ======================================================================================================================
  const NEB_FIRST = ['Your nurse’s or the leaflet’s steps come first.', 'This checks the parts you show and where the mask sits.'];
  const MIRROR = 'Not sure: please check the mask in a mirror.';
  const FALLBACK = 'Checking the mask live isn’t reliable enough yet, so this is a checklist you tick.';
  const stepH = (n, word) => `<h4 class="r8-sub-h" id="r10-step">Step ${n} of 3 · ${word}</h4>`;
  const PARTS = ['cup', 'mask', 'tubing', 'compressor'];
  const PNAME = { cup: 'The cup', mask: 'The mask (or mouthpiece)', tubing: 'The tubing', compressor: 'The compressor' };

  /** The live mask view: no face is drawn, only the oval, pose's face points, the four bands and the mask's shape. */
  function maskView(state) {
    const off = state === 'mask-fit' ? [118, -46] : [0, 0], [dx, dy] = off;
    const P = { eyeL: [292, 150], eyeR: [348, 150], nose: [320, 194], mouthL: [302, 230], mouthR: [338, 230] };
    const pts = Object.values(P).map(([x, y]) => `<circle class="m-pt" cx="${x + dx}" cy="${y + dy}" r="7"/>`).join('');
    const mp = (t) => `M272 ${t}c18-14 78-14 96 0l18 62c4 24-24 36-66 36s-70-12-66-36z`;
    const top = { 'mask-covers': 168, 'mask-low': 214, 'mask-high': 116, 'mask-unsure': 172 }[state];
    const shape = top ? `<path class="m-mask${state === 'mask-unsure' ? ' faint' : ''}" d="${mp(top)}"/>` + (state === 'mask-unsure' ? '<path class="m-glare" d="M292 190l34 58M340 186l22 44"/>' : '') : '';
    const bands = [122, 172, 252].map((y) => `<line class="m-band" x1="222" x2="418" y1="${y}" y2="${y}"/>`).join('');
    const ok = !['mask-fit'].includes(state);
    const svg = `<svg viewBox="0 0 640 400" role="img" aria-label="The live view: the oval to fit the face in, the face points and the mask's place. No face is drawn.">` +
      '<defs><radialGradient id="mvbg" cx=".5" cy=".45" r=".7"><stop offset="0" stop-color="#3A4048"/><stop offset="1" stop-color="#1E2227"/></radialGradient></defs>' +
      `<rect width="640" height="400" fill="url(#mvbg)"/><ellipse class="m-oval${ok ? ' fit' : ''}" cx="320" cy="190" rx="104" ry="140"/>${bands}${shape}${pts}</svg>`;
    const tags = [['Forehead', 22], ['Eyes', 36.8], ['Nose and mouth', 53], ['Chin', 72]].map(([t, y]) => ({ kind: 'tag', x: 1.6, y, tag: t, cls: 'band' }));
    return stage(svg, { cls: 'r10-maskview', over: marks(tags) });
  }
  const MASK = {
    'mask-fit': ['', 'Face not in the oval', 'Fit Amma’s face inside the oval: the eyes in its upper part, the nose and mouth in the middle.', ''],
    'mask-still': ['', 'Hold still', 'Hold still for a second.', ''],
    'mask-covers': ['ok', 'Covers', 'The mask covers the nose and mouth.', 'ok'],
    'mask-low': ['amber', 'Low', 'The mask sits low: the nose isn’t covered.', 'warn'],
    'mask-high': ['amber', 'High', 'The mask sits high: it reaches the eyes.', 'warn'],
    'mask-unsure': ['amber', 'Not sure', MIRROR, 'warn'],
  };
  const BANDS = {
    'mask-covers': [['ok', '✓', 'Eyes', 'Nearer “mask off”: clear', 'Clear'], ['ok', '✓', 'Nose and mouth', 'Nearer “mask on, right”', 'Covered']],
    'mask-low': [['ok', '✓', 'Eyes', 'Clear', 'Clear'], ['warn', '◆', 'Nose and mouth', 'Nearer “mask off”', 'Not covered']],
    'mask-high': [['warn', '◆', 'Eyes', 'Nearer “mask on, right”', 'Covered'], ['ok', '✓', 'Nose and mouth', '', 'Covered']],
    'mask-unsure': [['', '?', 'Eyes', 'Between the two looks', 'Not sure'], ['', '?', 'Nose and mouth', 'Between the two looks', 'Not sure']],
  };
  function nebuliser(st) {
    const p = PEOPLE.amma, top = first(NEB_FIRST);
    if (st === 'setup') {
      const list = checks([['ok', '✓', 'The cup', '', 'Set up'], ['ok', '✓', PNAME.mask, '', 'Set up'], ['', '›', 'The tubing', 'Alone in the corners', 'Now'], ['', '·', 'The compressor', '', 'Next']]);
      return { live: true, body: check('Nebuliser · set up the kit', p, top + '<h4 class="r8-sub-h">Once for each kit · part 3 of 4</h4>' +
        stage(PIC.part('tubing'), { corners: true, id: 'r10-stage' }) + '<p class="r9-hint">Put the tubing alone inside the corners, on a plain surface.</p>' + ctl() +
        list + fine('Each part is kept as numbers: its colours. Never the photo.'), true) };
    }
    if (st === 'part') {
      const shot = `<div class="r9-shot"><figure class="r9-pic r10-shotpic">${PIC.part('compressor')}</figure><p><b>Not sure this is the compressor.</b>It doesn’t match the compressor you set up. Show it alone on the plain surface, or tick it yourself.</p></div>`;
      const list = checks([['ok', '✓', 'The cup', '', 'Seen'], ['ok', '✓', 'The mask', '', 'Seen'], ['ok', '✓', 'The tubing', '', 'Seen'], ['warn', '?', 'The compressor', 'Just now', 'Not sure']]);
      return { live: false, body: check('Nebuliser · session check', p, top + stepH(1, 'Parts') +
        card('r10-part', 'The compressor', chip('amber', 'Not sure'), shot + acts(btn('Retake', 'primary'), btn('Tick it: it’s the compressor')), 'r8-warn', 'status') +
        `<h4 class="r8-sub-h">The parts</h4>${list}` + fine('A part counts as seen when its colours match the ones you set up. Your tick always wins.')) };
    }
    if (st === 'joins') {
      const j = PIC.KIT_JOINS;
      const over = marks([{ x: j[0][0], y: j[0][1], n: 1, cls: 'sm' }, { x: j[1][0], y: j[1][1], n: 2, cls: 'sm' }, { x: j[2][0], y: j[2][1], n: 3, cls: 'sm' }]);
      const opt = (id, title, sub, on) => `<label class="vopt" for="${id}"><input class="vin" type="checkbox" id="${id}"${on ? ' checked' : ''}><span class="vlab"><b>${title}</b><small>${sub}</small></span></label>`;
      return { live: false, body: check('Nebuliser · session check', p, top + stepH(2, 'Joins') +
        `<figure class="r9-pic r10-kitpic">${PIC.kit()}${over}<figcaption>The joins · drawn, not a photo</figcaption></figure>` +
        `<fieldset class="r9-fs"><legend class="hp-h">Tick each join you checked</legend><div class="vlist">${opt('r10-j1', '1 · The cup to the mask', 'Pushed fully together', true)}` +
        `${opt('r10-j2', '2 · The tubing to the cup', 'At the bottom of the cup', true)}${opt('r10-j3', '3 · The tubing to the compressor', 'At the compressor’s port', false)}</div></fieldset>` +
        fine('Your ticks: the camera doesn’t check the joins.') + acts(btn('Next: the mask', 'primary'))) };
    }
    if (MASK[st]) {
      const [cs, cw, line, kind] = MASK[st];
      const live = st === 'mask-fit' || st === 'mask-still';
      const status = live
        ? `<div class="r10-live" role="status">${chip(cs, cw)}<p class="r9-say r10-say">${line}</p></div>` + (st === 'mask-still' ? meter('Still for 1 s', 0.6, 1, '0.6 of 1 s') : fine('The camera looks 5 times a second, on this phone only.'))
        : card('r10-mask', 'Is this right?', chip(cs, cw), `<p class="r10-verdict ${kind}">${icon(kind === 'ok' ? 'check' : 'warn', 1.8)}<span>${line}</span></p>` +
          checks(BANDS[st]) + acts(btn('Confirm', 'primary', ` aria-label="Confirm: ${esc(cw)}"`), btn('Check again')) +
          fine('Compared with Amma’s own “mask on, right” and “mask off” looks, taken once.'), kind === 'warn' ? 'r8-warn' : '');
      return { live, body: check('Nebuliser · the mask', p, top + stepH(3, 'The mask') + maskView(st) + status, live) };
    }
    if (st === 'checklist') {
      const opt = (id, title, on) => `<label class="vopt" for="${id}"><input class="vin" type="checkbox" id="${id}"${on ? ' checked' : ''}><span class="vlab"><b>${title}</b></span></label>`;
      return { live: false, body: check('Nebuliser · the mask', p, top + stepH(3, 'The mask') +
        `<p class="bnote r10-fallback">${icon('wait', 1.8)}<span>${FALLBACK}</span></p>` +
        `<fieldset class="r9-fs"><legend class="hp-h">Tick what you see, in a mirror or on Amma</legend><div class="vlist">${opt('r10-c1', 'The mask covers the nose and mouth', true)}` +
        `${opt('r10-c2', 'It sits below the eyes', true)}${opt('r10-c3', 'The strap holds it in place', false)}</div></fieldset>` +
        acts(btn('Done', 'primary'), btn('Back to the joins')) + fine('Kept as your ticks. The camera stays off for this step.')) };
    }
    // kept
    const body = '<p class="r8-lead">Session check kept for Amma, 18:36.</p>' +
      checks([['ok', '✓', 'Parts', 'The cup, the mask, the tubing seen; the compressor you ticked', '3 + 1'], ['ok', '✓', 'Joins', 'All three ticked', '3 of 3'], ['ok', '✓', 'The mask', 'Checked live', 'Covers']]) +
      tiles([['3', 'Parts seen'], ['1', 'You ticked'], ['3 of 3', 'Joins']]) + acts(btn('Another check', 'primary'), btn('Back')) +
      fine('Kept as numbers and your ticks only. Never a picture.');
    return { live: false, body: check('Nebuliser · session check', p, top + card('r10-kept', 'Kept', chip('ok', 'Saved'), body)) };
  }
  const SCREEN6 = ['setup', 'part', 'joins', 'mask-fit', 'mask-still', 'mask-covers', 'mask-low', 'mask-high', 'mask-unsure', 'checklist', 'kept'];

  // ======================================================================================================================
  // Screen 7: skin (the strictest; never a picture on any result)
  // ======================================================================================================================
  const SK = Object.freeze({
    door: 'Skin tracking is the most private part of Care: open it with your passkey.',
    agree: (n) => `Only with ${n}’s agreement.`,
    colour: ['This measures colour only.', 'It can’t tell why the skin changed. Show your stoma nurse any change that worries you.'],
    gone: 'Numbers only: the photo is gone.',
  });
  const DIRS = ['Top', 'Top right', 'Right', 'Bottom right', 'Bottom', 'Bottom left', 'Left', 'Top left'];
  const REACH = [1.4, 1.9, 1.6, 1.2, 1.0, 1.0, 1.1, 1.3];
  /** The ring drawn from the eight reaches (a radar of 8 axes: the stoma's radius 1 at the disc, 3 at the edge). */
  function ring(reach, o) {
    const sm = o && o.small, cx = sm ? 30 : 180, cy = sm ? 30 : 150, u = sm ? 12 : 40;
    const at = (i, r) => { const a = (i * 45 - 90) * Math.PI / 180; return [cx + r * u * Math.cos(a), cy + r * u * Math.sin(a)]; };
    const grid = sm ? `<circle class="k-grid" cx="${cx}" cy="${cy}" r="${2 * u}"/>` : [2, 3].map((r) => `<circle class="k-grid" cx="${cx}" cy="${cy}" r="${r * u}"/>`).join('') +
      DIRS.map((_, i) => { const [x, y] = at(i, 3); return `<line class="k-grid" x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}"/>`; }).join('') +
      DIRS.map((d, i) => { const [x, y] = at(i, 3.3); const anc = Math.abs(x - cx) < 2 ? 'middle' : x > cx ? 'start' : 'end'; return `<text x="${x.toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="${anc}">${d}</text>`; }).join('') +
      `<text class="k-r" x="${cx + 4}" y="${cy - 2 * u + 12}">2×</text><text class="k-r" x="${cx + 4}" y="${cy - 3 * u + 12}">3×</text>`;
    const poly = reach ? `<polygon class="k-area" points="${reach.map((r, i) => at(i, r).map((v) => v.toFixed(1)).join(',')).join(' ')}"/>` : '';
    const dots = reach && !sm ? reach.map((r, i) => { const [x, y] = at(i, r); return `<circle class="k-dot" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.5"/>`; }).join('') : '';
    const label = reach ? `The colour change's reach in eight directions, as times the stoma's radius: ${DIRS.map((d, i) => `${d.toLowerCase()} ${reach[i]}`).join(', ')}` : 'The ring, waiting for the numbers';
    return `<svg class="r10-ring${sm ? ' sm' : ''}" viewBox="0 0 ${sm ? 60 : 360} ${sm ? 60 : 300}" role="img" aria-label="${label}">${grid}` +
      `${poly}<circle class="k-stoma" cx="${cx}" cy="${cy}" r="${u}"/>${dots}${sm ? '' : `<text class="k-in" x="${cx}" y="${cy + 4}" text-anchor="middle">Stoma</text>`}</svg>`;
  }
  const reachGrid = (reach) => `<div class="r10-reach" role="list">${DIRS.map((d, i) => `<div class="r10-rc" role="listitem"><span>${d}</span><b>${reach[i].toFixed(1)}×</b></div>`).join('')}</div>`;
  const opened = (left) => `<div class="r10-open">${chip('ok', 'Open · ' + left + ' left')}<span class="r10-closes">Closes by itself after 5 minutes.</span>${btn('Close now', '', ' aria-label="Close skin tracking now"')}</div>`;
  const colourLine = () => `<p class="bnote r10-colour"><b>${SK.colour[0]}</b> ${SK.colour[1]}</p>`;
  const door = (lead, sub, again) => `<section class="vt-card r8-card r10-door" aria-labelledby="r10-door-h"><div class="r10-lock" aria-hidden="true">${icon('lock', 1.6)}</div>` +
    `<h3 class="r10-door-h" id="r10-door-h">${lead}</h3><p class="r8-lead">${SK.door}</p>` +
    `<div class="r9-ctl r10-one">${btn(icon('key') + (again ? 'Open again with your passkey' : 'Open with your passkey'), 'primary')}</div>${sub}</section>`;
  function skin(st) {
    const p = PEOPLE.achan;
    if (st === 'door' || st === 'timeout') {
      const t = st === 'timeout';
      const sub = t ? fine('It closed after 5 minutes, so nothing of Achan’s skin tracking is on this screen now.')
        : fine('It opens for 5 minutes, on this device only. Each opening is written to the audit: when, and for whom. Never a number.');
      return { live: false, body: check('Skin tracking', p, door(t ? 'Closed after 5 minutes' : 'Locked', sub, t) +
        fine('The photo is looked at on this phone, then dropped. It is never kept, never sent and never shown on a result.')) };
    }
    if (st === 'agree') {
      const box = `<label class="vopt r10-agree" for="r10-ag"><input class="vin" type="checkbox" id="r10-ag" checked><span class="vlab"><b>Achan agrees to this check today</b><small>Asked at every check</small></span></label>`;
      return { live: false, body: check('Skin tracking', p, opened('4:48') +
        card('r10-ag-card', 'Agreement', chip('', 'Every check'), `<p class="r8-lead">${SK.agree('Achan')}</p>` + box +
          C.steps([['Put a plain white paper beside the area', 'It lets the colours be compared fairly in any light', ''], ['Take the photo, as the stoma nurse shows you', 'On this phone only', ''], ['Tap the paper, then the stoma’s centre, then its edge', 'Then JARVIS measures', '']]) +
          `<div class="r9-ctl r10-one">${btn(icon('shutter') + 'Take the photo', 'primary')}</div>`) + colourLine()) };
    }
    if (st === 'photo') {
      const t = PIC.SKIN_TAPS;
      const over = marks([{ kind: 'box', x: 70, y: 13, w: 24, h: 38, tag: 'White paper' }, { kind: 'circle', x: t.centre[0], y: t.centre[1], w: 27.5, h: 44 },
        { x: t.centre[0], y: t.centre[1], n: 1 }, { x: t.edge[0], y: t.edge[1], n: 2, cls: 'now' }], [[t.centre, t.edge, 'r']]);
      return { live: false, body: check('Skin tracking', p, opened('3:55') +
        stage(PIC.skinPlaceholder(), { cls: 'r10-photo', over, cap: 'Photo · on this phone only', capIcon: 'image' }) +
        checks([['ok', '✓', 'The white paper', 'Tapped', 'Done'], ['ok', '✓', 'The stoma’s centre', 'Tap 1', 'Done'], ['ok', '✓', 'Its edge', 'Tap 2: the radius', 'Done']]) +
        acts(btn('Measure', 'primary'), btn('Retake')) + fine('The photo stays in this phone’s memory only until it is measured. Then it is gone.')), scroll: 'r10-head' };
    }
    if (st === 'measuring') {
      return { live: false, body: check('Skin tracking', p, opened('3:49') +
        card('r10-meas', 'Measuring…', chip('', 'About a second'), meter('Small areas measured', 44, 80, '44 of 80') + ring(null) +
          fine('Each small area is compared with Achan’s own skin further out, never a fixed colour, so every skin tone is measured the same way.'), '', 'status') + colourLine()) };
    }
    if (st === 'result' || st === 'review') {
      const res = card('r10-res', 'Is this right?', chip('', 'Not kept yet'),
        `${tiles([['6.8', 'Colour change'], ['1.9×', 'Furthest reach'], ['Top right', 'Where']])}` +
        `<h4 class="r8-sub-h">How far the change reaches, × the stoma’s radius</h4>${ring(REACH)}${reachGrid(REACH)}` +
        `<p class="r10-gone">${icon('check', 1.8)}<span>${SK.gone}</span></p>` + fine('The ring is drawn from these numbers, never from the photo. The colour change is ΔE against Achan’s own skin further out.'));
      const review = `<section class="hp-sec r8-add" id="r10-review"><h3 class="hp-h">Who is looking?</h3>${seg('Who is looking', ['Achan', 'Stoma nurse', 'You'], 1, 'r10-three')}` +
        `<h3 class="hp-h r10-q">Does this match what you see?</h3>${seg('Does it match', ['Matches what I see', 'Doesn’t match'], st === 'review' ? 0 : -1, 'two r10-match')}` +
        acts(btn('Save', 'primary'), btn('Retake')) + fine('Saved: the eight reaches, the colour change and this answer. Never a picture or a point.') + '</section>';
      return { live: false, body: check('Skin tracking', p, opened(st === 'review' ? '3:20' : '3:42') + res + colourLine() + review), scroll: st === 'review' ? 'r10-review' : null };
    }
    // history, behind the passkey
    const H = [['3 Dec, 18:38', 6.8, REACH, 'Stoma nurse: matches'], ['26 Nov, 10:05', 5.1, [1.3, 1.6, 1.4, 1.1, 1.0, 1.0, 1.0, 1.2], 'Achan: matches'],
      ['19 Nov, 09:40', 4.9, [1.2, 1.5, 1.4, 1.1, 1.0, 1.0, 1.0, 1.1], 'Stoma nurse: doesn’t match'], ['12 Nov, 09:52', 3.2, [1.1, 1.3, 1.2, 1.0, 1.0, 1.0, 1.0, 1.0], 'You: matches']];
    const rows = H.map(([d, c, r, rv]) => `<div class="hp-row r8-sess r10-hist"><span class="r10-mini">${ring(r, { small: true })}</span><div class="hp-txt"><b>${d}</b>` +
      `<small>Change ${c.toFixed(1)} · furthest ${Math.max(...r).toFixed(1)}× · ${rv}</small></div><div class="hp-acts">${btn('Delete', '', ` aria-label="Delete the result of ${d}"`)}</div></div>`).join('');
    return { live: false, body: check('Skin tracking', p, opened('3:12') +
      `<section class="hp-sec r8-add"><h3 class="hp-h">Achan · last 30 days</h3>${fine('4 results. Colour change 3.2 on 12 Nov, 6.8 today. Each with its reviewer’s answer.')}${rows}` +
      fine('Kept 30 days (Settings). Deleting one asks first; deleting all is in Privacy, with your passkey.') + '</section>' + colourLine()) };
  }
  const SCREEN7 = ['door', 'agree', 'photo', 'measuring', 'result', 'review', 'history', 'timeout'];

  /** A page: the Camera panel with the Care tab chosen, its body from build(st). A check fills the phone's screen (the
   *  Kitchen coaches' #p-camera.r8-full); Readings and Settings stay in the panel, under the eight tabs. */
  function page(build, o) {
    const { camFrame, laptop, phone, P, scrollTo } = window.R9;
    const out = build(P.st), full = !(o && o.inPanel);
    const cam = { id: 'camera', title: 'Camera', icon: 'camera', meta: out.live ? 'On' : 'Off', metaCls: out.live ? 'ok' : '', bodyId: 'cameraBody', body: camFrame('care', out.body) };
    const chip = out.live ? 'Camera on' : '';
    if (P.v === 'phone') phone(full ? { full: true, panel: cam, chip } : { panel: cam, chip });
    else laptop({ panels: [Object.assign(cam, { front: true, x: 600, y: 116, w: 420, h: 876 })], chip, log: (o && o.log) || 'Console online' });
    requestAnimationFrame(() => { if (out.scroll) scrollTo(out.scroll, 4); });
  }

  window.R10C2 = Object.freeze({ page,
    nebuliser: (st) => nebuliser(SCREEN6.includes(st) ? st : 'part'),
    skin: (st) => skin(SCREEN7.includes(st) ? st : 'door'),
    SCREEN6, SCREEN7,
  });
}());
