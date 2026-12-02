// docs/plans/r10-mockups/tools/care-b.js -- R10 mockup agent M2: the Care pane's shared pieces (window.R10C) and
// screens 5 (sleep-study set-up and bed incline) and 8 (Readings and Settings); tools/care-b2.js adds screens 6 and 7.
// Drawn with the console's own classes only: the Kitchen pane's coach flow (console-kitchen.css: .r9-head, .r9-stage,
// .r9-corners, .r9-cap, .r9-hint, .r9-ctl, .r9-steps, .r9-shot, .r9-tips, .r9-fs; console-kitchen-camera.css: .r91-kit),
// console-coach.css (.r8-promise, .vt-card.r8-card, .r8-warn, .r8-lead, .r8-big, .r8-checks, .r8-bp-chart, .r8-bp-key,
// .r8-bp-every, .r8-sub-h, #p-camera.r8-full), the Helpers frame (.hp-sec, .hp-h, .hp-row, .hp-txt, .hp-acts), .vt-chip,
// .tiles, .mbar, .seg, .vopt, .minput, .bnote, .btn.sact, and tools/r10b-common.css for what Care adds. It follows the
// R10 plan (docs/plans/r10-care.md v10.0.1 on r10-plan): sections 3 (D3, D8, D9, D4, D5), 4.3, 4.6 and 6.2's fixed
// lines, word for word. Fixed example data for Thu 3 Dec 2026, an evening at home; the people are made up.
// Mockups only: nothing here is product code. Needs tools/deck.js (window.R9) and tools/pics-b.js (window.R10PIC).
(function () {
  'use strict';
  const { icon, chip, btn, esc } = window.R9;
  const PIC = window.R10PIC;
  // made-up people (the plan's D2: Me, and people he adds once, each with their own yes)
  const PEOPLE = Object.freeze({
    amma: { name: 'Amma', rel: 'Family', age: 'Adult', clin: [30, 45] },
    achan: { name: 'Achan', rel: 'Family', age: 'Adult', clin: null },
  });

  // ---- the plan's fixed lines (section 6.2), word for word -------------------------------------------------------------
  const L = Object.freeze({
    sleepFirst: ['Your sleep clinic’s instructions come first.', 'This checks only what the camera will see.'],
    blurred: 'Faces and personal things are blurred on this screen. The photo is never kept or sent.', // the survey's line, reused (4.3: the sleep set-up's photos are blurred too)
    cutLeft: 'The bed is cut off on the left: move the camera back or turn it left.',
    angleOnly: ['This measures the angle only.', 'Your clinician decides the angle.'],
    unset: 'Your clinician’s angle isn’t set. JARVIS never suggests one.',
    range: (word, a, b) => `${word} the ${a}–${b}° your clinician set.`,
    backrest: (deg) => `Backrest: about ${deg}°.`,
  });

  // ---- small builders ------------------------------------------------------------------------------------------------
  const slug = (s) => String(s).replace(/\W+/g, '');
  const seg = (name, opts, sel, cls, id) => `<div class="seg${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''} role="radiogroup" aria-label="${esc(name)}">` +
    opts.map((o, i) => `<input class="opt-in" type="radio" name="r10-${slug(name)}" id="r10-${slug(name)}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r10-${slug(name)}-${i}">${o}</label>`).join('') + '</div>';
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;
  const big = (value, unit) => `<div class="r8-big"><b>${value}</b><span>${unit}</span></div>`;
  const card = (id, title, chipHtml, body, cls, role) => `<section class="vt-card r8-card${cls ? ' ' + cls : ''}" id="${id}" aria-labelledby="${id}-h"${role ? ` role="${role}"` : ''}>` +
    `<div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const checks = (rows) => `<ul class="r8-checks">${rows.map(([cls, mark, name, small, word]) => `<li class="${cls}"><span class="r8-mark" aria-hidden="true">${mark}</span>` +
    `<span>${name}${small ? `<small>${small}</small>` : ''}</span><em>${word}</em></li>`).join('')}</ul>`;
  const acts = (...b) => `<div class="sacts">${b.join('')}</div>`;
  const steps = (list, cls) => `<ol class="r9-steps${cls ? ' ' + cls : ''}">${list.map(([t, s, st]) => `<li class="${st === 'done' ? 'done' : st === 'now' ? 'r91-now' : ''}"${st === 'now' ? ' aria-current="step"' : ''}><b>${t}</b>${s ? `<small>${s}</small>` : ''}</li>`).join('')}</ol>`;
  const fine = (t, cls) => `<p class="sfine${cls ? ' ' + cls : ''}">${t}</p>`;
  const meter = (label, now, max, word) => `<div class="r8-bar"><div class="rhead"><span class="k nw">${label}</span><span class="k">${word}</span></div>` +
    `<div class="mbar" role="meter" aria-valuemin="0" aria-valuemax="${max}" aria-valuenow="${now}" aria-label="${esc(label)}"><i style="width:${Math.round(now / max * 100)}%"></i></div></div>`;

  /** Every Care screen's two lines (6.2), in the console's promise box (.r8-promise, the eye). */
  const promise = () => `<p class="r8-promise r10-promise">${icon('eye')}<span><span class="r10-pl"><b>Pictures stay on this device.</b> Only the numbers you confirm are kept.</span>` +
    '<span class="r10-pl"><b>Not medical advice.</b> Talk to your doctor about any care decision.</span></span></p>';
  /** A check names its person (D3). */
  const who = (p) => `<p class="r10-who">${icon('person')}<span>For <b>${esc(p.name)}</b> · ${p.rel} · ${p.age}</span></p>`;
  /** The source-first line of a check (6.2): its first sentence bold. */
  const first = ([a, b]) => `<p class="bnote r10-first"><b>${a}</b> ${b}</p>`;
  /** A coach's head row (the Kitchen pane's): Back and its name; .r9-live while the camera is on (the chip's room). */
  const head = (title, live) => `<div class="r9-head${live ? ' r9-live' : ''}" id="r10-head">${btn(icon('back') + 'Back', 'r9-back')}<h3 class="r9-title">${title}</h3></div>`;
  /** The camera's view (the Kitchen pane's .r9-stage): a drawn picture, the corners when the thing must fit, the caption. */
  const corners = '<div class="r9-corners" aria-hidden="true"><i></i><i></i><i></i><i></i></div>';
  const stage = (pic, o) => `<div class="r9-stage r10-stage${o && o.cls ? ' ' + o.cls : ''}"${o && o.id ? ` id="${o.id}"` : ''}>${pic}${o && o.corners ? corners : ''}${(o && o.over) || ''}` +
    `<div class="r9-cap"><span>${icon((o && o.capIcon) || 'eye')}${(o && o.cap) || 'Live view · on this phone only'}</span></div></div>`;
  const ctl = (more) => `<div class="r9-ctl">${btn(icon('shutter') + 'Take the photo', 'primary')}${btn(icon('image') + 'Choose a photo')}${more || ''}</div>`;
  /** A check's frame: Back and its name, the two lines, whose check, then its body. */
  const check = (title, person, body, live) => `<div class="r9-kit r91-kit r10-care r10-check">${head(title, live)}${promise()}${who(person)}${body}</div>`;
  /** Marks on a picture, in percent (the R9.1 set-up's taps): spots (44 px), boxes, lines between two spots. */
  function marks(list, lines) {
    const ln = (lines || []).map(([a, b, cls]) => `<line class="${cls || ''}" x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}"/>`).join('');
    const m = list.map((k) => {
      const pos = `left:${k.x}%;top:${k.y}%` + (k.w != null ? `;width:${k.w}%;height:${k.h}%` : '');
      if (k.kind === 'box') return `<span class="r10-box" style="${pos}"><em class="r10-tag">${k.tag}</em></span>`;
      if (k.kind === 'circle') return `<span class="r10-circle" style="${pos}"></span>`;
      if (k.kind === 'tag') return `<em class="r10-tag r10-free${k.cls ? ' ' + k.cls : ''}" style="${pos}">${k.tag}</em>`;
      return `<span class="r10-spot${k.cls ? ' ' + k.cls : ''}" style="${pos}"><i class="r10-badge">${k.n}</i></span>`;
    }).join('');
    return `<div class="r10-marks" aria-hidden="true">${ln ? `<svg class="r10-lines" viewBox="0 0 100 100" preserveAspectRatio="none">${ln}</svg>` : ''}${m}</div>`;
  }

  // ---- charts in the console's chart material (.r8-bp-chart) ---------------------------------------------------------------
  /** The bed angle against the clinician's range: a bullet chart (0-80 degrees), the range a band, the angle a marker,
   *  with its key in words under it (never colour alone). */
  function gauge(deg, range) {
    const W = 360, H = 62, Lx = 14, R = 14, x = (d) => Lx + (W - Lx - R) * d / 80, y0 = 16, y1 = 36;
    const ticks = [0, 10, 20, 30, 40, 50, 60, 70, 80].map((d) => `<line class="r8-bp-grid" x1="${x(d)}" x2="${x(d)}" y1="${y1 + 2}" y2="${y1 + (d % 20 ? 6 : 9)}"/>` +
      (d % 20 ? '' : `<text x="${x(d)}" y="${H - 4}" text-anchor="middle">${d}°</text>`)).join('');
    const band = range ? `<rect class="r10-band" x="${x(range[0])}" y="${y0}" width="${x(range[1]) - x(range[0])}" height="${y1 - y0}" rx="3"/>` : '';
    const label = `The backrest at about ${deg} degrees` + (range ? `, against the ${range[0]} to ${range[1]} degrees your clinician set` : ', no clinician range set');
    const key = '<ul class="r8-bp-key r10-gkey">' + (range ? `<li><i class="r10-sw band" aria-hidden="true"></i>Your clinician: ${range[0]}–${range[1]}°</li>` : '') +
      `<li><i class="r10-sw mark" aria-hidden="true"></i>Backrest: ${deg}°</li></ul>`;
    return `<svg class="r8-bp-chart r10-gauge" viewBox="0 0 ${W} ${H}" role="img" aria-label="${label}"><rect class="r10-track" x="${Lx}" y="${y0 + 7}" width="${W - Lx - R}" height="6" rx="3"/>${band}${ticks}` +
      `<line class="r10-mark" x1="${x(deg)}" x2="${x(deg)}" y1="${y0 - 4}" y2="${y1 + 4}"/><path class="r10-markhead" d="M${x(deg) - 6} ${y0 - 12}h12l-6 8z"/></svg>${key}`;
  }

  // ======================================================================================================================
  // Screen 5: the sleep-study camera's set-up (row 264, D8) and the bed incline (row 273, D9)
  // ======================================================================================================================
  const SLEEP_STEPS = (at) => [
    ['Day photo', at > 0 ? 'Taken 18:31:05 · the room lit by day' : 'From where the sleep-study camera will stand, the room lit by day', at > 0 ? 'done' : 'now'],
    ['Second day photo, 10 s after the first', at > 1 ? 'Taken 18:31:15 · the camera not moved' : 'Hold the phone where it is: this checks it stays steady', at > 1 ? 'done' : at === 1 ? 'now' : ''],
    ['Night photo', 'The room as dark as at night', at > 2 ? 'done' : at === 2 ? 'now' : ''],
  ];
  const thumbs = (list) => `<div class="r10-thumbs">${list.map(([pic, cap, word]) => `<figure class="r9-pic r10-thumb">${pic}<figcaption>${cap}</figcaption>${word ? `<em class="r10-tw">${word}</em>` : ''}</figure>`).join('')}</div>`;
  function sleep(st) {
    const p = PEOPLE.achan, top = first(L.sleepFirst);
    if (st === 'sleep-day' || st === 'sleep-night') {
      const night = st === 'sleep-night';
      const done = night ? thumbs([[PIC.bedroom({}), 'Day · 18:31:05', '✓ Taken'], [PIC.bedroom({}), 'Second · 18:31:15', '✓ Taken']]) : '';
      return { live: true, body: check('Sleep-study camera', p, top +
        (night ? `<h4 class="r8-sub-h">Photo 3 of 3 · night</h4>` : '<h4 class="r8-sub-h">Photo 1 of 3 · day</h4>') +
        stage(PIC.bedroom(night ? { night: 'ir' } : {}), { id: 'r10-stage' }) +
        `<p class="r9-hint">${night ? 'Make the room as dark as at night, then take the photo.' : 'Stand the phone where the sleep-study camera will stand, then take the photo.'}</p>` +
        ctl() + fine(night ? 'The camera’s grey night picture counts: the bed only has to stand out from the room.' : 'Or choose a screenshot of the sleep-study camera’s own app.') +
        done + steps(SLEEP_STEPS(night ? 2 : 0)) + fine(L.blurred), true) };
    }
    if (st === 'sleep-usable') {
      const body = '<p class="r8-lead">Usable.</p>' + fine('The bed and Achan, lying on it, are fully in view; lit by day, visible at night, steady and sharp.') +
        thumbs([[PIC.bedroom({}), 'Day', ''], [PIC.bedroom({}), 'Second', ''], [PIC.bedroom({ night: 'ir' }), 'Night', '']]) +
        checks([['ok', '✓', 'The bed, fully in view', 'At least 3 % from every edge', 'Seen'], ['ok', '✓', 'Achan, lying on it', 'Head, hips and ankles inside the photo', 'Seen'],
          ['ok', '✓', 'Lit by day', '', 'Yes'], ['ok', '✓', 'Visible at night', 'The bed stands out from the room', 'Yes'],
          ['ok', '✓', 'Steady', '1 of 9 parts changed in 10 s', 'Yes'], ['ok', '✓', 'Sharp', '', 'Yes']]) +
        acts(btn('Confirm', 'primary', ' aria-label="Confirm: usable"'), btn('Retake')) +
        fine('Confirm keeps “usable”, the night photo checked and 0 retakes. Never a picture, a box or a point.');
      return { live: false, body: check('Sleep-study camera', p, top + card('r10-sleep', 'Is this right?', chip('ok', 'Usable'), body) + fine(L.blurred)) };
    }
    // not usable: each reason with its fix
    const body = '<p class="r8-lead">Not usable yet: 2 things to fix.</p>' +
      thumbs([[PIC.bedroom({ shift: 150 }), 'Day', '◆ Cut off'], [PIC.bedroom({ shift: 150 }), 'Second', ''], [PIC.bedroom({ night: 'dark', shift: 150 }), 'Night', '◆ Too dark']]) +
      checks([['warn', '◆', L.cutLeft, '', 'Fix'],
        ['warn', '◆', 'The bed isn’t visible at night: it can’t be told from the room. Turn on a dim night light or the camera’s night view, then retake the night photo.', '', 'Fix'],
        ['ok', '✓', 'Achan, lying on it', '', 'Seen'], ['ok', '✓', 'Lit by day', '', 'Yes'], ['ok', '✓', 'Steady and sharp', '', 'Yes']]) +
      acts(btn('Retake the photos', 'primary'), btn('Keep as not usable')) +
      fine('A retake asks only for the photos that need it. Retakes are counted.');
    return { live: false, body: check('Sleep-study camera', p, top + card('r10-sleep', 'Is this right?', chip('amber', '2 to fix'), body, 'r8-warn') + fine(L.blurred)) };
  }

  const WAYS = (sel) => seg('How to measure', ['Phone on the bed', 'Side photo'], sel, 'two r10-ways');
  /** The guide drawing for the tilt sensor: the bed side on, in the console's tokens, the phone where it goes. */
  function bedGuide(onBack, deg) {
    const hx = 150, hy = 120, len = 120, r = deg * Math.PI / 180;
    const phone = onBack
      ? `<g transform="rotate(${deg} ${hx} ${hy})"><rect class="g-phone" x="${hx - 98}" y="${hy - 22}" width="64" height="12" rx="3"/></g>`
      : `<rect class="g-phone" x="${hx + 50}" y="${hy - 22}" width="64" height="12" rx="3"/>`;
    const arc = `<path class="g-arc" d="M${hx - 44} ${hy}A44 44 0 0 1 ${hx - 44 * Math.cos(r)} ${hy - 44 * Math.sin(r)}"/>`;
    return `<svg class="r10-guide" viewBox="0 0 320 160" role="img" aria-label="${onBack ? 'The phone laid flat along the raised backrest' : 'The phone laid flat on the mattress'}">` +
      `<line class="g-floor" x1="10" y1="150" x2="310" y2="150"/><rect class="g-bed" x="${hx}" y="${hy - 10}" width="150" height="16" rx="3"/>` +
      `<g transform="rotate(${deg} ${hx} ${hy})"><rect class="g-bed" x="${hx - len}" y="${hy - 10}" width="${len}" height="16" rx="3"/></g>` +
      `<line class="g-leg" x1="${hx - 110}" y1="${hy + 6}" x2="${hx + 140}" y2="${hy + 6}"/><line class="g-leg" x1="${hx - 100}" y1="${hy + 6}" x2="${hx - 100}" y2="150"/><line class="g-leg" x1="${hx + 130}" y1="${hy + 6}" x2="${hx + 130}" y2="150"/>` +
      `${onBack ? arc : ''}${phone}<circle class="g-hinge" cx="${hx}" cy="${hy}" r="4"/></svg>`;
  }
  function incline(st) {
    const amma = PEOPLE.amma, [a, b] = amma.clin, top = first(L.angleOnly);
    const clinLine = fine(`Amma’s clinician set ${a}–${b}° (Care, Settings).`);
    if (st === 'incline-zero' || st === 'incline-measure') {
      const m = st === 'incline-measure';
      const live = m ? `<div class="r10-live" role="status">${big('32°', 'backrest, live')}${chip('amber', 'Hold still')}</div>${meter('Still for 2 s', 1.2, 2, '1.2 of 2 s')}` : '';
      const body = top + WAYS(0) + clinLine +
        `<figure class="r10-guidebox">${bedGuide(m, 32)}<figcaption>${m ? 'Step 2 · the phone along the backrest' : 'Step 1 · the phone flat on the mattress'}</figcaption></figure>` + live +
        steps([['Zero', m ? 'Zeroed: the mattress tilts 1.5°, taken out' : 'Lay the phone flat on the mattress (or the floor), tap Zero, hold still for 2 s', m ? 'done' : 'now'],
          ['Measure', 'Lay it flat along the backrest, tap Measure, hold still for 2 s', m ? 'now' : '']]) +
        `<div class="r9-ctl r10-one">${btn(m ? 'Measuring…' : 'Zero', 'primary', m ? ' aria-disabled="true"' : '')}</div>` +
        fine('The tilt sensor is read only after your tap, for 2 s, and never kept: only the angle is.');
      return { live: false, body: check('Bed incline', amma, body) };
    }
    if (st === 'incline-photo') {
      const deg = 48, t = PIC.bedTaps(deg);
      const over = marks([{ x: t[0][0], y: t[0][1], n: 1 }, { x: t[1][0], y: t[1][1], n: 2 }, { x: t[2][0], y: t[2][1], n: 3 }, { x: t[3][0], y: t[3][1], n: 4, cls: 'now' },
        { kind: 'tag', x: 4, y: 6, tag: 'Backrest · 1 and 2' }, { kind: 'tag', x: 40, y: 24, tag: 'Bed · 3 and 4' }], [[t[0], t[1]], [t[2], t[3]]]);
      const body = top + WAYS(1) +
        stage(PIC.bedSide(deg), { cls: 'r10-photo', over, cap: 'Photo · on this phone only', capIcon: 'image' }) +
        `<p class="r10-level">${icon('check', 1.8)}<span><b>Level when taken: 1.2°.</b> The phone was upright; a photo tilted past 5° is refused.</span></p>` +
        card('r10-incl', 'Is this right?', chip('amber', 'Above'), `${big('48°', 'backrest')}<p class="r8-lead">${L.backrest(48)}</p>${gauge(48, [a, b])}` +
          `<p class="r10-verdict warn">${icon('warn', 1.8)}<span>${L.range('Above', a, b)}</span></p>` +
          acts(btn('Confirm', 'primary', ' aria-label="Confirm: about 48 degrees"'), btn('Retake')) + fine('Measured by the photo’s four taps. Confirm keeps the angle, the way and “above”.'), 'r8-warn');
      return { live: false, body: check('Bed incline', amma, body), scroll: 'r10-head' };
    }
    const unset = st === 'incline-unset', below = st === 'incline-below';
    const deg = below ? 24 : 32, p = unset ? PEOPLE.achan : amma;
    const verdict = unset ? `<p class="r10-verdict">${icon('wait', 1.8)}<span>${L.unset}</span></p>`
      : `<p class="r10-verdict ${below ? 'warn' : 'ok'}">${icon(below ? 'warn' : 'check', 1.8)}<span>${L.range(below ? 'Below' : 'Inside', a, b)}</span></p>`;
    const body = top + card('r10-incl', 'Is this right?', unset ? chip('', 'Not set') : chip(below ? 'amber' : 'ok', below ? 'Below' : 'Inside'),
      `${big(deg + '°', 'backrest')}<p class="r8-lead">${L.backrest(deg)}</p>${gauge(deg, unset ? null : [a, b])}${verdict}` +
      tiles([['1.5°', 'Zero taken out'], ['Phone', 'On the bed'], ['2 s', 'Held still']]) +
      acts(btn('Confirm', 'primary', ` aria-label="Confirm: about ${deg} degrees"`), btn('Measure again')) +
      (unset ? acts(btn('Type the clinician’s angle in Settings')) : '') +
      fine(`Confirm keeps the angle${unset ? ' and the way' : ', the way and “' + (below ? 'below' : 'inside') + '”'}. Nothing else.`), below ? 'r8-warn' : '');
    return { live: false, body: check('Bed incline', p, body) };
  }
  /** Screen 5. st: sleep-day | sleep-night | sleep-usable | sleep-unusable | incline-zero | incline-measure | incline-photo |
   *  incline-inside | incline-below | incline-unset */
  function sleepIncline(st) {
    const s = SCREEN5.includes(st) ? st : 'sleep-usable';
    return s.startsWith('sleep') ? sleep(s) : incline(s);
  }
  const SCREEN5 = ['sleep-day', 'sleep-night', 'sleep-usable', 'sleep-unusable', 'incline-zero', 'incline-measure', 'incline-photo', 'incline-inside', 'incline-below', 'incline-unset'];

  // ======================================================================================================================
  // Screen 8: Readings and Settings (plan 4.3: in the Care pane, below the checks; no 112 line here, D12)
  // ======================================================================================================================
  const TEMPS = [['25 Nov', 36.8], ['26 Nov', 37.0], ['27 Nov', 37.4], ['28 Nov', 37.9], ['29 Nov', 38.4], ['30 Nov', 37.8], ['1 Dec', 37.3], ['2 Dec', 37.0], ['3 Dec', 36.9], ['Today', 37.2]];
  function tempChart() {
    const W = 360, H = 150, Lx = 40, R = 10, T = 10, B = 24, lo = 36, hi = 39;
    const x = (i) => Lx + (W - Lx - R) * i / (TEMPS.length - 1), y = (v) => T + (H - T - B) * (1 - (v - lo) / (hi - lo));
    const grid = [36, 37, 38, 39].map((v) => `<line class="r8-bp-grid" x1="${Lx}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/><text x="${Lx - 6}" y="${(y(v) + 3.5).toFixed(1)}" text-anchor="end">${v} °C</text>`).join('');
    const xs = [0, 3, 6, 9].map((i) => `<text x="${x(i).toFixed(1)}" y="${H - 6}" text-anchor="${i === 9 ? 'end' : i ? 'middle' : 'start'}">${TEMPS[i][0]}</text>`).join('');
    const pts = TEMPS.map(([, v], i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
    const dots = TEMPS.map(([, v], i) => `<circle class="r8-bp-dot top" cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="${i === TEMPS.length - 1 ? 4.5 : 3.2}"/>`).join('');
    return `<svg class="r8-bp-chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Amma's last 10 temperatures, 25 November to today: 36.8 to 38.4 °C, highest on 29 November, 37.2 today">` +
      `${grid}${xs}<polyline class="r8-bp-line top" points="${pts}"/>${dots}</svg>`;
  }
  const people = (sel) => seg('Whose readings', ['Me', 'Amma', 'Achan'], sel, 'r10-who3', 'r10-people');
  function checkRow(id, name, cs, cw, line, confirm) {
    const ask = confirm ? `<div class="bnote r10-ask" role="alertdialog" aria-labelledby="${id}-q"><p id="${id}-q"><b>Delete this check?</b> It can’t be undone.</p>` +
      `<div class="sacts">${btn('Delete', 'danger')}${btn('Keep it')}</div></div>` : '';
    return `<div class="hp-row r8-sess r10-rd${confirm ? ' r10-asking' : ''}" id="${id}"><div class="hp-txt"><b>${name}${chip(cs, cw)}</b><small>${line}</small></div>` +
      (confirm ? '' : `<div class="hp-acts">${btn('Delete', '', ` aria-label="Delete ${esc(name)}, ${esc(line.split(' · ')[0])}"`)}</div>`) + `</div>${ask}`;
  }
  function readings(st) {
    const asking = st === 'readings-delete';
    const thermo = card('r10-thermo', 'Thermometer', chip('', 'Last 10'),
      `${big('37.2 °C', 'today 18:20')}<h4 class="r8-sub-h">Last 10 readings</h4>${tempChart()}` +
      '<ul class="r8-bp-key"><li><i class="r8-bp-sw" aria-hidden="true"></i>Temperature, each reading you confirmed</li></ul>' +
      '<div class="bnote r10-band-line"><p><b>29 Nov, 21:15 · 38.4 °C</b></p><p>38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026).</p><p>Talk to your doctor about this reading.</p></div>' +
      '<details class="r8-bp-every"><summary>Every reading</summary></details>');
    const rows = checkRow('r10-rd-neb', 'Nebuliser', 'ok', 'Covers', '3 Dec, 18:36 · parts 3 seen, 1 ticked · joins 3 of 3') +
      checkRow('r10-rd-bed', 'Bed incline', 'ok', 'Inside', '2 Dec, 20:10 · about 32° · phone on the bed', asking) +
      checkRow('r10-rd-fall', 'Fall hazards · bedroom', 'amber', '2 found', '28 Nov, 11:02 · 2 seen, 1 not a hazard · 4 ticks');
    const body = '<div class="r9-kit r91-kit r10-care r10-view">' + head('Readings', false) + promise() + people(1) +
      `<section class="hp-sec r8-add" id="r10-thermo-sec"><h3 class="hp-h">Amma · last 30 days</h3>${thermo}</section>` +
      `<section class="hp-sec r8-add" id="r10-checks"><h3 class="hp-h">Checks</h3>${rows}` +
      fine('Kept 90 days (Settings). Delete removes one at once, after you say yes.') + '</section></div>';
    return { live: false, body, scroll: asking ? 'r10-checks' : null };
  }
  function settings(st) {
    const keep = (id, label, sel, small) => `<label class="hp-row r10-set" for="${id}"><span class="hp-txt"><b>${label}</b><small>${small}</small></span>` +
      `<select class="minput" id="${id}">${['7 days', '30 days', '90 days', '180 days', '365 days'].map((t, i) => `<option${i === sel ? ' selected' : ''}>${t}</option>`).join('')}</select></label>`;
    const angle = (p, set) => `<div class="hp-row r10-angle"><div class="hp-txt"><b>${p.name}</b><small>${set ? 'Set 2 Dec, from the clinician’s note' : 'Not set. JARVIS never suggests one.'}</small></div>` +
      (set ? `<div class="r10-range"><label><span class="sr-only">${p.name}: from</span><input class="minput" type="text" inputmode="numeric" value="${p.clin[0]}" aria-label="${p.name}: from, degrees"></label><span>to</span>` +
        `<label><input class="minput" type="text" inputmode="numeric" value="${p.clin[1]}" aria-label="${p.name}: to, degrees"></label><span>°</span></div>` : `<div class="hp-acts">${btn('Set', '', ` aria-label="Set ${p.name}'s clinician angle"`)}</div>`) + '</div>';
    const body = '<div class="r9-kit r91-kit r10-care r10-view">' + head('Settings', false) + promise() +
      `<section class="hp-sec r8-add"><h3 class="hp-h">How long to keep</h3>${keep('r10-k1', 'Readings and checks', 2, 'Thermometer, fall hazards, sleep-study camera, bed incline, nebuliser')}` +
      `${keep('r10-k2', 'Skin tracking', 1, 'Opened with your passkey')}${fine('From 7 to 365 days for each. Older ones are deleted each morning.')}</section>` +
      `<section class="hp-sec r8-add"><h3 class="hp-h">Thermometer unit</h3>${seg('Thermometer unit', ['°C', '°F'], 0, 'two')}` +
      fine('Used when the thermometer’s screen shows no unit. A reading in °F is kept as °C and shown your way.') + '</section>' +
      `<section class="hp-sec r8-add" id="r10-angles"><h3 class="hp-h">Clinician’s bed angle</h3>${angle(PEOPLE.amma, true)}${angle(PEOPLE.achan, false)}` +
      fine('Only the angle a clinician gave, typed once for each person: the bed incline check says inside, below or above it.') +
      acts(btn('Save', 'primary')) + '</section></div>';
    return { live: false, body, scroll: st === 'settings-angle' ? 'r10-angles' : null };
  }
  /** Screen 8. st: readings | readings-delete | settings | settings-angle */
  function readingsSettings(st) { return st && st.startsWith('settings') ? settings(st) : readings(st); }

  window.R10C = Object.freeze({ PEOPLE, L, seg, tiles, big, card, checks, acts, steps, fine, meter, promise, who, first, head, stage, ctl, check, marks, thumbs,
    sleepIncline, readingsSettings, SCREEN5 });
}());
