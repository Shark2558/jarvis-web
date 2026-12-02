// docs/plans/r10-mockups/tools/care.js -- the R10 Care pane's pieces for M1's four mockup pages (Camera -> Care home,
// Add a person and their yes, Thermometer, Fall survey), drawn with the console's own classes: the Camera panel's frame
// (.hp-tabs, eight tabs 4 + 4), the built Kitchen pane's coach pieces (console-kitchen.css: .r9-head, .r9-stage,
// .r9-corners, .r9-cap, .r9-hint, .r9-ctl, .r9-shot, .r9-tips, .r9-steps), the Desk pane's rows (.hp-sec, .hp-row.r8-sess),
// the cards (.vt-card.r8-card, amber .r8-warn, .vt-chip with data-status), the BP card's pieces (.r8-bpnum's look, the
// urgent box .bnote.bad.r8-bp-steps, the category line .r8-bp-cat, the chart .r8-bp-chart and .r8-bp-every), .seg,
// .vlist/.vopt, label.hp-field, .minput, .lerr, .r8-checks, .tiles, .bnote, .r8-promise and the confirm dialog
// .bdialog; tools/r10-common.css places them. Every fixed line is the R10 plan's (docs/plans/r10-care.md v10.0.1,
// section 6.2); the CDC's questions and tips are the STEADI brochure's own (2017). Fixed example data for Thu 3 Dec 2026,
// 19:05 IST, an evening at home. Mockups only: nothing here is product code. Needs tools/deck.js (window.R9) and
// tools/carepics.js (window.R10PIC).
(function () {
  'use strict';
  const { icon, chip, btn, esc } = window.R9;
  const PIC = window.R10PIC;
  // ---- the plan's fixed lines (6.2), word for word -------------------------------------------------------------------
  const L = Object.freeze({
    stays: 'Pictures stay on this device.', kept: 'Only the numbers you confirm are kept.',
    notMed: 'Not medical advice.', doctor: 'Talk to your doctor about any care decision.',
    sos: ['In an emergency, call 112', ' (India’s Emergency Response Support System).'],
    empty: 'Care is for you until you add someone, with their yes.',
    fit: 'Fit the thermometer’s screen inside the corners, flat and steady.', right: 'Is this right?',
    unread: 'I can’t read that screen. Please type the number, or hold it steady and retake.',
    letters: 'The screen shows letters, not a number. Measure again, then retake.',
    body: 'That doesn’t look like a body temperature. Check the screen, then retake or type it.',
    adults: '38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026).',
    children: '38 °C or above: a high temperature (by NHS, High temperature (fever) in children, 2024).',
    reading: 'Talk to your doctor about this reading.',
    urgent: 'The NHS (High temperature (fever) in children, 2024) says a baby this age with this temperature needs urgent medical advice. Talk to your doctor now.',
    inspect: ['This is not a safety inspection.', ' It points out what the camera can see; you decide what to change.'],
    cantSee: 'I can’t see rugs, cords or wires, wet floors, loose steps or handrails: please tick those yourself.',
    blurred: 'Faces and personal things are blurred on this screen. The photo is never kept or sent.',
    cdc: 'Questions and tips from the CDC’s STEADI checklist, Check for Safety (2017).',
    dim: 'The photo looks dim: is the room this dark at night?',
  });
  const PEOPLE = ['Me', 'Amma', 'Achan', 'Anu']; // the same made-up people as screens 5-8 (Achan), and a baby (Anu) for the NHS's rows

  // ---- small builders --------------------------------------------------------------------------------------------------
  const slug = (s) => String(s).replace(/\W+/g, '').toLowerCase();
  const ico = (name, label, cls, extra) => `<button class="btn lift sact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${icon(name, 1.8)}${label}</button>`;
  const seg = (name, opts, sel, cls, id) => `<div class="seg${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''} role="radiogroup" aria-label="${esc(name)}">` +
    opts.map((o, i) => `<input class="opt-in" type="radio" name="r10-${slug(name)}" id="r10-${slug(name)}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r10-${slug(name)}-${i}">${o}</label>`).join('') + '</div>';
  const card = (id, title, chipHtml, body, cls, role) => `<section class="vt-card r8-card${cls ? ' ' + cls : ''}" id="${id}" aria-labelledby="${id}-h"${role ? ` role="${role}"` : ''}>` +
    `<div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const acts = (...b) => `<div class="sacts">${b.join('')}</div>`;
  const row = (name, what, act, tag, id) => `<div class="hp-row r8-sess"${id ? ` id="${id}"` : ''}><div class="hp-txt"><b>${name}${tag || ''}</b><small>${what}</small></div><div class="hp-acts">${act}</div></div>`;
  const field = (label, control, id) => `<label class="hp-field"${id ? ` id="${id}"` : ''}><span class="snote">${label}</span>${control}</label>`;
  const select = (opts, sel) => `<select class="minput">${opts.map((o, i) => `<option${i === sel ? ' selected' : ''}>${o}</option>`).join('')}</select>`;
  const checks = (rows) => `<ul class="r8-checks">${rows.map(([cls, mark, name, small, word]) => `<li class="${cls}"><span class="r8-mark" aria-hidden="true">${mark}</span>` +
    `<span>${name}${small ? `<small>${small}</small>` : ''}</span><em>${word}</em></li>`).join('')}</ul>`;
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;

  /** Every Care screen's two fixed lines (6.2), in the coaches' promise box. */
  const promise = () => `<p class="r8-promise r10-promise">${icon('eye')}<span><span><b>${L.stays}</b> ${L.kept}</span><span><b>${L.notMed}</b> ${L.doctor}</span></span></p>`;
  /** The Care pane's root; the Kitchen pane's coach pieces come from console-kitchen.css (builder D loads it, as the
   *  Kitchen pane does), the Care pane's own places from tools/r10-common.css (console-care.css). */
  const pane = (inner, full) => `<div class="r10-care care-pane${full ? ' r10-check' : ''}">${inner}</div>`;
  /** A check's (or a sub-view's) head row: Back and its name, the person named (D3: before Start). */
  const head = (title, who, live) => `<div class="r9-head${live ? ' r9-live' : ''}">${ico('back', 'Back', 'r9-back')}<h3 class="r9-title">${title}${who ? ' · ' + who : ''}</h3></div>`;

  // ---- screen 1: Camera -> Care home ----------------------------------------------------------------------------------
  const CHECKS1 = [
    ['thermo', 'Thermometer reading', 'Photograph a digital thermometer’s screen; you confirm the number'],
    ['falls', 'Fall hazards at home', 'Photograph a room from its doorway; you tick what the camera can’t see'],
  ];
  const CHECKS2 = [
    ['sleep', 'Sleep-study camera', 'Is the whole bed, and the person on it, in view, lit and steady?'],
    ['incline', 'Bed incline', 'The backrest’s angle, with your phone flat on it'],
    ['nebuliser', 'Nebuliser', 'The parts you show, the joins you tick, where the mask sits'],
    ['skin', 'Skin', 'Colour around a stoma, as numbers only', chip('', 'Passkey')],
  ];
  const start = (name, who) => btn('Start', '', ` aria-label="Start ${esc(name)} for ${esc(who)}"`);
  function whoSec(st) {
    if (st === 'empty') {
      return '<section class="hp-sec r10-who" id="r10-who"><h3 class="hp-h">Whose care</h3>' +
        `<p class="bnote r10-empty">${L.empty}</p>${acts(ico('plus', 'Add a person', 'r10-add'))}</section>`;
    }
    const sel = st === 'me' ? 0 : 1;
    const line = sel === 0 ? '<p class="sfine r10-wholine">Your own checks: no yes is needed for you.</p>'
      : '<p class="sfine r10-wholine">Amma · family · adult · <span class="r10-nw">yes given 1 Dec 2025</span></p>';
    return `<section class="hp-sec r10-who" id="r10-who"><h3 class="hp-h">Whose care</h3>${seg('Whose care', PEOPLE, sel, 'r10-people')}${line}` +
      acts(ico('plus', 'Add a person', 'r10-add'), sel ? btn('Edit Amma', '', ' aria-label="Edit Amma, or remove Amma"') : '') + '</section>';
  }
  function dueCard() {
    return card('r10-due', 'Amma’s yearly yes', chip('amber', 'Due'),
      '<p class="r8-lead">Still OK to keep Amma’s care readings?</p>' +
      '<p class="sfine">Amma said yes on 1 Dec 2025. Ask Amma again before you tap. Care asks once a year, as Faces does.</p>' +
      acts(btn('Yes, still OK', 'primary', ' aria-label="Amma says yes again"'), btn('Remove Amma')), 'r8-warn');
  }
  function home(st) {
    const who = st === 'empty' || st === 'me' ? 'you' : 'Amma';
    const one = `<section class="hp-sec r8-add r10-group" id="r10-g1"><h3 class="hp-h">Checks for ${who}</h3>` +
      CHECKS1.map(([id, name, what]) => row(name, what, start(name, who), '', 'r10-c-' + id)).join('') + '</section>';
    const two = '<section class="hp-sec r8-add r10-group" id="r10-g2"><h3 class="hp-h">Set-up and skin checks</h3>' +
      '<p class="sfine r10-for">For someone at home who uses one.</p>' +
      CHECKS2.map(([id, name, what, tag]) => row(name, what, start(name, who), tag, 'r10-c-' + id)).join('') + '</section>';
    const more = st === 'empty' ? '' : '<section class="hp-sec r8-add" id="r10-more"><h3 class="hp-h">Readings and settings</h3>' +
      row('Readings', `${who === 'you' ? 'Your' : 'Amma’s'} last 30 days: ${who === 'you' ? '3 readings' : '10 readings, 1 survey'}`, btn('Open', '', ' aria-label="Open readings"')) +
      row('Settings', 'How long each kind is kept, the unit, a clinician’s bed angle', btn('Open', '', ' aria-label="Open settings"')) + '</section>';
    const sos = `<p class="bnote r10-sos" id="r10-sos"><b>${L.sos[0]}</b>${L.sos[1]}</p>`;
    return pane(promise() + whoSec(st) + (st === 'due' ? dueCard() : '') + one + two + more + sos);
  }

  // ---- screen 2: Add a person and their yes ---------------------------------------------------------------------------
  const AGES = ['Adult', 'Child', 'Baby, 3 to 6 months', 'Baby, under 3 months'];
  const ADULT = (n) => `${n} agreed that JARVIS may keep their care readings on my account: numbers only, never a picture. It is not medical advice. ${n} can ask me to delete them at any time.`;
  const CHILD = (n) => `${n} is under 18 and I am their parent or legal guardian (or have their parent’s agreement). JARVIS may keep ${n}’s care readings on my account: numbers only, never a picture, not medical advice; I can delete them at any time.`;
  function ages(sel) {
    return `<fieldset class="r10-fs"><legend class="snote">Age group <span class="r10-soft">(the NHS’s rows need it; never a birth date)</span></legend>${seg('Age group', AGES, sel, 'r10-ages')}</fieldset>` +
      '<p class="sfine r10-agenote">A child is under 18. A baby’s age group is asked again at each reading.</p>';
  }
  function yes(name, child, ticked, err) {
    const id = 'r10-yes-err';
    return '<section class="hp-sec r10-yes" id="r10-yes"><h3 class="hp-h">' + (child ? 'A parent’s or guardian’s yes' : `${name}’s own yes`) + '</h3>' +
      `<p class="sfine">${child ? `You tick this as ${name}’s parent or legal guardian.` : `Read this to ${name}. ${name} ticks it.`}</p>` +
      `<blockquote class="r10-stmt">${child ? CHILD(name) : ADULT(name)}</blockquote>` +
      `<label class="vopt r10-tick${err ? ' r10-bad' : ''}"><input class="vin" type="checkbox"${ticked ? ' checked' : ''}${err ? ` aria-invalid="true" aria-describedby="${id}"` : ''}>` +
      `<span class="vlab"><b>${child ? 'I confirm this' : `${name} agrees`}</b><small>${child ? 'Parent or legal guardian' : `Ticked by ${name}`}</small></span><span></span></label>` +
      (err ? `<p class="lerr" id="${id}" role="alert">${err}</p>` : '') + '</section>';
  }
  function personForm(o) {
    return field('Name <span class="r10-soft">(your words, up to 40 letters)</span>', `<input class="minput" type="text" maxlength="40" value="${o.name}" autocomplete="off">`) +
      field('Relation', select(['family', 'friend', 'helper', 'other'], 0)) + ages(o.age) +
      field('Link to someone in Faces <span class="r10-soft">(optional)</span>', select(o.face ? ['Amma (in Faces)', 'Not linked'] : ['Not linked', 'Amma (in Faces)'], 0)) +
      `<p class="sfine r10-linknote">${o.face ? 'The name comes from Faces. A yes to face recognition is not a yes to care readings: it is asked here.' : 'Linking only fills in the name. It never skips the yes.'}</p>`;
  }
  function addPerson(st) {
    if (st === 'remove') return removeView();
    const child = st === 'child', name = child ? 'Anu' : 'Amma';
    const err = st === 'refused' ? 'Tick the statement first: Care keeps nothing for Amma without Amma’s yes.' : '';
    const foot = st === 'refused' ? '<p class="bnote r10-rules">An adult agrees for themselves; a parent or guardian can’t agree for them. A child’s yes is a parent’s or legal guardian’s.</p>' : '';
    return pane(head('Add a person') + promise() + personForm({ name, age: child ? 2 : 0, face: !child }) + yes(name, child, st !== 'refused', err) + foot +
      acts(btn('Save', 'primary'), btn('Cancel')) + `<p class="sfine">Nothing is kept for ${name} until this is ticked and saved.</p>`, true);
  }
  function removeView() {
    const body = head('Edit', 'Amma') + promise() + personForm({ name: 'Amma', age: 0, face: true }) +
      '<section class="hp-sec r10-remove" id="r10-remove"><h3 class="hp-h">Remove</h3>' +
      '<p class="sfine">Deletes Amma and everything of Amma’s in Care: the yes, the readings, the checks and the skin results. You will be asked for your passkey.</p>' +
      acts(btn('Remove Amma', '', ' aria-haspopup="dialog"')) + '</section>';
    const dlg = '<div class="r10-scrim" aria-hidden="true"></div><dialog class="bdialog r10-dlg" open role="alertdialog" aria-labelledby="r10-dlg-h" aria-describedby="r10-dlg-p">' +
      '<h2 id="r10-dlg-h">Remove Amma?</h2><p class="strong" id="r10-dlg-p">Amma’s yes, readings, checks and skin results are deleted now. This can’t be undone.</p>' +
      '<p>You will be asked for your passkey.</p><div class="actions"><button class="btn" type="button">Keep Amma</button><button class="btn danger" type="button">Remove Amma</button></div></dialog>';
    return { body: pane(body, true), extra: dlg };
  }

  // ---- screen 3: Thermometer ------------------------------------------------------------------------------------------
  const TCHIPS = { confirm: ['', 'Not kept yet'], correct: ['', 'Not kept yet'], unread: ['amber', 'Can’t read'], letters: ['amber', 'Can’t read'],
    implausible: ['amber', 'Can’t read'], kept: ['ok', 'Kept'], baby: ['red', 'NHS urgent row'] };
  const temp = (v, unit, k, small) => `<div class="r10-temp"><span class="k">${k}</span><b>${v}<span>${unit}</span></b>${small ? `<small>${small}</small>` : ''}</div>`;
  const shot = (pic, lead, rest) => `<div class="r9-shot"><div class="r9-thumb r10-thumb" aria-hidden="true">${pic}</div><p><b>${lead}</b>${rest}</p></div>`;
  const urgent = (text) => `<div class="bnote bad r8-bp-steps" role="alert"><h4>Read this first</h4><p>${text}</p></div>`;
  function shoot() {
    return '<div class="r9-shoot"><div class="r9-stage r10-stage">' + PIC.thermo({ text: '37.8', unit: 'C' }) +
      '<div class="r9-corners r10-wide" aria-hidden="true"><i></i><i></i><i></i><i></i></div>' +
      `<div class="r9-cap"><span>${icon('eye')}Live view · on this phone only</span></div></div>` +
      `<p class="r9-hint">${L.fit}</p><p class="snote r10-status" role="status">Hold it still; the picture is looked at on this phone.</p>` +
      `<div class="r9-ctl">${ico('shutter', 'Take the photo', 'primary')}${ico('image', 'Choose a photo')}${btn('Type it instead')}</div></div>`;
  }
  const NOT_YET = '<p class="sfine">Nothing is kept until you confirm.</p>';
  const NOTHING = '<p class="sfine">Nothing was kept from this photo.</p>';
  function thermoCard(st) {
    const [cs, cw] = TCHIPS[st];
    const ch = chip(cs, cw);
    if (st === 'confirm') {
      return card('r10-th', 'Thermometer reading', ch, shot(PIC.thermo({ text: '37.8', unit: 'C', thumb: true }), 'Looked at on this phone.', ' Compare the number with the screen, then tap.') +
        `<p class="r8-lead r10-ask">${L.right}</p>` + temp('37.8', '°C', 'Amma · temperature', 'read by the camera · °C from the screen') +
        acts(btn('Confirm', 'primary'), btn('Correct'), btn('Retake')) + NOT_YET, 'r10-th');
    }
    if (st === 'correct') {
      return card('r10-th', 'Thermometer reading', ch, '<p class="r8-lead r10-ask">Change what the camera read.</p>' +
        `<div class="r10-typed">${field('Temperature <span class="r10-soft">(32.0 to 43.9 °C)</span>', '<input class="minput" type="text" inputmode="decimal" value="37.8" autocomplete="off" aria-describedby="r10-th-err">')}` +
        `<div class="r10-unit"><span class="snote">Unit</span>${seg('Unit', ['°C', '°F'], 0, 'two', 'r10-unitseg')}</div></div>` +
        '<p class="lerr" id="r10-th-err" role="alert"></p>' +
        '<p class="sfine">The camera saw °C on the screen. °F readings are kept as °C and shown your way.</p>' +
        acts(btn('Confirm', 'primary'), btn('Cancel')) + NOT_YET, 'r10-th');
    }
    if (st === 'unread' || st === 'letters' || st === 'implausible') {
      const pic = { unread: { text: '37.8', unit: 'C', glare: true }, letters: { text: 'Lo', unit: '' }, implausible: { text: '25.4', unit: 'C' } }[st];
      const lead = { unread: L.unread, letters: L.letters, implausible: L.body }[st];
      const cause = { unread: ' A lamp’s glare covers the screen.', letters: ' It shows “Lo”.', implausible: ' It shows 25.4 °C, the room’s air, not a body.' }[st];
      const ways = st === 'unread' ? [btn('Type the number', 'primary'), btn('Retake'), ico('image', 'Choose a photo')]
        : [btn('Retake', 'primary'), btn('Type the number'), ico('image', 'Choose a photo')];
      return card('r10-th', 'Can’t read this one', ch, shot(PIC.thermo(Object.assign({ thumb: true }, pic)), lead, cause) + acts(...ways) + NOTHING, 'r8-warn r10-th', 'status');
    }
    if (st === 'kept') {
      return card('r10-th', 'Thermometer reading', ch, '<p class="r8-lead r10-ask">Amma’s reading is kept.</p>' +
        temp('38.4', '°C', 'Amma · temperature', 'today 19:05 · read by the camera') +
        `<p class="r8-bp-cat">${L.adults}</p><p class="r10-doc">${L.reading}</p>` + trend() +
        acts(btn('Read another', 'primary'), btn('Done')), 'r10-th');
    }
    // a baby: the age group asked again at this reading; the NHS's urgent row first (on the proposal, as the BP card does)
    return card('r10-th', 'Thermometer reading', ch, urgent(L.urgent) + `<p class="r8-lead r10-ask">${L.right}</p>` +
      temp('39.2', '°C', 'Anu · temperature', 'read by the camera · °C from the screen') +
      `<fieldset class="r10-fs r10-agenow"><legend class="snote">Anu’s age group today <span class="r10-soft">(asked at each reading of a baby)</span></legend>${seg('Anu’s age group today', ['Under 3 months', '3 to 6 months', 'Child'], 1, 'r10-three')}</fieldset>` +
      `<p class="r8-bp-cat">${L.children}</p><p class="r10-doc">${L.reading}</p>` +
      acts(btn('Confirm', 'primary'), btn('Correct'), btn('Retake')) + NOT_YET, 'r8-bp-alert r10-th');
  }
  // Amma's last 10 readings, oldest first: [day label, time, tenths of a °C, how]
  const SERIES = [['24 Nov', '08:10', 367, 'Camera'], ['25 Nov', '08:05', 366, 'Camera'], ['26 Nov', '20:40', 369, 'Typed'], ['27 Nov', '08:20', 368, 'Camera'],
    ['28 Nov', '21:00', 371, 'Camera'], ['30 Nov', '08:15', 368, 'Camera'], ['1 Dec', '20:30', 374, 'Camera'], ['2 Dec', '21:10', 379, 'Camera'],
    ['3 Dec', '07:40', 378, 'Camera'], ['3 Dec', '19:05', 384, 'Camera']];
  const DAYX = { '24 Nov': 0, '25 Nov': 1, '26 Nov': 2, '27 Nov': 3, '28 Nov': 4, '30 Nov': 6, '1 Dec': 7, '2 Dec': 8, '3 Dec': 9 };
  function trend() {
    const G = { W: 320, H: 132, L: 34, R: 40, T: 10, B: 22 }, w = G.W - G.L - G.R, h = G.H - G.T - G.B, lo = 360, hi = 390;
    const x = (d, t) => (G.L + ((DAYX[d] + Number(t.slice(0, 2)) / 24) / 10) * w).toFixed(1), y = (v) => (G.T + ((hi - v) / (hi - lo)) * h).toFixed(1);
    let g = '';
    [lo, hi].forEach((v) => { g += `<line class="r8-bp-grid" x1="${G.L}" x2="${G.L + w}" y1="${y(v)}" y2="${y(v)}"/><text x="${G.L - 5}" y="${Number(y(v)) + 3}" text-anchor="end">${(v / 10).toFixed(1)}</text>`; });
    g += `<text x="${G.L}" y="${G.H - 6}">24 Nov</text><text x="${G.L + w}" y="${G.H - 6}" text-anchor="end">Today</text>`;
    g += `<path class="r8-bp-line top" d="${SERIES.map(([d, t, v], i) => (i ? 'L' : 'M') + x(d, t) + ' ' + y(v)).join(' ')}"/>`;
    g += SERIES.map(([d, t, v]) => `<circle class="r8-bp-dot top" cx="${x(d, t)}" cy="${y(v)}" r="4"><title>${d} ${t}: ${(v / 10).toFixed(1)} °C</title></circle>`).join('');
    const last = SERIES[SERIES.length - 1];
    g += `<text class="r8-bp-lab" x="${G.L + w + 8}" y="${Number(y(last[2])) + 3}">°C</text>`;
    const rows = SERIES.slice().reverse().map(([d, t, v, how]) => `<tr><td>${d}, ${t}</td><td>${(v / 10).toFixed(1)}</td><td>${how}</td></tr>`).join('');
    return '<div class="r8-bp-trend r10-trend"><h4 class="r8-sub-h">Amma’s last 10 readings</h4>' +
      '<p class="sfine r10-sum">From 36.6 to 38.4 °C between 24 Nov and today; today’s is the highest.</p>' +
      `<svg viewBox="0 0 ${G.W} ${G.H}" class="r8-bp-chart" role="img" aria-label="Amma’s temperature: 10 readings from 24 Nov to today, from 36.6 to 38.4 °C. Every reading is listed below.">${g}</svg>` +
      `<details class="r8-bp-every"><summary>Every reading (10)</summary><table class="r8-bp-table"><thead><tr><th scope="col">Date</th><th scope="col">°C</th><th scope="col">How</th></tr></thead><tbody>${rows}</tbody></table></details></div>`;
  }
  function thermometer(st) {
    const who = st === 'baby' ? 'Anu' : 'Amma';
    const body = st === 'take' ? shoot() : thermoCard(st);
    return pane(head('Thermometer', who, st === 'take') + promise() + body, true);
  }

  // ---- screen 4: Fall survey ------------------------------------------------------------------------------------------
  const inspect = () => `<p class="bnote r10-inspect">${icon('warn', 1.8)}<span><b>${L.inspect[0]}</b>${L.inspect[1]}</span></p>`;
  const ROOMS = ['Bedroom', 'Bathroom', 'Kitchen', 'Hall', 'Stairs', 'Living room', 'Other'];
  // the CDC's STEADI questions and tips for a bedroom that the camera can't answer (the floors' and the bedrooms')
  const CDC = [
    ['rugs', 'Do you have throw rugs on the floor?', 'Remove the rugs, or use double-sided tape or a non-slip backing so the rugs won’t slip.', true],
    ['floor', 'Are there papers, shoes, books, or other objects on the floor?', 'Pick up things that are on the floor. Always keep objects off the floor.', false],
    ['cords', 'Do you have to walk over or around wires or cords (like lamp, telephone, or extension cords)?', 'Coil or tape cords and wires next to the wall so you can’t trip over them. If needed, have an electrician put in another outlet.', true],
    ['lamp', 'Is the light near the bed hard to reach?', 'Place a lamp close to the bed where it’s easy to reach.', false],
    ['night', 'Is the path from your bed to the bathroom dark?', 'Put in a nightlight so you can see where you’re walking. Some nightlights go on by themselves after dark.', true],
  ];
  function photoFig() {
    // the floor line (55 % down, draggable), the path (the floor's middle third), the findings' numbers
    return '<figure class="r10-still" id="r10-still">' + PIC.room({ dim: true }) + '<figcaption>Photo 1 of 3 · the doorway</figcaption>' +
      '<div class="r10-marks" aria-hidden="true">' +
      '<div class="r10-path" style="left:33.3%;width:33.4%;top:55%"><span class="r10-tag r10-pathtag">Path</span></div>' +
      '<div class="r10-floor" style="top:55%"><span class="r10-tag">Floor line</span><span class="r10-grab">' + icon('up', 1.8) + '</span></div>' +
      '<span class="r10-num" style="left:41.5%;top:66%">1</span><span class="r10-num" style="left:55%;top:80%">2</span><span class="r10-num" style="left:43%;top:86%">3</span>' +
      '</div></figure>' +
      `<p class="sfine r10-blurred">${L.blurred}</p>` +
      '<p class="sfine">Drag the floor line or the path’s sides if they’re wrong; Tab to one and use the arrow keys to move it.</p>';
  }
  const answer = (name, sel, opts) => seg(name, opts || ['Yes, a hazard', 'Not a hazard'], sel, 'two r10-ans');
  function findings() {
    const item = (n, b, s, sel, opts) => `<li><div class="r10-fhead"><span class="r10-num">${n}</span><span><b>${b}</b><small>${s}</small></span></div>${answer('Photo 1, finding ' + n, sel, opts)}</li>`;
    return '<section class="hp-sec r10-finds-sec" id="r10-finds"><h3 class="hp-h">What the camera can see in photo 1</h3><ol class="r10-finds">' +
      item(1, 'Furniture in the way', 'A chair covers part of the path.', 0) +
      item(2, 'Something on the floor', 'A bag on the floor, by the bed.', 1) +
      item(3, 'A pet in the way', 'A cat on the path.', -1) +
      `<li><div class="r10-fhead"><span class="r10-num r10-q">?</span><span><b>${L.dim}</b><small>Phones brighten dim rooms, so I ask.</small></span></div>${answer('Is the room this dark at night', -1, ['Yes, this dark', 'No, lighter'])}</li>` +
      '</ol>' + acts(btn('Next photo', 'primary'), btn('Retake'), btn('Tick the rest')) + '</section>';
  }
  function ticks() {
    return '<section class="hp-sec r10-ticks" id="r10-ticks"><h3 class="hp-h">Bedroom: what you tick</h3>' +
      `<p class="bnote r10-cant">${L.cantSee}</p><div class="vlist">` +
      CDC.map(([id, q, tip, on]) => `<label class="vopt"><input class="vin" type="checkbox"${on ? ' checked' : ''}><span class="vlab"><b>${q}</b>${on ? `<small><span class="r10-tip">CDC tip</span> ${tip}</small>` : ''}</span><span></span></label>`).join('') +
      `</div><p class="sfine r10-src">${L.cdc}</p>` + acts(btn('Save', 'primary'), btn('Back to the photos')) + '</section>';
  }
  function surveyKept() {
    return card('r10-fk', 'Bedroom survey', chip('ok', 'Kept'), '<p class="r8-lead">Amma’s bedroom survey is kept.</p>' +
      '<p class="sfine">The photos are gone. Kept: the room, your answers and your ticks.</p>' +
      tiles([['2', 'hazards you confirmed'], ['1', 'not a hazard'], ['3', 'you ticked']]) +
      '<h4 class="r8-sub-h">What the camera saw</h4>' +
      checks([['warn', '◆', 'Furniture in the way', 'A chair on the path', 'Yes, a hazard'], ['warn', '◆', 'A pet in the way', 'A cat on the path', 'Yes, a hazard'],
        ['ok', '✓', 'Something on the floor', 'A bag by the bed', 'Not a hazard'], ['', '·', 'The photo looked dim', 'Lighter at night, you said', 'Not this dark']]) +
      '<h4 class="r8-sub-h">What you ticked</h4>' +
      checks(CDC.filter((c) => c[3]).map(([, q, tip]) => ['warn', '◆', q, `<span class="r10-tip">CDC tip</span> ${tip}`, 'Ticked'])) +
      `<p class="sfine r10-src">${L.cdc}</p>` + acts(btn('Another room', 'primary'), btn('Done')), 'r10-fk');
  }
  function survey(st) {
    let body;
    if (st === 'room') {
      body = `<section class="hp-sec r10-room" id="r10-room"><h3 class="hp-h">Which room?</h3>${seg('Which room', ROOMS, 0, 'r10-rooms')}` +
        '<ol class="r9-steps r10-plan"><li><b>The doorway</b><small>Stand in the doorway; the whole floor in the photo.</small></li>' +
        '<li><b>The way through</b><small>Where Amma walks across the room.</small></li><li><b>The bed or the bath</b><small>If it helps. Up to 3 photos a room.</small></li></ol>' +
        `<p class="sfine r10-blurred">${L.blurred}</p>` +
        `<div class="r9-ctl r10-one">${ico('shutter', 'Start', 'primary', ' aria-label="Start the camera for the bedroom"')}${ico('image', 'Choose a photo')}</div></section>`;
    } else if (st === 'photo' || st === 'findings') body = photoFig() + findings();
    else if (st === 'ticks') body = ticks();
    else body = surveyKept();
    return pane(head('Fall hazards', 'Amma') + promise() + inspect() + body, true);
  }

  window.R10C = Object.freeze({ home, addPerson, thermometer, survey, L });
}());
