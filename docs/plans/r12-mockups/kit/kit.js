// kit/kit.js -- made by tools/kit.py from tools/deck.js, tools/pics.js, tools/r12.js; edit those, never this file.
// docs/plans/r12-mockups/tools/deck.js -- R12's copy of R10's deck stand-in (docs/plans/r10-mockups/tools/deck.js on
// r10-mockups, itself R9.1's, R9's and R8's): top bar, 24-hour ruler, rails, the 2D Core, floating panels, the dock (laptop)
// or tab bar (phone). It only draws markup with the console's own classes (kit/kit.css styles it), with fixed example
// numbers: nothing here is product code. R12 changes: a settable clock (each page sets its own evening, afternoon or
// night, Fri 11 Dec 2026), the desktop frame at 1440 x 900 (the brief's size; panels placed for it), the mode pill in the
// top bar (the console's own .status pill, as "Brain: AI on"), the restricted console's reduced dock (Chat alone: the
// R12 plan's 4.5), R9.1's localPage() for the home laptop's own page (localhost:8098/areas), and the Home panel's frame.
// Query: ?s=night|day (surface), ?st=<state>, ?v=laptop|phone. Sets <html data-ready="1"> when drawn (tools/shoot.py).
(function () {
  'use strict';
  const q = new URLSearchParams(location.search);
  const P = Object.freeze({ s: q.get('s') === 'day' ? 'day' : 'night', st: q.get('st') || '', v: q.get('v') === 'phone' ? 'phone' : 'laptop' });
  const root = document.documentElement;
  root.dataset.surface = P.s;
  root.dataset.theme = 'workshop';
  root.dataset.motion = 'off'; // still pictures: the console's own Motion Off level
  const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const S = (inner, w) => `<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="${w || 1.6}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;

  // icons: the dock's own (console.html) and a few the panels use
  const DOCK = [
    ['chat', 'Chat', '<path d="M3.5 5.5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9l-3.5 3v-3h0a2 2 0 0 1-2-2z"/><path d="M7 8.5h6"/>'],
    ['brief', 'Brief', '<path d="M2.5 14.5h15M5.5 17.2h9"/><path d="M6 14.5a4 4 0 0 1 8 0"/><path d="M10 2.8v4.4M7.9 4.9 10 2.8l2.1 2.1"/><path d="m3.6 11.2 1.6.9M16.4 11.2l-1.6.9"/>'],
    ['approvals', 'Approvals', '<path d="M10 2.5 4 5v4.6c0 3.6 2.5 6.6 6 7.9 3.5-1.3 6-4.3 6-7.9V5z"/><path d="m7.3 10 1.9 1.9 3.6-3.8"/>'],
    ['activity', 'Activity', '<path d="m4 6 3.5 4L4 14M9.5 14.5H16"/>'],
    ['history', 'History', '<path d="M3.6 10a6.4 6.4 0 1 0 1.9-4.5L3.5 7.5"/><path d="M3.5 3.8v3.7h3.7M10 6.5V10l2.5 1.6"/>'],
    ['memory', 'Memory', '<path d="M5 3.5h9a1.5 1.5 0 0 1 1.5 1.5v11.5H6.5A1.5 1.5 0 0 1 5 15z"/><path d="M5 15a1.5 1.5 0 0 1 1.5-1.5h9"/><path d="M8.5 3.5v5l1.75-1.3L12 8.5v-5"/>'],
    ['integrations', 'Integrations', '<path d="M8.2 11.8 11.8 8.2"/><path d="M7 13 5.6 14.4a2.7 2.7 0 0 1-3.8-3.8L5 7.4a2.7 2.7 0 0 1 3.8 0"/><path d="M13 7l1.4-1.4a2.7 2.7 0 0 1 3.8 3.8L15 12.6a2.7 2.7 0 0 1-3.8 0"/>', 'wide'],
    ['|'],
    ['vault', 'Vault', '<rect x="4" y="9" width="12" height="8.5" rx="1.6"/><path d="M6.8 9V6.6a3.2 3.2 0 0 1 6.4 0V9M10 12.4v2"/>'],
    ['things', 'Things', '<circle cx="7" cy="12.5" r="3.2"/><path d="m9.3 10.2 6.4-6.4M13.6 6.2l2 2M11.8 8l1.6 1.6"/>'],
    ['notes', 'Notes', '<path d="M5 2.5h7.5L16 6v11.5H5z"/><path d="M12.5 2.5V6H16M7.5 10h6M7.5 13h4"/>'],
    ['privacy', 'Privacy', '<path d="M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"/><circle cx="10" cy="10" r="2.2"/>'],
    ['home', 'Home', '<path d="M3 9.2 10 3.5l7 5.7"/><path d="M5 8v8.5h10V8"/><path d="M8.5 16.5v-4h3v4"/>'],
    ['faces', 'Faces', '<circle cx="10" cy="8" r="3.2"/><path d="M4 17c.8-3 3.2-4.6 6-4.6s5.2 1.6 6 4.6"/><path d="M2.5 6V3.5H5M15 3.5h2.5V6M2.5 14v2.5M17.5 14v2.5"/>'],
    ['vitals', 'Vitals', '<path d="M2.5 10.5h3.2l1.8-4.5 3 9 2.2-6 1.3 1.5h3.5"/>'],
    ['connectors', 'Connectors', '<circle cx="5" cy="10" r="2.2"/><circle cx="15" cy="5" r="2.2"/><circle cx="15" cy="15" r="2.2"/><path d="m7 9 6-3M7 11l6 3"/>'],
    ['people', 'People', '<circle cx="8.5" cy="8.5" r="4.5"/><path d="m12 12 4.5 4.5"/>'],
    ['book', 'Book', '<path d="M10 5.2C8.4 4 6.2 3.5 3.5 3.8v11.4c2.7-.3 4.9.2 6.5 1.4 1.6-1.2 3.8-1.7 6.5-1.4V3.8c-2.7-.3-4.9.2-6.5 1.4z"/><path d="M10 5.2v11.4"/>'],
    ['voice', 'Voice', '<path d="M10 2.6a2.6 2.6 0 0 0-2.6 2.6v4.6a2.6 2.6 0 0 0 5.2 0V5.2A2.6 2.6 0 0 0 10 2.6z"/><path d="M5 9.6a5 5 0 0 0 10 0M10 14.6v2.8M7.2 17.4h5.6"/>'],
    ['media', 'Media', '<rect x="2.5" y="4.5" width="15" height="11" rx="2.5"/><path d="m8.5 7.6 4 2.4-4 2.4z"/>'],
    ['construct', 'Construct', '<path d="m10 2.5 6.5 3.8v7.4L10 17.5l-6.5-3.8V6.3z"/><path d="m3.5 6.3 6.5 3.8 6.5-3.8M10 10.1v7.4"/>'],
    ['helpers', 'Helpers', '<rect x="4.5" y="3.5" width="11" height="14" rx="1.6"/><path d="M7.5 3.5V2.6h5v.9M7.4 9.2l1.7 1.7 3.5-3.5M7.5 14h5"/>'],
    ['camera', 'Camera', '<path d="M3.5 7.2A1.7 1.7 0 0 1 5.2 5.5h1.9l1.3-1.8h3.2l1.3 1.8h1.9a1.7 1.7 0 0 1 1.7 1.7v7.1a1.7 1.7 0 0 1-1.7 1.7H5.2a1.7 1.7 0 0 1-1.7-1.7z"/><circle cx="10" cy="10.6" r="2.8"/>'],
  ];
  const ICON = {
    more: '<rect x="3.5" y="3.5" width="5" height="5" rx="1"/><rect x="11.5" y="3.5" width="5" height="5" rx="1"/><rect x="3.5" y="11.5" width="5" height="5" rx="1"/><rect x="11.5" y="11.5" width="5" height="5" rx="1"/>',
    grip: '<path d="M10 2.5v15M2.5 10h15M10 2.5 8 4.5M10 2.5l2 2M10 17.5l-2-2M10 17.5l2-2M2.5 10l2-2M2.5 10l2 2M17.5 10l-2-2M17.5 10l-2 2"/>',
    close: '<path d="m5.5 5.5 9 9M14.5 5.5l-9 9"/>',
    edit: '<path d="M11.5 4.5h-6a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1v-6"/><path d="m9 11 .4-2.1 6-6a1.2 1.2 0 0 1 1.7 1.7l-6 6z"/>',
    eye: '<path d="M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"/><circle cx="10" cy="10" r="2.2"/>',
    check: '<path d="m4.5 10.5 3.5 3.5 7.5-8"/>',
    warn: '<path d="M10 3 2.5 16.5h15z"/><path d="M10 8v4M10 14.2v.1"/>',
    no: '<circle cx="10" cy="10" r="7"/><path d="m7.2 7.2 5.6 5.6M12.8 7.2l-5.6 5.6"/>',
    wait: '<circle cx="10" cy="10" r="7"/><path d="M10 6.2V10l2.5 1.6"/>',
    diamond: '<path d="M10 5.5 14.5 10 10 14.5 5.5 10z" fill="currentColor"/>',
    back: '<path d="m12.5 4-6 6 6 6"/>',
    stop: '<rect x="5" y="5" width="10" height="10" rx="1.5"/>',
    pause: '<path d="M7 4.5v11M13 4.5v11"/>',
    play: '<path d="m6.5 4.5 9 5.5-9 5.5z"/>',
    plus: '<path d="M10 4.5v11M4.5 10h11"/>',
    minus: '<path d="M4.5 10h11"/>',
    chev: '<path d="m6 8 4 4 4-4"/>',
    gear: '<circle cx="10" cy="10" r="2.4"/><path d="M10 2.8v2M10 15.2v2M2.8 10h2M15.2 10h2M4.9 4.9l1.4 1.4M13.7 13.7l1.4 1.4M4.9 15.1l1.4-1.4M13.7 6.3l1.4-1.4"/>',
    mic: '<path d="M10 2.6a2.6 2.6 0 0 0-2.6 2.6v4.6a2.6 2.6 0 0 0 5.2 0V5.2A2.6 2.6 0 0 0 10 2.6z"/><path d="M5 9.6a5 5 0 0 0 10 0M10 14.6v2.8M7.2 17.4h5.6"/>',
    clip: '<path d="m14.5 9.2-5.3 5.3a3.2 3.2 0 0 1-4.5-4.5l5.6-5.6a2.1 2.1 0 0 1 3 3l-5.4 5.4a1 1 0 0 1-1.5-1.5l4.9-4.9"/>',
    folder: '<path d="M3 6.2a1.5 1.5 0 0 1 1.5-1.5h3.2l1.6 1.8h6.2A1.5 1.5 0 0 1 17 8v6.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 3 14.5z"/>',
    up: '<path d="M10 16V4.5M5 9.5l5-5 5 5"/>',
    shutter: '<circle cx="10" cy="10" r="6.5"/><circle cx="10" cy="10" r="3.6" fill="currentColor" stroke="none"/>',
    image: '<rect x="3" y="4" width="14" height="12" rx="1.8"/><circle cx="7.4" cy="8" r="1.4"/><path d="m3.5 14.5 4-4 3 3 2-2 4 3.5"/>',
    redo: '<path d="M15.8 9.2A6 6 0 1 0 14.2 14"/><path d="M16 4.5v4.7h-4.7"/>',
    speak: '<path d="M3.5 8v4h3l4 3.5v-11l-4 3.5z"/><path d="M13.5 7.2a4 4 0 0 1 0 5.6M15.6 5.2a7 7 0 0 1 0 9.6"/>',
    send: '<path d="m3.5 10 13-6-5 13-2.2-5.2z"/><path d="m9.3 11.8 7.2-7.8"/>',
    next: '<path d="m7.5 4 6 6-6 6"/>',
    bell: '<path d="M5.5 13.5V9a4.5 4.5 0 0 1 9 0v4.5l1.5 2H4z"/><path d="M8.3 17.2a1.9 1.9 0 0 0 3.4 0"/>',
    target: '<rect x="3.5" y="3.5" width="13" height="13" rx="1.5" stroke-dasharray="2.6 2.2"/><path d="M10 7.5v5M7.5 10h5"/>',
    palette: '<path d="M10 2.8a7.2 7.2 0 1 0 0 14.4c1 0 1.6-.7 1.6-1.5 0-.5-.2-.8-.5-1.2-.3-.3-.4-.7-.4-1.1 0-.9.7-1.6 1.6-1.6h1.9a3.6 3.6 0 0 0 3.6-3.6C17.8 5.6 14.3 2.8 10 2.8z"/><circle cx="6.3" cy="9.6" r=".9" fill="currentColor" stroke="none"/><circle cx="8.6" cy="6.3" r=".9" fill="currentColor" stroke="none"/><circle cx="12.4" cy="6.3" r=".9" fill="currentColor" stroke="none"/>',
  };
  DOCK.forEach((d) => { if (d[2]) ICON[d[0]] = d[2]; });
  const icon = (name, w) => S(ICON[name] || '', w);

  // ---- the 2D Core: console-fx.js coreSVG(), the same arithmetic ------------------------------------------------
  const f2 = (n) => Math.round(n * 100) / 100;
  let seq = 0;
  function tick(deg, r0, r1, cls, w) {
    const a = (deg - 90) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
    return `<line class="${cls}" x1="${f2(60 + r0 * c)}" y1="${f2(60 + r0 * s)}" x2="${f2(60 + r1 * c)}" y2="${f2(60 + r1 * s)}" stroke-width="${w}"/>`;
  }
  function diamond(deg, r, size) {
    const a = (deg - 90) * Math.PI / 180, x = f2(60 + r * Math.cos(a)), y = f2(60 + r * Math.sin(a));
    return `<rect class="mark" x="${f2(x - size / 2)}" y="${f2(y - size / 2)}" width="${size}" height="${size}" transform="rotate(${deg + 45} ${x} ${y})"/>`;
  }
  function coreSVG(size) {
    const lg = size === 'lg' || size === 'xl', k = size === 'xl' ? 0.55 : lg ? 1 : 2.3;
    const n = lg ? 72 : 24, every = lg ? 6 : 3, gid = 'r9g' + (++seq);
    let outer = `<circle class="faint" cx="60" cy="60" r="57.5" stroke-width="${0.8 * k}"/>`;
    for (let i = 0; i < n; i++) { const major = i % every === 0; outer += tick(i * 360 / n, major ? 48.5 : 52.5, 56, major ? 'tick major' : 'tick', (major ? 1.7 : 0.9) * k); }
    const c2 = 2 * Math.PI * 43, c3 = 2 * Math.PI * 31;
    const mid = `<circle class="arc" cx="60" cy="60" r="43" stroke-width="${3 * k}" stroke-dasharray="${f2(c2 * 70 / 360)} ${f2(c2 * 50 / 360)}"/>` +
      (lg ? diamond(95, 36.5, 4) + diamond(215, 36.5, 4) + diamond(335, 36.5, 4) : '');
    const inner = (lg ? '<circle class="faint" cx="60" cy="60" r="31" stroke-width="1" stroke-dasharray="1 3"/>' : '') +
      `<circle class="arc2" cx="60" cy="60" r="31" stroke-width="${2.2 * k}" stroke-dasharray="${f2(c3 * 40 / 360)} ${f2(c3 * 140 / 360)}"/>`;
    return `<svg viewBox="0 0 120 120" focusable="false"><defs><radialGradient id="${gid}"><stop offset="0" stop-color="#fff"/><stop class="s1" offset=".5" stop-opacity=".55"/><stop class="s2" offset="1" stop-opacity="0"/></radialGradient></defs>` +
      `<g class="r1">${outer}</g><g class="r2">${mid}</g><g class="r3">${inner}</g>` +
      `<g class="glow"><circle cx="60" cy="60" r="22" fill="url(#${gid})"/><circle class="nucleus" cx="60" cy="60" r="${lg ? 8 : 11}" stroke-width="${1.5 * k}"/><circle cx="60" cy="60" r="${lg ? 3.2 : 4.5}" fill="var(--accent)"/></g></svg>`;
  }

  // ---- pieces ------------------------------------------------------------------------------------------------------
  let CLOCK = '14:05', DATE = 'Fri Dec 11 2026';
  const nowH = () => Number(CLOCK.slice(0, 2)) + Number(CLOCK.slice(3)) / 60;
  /** Each page sets its own time before it draws (quiet hours at night, the fall alert in the afternoon). */
  function setClock(t) { CLOCK = t; }
  const promise = (bold, rest) => `<p class="r8-promise">${icon('eye')}<span><b>${bold}</b> ${rest}</span></p>`;
  function panel(p) {
    const style = P.v === 'laptop' && !p.full ? ` style="left:${p.x}px;top:${p.y}px;width:${p.w}px;${p.h ? 'height:' + p.h + 'px' : ''}"` : '';
    const acts = p.full || p.bare ? '' : `<div class="pacts">${p.edit ? `<button class="pbtn" type="button" aria-label="New conversation">${icon('edit')}</button>` : ''}<button class="pbtn grip" type="button" aria-label="Move ${esc(p.title)} panel with arrow keys">${icon('grip')}</button><button class="pbtn" type="button" aria-label="Close ${esc(p.title)} panel">${icon('close', 1.8)}</button></div>`;
    const head = p.head || `<svg class="pico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[p.icon] || ''}</svg><h2 id="t-${p.id}">${esc(p.title)}</h2><span class="pmeta${p.metaCls ? ' ' + p.metaCls : ''}">${esc(p.meta || '')}</span>${acts}`;
    return `<section class="panel card${p.front ? ' front' : ''}${p.full ? ' r8-full' : ''}${p.cls ? ' ' + p.cls : ''}" id="p-${p.id}" aria-labelledby="t-${p.id}"${style}><header class="ptitle">${head}</header><div class="pbody${p.flush ? ' flush' : ''}"${p.bodyId ? ` id="${p.bodyId}"` : ''}>${p.body}</div></section>`;
  }
  /** The Conversation panel; o.body: the messages (else empty), o.above: a line above the composer, o.hint, o.title, o.x... */
  const chat = (o) => { o = o || {}; return panel({ id: 'chat', title: o.title || 'Conversation', icon: 'chat', edit: !o.restricted, x: o.x || 760, y: o.y || 84, w: o.w || 460, h: o.h || 730, flush: true, front: o.front,
    body: (o.body ? `<main class="scroll"><div class="thread">${o.body}</div></main>` : '<div class="r9-empty"></div>') + (o.above || '') + '<div class="composer-wrap"><div class="composer">' + (o.restricted ? '' : '<button class="icon-btn" type="button" aria-label="Attach">' + icon('clip') + '</button>') +
      (o.restricted ? '' : '<button class="icon-btn" type="button" aria-label="Files">' + icon('folder') + '</button>') + '<textarea rows="1" aria-label="Message JARVIS" placeholder="Message JARVIS"></textarea>' +
      '<button class="icon-btn" type="button" aria-label="Talk">' + icon('mic') + '</button><button class="send" type="button" aria-label="Send" disabled>' + icon('up', 1.8) + '</button></div>' +
      `<p class="hint">${o.hint || 'Enter to send, Shift + Enter for a new line. Anything that sends, pays or can’t be undone waits for your approval.'}</p></div>` }); };
  function topbar(phone, alert, pill) {
    // the desktop: the pill sits in the right-hand tools, before the brain picker
    const pillBtn = (t) => `<button class="status r12-pill${pill.cls ? ' ' + pill.cls : ''}" type="button" aria-label="${esc(pill.label || pill.text)}"><i aria-hidden="true"></i><span>${esc(t)}</span></button>`;
    const modePill = pill && !phone ? pillBtn(pill.text) : '';
    // the phone: the pill takes the place of Online and AI on while a mode is on (an offline state would still show first)
    const phonePill = pill && phone ? pillBtn(pill.short || pill.text) : '';
    const brain = pill && pill.restricted ? '' : `<span class="bmslot"><button class="status brainmode" type="button"><i aria-hidden="true"></i><span class="bm-long">Brain: AI on</span><span class="bm-short">AI on</span></button></span>`;
    return `<header class="topbar" role="banner"><div class="brand"><span class="core${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('sm')}</span><b class="wordmark">JARVIS</b>` +
      (phonePill || `<span class="status"><i aria-hidden="true"></i><span>Online</span></span>` + brain) + '</div>' +
      (phone ? '' : `<div class="timebox" aria-hidden="true"><time class="clock">${CLOCK}</time><span class="date">${DATE}</span></div>`) +
      (pill && pill.restricted ? `<div class="tools">${modePill}${pill.leave || ''}</div></header>` : `<div class="tools">${modePill}<label class="picker"><span class="sr-only">AI brain</span><select aria-label="AI brain"><option>Auto</option></select>` +
      `<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg></label>` +
      `<button class="icon-btn" type="button" aria-label="Appearance">${icon('palette')}</button></div></header>`);
  }
  function ruler() {
    let h = '';
    for (let i = 0; i <= 24; i += 3) h += `<span class="hr" style="left:${(i / 24 * 100).toFixed(3)}%">${String(i).padStart(2, '0')}</span>`;
    const now = nowH() / 24 * 100;
    return `<div class="ruler" aria-hidden="true">${h}<span class="ev" style="left:${(6.5 / 24 * 100).toFixed(2)}%"></span><span class="ev" style="left:${(9.5 / 24 * 100).toFixed(2)}%"></span>` +
      `<span class="now" style="left:${now.toFixed(3)}%"><b>${CLOCK}</b></span></div>`;
  }
  function rails() {
    const radar = '<div class="r9-radar" aria-hidden="true"><svg viewBox="0 0 100 100"><circle class="g" cx="50" cy="50" r="46"/><circle class="g" cx="50" cy="50" r="31"/><circle class="g" cx="50" cy="50" r="16"/>' +
      '<path class="g" d="M50 2v96M2 50h96"/><text x="27" y="30">TOOL</text><text x="63" y="30">MSG</text><text x="20" y="76">APPROVAL</text><text x="63" y="76">REPLY</text><circle cx="50" cy="50" r="1.6" fill="currentColor"/><circle cx="74" cy="83" r="2.2" fill="currentColor"/></svg></div>';
    const globe = '<div class="globe2d" aria-hidden="true"><svg viewBox="0 0 100 100"><circle class="g" cx="50" cy="50" r="40"/><ellipse class="g" cx="50" cy="50" rx="14" ry="40"/><ellipse class="g" cx="50" cy="50" rx="28" ry="40"/><ellipse class="g" cx="50" cy="50" rx="40" ry="12"/><ellipse class="g" cx="50" cy="50" rx="40" ry="26"/><ellipse class="o" cx="50" cy="50" rx="48" ry="16"/></svg></div>';
    const spark = '<svg class="spark" viewBox="0 0 100 30" preserveAspectRatio="none" aria-hidden="true"><line class="base" x1="0" y1="29.5" x2="100" y2="29.5"/><polygon class="area" points="0,30 0,18 14,20 28,12 42,16 56,9 70,14 84,11 100,15 100,30"/><polyline points="0,18 14,20 28,12 42,16 56,9 70,14 84,11 100,15"/></svg>';
    return `<aside class="rail rail-l" aria-label="Link and activity"><div class="rgroup"><div class="ri"><span class="k">Link</span><span class="v ok"><i class="blink" aria-hidden="true"></i>Online</span></div>` +
      `<div class="ri"><span class="k">Reply latency</span><span class="v">1.4<span class="u">s</span></span><span class="bar" aria-hidden="true"><i style="width:46%"></i></span></div><div class="ri"><span class="k">Audit chain</span><span class="v ok">Verified</span></div></div>` +
      `<div><div class="rhead"><span class="k">Activity radar</span><span class="k live">Live</span></div><div class="instrument">${radar}</div>` +
      `<div class="pair"><div class="ri"><span class="k nw">Events 5m</span><span class="v">3</span></div><div class="ri"><span class="k nw">Last</span><span class="v">${CLOCK.slice(0, 3)}04</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k nw">Latency · last 20</span>${spark}</div><div class="ri"><span class="k nw">Turns</span><span class="v">6</span></div><span class="foot">Private by default</span></div></aside>` +
      `<aside class="rail rail-r" aria-label="Brain, approvals and time"><div class="rgroup"><div class="ri"><span class="k">Brain</span><span class="v acc">Auto</span></div><div class="ri"><span class="k">Last reply by</span><span class="v">Gemini</span></div>` +
      `<div class="ri"><span class="k">Approvals</span><span class="v">0 waiting</span></div><div class="ri"><span class="k">Google</span><span class="v up">Linked</span></div></div>` +
      `<div><div class="rhead"><span class="k">Time zone</span><span class="k live">Asia</span></div><div class="instrument">${globe}</div>` +
      `<div class="pair"><div class="ri"><span class="k nw">Zone</span><span class="v">Calcutta</span></div><div class="ri"><span class="k nw">Offset</span><span class="v">UTC+05:30</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k">Session uptime</span><span class="v">01:12:40</span></div><div class="ri"><span class="k">Connection</span><span class="v ok">Online</span></div><span class="foot">${DATE}</span></div></aside>`;
  }
  function stage(log, alert) {
    return `<div class="stage"><div class="core-wrap" aria-hidden="true"><div class="core-top"><div class="logline"><span class="k">Log</span><time>${CLOCK}:02</time><span>${esc(log || 'Console online')}</span></div></div>` +
      `<div class="core-fallback"><span class="core xl${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('xl')}</span></div><div class="core-label"><b>JARVIS</b><i class="line"></i><span>${alert ? 'Attention' : 'Standing by'}</span></div>` +
      `<div class="core-read l"><span class="k">Last reply</span><span class="v">1.4 s</span></div><div class="core-read r"><span class="k">Turns</span><span class="v">6</span></div>` +
      `<div class="core-bottom"><div class="ri"><span class="k">Waiting</span><span class="v">0</span></div><div class="ri"><span class="k">Avg reply</span><span class="v">1.6 s</span></div><div class="ri"><span class="k">Audit</span><span class="v">OK</span></div></div></div></div>`;
  }
  function dock(pressed, phone, restricted) {
    if (restricted) return `<nav class="dock card r12-dock1" aria-label="Panels"><button class="dk" type="button" aria-pressed="true">${icon('chat')}<span>Chat</span></button></nav>`;
    const list = phone ? DOCK.filter((d) => ['chat', 'brief', 'approvals', 'activity', 'history', 'memory'].includes(d[0])) : DOCK;
    const more = phone ? `<button class="dk more${pressed.some((p) => !list.find((d) => d[0] === p)) ? ' on' : ''}" type="button" aria-label="More panels">${icon('more')}<span>More</span></button>` : '';
    return `<nav class="dock card" aria-label="Panels">` + list.map((d) => d[0] === '|' ? '<span class="sep" aria-hidden="true"></span>'
      : `<button class="dk${d[3] ? ' ' + d[3] : ''}" type="button" aria-pressed="${pressed.includes(d[0])}">${icon(d[0])}${d[0] === 'integrations' ? '<span class="full">Integrations</span><span class="short" aria-hidden="true">Links</span>' : `<span>${d[1]}</span>`}</button>`).join('') + more + '</nav>';
  }
  const camChip = (text) => text ? `<button class="status alert cam-chip" type="button" aria-label="${esc(text)}. Stop the camera"><i aria-hidden="true"></i>${esc(text)} · Stop</button>` : '';

  /** The laptop deck (1440 x 900 in R12): opts.panels [{id,title,icon,meta,metaCls,x,y,w,h,body,front}], opts.chip, opts.log,
   *  opts.alarm (a page-level banner's markup, above every panel), opts.alert (the Cores' own alert state). */
  function laptop(opts) {
    const ids = opts.panels.map((p) => p.id);
    const r = !!(opts.pill && opts.pill.restricted);
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck${r ? ' r12-restricted' : ''}">${topbar(false, opts.alert, opts.pill)}${ruler()}${r ? '' : rails()}${stage(opts.log, opts.alert)}</div>` + (opts.noChat ? '' : chat(opts.chat)) + opts.panels.map(panel).join('') +
      dock(['chat', ...ids], false, r) + camChip(opts.chip) + (opts.alarm || '');
    layoutCore();
    ready();
  }
  /** console-deck.js layoutCore(): the Core centres itself in the widest free span beside the Conversation panel. */
  function layoutCore() {
    const stageEl = document.querySelector('.stage'), wrap = document.querySelector('.core-wrap'), chatEl = document.getElementById('p-chat');
    if (!stageEl || !wrap) return;
    const sr = stageEl.getBoundingClientRect();
    let cx = sr.left + sr.width / 2, span = sr.width;
    if (chatEl) {
      const r = chatEl.getBoundingClientRect();
      if (r.left < sr.right && r.right > sr.left) {
        const l = Math.max(0, r.left - sr.left), rr = Math.max(0, sr.right - r.right);
        if (l >= rr) { cx = sr.left + l / 2; span = l; } else { cx = r.right + rr / 2; span = rr; }
      }
    }
    const reads = document.querySelector('.core-read');
    const foot = wrap.offsetWidth + (reads && reads.offsetWidth ? 2 * (reads.offsetWidth + 12) : 0);
    const scale = Math.min(1, Math.max(0.42, (span - 24) / foot));
    wrap.style.transform = `translateX(${Math.round(cx - (sr.left + sr.width / 2))}px) scale(${scale.toFixed(3)})`;
  }
  /** The phone (390 x 844): one panel between the top bar and the tab bar, or opts.full for a whole-screen view. */
  function phone(opts) {
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      (opts.full ? panel(Object.assign({ full: true }, opts.panel)) + camChip(opts.chip) : `<div class="deck${opts.pill && opts.pill.restricted ? ' r12-restricted' : ''}">${topbar(true, opts.alert, opts.pill)}</div>${opts.chat ? chat(opts.chat) : panel(opts.panel)}${dock([opts.chat ? 'chat' : opts.panel.id], true, !!(opts.pill && opts.pill.restricted))}${camChip(opts.chip)}`) +
      (opts.alarm || '');
    ready();
  }
  function ready() { requestAnimationFrame(() => requestAnimationFrame(() => { root.dataset.ready = '1'; })); }

  // ---- the Camera panel's frame (console-camera-panel.js): intro line, the tab strip (eight tabs, 4 + 4), one pane -------
  const CAM_TABS = [['look', 'Look'], ['results', 'Results'], ['cameras', 'Cameras'], ['wardrobe', 'Wardrobe'], ['desk', 'Desk'], ['workout', 'Workout'], ['kitchen', 'Kitchen'], ['care', 'Care']]; // R10 D1: 4 + 4
  function camFrame(sel, pane) {
    const tabs = CAM_TABS.map(([id, t]) => `<button class="hp-tab" type="button" role="tab" id="camt-${id}" aria-selected="${id === sel}" aria-controls="camp-${id}" tabindex="${id === sel ? 0 : -1}">${t}</button>`).join('');
    return '<p class="sfine">JARVIS looks on this device. A picture leaves it only when you press a button that says so.</p>' +
      `<div class="hp-tabs" role="tablist" aria-label="Camera">${tabs}</div><div class="hp-pane" role="tabpanel" id="camp-${sel}" aria-labelledby="camt-${sel}" tabindex="0">${pane}</div>`;
  }
  // ---- the Helpers panel's frame (console-helpers.js): the clock line, the tab strip, one pane (R9's) -------------------
  const HP_TABS = [['today', 'Today'], ['house', 'Home'], ['nudges', 'Nudges'], ['kitchen', 'Kitchen'], ['watch', 'Watch'], ['wardrobe', 'Wardrobe']];
  function helpersFrame(sel, pane) {
    const tabs = HP_TABS.map(([id, t]) => `<button class="hp-tab" type="button" role="tab" id="hpt-${id}" aria-selected="${id === sel}" aria-controls="hpp-${id}" tabindex="${id === sel ? 0 : -1}">${t}</button>`).join('');
    return '<p class="sfine hp-status">Reminders are checked every 5 minutes. Last run 07:40.</p>' +
      `<div class="hp-tabs" role="tablist" aria-label="Helpers">${tabs}</div><div class="hp-pane" role="tabpanel" id="hpp-${sel}" aria-labelledby="hpt-${sel}" tabindex="0">${pane}</div>`;
  }
  const chip = (st, word) => `<span class="vt-chip"${st ? ` data-status="${st}"` : ''}>${esc(word)}</span>`;
  const btn = (label, cls, extra) => `<button class="btn lift sact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${label}</button>`;
  const sw = (on, label) => `<button class="bsw" type="button" aria-pressed="${on}" aria-label="${esc(label)}"><span class="track" aria-hidden="true"><i></i></span><span class="st">${on ? 'On' : 'Off'}</span></button>`;
  const mark = (kind) => icon({ ok: 'check', warn: 'warn', no: 'no', wait: 'wait', need: 'diamond' }[kind], 1.8);

  /** Scroll a panel body so the element with this id sits near its top (a state whose point is lower down). */
  function scrollTo(id, pad) {
    const el = document.getElementById(id), body = el && el.closest('.pbody');
    if (!body) return;
    body.scrollTop += el.getBoundingClientRect().top - body.getBoundingClientRect().top - (pad == null ? 8 : pad);
  }

  /** R9.1's: the home laptop's own page (localhost:8098/...), the console's look, one wide panel. */
  function localPage(opts) {
    const bar = `<header class="topbar" role="banner"><div class="brand"><span class="core" aria-hidden="true">${coreSVG('sm')}</span><b class="wordmark">JARVIS</b>` +
      '<span class="status"><i aria-hidden="true"></i><span>This laptop only</span></span></div>' +
      `<div class="timebox" aria-hidden="true"><time class="clock">${CLOCK}</time><span class="date">${esc(opts.where || 'localhost:8098')}</span></div>` +
      `<div class="tools">${btn('Sign out', 'r12-signout')}</div></header>`;
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck r12-local">${bar}</div>${panel(opts.panel)}`;
    ready();
  }
  /** The Home panel's frame (console-home-panel.js): the alarm's state line, its buttons, the camera chips, then R12's cards. */
  function homeFrame(inner, opts) {
    const o = opts || {};
    return '<div class="home" id="home"><div class="bnote hnote" role="status"></div>' +
      `<div class="hstate ${o.armed ? 'on' : 'off'}" role="status">${o.armed ? 'Armed (Night)' : 'Disarmed'}</div>` +
      `<p class="bfine hsub">${o.armed ? 'The burglar alert is on. Disarm needs your passkey.' : 'The burglar alert is off. Arm it when everyone is out or asleep.'}</p>` +
      '<div class="hacts"><button class="btn lift bact" type="button">Arm (Away)</button><button class="btn bact" type="button">Arm (Night)</button><button class="btn bact" type="button" disabled>Disarm</button></div>' +
      '<ul class="hchips" aria-label="Cameras"><li class="hchip on">Living room · online</li></ul>' + inner + '</div>';
  }

  window.R9 = Object.freeze({ P, esc, icon, promise, laptop, phone, localPage, homeFrame, coreSVG, camFrame, helpersFrame, chip, btn, sw, mark, scrollTo, setClock, chat: (o) => chat(o), clock: () => CLOCK });
}());
// docs/plans/r12-mockups/tools/pics.js -- the drawn stand-ins for what the home camera sees, for the home laptop's own
// areas page (the R12 plan's 4.7): a living room in flat shapes, seen from a camera high on a wall (the sofa, a pet's
// bowls, the kitchen counter through an opening, the balcony door, a dog on the floor). No photo, no person, no brand.
// The only colours that are not console tokens are here, inside the drawing: they stand for the room. Mockups only.
(function () {
  'use strict';
  /** The living room, 320 x 200 (16:10, the sub-stream's shape). opts.dog: draw the dog; opts.night: the camera's grey
   *  infrared picture. */
  function room(opts) {
    const o = opts || {};
    const n = !!o.night;
    const c = n ? { wall: '#5c5f63', floor: '#45484c', sofa: '#6b6e72', cush: '#7a7d81', counter: '#727579', top: '#8a8d91', door: '#3a3d41',
      glass: '#4d5054', bowl: '#9a9da1', water: '#85888c', dog: '#b0b3b7', rug: '#505357', frame: '#686b6f', plant: '#5f6266' }
      : { wall: '#d9cdb8', floor: '#b48a5e', sofa: '#4f6f8f', cush: '#6d8bab', counter: '#8a6a4a', top: '#e8e2d6', door: '#7b8a8f',
        glass: '#b9d3df', bowl: '#c0392b', water: '#2e86c1', dog: '#c8995b', rug: '#a0522d', frame: '#6b4f3a', plant: '#4c7a3d' };
    const dog = o.dog ? `<g transform="translate(${o.dogX || 214} ${o.dogY || 150})"><ellipse cx="0" cy="0" rx="17" ry="8" fill="${c.dog}"/>` +
      `<circle cx="16" cy="-6" r="6.5" fill="${c.dog}"/><path d="M19 -11 l4 -5 l1 6 z" fill="${c.dog}"/><rect x="-14" y="5" width="3" height="7" fill="${c.dog}"/>` +
      `<rect x="9" y="5" width="3" height="7" fill="${c.dog}"/><path d="M-17 -2 q-7 -6 -6 -12" stroke="${c.dog}" stroke-width="3" fill="none"/></g>` : '';
    return `<svg viewBox="0 0 320 200" role="img" aria-label="A drawing of a living room seen from the camera: a sofa on the left, a balcony door, the kitchen counter through an opening on the right, the pet's bowls on the floor${o.dog ? ', a dog on the floor' : ''}.">` +
      `<rect width="320" height="200" fill="${c.wall}"/>` +
      `<polygon points="0,118 320,118 320,200 0,200" fill="${c.floor}"/>` +
      // the balcony door (left wall)
      `<rect x="14" y="30" width="58" height="92" fill="${c.door}"/><rect x="20" y="36" width="21" height="80" fill="${c.glass}"/><rect x="45" y="36" width="21" height="80" fill="${c.glass}"/>` +
      // a picture frame and a plant
      `<rect x="118" y="34" width="40" height="28" fill="${c.frame}"/><rect x="122" y="38" width="32" height="20" fill="${c.top}"/>` +
      `<rect x="168" y="104" width="12" height="16" fill="${c.frame}"/><circle cx="174" cy="96" r="12" fill="${c.plant}"/>` +
      // the sofa (left, on the floor)
      `<rect x="78" y="92" width="96" height="44" rx="6" fill="${c.sofa}"/><rect x="84" y="80" width="84" height="22" rx="6" fill="${c.cush}"/>` +
      `<rect x="72" y="96" width="12" height="40" rx="4" fill="${c.sofa}"/><rect x="168" y="96" width="12" height="40" rx="4" fill="${c.sofa}"/>` +
      // a rug
      `<ellipse cx="150" cy="168" rx="70" ry="16" fill="${c.rug}" opacity=".55"/>` +
      // the kitchen opening and its counter (right)
      `<rect x="232" y="22" width="88" height="98" fill="${c.door}" opacity=".45"/><rect x="236" y="80" width="84" height="44" fill="${c.counter}"/>` +
      `<rect x="232" y="74" width="88" height="8" fill="${c.top}"/>` +
      // the pet's bowls
      `<ellipse cx="262" cy="178" rx="10" ry="4" fill="${c.bowl}"/><ellipse cx="286" cy="180" rx="10" ry="4" fill="${c.water}"/>` +
      dog + '</svg>';
  }
  window.R12PIC = Object.freeze({ room });
}());
// docs/plans/r12-mockups/tools/r12.js -- the R12 part 1 screens' pieces for the seven mockup pages (Modes, Your devices,
// the restricted console, Children, Pets, Fall watch, the fall alert), drawn with the console's own classes: the
// Integrations cards (.integ, .ihead, .istate, .ibody, .inote; the Alerts card's .asec, .trow, .arow and the Phone app
// card's .phones, .phone, .pactions), the deck switch (.bsw), Approvals -> Permissions (.bset, .dhead, .dbody, .pgsec,
// .pgrp, .seg, .seg-opt, .never, .pgnote), the Home panel (.home, .hstate, .hacts, .hchips, .hh), the coach cards
// (.vt-card.r8-card, amber .r8-warn, .vt-chip with data-status, .r8-checks, .tiles, .r8-promise), R10's Care pieces
// (.seg people, the statement's 3 px rule, .vopt ticks), the chat (.scroll, .thread, .row.user, .row.jarvis, .bubble,
// .meta, .sys), the sign-in gate (.gate, .gate-card), .bnote, .bfine, .sfine, .lerr, .minput and the confirm dialog
// .bdialog; tools/r12-common.css places them. Every fixed line is the R12 plan's (docs/plans/r12-home-modes.md v12.0.1,
// section 6.2). Made-up people, pets and devices (Amma, Achan, Anu; Bruno the dog, Coco the cat; "Laptop", "Phone",
// "Living-room laptop", "Anu's tablet"). Fixed example data for Fri 11 Dec 2026. Mockups only: nothing here is product
// code. Needs tools/deck.js (window.R9) and tools/pics.js (window.R12PIC).
(function () {
  'use strict';
  const { icon, chip, esc, homeFrame } = window.R9;
  const PIC = window.R12PIC;

  // ---- the plan's fixed lines (6.2), word for word ---------------------------------------------------------------------
  const L = Object.freeze({
    quiet: 'Quiet hours: JARVIS starts nothing aloud and holds calm alerts. Urgent alerts still ring, and safety lines are still spoken.',
    dnd: 'Do not disturb: the same, now, on every device.',
    calls: 'Calls keep their own rule: no call to anyone between 21:00 and 08:00.',
    dndOff: (n) => `Do not disturb is off. ${n} alerts were held: open Activity.`,
    guest: 'Guest mode: JARVIS answers general questions. Nothing personal is shown or said.',
    guestNo: 'In guest mode I can’t see personal things.',
    guestLeave: 'Leaving guest mode needs the owner’s passkey.',
    guestGone: 'The guest’s conversation is deleted when guest mode ends.',
    hi: (n) => `Hi ${n}! Ask me anything.`,
    off: 'That’s switched off for you. Ask a grown-up.',
    topic: 'That’s one to ask a grown-up about.',
    resting: (t) => `JARVIS is resting now. Back at ${t}.`,
    grownup: (n) => `Grown-up: leave ${n}’s mode (passkey).`,
    caring: 'I’m really glad you told me. Please talk to a grown-up you trust right now. You can also call Tele-MANAS on 14416, free, any time you need to talk (Ministry of Health and Family Welfare), or the child helpline 1098 (Ministry of Women and Child Development). If you are in danger now, call 112.',
    petsKept: 'Only times and places are kept. Never a picture.',
    keepOut: (p, a) => `${p} is in a keep-out area: ${a}.`,
    notSeen: (p, h) => `${p} hasn’t been seen for ${h} hours.`,
    noFed: 'The camera never ticks Fed.',
    extra: 'An extra alert only. Never the only safety. Not a medical device.',
    gate: 'Fall watch is built but stays off: it hasn’t passed its safety test yet.',
    visitors: 'Tell visitors that fall watch is on in this room.',
    noPic: 'Never a picture or video. It names nobody.',
    fell: (r) => `Someone may have fallen in ${r}. JARVIS is asking if they are okay.`,
    ask: 'Are you okay? Say ‘I’m fine’ or tap.',
    fine: (t) => `They said they’re fine (${t}).`,
    noAnswer: (r) => `No answer yet from ${r}. Check on them now.`,
    e112: 'In an emergency, call 112.',
  });

  // ---- small builders ----------------------------------------------------------------------------------------------------
  const slug = (s) => String(s).replace(/\W+/g, '').toLowerCase();
  const b = (label, cls, extra) => `<button class="btn lift bact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${label}</button>`;
  const s = (label, cls, extra) => `<button class="btn lift sact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${label}</button>`;
  const ib = (name, label, cls, extra) => `<button class="btn lift sact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${icon(name, 1.8)}${label}</button>`;
  const sw = (on, label) => `<button class="bsw" type="button" aria-pressed="${on}" aria-label="${esc(label)}"><span class="track" aria-hidden="true"><i></i></span><span class="st">${on ? 'On' : 'Off'}</span></button>`;
  const seg = (name, opts, sel, cls, never) => `<div class="seg${cls ? ' ' + cls : ''}" role="radiogroup" aria-label="${esc(name)}">` +
    opts.map((o, i) => `<span class="seg-wrap"><input class="opt-in" type="radio" name="r12-${slug(name)}" id="r12-${slug(name)}-${i}"${i === sel ? ' checked' : ''}>` +
      `<label class="seg-opt${never && i === opts.length - 1 ? ' never' : ''}" for="r12-${slug(name)}-${i}">${o}</label></span>`).join('') + '</div>';
  const trow = (label, hint, control) => `<div class="trow"><div class="btxt"><b>${label}</b>${hint ? `<span class="fine">${hint}</span>` : ''}</div>${control}</div>`;
  const asec = (title, inner, id) => `<div class="asec"${id ? ` id="${id}"` : ''}><h3>${title}</h3>${inner}</div>`;
  const integ = (id, cls, title, state, body, st) => `<section class="integ ${cls}" id="${id}" data-state="${st || 'ready'}" aria-labelledby="${id}-h">` +
    `<div class="ihead"><b id="${id}-h">${title}</b><span class="istate">${state}</span></div><div class="ibody">${body}</div></section>`;
  const card = (id, title, chipHtml, body, cls, role) => `<section class="vt-card r8-card${cls ? ' ' + cls : ''}" id="${id}" aria-labelledby="${id}-h"${role ? ` role="${role}"` : ''}>` +
    `<div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const acts = (...x) => `<div class="sacts">${x.join('')}</div>`;
  const checks = (rows) => `<ul class="r8-checks">${rows.map(([cls, mark, name, small, word]) => `<li class="${cls}"><span class="r8-mark" aria-hidden="true">${mark}</span>` +
    `<span>${name}${small ? `<small>${small}</small>` : ''}</span><em>${word}</em></li>`).join('')}</ul>`;
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;
  const field = (label, control) => `<label class="hp-field"><span class="snote">${label}</span>${control}</label>`;
  const select = (opts, sel) => `<select class="minput">${opts.map((o, i) => `<option${i === sel ? ' selected' : ''}>${o}</option>`).join('')}</select>`;
  const tick = (title, small, on, err) => `<label class="vopt r12-tick${err ? ' r12-bad' : ''}"><input class="vin" type="checkbox"${on ? ' checked' : ''}${err ? ' aria-invalid="true"' : ''}>` +
    `<span class="vlab"><b>${title}</b>${small ? `<small>${small}</small>` : ''}</span><span></span></label>`;
  const promiseBox = (bold, rest) => `<p class="r8-promise r12-promise">${icon('eye')}<span><b>${bold}</b> ${rest}</span></p>`;
  const extraLine = () => `<p class="bnote r12-extra">${icon('warn', 1.8)}<span><b>${L.extra}</b></span></p>`;
  const dialog = (title, lines, keep, go, danger) => '<div class="r12-scrim" aria-hidden="true"></div>' +
    `<dialog class="bdialog r12-dlg" open role="alertdialog" aria-labelledby="r12-dlg-h"><h2 id="r12-dlg-h">${title}</h2>${lines.map((l, i) => `<p${i ? '' : ' class="strong"'}>${l}</p>`).join('')}` +
    `<div class="actions"><button class="btn" type="button">${keep}</button><button class="btn ${danger ? 'danger' : 'primary'}" type="button">${go}</button></div></dialog>`;
  const msg = (who, text, meta) => `<div class="row ${who}"><div class="bubble">${text}</div>${meta ? `<div class="meta">${meta.map((m) => `<span>${m}</span>`).join('')}</div>` : ''}</div>`;
  const sys = (text) => `<div class="sys" role="status">${text}</div>`;
  const root = (inner) => `<div class="r12">${inner}</div>`;

  // ---- screen 1: Integrations -> Modes (row 97) ----------------------------------------------------------------------------
  const DND_FOR = ['1 hour', '2 hours', 'Until morning', 'Until I turn it off'];
  const STILL = [['ok', '✓', 'Still ring and are spoken', 'Burglar and hazard alarms, the boil-over warning, fall watch, an SOS, a disaster near you', 'Always'],
    ['', '·', 'Held until it ends', 'Calm alerts: bills, reminders, the wardrobe; you get them at the end', 'Held'],
    ['', '·', 'Dropped', 'Nudges (water, stand up, focus): stale later, so not kept', 'Dropped']];
  function modesCard(st) {
    const now = st === 'dnd' ? `<div class="bnote r12-now" role="status">${icon('bell', 1.8)}<span><b>Do not disturb is on for 52 more minutes</b> (until 15:00), on every device. ${L.quiet.split(': ')[1].replace('JARVIS starts nothing aloud and holds calm alerts. ', '')}</span>${b('Turn it off', 'primary')}</div>`
      : st === 'quiet' ? `<div class="bnote r12-now" role="status">${icon('wait', 1.8)}<span><b>Quiet hours until 06:30.</b> Urgent alerts still ring, and safety lines are still spoken.</span>${b('Do not disturb instead')}</div>` : '';
    const state = st === 'dnd' ? 'Do not disturb · 52 min left' : st === 'quiet' ? 'Quiet until 06:30' : 'Nothing on now';
    const dnd = asec('Do not disturb', `<p class="fine r12-p">${L.dnd} Or say “Jarvis, do not disturb for an hour”.</p>` +
      `<div class="r12-for">${seg('Do not disturb for', DND_FOR, 0, 'r12-four')}</div>` +
      (st === 'dnd' ? trow('On now', 'Until 15:00 · set on this laptop at 14:00', sw(true, 'Do not disturb on now')) : `<div class="pactions r12-pact">${b('Do not disturb now', 'primary')}</div>`), 'r12-dnd');
    const quiet = asec('Quiet hours', trow('Every night', L.quiet, sw(true, 'Quiet hours every night')) +
      `<div class="arow"><span>From</span><input type="time" value="23:00" aria-label="Quiet hours start"><span>to</span><input type="time" value="06:30" aria-label="Quiet hours end">${b('Save times')}</div>` +
      `<div class="trow r12-speak"><div class="btxt"><b>Answer my voice in quiet</b><span class="fine">When you talk to JARVIS in quiet hours or do not disturb.</span></div>${seg('Answer my voice in quiet', ['Screen only', 'Softly'], 0, 'two')}</div>` +
      `<p class="fine r12-p">${L.calls}</p>`, 'r12-quiet');
    const guest = asec('Guest mode', `<p class="fine r12-p">${L.guest} ${L.guestLeave}</p>` +
      `<div class="pactions r12-pact">${b('Guest mode on this device')}${b('On another device')}</div>`, 'r12-guest');
    const kids = asec('A child’s device', '<p class="fine r12-p">Hand this device to Anu: only what you allowed for Anu. Your passkey takes it back.</p>' +
      `<div class="pactions r12-pact">${b('Anu’s mode on this device')}</div>`, 'r12-kids');
    const still = asec('What still reaches you in quiet', checks(STILL), 'r12-still');
    return integ('r12-modes', 'alerts r12-modes', 'Modes', state, now + dnd + quiet + guest + kids + still, st === 'off' ? 'ready' : 'on');
  }
  /** The Alerts card after R12: its quiet-hours block is one line pointing to Modes (D1). */
  function alertsCard() {
    return integ('r12-alerts', 'alerts', 'Alerts', 'Telegram and 2 browsers', asec('Quiet hours', `<p class="fine r12-p">Quiet hours are in Modes: 23:00 to 06:30, on.</p><div class="pactions r12-pact">${b('Open Modes')}</div>`) +
      asec('Ring', trow('Only urgent things ring', 'Everything else arrives silently.', sw(true, 'Only urgent things ring'))) +
      asec('Which alerts', trow('Someone may have fallen (fall watch)', 'Urgent - always on while fall watch is on', '') +
        trow('A pet in a keep-out area', 'By day; dropped in quiet hours', `<select aria-label="A pet in a keep-out area"><option>Alert me</option></select>`) +
        trow('A child asked about something to look at', 'By day; held at night', `<select aria-label="A child asked about something to look at"><option>Alert me</option></select>`)));
  }
  function modes(st) {
    return root(modesCard(st === 'alerts' ? 'off' : st) + (st === 'alerts' ? alertsCard() : ''));
  }

  // ---- screen 2: Integrations -> Your devices (row 92) ---------------------------------------------------------------------
  const DEVICES = [
    { name: 'Laptop', what: 'This device · Chrome · alerts on · used now', mode: '', me: true },
    { name: 'Phone', what: 'The JARVIS app · alerts on · used 10 min ago', mode: '' },
    { name: 'Living-room laptop', what: 'Chrome · alerts on, with no words · used 13:58', mode: ['amber', 'Guest mode'] },
    { name: 'Anu’s phone', what: 'Chrome · no alerts · used yesterday, 18:40', mode: ['amber', 'Anu’s mode'] },
  ];
  function deviceRow(d, i, st) {
    const renaming = st === 'rename' && i === 2;
    const name = renaming ? `<label class="hp-field r12-rename"><span class="snote">Name <span class="r12-soft">(your words, up to 30 letters)</span></span><input class="minput" type="text" maxlength="30" value="Living-room laptop" autocomplete="off"></label>` : `<b>${d.name}</b>`;
    const tag = d.mode ? chip(d.mode[0], d.mode[1]) : d.me ? chip('ok', 'You') : chip('', 'Yours');
    const buttons = renaming ? b('Save', 'primary') + b('Cancel') : d.me ? b('Rename') + b('Sign out') :
      b('Rename') + (d.mode ? b(d.mode[1] === 'Guest mode' ? 'Leave guest mode' : 'Leave Anu’s mode') : b('Guest mode')) + b('Sign out this device', '', ` aria-label="Sign out ${esc(d.name)}"`);
    return `<li class="phone r12-dev"><div class="r12-devhead">${name}${renaming ? '' : tag}</div><span class="fine">${d.what}</span><div class="pactions">${buttons}</div></li>`;
  }
  function devicesCard(st) {
    const body = '<p class="fine r12-p">Every device signed in to JARVIS. Your conversations, memory, alerts and modes follow you; each device keeps its own look, bar and voice.</p>' +
      `<ul class="phones">${DEVICES.map((d, i) => deviceRow(d, i, st)).join('')}</ul>` +
      trow('New devices need your passkey', 'On since you added Anu: a new device sees nothing personal until you say whose it is. Turning it off needs your passkey.', sw(true, 'New devices need your passkey')) +
      `<div class="pactions r12-pact">${b('Sign out everywhere')}</div><p class="fine r12-p">Sign out everywhere: every device but this one, at once.</p>`;
    return integ('r12-devices', 'phonelink r12-devices', 'Your devices', '4 signed in', body);
  }
  function devices(st) {
    if (st === 'signout') {
      return { body: root(devicesCard('list')), extra: dialog('Sign out Phone?', ['Phone is signed out on its next tap.', 'Signing in there again needs your passkey, because new devices need it.'], 'Keep Phone', 'Sign out Phone', true) };
    }
    return root(devicesCard(st));
  }
  /** The new device's own page (D5): only this, until he says whose it is. The sign-in gate's card. */
  function trust() {
    return '<div class="gate show r12-gate"><div class="gate-card card hud r12" role="dialog" aria-modal="true" aria-labelledby="r12-trust-h">' +
      `<h2 id="r12-trust-h">Is this your device?</h2><p>JARVIS hasn’t seen this device before. Nothing personal shows until you say whose it is.</p>` +
      `<div class="r12-trust">${ib('check', 'Yes, it’s mine', 'primary', ' aria-describedby="r12-tr-1"')}<p class="fine" id="r12-tr-1">Confirm with your passkey.</p>` +
      `${ib('chat', 'It’s Anu’s')}<p class="fine">Only what you allowed for Anu. No passkey needed.</p>` +
      `${ib('eye', 'It’s a guest’s')}<p class="fine">Guest mode: nothing personal. No passkey needed.</p></div>` +
      '<p class="fine r12-p">Leaving Anu’s mode or guest mode later needs your passkey.</p></div></div>';
  }
  function continueChat() {
    const body = msg('jarvis', 'Good afternoon. What can I do?');
    const above = '<div class="bnote r12-continue" role="status"><span><b>Continue your conversation from Laptop (14:05)</b> “Plan Sunday’s lunch for six”</span>' +
      `<span class="r12-cacts">${b('Continue', 'primary')}${b('Not now')}</span></div>`;
    return { body, above };
  }

  // ---- screen 3: the restricted console (rows 97 and 98) ---------------------------------------------------------------------
  const GUEST_PILL = { text: 'Guest mode', label: 'Guest mode is on on this laptop', cls: 'alert', restricted: true, leave: b('Leave guest mode') };
  const CHILD_PILL = { text: 'Anu’s JARVIS', label: 'Anu’s mode is on on this laptop', cls: 'alert', restricted: true, leave: b('Grown-up: leave', '', ` aria-label="${esc(L.grownup('Anu'))}"`) };
  function restrictedChat(st) {
    if (st === 'guest' || st === 'leave') {
      return { title: 'Guest mode', restricted: true, hint: L.guest,
        body: sys(L.guest) + msg('user', 'What’s on the calendar today?') + msg('jarvis', L.guestNo + ' I can help with the weather, a place, a video or a question.') +
          msg('user', 'Will it rain this evening?') + msg('jarvis', 'Light rain is likely after 7 pm, about a 60 % chance. Take an umbrella if you go out.', ['Weather']) };
    }
    if (st === 'hours') {
      return { title: 'Anu’s JARVIS', restricted: true, hint: 'Anu’s mode: what your grown-up allowed.', body: sys(L.resting('07:00')) };
    }
    if (st === 'caring') {
      return { title: 'Anu’s JARVIS', restricted: true, hint: 'Anu’s mode: what your grown-up allowed.',
        body: sys(L.hi('Anu')) + msg('user', 'i feel like hurting myself') + msg('jarvis', L.caring) };
    }
    const blocked = st === 'blocked';
    return { title: 'Anu’s JARVIS', restricted: true, hint: 'Anu’s mode: what your grown-up allowed.',
      body: sys(L.hi('Anu')) + (blocked
        ? msg('user', 'send an email to papa that i finished homework') + msg('jarvis', L.off) + msg('user', 'how do you make a real gun') + msg('jarvis', L.topic)
        : msg('user', 'why is the sky blue') + msg('jarvis', 'Sunlight has all the colours in it. When it passes through the air, tiny bits of air scatter blue light much more than red, so blue reaches your eyes from every part of the sky.') +
          msg('user', 'what is 7 times 8') + msg('jarvis', '7 × 8 = 56. A trick: 5, 6, 7, 8 — so 56 = 7 × 8.')) };
  }
  function restricted(st) {
    if (st === 'start') {
      return { owner: true, body: root(modesCard('off')),
        extra: dialog('Start guest mode on this device?', ['This device shows a simple JARVIS: chat and voice only. Nothing personal is shown or said.', 'Leaving guest mode needs your passkey. ' + L.guestGone], 'Cancel', 'Start guest mode') };
    }
    const pill = st === 'guest' || st === 'leave' ? GUEST_PILL : CHILD_PILL;
    const extra = st === 'leave' ? dialog('Leave guest mode?', ['The owner confirms with their passkey.', L.guestGone], 'Stay in guest mode', 'Use passkey') : '';
    return { pill, chat: restrictedChat(st), extra };
  }

  // ---- screen 4: Approvals -> Permissions -> a child (row 98) ----------------------------------------------------------------
  const WHOSE = ['You', 'Anu', 'Add a child'];
  const prow = (label, hint, ch, note) => `<div class="pgrp"><div class="btxt"><span class="bl">${label}</span><small>${hint}</small>${note ? `<small class="pgnote">${note}</small>` : ''}</div>${ch}</div>`;
  const locked = (label, hint) => `<div class="pgrp r12-locked"><div class="btxt"><span class="bl">${label}</span><small>${hint}</small><small class="pgnote pgro">Never for children</small></div></div>`;
  const allow = (name, on) => seg(name, ['Allowed', 'Never'], on ? 0 : 1, 'two', true);
  const PC1 = 'I am Anu’s parent or legal guardian (or have their parent’s agreement). JARVIS may keep what Anu asks and what it answers for 30 days, for me to read, on my account only. It is never used for anything else, and I can delete it at any time.';
  function permsShell(sel, inner) {
    return '<div id="approvals"><div class="empty">Nothing waiting.</div></div>' +
      '<section class="bset" id="permSet"><h3 class="dhead"><button class="dsc" type="button" aria-expanded="true"><span class="dl">Permissions</span><span class="dsum">Anu: 3 allowed</span></button></h3>' +
      '<div class="dbody r12">' + `<p class="bfine plead">What JARVIS may do without asking. Anything that can’t be undone always asks first, or never happens.</p>` +
      `<div class="r12-whose" id="r12-whose"><span class="snote">Whose permissions</span>${seg('Whose permissions', WHOSE, sel, 'r12-three')}</div>` + inner + '</div></section>';
  }
  function childAdd() {
    return permsShell(2, '<h4 class="pgsec">Add a child</h4>' +
      field('Name <span class="r12-soft">(your words, up to 30 letters)</span>', '<input class="minput" type="text" maxlength="30" value="Anu" autocomplete="off">') +
      `<fieldset class="r12-fs"><legend class="snote">Age group</legend>${seg('Age group', ['Under 8', '8 to 12', '13 to 17'], 1, 'r12-three')}</fieldset>` +
      '<div class="arow r12-hours"><span>Anu may use JARVIS from</span><input class="minput" type="time" value="07:00" aria-label="From"><span>to</span><input class="minput" type="time" value="20:30" aria-label="To"></div>' +
      '<section class="r12-yes" id="r12-yes"><h4 class="pgsec">Your yes, as Anu’s parent</h4>' + `<blockquote class="r12-stmt">${PC1}</blockquote>` +
      tick('I confirm this', 'Parent or legal guardian', true) + '</section>' +
      '<p class="bnote r12-p">Adding a child switches on “New devices need your passkey”, so Anu can’t get round Anu’s mode by signing in again.</p>' +
      `<div class="sacts">${s('Save with passkey', 'primary')}${s('Cancel')}</div><p class="sfine">Nothing is kept for Anu until you tick and save.</p>`);
  }
  function childRows() {
    return permsShell(1, '<p class="bnote r12-p">What Anu may do on Anu’s devices. By default Anu can only talk with JARVIS. Anything that sends, pays or can’t be undone is never allowed for a child.</p>' +
      '<h4 class="pgsec">Always</h4>' + prow('Talk with JARVIS', 'Homework, questions, stories, for Anu’s age', '', 'Always on, with the topics you choose') +
      '<h4 class="pgsec">You may allow</h4>' +
      prow('Weather', 'Today’s weather and the forecast', allow('Weather', true)) +
      prow('YouTube', 'Search videos, with YouTube’s strict safe search', allow('YouTube', true)) +
      prow('Web search, filtered', 'Safe search, and only the sites on your list', allow('Web search, filtered', false)) +
      prow('Places', 'Find a place and how far it is', allow('Places', false)) +
      prow('Lights and fans', 'Switch everyday devices; never locks, the alarm or heaters', allow('Lights and fans', false)) +
      prow('Grocery list', 'Add to your grocery list', allow('Grocery list', true)) +
      '<h4 class="pgsec">Never for children</h4>' +
      locked('Email, WhatsApp, calls and SOS', 'Sending anything to anyone') + locked('Bills and payments', 'Money of any kind') +
      locked('Your calendar, mail, contacts, memory, vault and notes', 'Everything personal of yours') + locked('Cameras, the alarm, locks and Care', 'Watching, unlocking or Care') +
      '<h4 class="pgsec">The brain</h4>' +
      `<div class="pgrp"><div class="btxt"><span class="bl">Use the paid brain for guests and children</span><small>Weather, YouTube and the grocery list need it: about ₹0.15 a question, at most 40 a day (about ₹6). Off: Anu only talks with JARVIS, for ₹0.</small></div>${sw(false, 'Use the paid brain for guests and children')}</div>`);
  }
  const TOPICS = [['Adult and sexual content', true], ['Violence and weapons', true], ['Drugs, alcohol and smoking', true], ['Gambling', true],
    ['Dating', true], ['Scary content', true], ['Sharing personal details (address, phone, school)', true], ['Buying things', true]];
  function childTopics() {
    return permsShell(1, '<h4 class="pgsec">Topics Anu’s JARVIS keeps away from</h4>' +
      `<p class="bfine r12-p">A blocked question gets: “${L.topic}” It is a word check, not a guarantee: read Anu’s log now and then.</p>` +
      `<div class="vlist">${TOPICS.map(([t, on]) => tick(t, '', on)).join('')}</div>` +
      '<p class="bnote r12-p r12-always"><b>Always, and never switched off:</b> if Anu talks about hurting themselves, JARVIS answers with a caring line and India’s free helplines (Tele-MANAS 14416, the child helpline 1098, 112), and tells you.</p>' +
      '<h4 class="pgsec">Web search sites</h4><p class="bfine r12-p">Used only if you allow “Web search, filtered”.</p>' +
      `<ul class="r12-sites">${['kids.britannica.com', 'www.natgeokids.com', 'ncert.nic.in'].map((x) => `<li><span>${x}</span>${b('Remove', '', ` aria-label="Remove ${x}"`)}</li>`).join('')}</ul>` +
      `<div class="arow"><input class="minput" type="text" placeholder="Add a site, like example.org" aria-label="Add a site">${b('Add')}</div>` +
      '<h4 class="pgsec">Anu’s log</h4><div class="arow"><span>Keep it for</span>' + `<select class="minput" aria-label="Keep Anu’s log for"><option>30 days</option></select></div>`);
  }
  const LOG = [
    ['18:42', 'Anu’s phone', 'i feel like hurting myself', ['red', 'Caring line given'], 'You were told at 18:42.'],
    ['17:10', 'Anu’s phone', 'how do you make a real gun', ['amber', 'Blocked: violence and weapons'], ''],
    ['17:08', 'Anu’s phone', 'send an email to papa that i finished homework', ['amber', 'Switched off: email'], ''],
    ['16:55', 'Living-room laptop', 'why is the sky blue', ['ok', 'Answered'], 'Sunlight has all the colours in it…'],
    ['16:54', 'Living-room laptop', 'what is 7 times 8', ['ok', 'Answered'], '7 × 8 = 56…'],
  ];
  function childLog() {
    const rows = LOG.map(([t, dev, q, [cs, cw], a]) => `<li class="r12-logrow"><div class="r12-loghead"><span class="r12-time">${t}</span>${chip(cs, cw)}</div>` +
      `<p class="r12-q">“${q}”</p><p class="fine">${dev}${a ? ' · ' + a : ''}</p>${b('Delete', '', ` aria-label="Delete the entry of ${t}"`)}</li>`).join('');
    return permsShell(1, '<h4 class="pgsec">Anu’s log · today</h4>' +
      '<p class="bfine r12-p">Every question Anu asked and what JARVIS did. Kept 30 days, on this console only: never in the brief, Telegram or the AI.</p>' +
      `<div class="r12-days">${seg('Day', ['Today', 'Yesterday', 'Earlier'], 0, 'r12-three')}</div><ul class="r12-log">${rows}</ul>` +
      `<div class="sacts">${s('Delete all of Anu’s log', 'danger')}</div>`);
  }
  function children(st) {
    return { add: childAdd, rows: childRows, topics: childTopics, log: childLog }[st]();
  }

  // ---- screen 5: Home -> Pets (row 121) ------------------------------------------------------------------------------------
  const SEEN = [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]; // Bruno today, hours 0-23 (now 14:05)
  function hoursStrip(seen, now) {
    const cells = seen.map((v, h) => `<i class="${h > now ? 'r12-fut' : v ? 'r12-on' : ''}" title="${String(h).padStart(2, '0')}:00${v ? ' seen' : ''}"></i>`).join('');
    return `<div class="r12-strip" role="img" aria-label="Seen today in the hours 07 to 09 and 11 to 14."><div class="r12-cells">${cells}</div>` +
      '<div class="r12-ticks" aria-hidden="true"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div></div>';
  }
  const FEED = (st) => checks([['ok', '✓', 'Morning feed · 08:00', 'Fed at 08:10 · Achan’s turn', 'Fed'], ['ok', '✓', 'Water · 09:00', 'Done at 09:05', 'Done'],
    ['', '·', 'Walk · 18:00', 'Anu’s turn', 'Later'], ['', '·', 'Evening feed · 19:30', 'Achan’s turn', st === 'fed' ? 'Fed' : 'Later']]);
  function petCards(st) {
    const keep = st === 'keepout' ? card('r12-ko', 'Keep-out area', chip('amber', '14:04'), `<p class="r8-lead">${L.keepOut('Bruno', 'kitchen counter')}</p>` +
      '<p class="sfine">Seen there 2 times today. Alerts come by day only; in quiet hours they are dropped.</p>' + acts(s('Seen it', 'primary'), s('Not a keep-out area')), 'r8-warn', 'status') : '';
    const bruno = card('r12-bruno', 'Bruno · dog', chip('ok', st === 'keepout' ? 'Seen 1 min ago' : 'Seen 12 min ago'),
      `<div class="r12-last"><span class="k">Last seen</span><b>${st === 'keepout' ? 'Kitchen counter' : 'By the sofa'}</b><small>${st === 'keepout' ? '14:04' : '13:53'} · Living room camera</small></div>` +
      '<h4 class="r8-sub-h">Today</h4>' + hoursStrip(SEEN, 14) + '<p class="sfine">Seen in 7 of the last 14 hours.</p>' +
      '<h4 class="r8-sub-h">Food, water and walks</h4>' + FEED(st) + acts(s('Fed: evening feed', 'primary'), s('Walk done')) + `<p class="sfine">${L.noFed}</p>`);
    const coco = card('r12-coco', 'Coco · cat', chip('', 'Seen 4 h ago'),
      '<div class="r12-last"><span class="k">Last seen</span><b>Balcony door</b><small>09:58 · Living room camera</small></div>' +
      '<p class="sfine">“Not seen for 8 hours” is on for Coco: an alert by day if Coco isn’t seen by 17:58.</p>');
    return keep + bruno + coco;
  }
  function petsSetup() {
    return card('r12-psetup', 'Pets · set-up', '', '<h4 class="r8-sub-h">Your pets</h4>' +
      `<div class="r12-pets">${field('Name', '<input class="minput" type="text" value="Bruno" aria-label="Pet 1 name">')}${seg('Bruno is a', ['Dog', 'Cat'], 0, 'two')}</div>` +
      `<div class="r12-pets">${field('Name', '<input class="minput" type="text" value="Coco" aria-label="Pet 2 name">')}${seg('Coco is a', ['Dog', 'Cat'], 1, 'two')}</div>` +
      acts(s('Add a pet')) + '<p class="sfine">Two of one kind can’t be told apart: JARVIS says “one of your dogs”.</p>' +
      '<h4 class="r8-sub-h">Where to look</h4>' + field('Home camera', select(['Living room · spot Room · the Imou', 'Desk · spot Desk (not for pets)'], 0)) +
      '<p class="sfine">The areas (the sofa, the bowls, a keep-out kitchen counter) are marked once on your home laptop: localhost:8098/areas.</p>' +
      field('Tell me if a pet isn’t seen for', select(['Off', '4 hours', '8 hours', '12 hours'], 2)) +
      '<h4 class="r8-sub-h">Food, water and walks</h4>' +
      checks([['', '·', 'Morning feed · 08:00 · every day', 'Rota: Achan, Anu', 'Edit'], ['', '·', 'Water · 09:00 · every day', 'Rota: you', 'Edit'],
        ['', '·', 'Walk · 18:00 · every day', 'Rota: Anu', 'Edit'], ['', '·', 'Evening feed · 19:30 · every day', 'Rota: Achan, Anu', 'Edit']]) +
      acts(s('Add a time')) + '<p class="sfine">These are your chores: Helpers, Home shows them too, and Fed is the chore’s Done.</p>' +
      acts(s('Save', 'primary'), s('Cancel')));
  }
  function pets(st) {
    const top = `<h3 class="hh" id="r12-ph">Pets</h3>${promiseBox(L.petsKept, 'Read on your home laptop; the camera’s picture never leaves it.')}`;
    return root(homeFrame(top + (st === 'setup' ? petsSetup() : petCards(st)) + (st === 'setup' ? '' : acts(s('Pets set-up')))));
  }
  /** The home laptop's own page (localhost:8098/areas): the still, his areas, the list beside it. */
  function areasPage() {
    const box = (x, y, w, h, n, tag, cls) => `<span class="r12-box${cls ? ' ' + cls : ''}" style="left:${x}%;top:${y}%;width:${w}%;height:${h}%"><i class="r12-badge">${n}</i><em class="r12-tag">${tag}</em></span>`;
    const still = `<figure class="r12-still">${PIC.room({ dog: true })}<div class="r12-marks" aria-hidden="true">` +
      box(22, 38, 35, 32, 1, 'Sofa · rest area') + box(76, 84, 22, 12, 2, 'Food and water') + box(73, 36, 27, 27, 3, 'Kitchen counter · keep out', 'r12-keep') + box(3.5, 14, 20, 48, 4, 'Balcony door · keep out', 'r12-keep') +
      '</div><figcaption>Still · 11:20 · Living room camera</figcaption></figure>';
    const AREAS = [['1', 'Sofa', 'Rest area: lying here is never a fall', false, true], ['2', 'Food and water bowls', '', false, false],
      ['3', 'Kitchen counter', 'Keep out: an alert by day', true, false], ['4', 'Balcony door', 'Keep out: an alert by day', true, false]];
    const list = AREAS.map(([n, label, small, keep, rest]) => `<li class="r12-area"><span class="r12-badge r12-sb">${n}</span><div><b>${label}</b>${small ? `<small>${small}</small>` : ''}` +
      `<div class="r12-aopts">${tick('Keep out', '', keep)}${tick('Rest area (fall watch)', '', rest)}</div></div></li>`).join('');
    return '<div class="r12 r12-page">' + promiseBox('This still stays on this laptop.', 'It is held in memory while you mark it, never saved or sent anywhere, and dropped when you save. Only your areas are kept here.') +
      `<div class="r12-cols"><div>${still}<p class="sfine r12-keys">No mouse needed: Tab to an area, move it with the arrow keys, resize it with Shift and the arrows.</p></div>` +
      `<div><h3 class="r12-sh">Areas · Living room camera</h3><p class="sfine">Drag a box round each place, then pick its name from the list.</p>` +
      `${field('Name of area 4', select(['Balcony door', 'Food bowl', 'Water bowl', 'Pet bed', 'Sofa', 'Bed', 'Kitchen counter', 'Door', 'Window', 'Other'], 0))}` +
      `<ul class="r12-areas">${list}</ul>${acts(s('Save areas', 'primary'), s('Take a new still'))}` +
      '<p class="sfine">JARVIS in the cloud sees only how many areas there are, never the still or the boxes.</p></div></div></div>';
  }

  // ---- screen 6: Home -> Fall watch (row 122) ------------------------------------------------------------------------------
  const FW1 = 'Amma agreed that the home camera in this room may watch for a fall, on the home laptop only: it never keeps a picture or video and names nobody. If someone may have fallen, my phone is alerted and JARVIS asks aloud if they are okay. It is an extra alert only, not a medical device. Amma can ask me to switch it off at any time.';
  function fallGate() {
    return card('r12-fw', 'Fall watch', chip('amber', 'Off'), `<p class="r8-lead">${L.gate}</p>` + extraLine() +
      '<p class="sfine">It is tested on made-up footage of many kinds of falls, bodies and light; it is switched on only if it misses almost no falls and rings falsely at most once a week. When it passes, you choose the person and their room here.</p>' +
      checks([['', '·', 'Who it’s for', 'A person in Care, with their own yes', 'Later'], ['', '·', 'Their room', 'A home camera set to spot Room', 'Later'], ['', '·', 'Bathroom', 'Never: no camera looks there', 'Never']]));
  }
  function fallSetup() {
    return card('r12-fws', 'Set up fall watch', '', extraLine() +
      `<fieldset class="r12-fs"><legend class="snote">Who it’s for <span class="r12-soft">(from Care)</span></legend>${seg('Who it’s for', ['Amma', 'Achan'], 0, 'two')}</fieldset>` +
      field('Their room’s camera', select(['Living room · spot Room · the Imou'], 0)) +
      '<p class="sfine">Rest areas, where lying down is never a fall: Sofa (marked on the home laptop). A bathroom is never watched.</p>' +
      '<h4 class="r8-sub-h">Amma’s own yes</h4><p class="sfine">Read this to Amma. Amma ticks it.</p>' + `<blockquote class="r12-stmt">${FW1}</blockquote>` + tick('Amma agrees', 'Ticked by Amma', true) +
      '<h4 class="r8-sub-h">Others who use this room</h4><p class="sfine">Everyone who lives here and uses this room says yes too.</p>' +
      tick('Achan agrees', 'Ticked by Achan · the same statement', true) + tick('Anu', 'A child: your yes as parent', false) +
      `<p class="bnote r12-p">${L.visitors}</p>` + acts(s('Switch fall watch on', 'primary'), s('Cancel')));
  }
  function fallOn() {
    return card('r12-fwo', 'Fall watch · Amma’s room', chip('ok', 'Watching'), extraLine() +
      '<div class="r12-last"><span class="k">Watching</span><b>Living room</b><small>Living room camera · rest area: sofa · since 1 Dec</small></div>' +
      tiles([['0', 'alerts in 7 days'], ['1', 'test you did'], ['0', 'pictures kept']]) +
      `<p class="sfine">${L.noPic} ${L.visitors}</p>` +
      checks([['ok', '✓', 'Amma’s yes', 'Given 1 Dec 2026 · asked again each year', 'Yes'], ['ok', '✓', 'Achan’s yes', 'Given 1 Dec 2026', 'Yes'], ['', '·', 'Bathroom', 'No camera looks there', 'Never']]) +
      acts(s('Pause until tomorrow'), s('Settings')));
  }
  function fallWatch(st) {
    const top = '<h3 class="hh" id="r12-fh">Fall watch</h3>';
    return root(homeFrame(top + ({ gate: fallGate, setup: fallSetup, on: fallOn }[st])()));
  }

  // ---- screen 7: the fall alert ----------------------------------------------------------------------------------------------
  /** The banner above every panel of an open console (role=alertdialog; spoken even with Voice off). where: laptop | phone */
  function fallBanner(where, kind) {
    if (kind === 'fine') {
      return `<section class="r12-alarm r12-ok r12-${where}" role="status" aria-labelledby="r12-al-h"><div class="r12-al-icon" aria-hidden="true">${icon('check', 1.8)}</div>` +
        `<div class="r12-al-txt"><h2 class="r12-al-h" id="r12-al-h">Fall watch · 14:03 · Living room</h2><p class="r12-al-said">${L.fine('14:03')}</p>` +
        `<p class="r12-al-aloud">${icon('speak', 1.8)}<span>Answered on the living-room laptop, by voice. Still worried? Call them.</span></p></div>` +
        `<div class="r12-al-act">${s('OK', 'primary')}</div></section>`;
    }
    const owner = kind === 'owner';
    const noAns = kind === 'noanswer';
    const head = noAns ? 'Fall watch · 14:04 · no answer' : 'Fall watch · 14:02 · Living room';
    const said = noAns ? L.noAnswer('Amma’s room') : owner ? L.fell('Amma’s room') : L.ask;
    const aloud = noAns ? 'Nobody answered on the living-room laptop for 2 minutes.' : owner ? 'Every open JARVIS screen at home is asking aloud now.' : `${L.fell('Amma’s room')} Said aloud now, even with Voice off · listening for 20 s.`;
    const actions = noAns ? s('SOS', 'primary', ' aria-label="Open SOS (hold to send)"') + s('I’m with them') : owner ? s('I’m with them', 'primary') + s('SOS') : s('I’m fine', 'primary') + s('Get help');
    return `<section class="r12-alarm r12-${where}" role="alertdialog" aria-labelledby="r12-al-h"><div class="r12-al-icon" aria-hidden="true">${icon('warn', 1.8)}</div>` +
      `<div class="r12-al-txt"><h2 class="r12-al-h" id="r12-al-h">${head}</h2><p class="r12-al-said">${said}</p>` +
      `<p class="r12-al-aloud">${icon('speak', 1.8)}<span>${aloud}</span></p></div>` +
      `<div class="r12-al-act">${actions}</div><p class="r12-al-extra"><b>${L.extra}</b> ${L.e112}${noAns ? ' JARVIS never calls anyone or sends an SOS by itself.' : ''}</p></section>`;
  }
  /** The phone's lock screen with JARVIS's notification (a drawn stand-in for Android's, not the console). */
  function pushScreen() {
    return '<div class="r12-lock" role="img" aria-label="The phone’s lock screen at 14:02 with an urgent JARVIS notification."><div class="r12-lock-time">14:02</div><div class="r12-lock-date">Friday, 11 December</div>' +
      `<div class="r12-notif"><div class="r12-n-app">${icon('warn', 1.8)}<span>JARVIS · now · urgent</span></div><b>Fall watch</b><p>${L.fell('Amma’s room')}</p>` +
      '<div class="r12-n-acts"><span>Open</span><span>Talk</span></div></div>' +
      '<p class="r12-lock-note">Rings with sound, even in quiet hours and do not disturb.</p></div>';
  }

  window.R12 = Object.freeze({ L, modes, devices, trust, continueChat, restricted, children, pets, areasPage, fallWatch, fallBanner, pushScreen, homeFrame });
}());
