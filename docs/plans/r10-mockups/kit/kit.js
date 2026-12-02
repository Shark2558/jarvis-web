// kit/kit.js -- made by tools/kit.py from tools/deck.js, tools/pics-b.js, tools/care-b.js, tools/care-b2.js; edit those, never this file.
// docs/plans/r10-mockups/tools/deck.js -- R10 mockup agent M2's copy of R9.1's deck stand-in
// (docs/plans/r9-1-mockups/tools/deck.js on r9-1-mockups, itself R9's and R8's): top bar, 24-hour ruler, rails, the 2D
// Core, floating panels, the dock (laptop) or tab bar (phone). It only draws markup with the console's own classes
// (kit/kit.css styles it), with fixed example numbers: nothing here is product code. R10 changes: the date and time
// (Thu 3 Dec 2026, 18:40, an evening at home), and the Camera panel's EIGHTH tab, Care (the R10 plan's D1: the tabs sit
// 4 + 4 under console-camera.css's existing rule, Look, Results, Cameras, Wardrobe / Desk, Workout, Kitchen, Care).
// R9.1's localPage() and alarm slot stay, unused here. A few icons are added (lock, person, level, ring).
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
    lock: '<rect x="4" y="9" width="12" height="8.5" rx="1.6"/><path d="M6.8 9V6.6a3.2 3.2 0 0 1 6.4 0V9M10 12.4v2"/>',
    person: '<circle cx="10" cy="7" r="3.2"/><path d="M4 17c.8-3 3.2-4.6 6-4.6s5.2 1.6 6 4.6"/>',
    key: '<circle cx="6.5" cy="10" r="3.5"/><path d="M10 10h7.5M15 10v3M17.5 10v2"/>',
    trash: '<path d="M3.5 5.5h13M8 5.5V3.5h4v2M5.5 5.5l.8 11h7.4l.8-11"/>',
    timer: '<circle cx="10" cy="11" r="6.2"/><path d="M10 7.6V11l2.2 1.4M8 2.8h4"/>',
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
  const CLOCK = '18:40', DATE = 'Thu Dec 03 2026';
  const NOW_H = Number(CLOCK.slice(0, 2)) + Number(CLOCK.slice(3)) / 60;
  const promise = (bold, rest) => `<p class="r8-promise">${icon('eye')}<span><b>${bold}</b> ${rest}</span></p>`;
  function panel(p) {
    const style = P.v === 'laptop' && !p.full ? ` style="left:${p.x}px;top:${p.y}px;width:${p.w}px;${p.h ? 'height:' + p.h + 'px' : ''}"` : '';
    const acts = p.full || p.bare ? '' : `<div class="pacts">${p.edit ? `<button class="pbtn" type="button" aria-label="New conversation">${icon('edit')}</button>` : ''}<button class="pbtn grip" type="button" aria-label="Move ${esc(p.title)} panel with arrow keys">${icon('grip')}</button><button class="pbtn" type="button" aria-label="Close ${esc(p.title)} panel">${icon('close', 1.8)}</button></div>`;
    const head = p.head || `<svg class="pico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[p.icon] || ''}</svg><h2 id="t-${p.id}">${esc(p.title)}</h2><span class="pmeta${p.metaCls ? ' ' + p.metaCls : ''}">${esc(p.meta || '')}</span>${acts}`;
    return `<section class="panel card${p.front ? ' front' : ''}${p.full ? ' r8-full' : ''}${p.cls ? ' ' + p.cls : ''}" id="p-${p.id}" aria-labelledby="t-${p.id}"${style}><header class="ptitle">${head}</header><div class="pbody${p.flush ? ' flush' : ''}"${p.bodyId ? ` id="${p.bodyId}"` : ''}>${p.body}</div></section>`;
  }
  const chat = () => panel({ id: 'chat', title: 'Conversation', icon: 'chat', edit: true, x: 1238, y: 92, w: 437, h: 680, flush: true,
    body: '<div class="r9-empty"></div><div class="composer-wrap"><div class="composer"><button class="icon-btn" type="button" aria-label="Attach">' + icon('clip') + '</button>' +
      '<button class="icon-btn" type="button" aria-label="Files">' + icon('folder') + '</button><textarea rows="1" aria-label="Message JARVIS" placeholder="Message JARVIS"></textarea>' +
      '<button class="icon-btn" type="button" aria-label="Talk">' + icon('mic') + '</button><button class="send" type="button" aria-label="Send" disabled>' + icon('up', 1.8) + '</button></div>' +
      '<p class="hint">Enter to send, Shift + Enter for a new line. Anything that sends, pays or can’t be undone waits for your approval.</p></div>' });
  function topbar(phone, alert) {
    return `<header class="topbar" role="banner"><div class="brand"><span class="core${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('sm')}</span><b class="wordmark">JARVIS</b>` +
      `<span class="status"><i aria-hidden="true"></i><span>Online</span></span>` +
      `<span class="bmslot"><button class="status brainmode" type="button"><i aria-hidden="true"></i><span class="bm-long">Brain: AI on</span><span class="bm-short">AI on</span></button></span></div>` +
      (phone ? '' : `<div class="timebox" aria-hidden="true"><time class="clock">${CLOCK}</time><span class="date">${DATE}</span></div>`) +
      `<div class="tools"><label class="picker"><span class="sr-only">AI brain</span><select aria-label="AI brain"><option>Auto</option></select>` +
      `<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg></label>` +
      `<button class="icon-btn" type="button" aria-label="Appearance">${icon('palette')}</button></div></header>`;
  }
  function ruler() {
    let h = '';
    for (let i = 0; i <= 24; i += 3) h += `<span class="hr" style="left:${(i / 24 * 100).toFixed(3)}%">${String(i).padStart(2, '0')}</span>`;
    const now = NOW_H / 24 * 100;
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
      `<div class="pair"><div class="ri"><span class="k nw">Events 5m</span><span class="v">3</span></div><div class="ri"><span class="k nw">Last</span><span class="v">18:39</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k nw">Latency · last 20</span>${spark}</div><div class="ri"><span class="k nw">Turns</span><span class="v">6</span></div><span class="foot">Private by default</span></div></aside>` +
      `<aside class="rail rail-r" aria-label="Brain, approvals and time"><div class="rgroup"><div class="ri"><span class="k">Brain</span><span class="v acc">Auto</span></div><div class="ri"><span class="k">Last reply by</span><span class="v">Gemini</span></div>` +
      `<div class="ri"><span class="k">Approvals</span><span class="v">0 waiting</span></div><div class="ri"><span class="k">Google</span><span class="v up">Linked</span></div></div>` +
      `<div><div class="rhead"><span class="k">Time zone</span><span class="k live">Asia</span></div><div class="instrument">${globe}</div>` +
      `<div class="pair"><div class="ri"><span class="k nw">Zone</span><span class="v">Calcutta</span></div><div class="ri"><span class="k nw">Offset</span><span class="v">UTC+05:30</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k">Session uptime</span><span class="v">00:46:09</span></div><div class="ri"><span class="k">Connection</span><span class="v ok">Online</span></div><span class="foot">${DATE}</span></div></aside>`;
  }
  function stage(log, alert) {
    return `<div class="stage"><div class="core-wrap" aria-hidden="true"><div class="core-top"><div class="logline"><span class="k">Log</span><time>${CLOCK}:02</time><span>${esc(log || 'Console online')}</span></div></div>` +
      `<div class="core-fallback"><span class="core xl${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('xl')}</span></div><div class="core-label"><b>JARVIS</b><i class="line"></i><span>${alert ? 'Attention' : 'Standing by'}</span></div>` +
      `<div class="core-read l"><span class="k">Last reply</span><span class="v">1.4 s</span></div><div class="core-read r"><span class="k">Turns</span><span class="v">6</span></div>` +
      `<div class="core-bottom"><div class="ri"><span class="k">Waiting</span><span class="v">0</span></div><div class="ri"><span class="k">Avg reply</span><span class="v">1.6 s</span></div><div class="ri"><span class="k">Audit</span><span class="v">OK</span></div></div></div></div>`;
  }
  function dock(pressed, phone) {
    const list = phone ? DOCK.filter((d) => ['chat', 'brief', 'approvals', 'activity', 'history', 'memory'].includes(d[0])) : DOCK;
    const more = phone ? `<button class="dk more${pressed.some((p) => !list.find((d) => d[0] === p)) ? ' on' : ''}" type="button" aria-label="More panels">${icon('more')}<span>More</span></button>` : '';
    return `<nav class="dock card" aria-label="Panels">` + list.map((d) => d[0] === '|' ? '<span class="sep" aria-hidden="true"></span>'
      : `<button class="dk${d[3] ? ' ' + d[3] : ''}" type="button" aria-pressed="${pressed.includes(d[0])}">${icon(d[0])}${d[0] === 'integrations' ? '<span class="full">Integrations</span><span class="short" aria-hidden="true">Links</span>' : `<span>${d[1]}</span>`}</button>`).join('') + more + '</nav>';
  }
  const camChip = (text) => text ? `<button class="status alert cam-chip" type="button" aria-label="${esc(text)}. Stop the camera"><i aria-hidden="true"></i>${esc(text)} · Stop</button>` : '';

  /** The laptop deck (1920 x 1080): opts.panels [{id,title,icon,meta,metaCls,x,y,w,h,body,front}], opts.chip, opts.log,
   *  opts.alarm (a page-level banner's markup, above every panel), opts.alert (the Cores' own alert state). */
  function laptop(opts) {
    const ids = opts.panels.map((p) => p.id);
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck">${topbar(false, opts.alert)}${ruler()}${rails()}${stage(opts.log, opts.alert)}</div>` + (opts.noChat ? '' : chat()) + opts.panels.map(panel).join('') +
      dock(['chat', ...ids], false) + camChip(opts.chip) + (opts.alarm || '');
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
      (opts.full ? panel(Object.assign({ full: true }, opts.panel)) + camChip(opts.chip) : `<div class="deck">${topbar(true, opts.alert)}</div>${panel(opts.panel)}${dock([opts.panel.id], true)}${camChip(opts.chip)}`) +
      (opts.alarm || '');
    ready();
  }
  /** The home laptop's own page (localhost:8098/kitchen, R9.1 plan D3): not the console, but in its look: the
   *  console's background, a top bar with the brand and "this laptop only", and one panel. opts.panel as panel(). */
  function localPage(opts) {
    const bar = `<header class="topbar" role="banner"><div class="brand"><span class="core" aria-hidden="true">${coreSVG('sm')}</span><b class="wordmark">JARVIS</b>` +
      '<span class="status"><i aria-hidden="true"></i><span>This laptop only</span></span></div>' +
      `<div class="timebox" aria-hidden="true"><time class="clock">${CLOCK}</time><span class="date">localhost:8098/kitchen</span></div>` +
      `<div class="tools">${btn('Sign out', 'r91-signout')}</div></header>`;
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck r91-local">${bar}</div>${panel(opts.panel)}`;
    ready();
  }
  function ready() { requestAnimationFrame(() => requestAnimationFrame(() => { root.dataset.ready = '1'; })); }

  // ---- the Camera panel's frame (console-camera-panel.js): intro line, the tab strip, one pane -----------------------
  const CAM_TABS = [['look', 'Look'], ['results', 'Results'], ['cameras', 'Cameras'], ['wardrobe', 'Wardrobe'], ['desk', 'Desk'], ['workout', 'Workout'], ['kitchen', 'Kitchen'], ['care', 'Care']];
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

  window.R9 = Object.freeze({ P, esc, icon, promise, laptop, phone, localPage, coreSVG, camFrame, helpersFrame, chip, btn, sw, mark, scrollTo, CLOCK });
}());
// docs/plans/r10-mockups/tools/pics-b.js -- R10 mockup agent M2: the drawn stand-ins for what the phone's camera sees in
// screens 5 to 7 (R9.1's pics.js drew the kitchen; these replace it). Drawn shapes only: no photo, no person, no brand,
// no body. A bedroom from the sleep-study camera's spot (a blanket on the bed, a BLURRED BLOB where a face is, a blurred
// blob over a personal thing: the plan's 4.3 masking, shown as the screen would show it), by day, by night (an infrared
// grey picture) and too dark; a bed from the side for the photo way of the bed incline; the four nebuliser parts on a
// plain surface and the kit put together; for skin only a NEUTRAL placeholder (a plain grey field, a white paper and a
// grey disc where the stoma is: no skin colour, no body). Pictures keep their own colours whatever the theme; what JARVIS
// draws on top (taps, lines, the oval, the corners) is drawn in the console's tokens by tools/care-b.js.
// Mockups only: nothing here is product code.
(function () {
  'use strict';
  let n = 0;
  const uid = (p) => `${p}${++n}`;
  const svg = (label, inner) => `<svg viewBox="0 0 640 400" role="img" aria-label="${label}" preserveAspectRatio="xMidYMid slice">${inner}</svg>`;
  const blur = (id, sd) => `<filter id="${id}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${sd}"/></filter>`;

  // ---- the bedroom, from where the sleep-study camera will stand (high, at the bed's foot) ---------------------------
  const DAY = { wall: '#D9D2C5', floor: '#A98C6B', board: '#7A5636', sheet: '#F2EFE8', frame: '#8A6748', pillow: '#FFFFFF', blanket: '#6F8FB8', fold: '#5E7CA3',
    sky: '#BFE0F2', sill: '#F4F1EA', table: '#8C6A4A', shade: '#F3E3B0', lampBase: '#5B4A3A', blob: '#B7AEA2', rug: '#7C8C6E' };
  const IR = { wall: '#3B3B3B', floor: '#2C2C2C', board: '#575757', sheet: '#A3A3A3', frame: '#4A4A4A', pillow: '#C2C2C2', blanket: '#858585', fold: '#747474',
    sky: '#1F1F1F', sill: '#4E4E4E', table: '#454545', shade: '#5C5C5C', lampBase: '#3A3A3A', blob: '#9A9A9A', rug: '#353535' };
  const DARK = { wall: '#121314', floor: '#0D0E0F', board: '#17181A', sheet: '#1B1C1E', frame: '#141517', pillow: '#1E1F21', blanket: '#18191B', fold: '#151618',
    sky: '#0B0C0D', sill: '#161719', table: '#121315', shade: '#1A1B1D', lampBase: '#101112', blob: '#1D1E20', rug: '#101112' };
  /** o: {night: false | 'ir' | 'dark', shift: px to the left (the bed cut off on the left), empty: nobody on the bed} */
  function bedroom(o) {
    const opt = o || {}, c = opt.night === 'ir' ? IR : opt.night === 'dark' ? DARK : DAY, b = uid('bb'), b2 = uid('bs');
    const dx = -(opt.shift || 0);
    const person = opt.empty ? '' :
      // the blanket over someone lying on their back, head on the pillow (the head itself is never drawn: a blurred blob)
      `<path d="M226 238c30-14 158-14 188 0 14 40 30 92 40 128H186c10-36 26-88 40-128z" fill="${c.blanket}"/>` +
      `<path d="M262 262c22 10 94 10 116 0M240 318c40 12 120 12 160 0" stroke="${c.fold}" stroke-width="5" fill="none" stroke-linecap="round"/>` +
      `<ellipse cx="320" cy="212" rx="34" ry="28" fill="${c.blob}" filter="url(#${b})"/>`;
    const label = opt.night === 'dark' ? 'The bedroom at night, too dark to see the bed' : opt.night === 'ir' ? 'The bedroom at night in the camera’s grey night view: the bed stands out from the room'
      : 'The bedroom by day from the camera’s spot: the bed, ' + (opt.empty ? 'nobody on it' : 'someone lying under a blanket with the face blurred') + ', a lamp and a bedside table' + (opt.shift ? ', the bed cut off on the left' : '');
    return svg(label, `<defs>${blur(b, 9)}${blur(b2, 6)}</defs>` +
      `<rect width="640" height="400" fill="${c.floor}"/><g transform="translate(${dx} 0)">` +
      `<rect x="-200" width="1040" height="232" fill="${c.wall}"/><path d="M-200 232H840" stroke="${c.frame}" stroke-width="4" opacity=".5"/>` +
      // the window, the bedside table and its lamp; a phone on the table (a personal thing: blurred)
      `<rect x="34" y="38" width="118" height="116" rx="4" fill="${c.sill}"/><rect x="44" y="48" width="98" height="96" fill="${c.sky}"/><path d="M93 48v96M44 96h98" stroke="${c.sill}" stroke-width="5"/>` +
      `<rect x="470" y="168" width="78" height="86" rx="4" fill="${c.table}"/><path d="M476 210h66" stroke="${c.frame}" stroke-width="3" opacity=".6"/>` +
      `<rect x="500" y="150" width="14" height="20" fill="${c.lampBase}"/><path d="M486 112h42l10 40h-62z" fill="${c.shade}"/>` +
      `<ellipse cx="534" cy="162" rx="16" ry="8" fill="${c.blob}" filter="url(#${b2})"/>` +
      // the bed: its headboard, the mattress in perspective, the pillow, the frame at the foot
      `<rect x="198" y="104" width="244" height="96" rx="10" fill="${c.board}"/>` +
      `<path d="M200 196h240l84 182H116z" fill="${c.sheet}"/><path d="M116 378h408v22H116z" fill="${c.frame}"/>` +
      `<ellipse cx="320" cy="206" rx="86" ry="22" fill="${c.pillow}"/>${person}` +
      `<path d="M60 372c30-14 70-14 96 0" stroke="${c.rug}" stroke-width="10" fill="none" opacity=".7" stroke-linecap="round"/></g>`);
  }

  // ---- the bed from the side, for the photo way of the bed incline (D9) ------------------------------------------------
  const HINGE = [262, 236], BACK = 176;
  /** The adjustable bed seen side on, its backrest raised by deg; -> the svg. Taps are drawn by care-b.js (bedTaps). */
  function bedSide(deg) {
    const a = deg;
    return svg(`A bed seen from its side, the backrest raised to about ${Math.round(deg)} degrees`,
      `<rect width="640" height="400" fill="#DDD6CA"/><rect y="302" width="640" height="98" fill="#B49877"/><path d="M0 302H640" stroke="#8C7255" stroke-width="3"/>` +
      `<rect x="470" y="70" width="120" height="150" rx="4" fill="#EEE9DF" stroke="#C9C0B1" stroke-width="3"/><path d="M530 70v150M470 145h120" stroke="#C9C0B1" stroke-width="3"/>` +
      // the frame and its legs
      `<rect x="96" y="252" width="480" height="20" rx="4" fill="#7D8A96"/><rect x="110" y="272" width="12" height="32" fill="#5F6B76"/><rect x="550" y="272" width="12" height="32" fill="#5F6B76"/>` +
      // the flat part of the mattress
      `<rect x="${HINGE[0]}" y="220" width="300" height="32" rx="6" fill="#F1ECE2" stroke="#B9AF9F" stroke-width="2"/>` +
      // the backrest, raised about the hinge, with its pillow
      `<g transform="rotate(${a} ${HINGE[0]} ${HINGE[1]})"><rect x="${HINGE[0] - BACK}" y="220" width="${BACK}" height="32" rx="6" fill="#F1ECE2" stroke="#B9AF9F" stroke-width="2"/>` +
      `<rect x="${HINGE[0] - BACK + 14}" y="200" width="70" height="22" rx="10" fill="#FFFFFF" stroke="#D3CCBF" stroke-width="2"/></g>` +
      `<circle cx="${HINGE[0]}" cy="${HINGE[1]}" r="6" fill="#5F6B76"/>`);
  }
  /** Where the four taps sit on bedSide(deg), in percent of the picture: two on the backrest's top edge, two on the flat. */
  function bedTaps(deg) {
    const r = deg * Math.PI / 180, top = 220, pt = (d) => [HINGE[0] - d * Math.cos(r) + (HINGE[1] - top) * Math.sin(r), HINGE[1] - d * Math.sin(r) - (HINGE[1] - top) * Math.cos(r)];
    const pc = ([x, y]) => [Math.round(x / 6.4 * 10) / 10, Math.round(y / 4 * 10) / 10];
    return [pc(pt(BACK - 30)), pc(pt(40)), pc([HINGE[0] + 70, top]), pc([HINGE[0] + 260, top])];
  }

  // ---- the nebuliser's parts, each alone on a plain surface, and the kit put together (D10) ------------------------------
  const SURF = (id) => `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#EFEBE4"/><stop offset="1" stop-color="#E2DDD4"/></linearGradient></defs><rect width="640" height="400" fill="url(#${id})"/>`;
  const SHADOW = (cx, cy, rx, ry) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="#000" opacity=".1"/>`;
  const PART = {
    cup: (x, y) => `${SHADOW(x, y + 92, 64, 12)}<rect x="${x - 50}" y="${y - 70}" width="100" height="150" rx="22" fill="#D7E8F0" fill-opacity=".85" stroke="#7FA6B8" stroke-width="4"/>` +
      `<rect x="${x - 58}" y="${y - 86}" width="116" height="26" rx="10" fill="#B9D4E1" stroke="#7FA6B8" stroke-width="4"/><rect x="${x - 14}" y="${y - 122}" width="28" height="38" rx="6" fill="#B9D4E1" stroke="#7FA6B8" stroke-width="4"/>` +
      `<rect x="${x - 9}" y="${y + 78}" width="18" height="26" rx="4" fill="#B9D4E1" stroke="#7FA6B8" stroke-width="4"/><path d="M${x - 34} ${y - 30}v70" stroke="#FFFFFF" stroke-width="6" opacity=".7" stroke-linecap="round"/>`,
    mask: (x, y) => `${SHADOW(x, y + 96, 96, 14)}<path d="M${x - 44} ${y - 84}c20-12 68-12 88 0l40 120c8 34-24 56-84 56s-92-22-84-56z" fill="#CFE6EE" fill-opacity=".85" stroke="#6F9AAE" stroke-width="4"/>` +
      `<path d="M${x - 30} ${y - 60}c14-8 46-8 60 0l26 84" stroke="#FFFFFF" stroke-width="5" fill="none" opacity=".7" stroke-linecap="round"/><rect x="${x - 16}" y="${y + 86}" width="32" height="22" rx="6" fill="#B9D4E1" stroke="#6F9AAE" stroke-width="4"/>` +
      `<path d="M${x - 92} ${y + 16}c-60-10-70-90 0-120M${x + 92} ${y + 16}c60-10 70-90 0-120" stroke="#5E6C78" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    tubing: (x, y) => `${SHADOW(x, y + 70, 150, 14)}<path d="M${x - 170} ${y + 40}c40-90 120-110 170-60s20 120-60 110-90-90 0-130 190-10 180 80" stroke="#7FA6B8" stroke-width="16" fill="none" stroke-linecap="round"/>` +
      `<path d="M${x - 170} ${y + 40}c40-90 120-110 170-60s20 120-60 110-90-90 0-130 190-10 180 80" stroke="#D3E5EE" stroke-width="10" fill="none" stroke-linecap="round"/>`,
    compressor: (x, y) => `${SHADOW(x, y + 96, 140, 16)}<rect x="${x - 130}" y="${y - 70}" width="260" height="160" rx="22" fill="#F7F7F5" stroke="#9EA3A9" stroke-width="4"/>` +
      `<path d="M${x - 60} ${y - 70}c0-34 120-34 120 0" stroke="#9EA3A9" stroke-width="10" fill="none"/>` +
      `<rect x="${x - 100}" y="${y - 30}" width="46" height="26" rx="6" fill="#5E6C78"/><circle cx="${x + 84}" cy="${y + 20}" r="16" fill="#D7DCE1" stroke="#7E868E" stroke-width="4"/>` +
      `<path d="M${x - 100} ${y + 30}h120M${x - 100} ${y + 46}h120M${x - 100} ${y + 62}h120" stroke="#C7CCD2" stroke-width="4" stroke-linecap="round"/>`,
  };
  const PART_WORDS = { cup: 'The cup', mask: 'The mask', tubing: 'The tubing', compressor: 'The compressor' };
  /** One part alone on the plain surface (the set-up and a review's look). */
  function part(kind) {
    const s = uid('sf');
    return svg(`${PART_WORDS[kind]} alone on a plain surface`, SURF(s) + PART[kind](320, 200));
  }
  /** The kit put together: the compressor, the tubing from its port to the cup, the cup under the mask. */
  function kit() {
    const s = uid('sk');
    return svg('The nebuliser kit put together: the compressor, the tubing to the cup, the cup under the mask', SURF(s) + '<g transform="translate(0 16)">' +
      PART.compressor(170, 270) +
      '<path d="M254 290c60 44 170 52 226 14" stroke="#7FA6B8" stroke-width="16" fill="none" stroke-linecap="round"/>' +
      '<path d="M254 290c60 44 170 52 226 14" stroke="#D3E5EE" stroke-width="10" fill="none" stroke-linecap="round"/>' +
      PART.cup(480, 200).replace(/<ellipse[^>]*opacity=".1"\/>/, '') +
      `<g transform="translate(480 78) scale(.38) translate(-480 -108)">${PART.mask(480, 0).replace(/<ellipse[^>]*opacity=".1"\/>/, '')}</g></g>`);
  }
  /** Where the three joins sit on kit(), in percent: 1 cup to mask, 2 tubing to cup, 3 tubing to compressor. */
  const KIT_JOINS = [[75, 23.5], [75, 79], [39.7, 76.5]];

  // ---- skin: a NEUTRAL placeholder only (plan 4 / D5: never a body image, and no photo on any result) -------------------
  function skinPlaceholder() {
    const g = uid('sg');
    return svg('A neutral stand-in for the photo: a plain grey field, a white paper on the right and a grey disc where the stoma is. No body is drawn.',
      `<defs><radialGradient id="${g}" cx=".45" cy=".5" r=".75"><stop offset="0" stop-color="#A6A6A6"/><stop offset="1" stop-color="#8C8C8C"/></radialGradient></defs>` +
      `<rect width="640" height="400" fill="url(#${g})"/>` +
      '<g transform="rotate(-4 520 130)"><rect x="452" y="54" width="150" height="150" rx="3" fill="#000" opacity=".12" transform="translate(5 6)"/><rect x="452" y="54" width="150" height="150" rx="3" fill="#FAFAF8"/></g>' +
      '<circle cx="270" cy="222" r="88" fill="#7A7A7A"/><circle cx="270" cy="222" r="88" fill="none" stroke="#6C6C6C" stroke-width="4"/>');
  }
  const SKIN_TAPS = { paper: [82, 32], centre: [42.2, 55.5], edge: [55.9, 55.5] }; // percent of the placeholder

  window.R10PIC = Object.freeze({ bedroom, bedSide, bedTaps, part, kit, KIT_JOINS, skinPlaceholder, SKIN_TAPS, PART_WORDS });
}());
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
