// kit/kit.js -- made by tools/kit.py from tools/deck.js, tools/carepics.js, tools/care.js; edit those, never this file.
// docs/plans/r10-mockups/tools/deck.js -- R10's copy of R9.1's deck stand-in (docs/plans/r9-1-mockups/tools/deck.js on
// r9-1-mockups, itself R9's and R8's): top bar, 24-hour ruler, rails, the 2D Core, floating panels, the dock (laptop) or
// tab bar (phone). It only draws markup with the console's own classes (kit/kit.css styles it), with fixed example
// numbers: nothing here is product code. R10 changes: the date and time (Thu 3 Dec 2026, 19:05, an evening at home), the
// rails' times from the clock, and the Camera panel's EIGHTH tab, Care, laid 4 + 4 by the console's own rule (the R10
// plan's D1: Look, Results, Cameras, Wardrobe / Desk, Workout, Kitchen, Care).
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
  const CLOCK = '19:05', DATE = 'Thu Dec 03 2026';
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

  window.R9 = Object.freeze({ P, esc, icon, promise, laptop, phone, coreSVG, camFrame, helpersFrame, chip, btn, sw, mark, scrollTo, CLOCK });
}());
// docs/plans/r10-mockups/tools/carepics.js -- the drawn stand-ins for what the phone's camera sees in R10's Care checks
// (screens 3 and 4): a digital thermometer's seven-segment screen on a bedsheet (read, glary, letters, a room's
// temperature) and a bedroom seen from its doorway in flat shapes, with blurred blobs where a face (in a framed photo)
// and personal things (a bag, a book, a laptop) are masked, as the Care pane blurs them on its own canvas before the
// photo is shown (the R10 plan 4.3). Drawn shapes only: no photo, no person, no body, no brand. They are pictures, not
// console chrome, so they keep a home's own colours whatever the theme; what JARVIS adds on top (the corners, the floor
// line, the path, the numbered marks) is drawn by tools/care.js in the console's tokens. Mockups only.
(function () {
  'use strict';
  let n = 0;
  const uid = (p) => `${p}${++n}`;
  const svg = (label, inner, box) => `<svg viewBox="${box || '0 0 640 400'}" role="img" aria-label="${label}" preserveAspectRatio="xMidYMid slice">${inner}</svg>`;

  // ---- seven segments: a digit or letter as the LCD draws it, its unlit segments faint ---------------------------------
  const SEGS = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg',
    L: 'def', o: 'cdeg', C: 'adef', F: 'aefg', E: 'adefg', r: 'eg', H: 'bcefg', ' ': '' };
  function seg(x0, y0, x1, y1, t) { // a hexagonal bar from (x0,y0) to (x1,y1), horizontal or vertical
    const h = t / 2;
    if (y0 === y1) return `${x0},${y0} ${x0 + h},${y0 - h} ${x1 - h},${y0 - h} ${x1},${y0} ${x1 - h},${y0 + h} ${x0 + h},${y0 + h}`;
    return `${x0},${y0} ${x0 + h},${y0 + h} ${x0 + h},${y1 - h} ${x0},${y1} ${x0 - h},${y1 - h} ${x0 - h},${y0 + h}`;
  }
  function glyph(ch, x, y, w, h, t, on, off) {
    const lit = SEGS[ch] || '', g = t * 0.8, m = y + h / 2; // g: the small gap an LCD leaves between segments
    const parts = { a: seg(x + g, y, x + w - g, y, t), d: seg(x + g, y + h, x + w - g, y + h, t), g: seg(x + g, m, x + w - g, m, t),
      f: seg(x, y + g, x, m - g, t), b: seg(x + w, y + g, x + w, m - g, t), e: seg(x, m + g, x, y + h - g, t), c: seg(x + w, m + g, x + w, y + h - g, t) };
    return Object.entries(parts).map(([k, pts]) => `<polygon points="${pts}" fill="${lit.includes(k) ? on : off}"/>`).join('');
  }
  /** The screen's line: digits (and one decimal point), then the degree mark and the C or F glyph at its right end. */
  function lcdLine(text, unit, x, y) {
    const on = '#1C2A22', off = 'rgba(28,42,34,.06)', W = 46, H = 86, T = 10, gap = 22;
    let out = '', cx = x;
    for (const ch of text) {
      if (ch === '.') { out += `<rect x="${cx - gap / 2 - 5}" y="${y + H - 6}" width="10" height="10" fill="${on}"/>`; continue; }
      out += glyph(ch, cx, y, W, H, T, on, off);
      cx += W + gap;
    }
    if (unit) {
      out += `<circle cx="${cx + 2}" cy="${y + 7}" r="6" fill="none" stroke="${on}" stroke-width="4"/>`;
      out += glyph(unit, cx + 18, y + 2, 26, 46, 7, on, off);
    }
    return out;
  }
  /** A bedsheet, close up (the thermometer lies on it). */
  function sheet(id) {
    return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C9D3DC"/><stop offset="1" stop-color="#AEBAC6"/></linearGradient></defs>` +
      `<rect width="640" height="400" fill="url(#${id})"/>` +
      '<path d="M-20 60c140 30 260-10 400 20s220 10 280-10M-20 340c160-30 300 20 420-6s180-20 260 0" stroke="#9EABB8" stroke-width="14" fill="none" opacity=".45" stroke-linecap="round"/>' +
      '<path d="M0 0h640v400H0z" fill="none"/>';
  }
  /** A digital thermometer lying on a bedsheet, its screen up. opts.text ('37.8'), opts.unit ('C' | 'F' | ''),
   *  opts.glare (a lamp's glare over the screen), opts.thumb (a 4:3 crop on the screen, for a card's small copy). */
  function thermo(opts) {
    const o = opts || {}, b = uid('tb'), s = uid('ts'), gl = uid('tg');
    const label = o.glare ? 'A thermometer on a bedsheet; a lamp’s glare covers its screen'
      : `A thermometer on a bedsheet; its screen shows ${o.text}${o.unit ? ' degrees ' + o.unit : ''}`;
    const glare = o.glare ? `<defs><radialGradient id="${gl}"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".96"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity=".7"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient></defs>` +
      `<ellipse cx="300" cy="196" rx="150" ry="84" fill="url(#${gl})"/>` : '';
    return svg(label, sheet(s) +
      `<defs><linearGradient id="${b}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBFCFD"/><stop offset="1" stop-color="#D9DEE3"/></linearGradient></defs>` +
      '<g transform="rotate(-3 320 200)">' +
      // the probe and its metal tip, then the body, the screen's window, the screen, the one button
      '<path d="M-10 186h70v28h-70z" fill="#C9CED3"/><path d="M-30 190h24a10 10 0 0 1 0 20h-24z" fill="#A7AEB5"/>' +
      `<rect x="40" y="118" width="590" height="164" rx="70" fill="url(#${b})" stroke="#AEB6BE" stroke-width="3"/>` +
      '<rect x="172" y="136" width="316" height="128" rx="14" fill="#5E6B72"/>' +
      '<rect x="182" y="146" width="296" height="108" rx="8" fill="#B9C6B2"/>' +
      lcdLine(o.text || '', o.unit || '', 204, 156) +
      '<circle cx="556" cy="200" r="26" fill="#3F7CB5" stroke="#2D5F8C" stroke-width="3"/><circle cx="556" cy="200" r="15" fill="none" stroke="#9FC2E3" stroke-width="2"/>' +
      '</g>' + glare, o.thumb ? '140 84 380 285' : '');
  }

  // ---- a bedroom from its doorway (screen 4) ---------------------------------------------------------------------------
  /** Flat shapes in one-point perspective: the floor below the back wall (55 % down), a bed on the right, a chair in
   *  the way, a cat on the path, a bag by the bed, a rug by the door, a lamp; a framed photo on the wall (its face
   *  masked), a book and a laptop: every face and personal thing a blurred blob. opts.dim: an evening's low light. */
  function room(opts) {
    const o = opts || {}, f = uid('bl'), fl = uid('fl'), w = uid('wl');
    const planks = [150, 230, 300, 360, 420, 490].map((x) => `<path d="M${320 + (x - 320) * 0.32} 220L${x * 1.6 - 192} 400" stroke="#8E6A47" stroke-width="2" opacity=".7"/>`).join('');
    const blob = (cx, cy, rx, ry, fill) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${fill}" filter="url(#${f})"/>`;
    return svg(`A bedroom seen from its doorway${o.dim ? ' in low light' : ''}: a bed on the right, a chair in the way, a cat on the floor, a rug by the door; a framed photo, a bag, a book and a laptop are blurred`,
      `<defs><filter id="${f}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>` +
      `<linearGradient id="${fl}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9C7650"/><stop offset="1" stop-color="#B58C63"/></linearGradient>` +
      `<linearGradient id="${w}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F8399"/><stop offset="1" stop-color="#93A4B6"/></linearGradient></defs>` +
      // the room's box: ceiling, side walls, back wall, floor
      '<path d="M0 0h640L530 40H110z" fill="#E7DED1"/><path d="M0 0l110 40v180L0 400z" fill="#CDBEA8"/><path d="M640 0l-110 40v180l110 180z" fill="#C7B7A0"/>' +
      '<rect x="110" y="40" width="420" height="180" fill="#D9CBB6"/>' +
      `<path d="M0 400l110-180h420l110 180z" fill="url(#${fl})"/>${planks}` +
      '<path d="M110 220h420" stroke="#B8A68C" stroke-width="4"/>' +
      // the window (dusk) and the framed photo on the back wall: the face inside it is masked
      `<rect x="290" y="66" width="120" height="92" rx="3" fill="url(#${w})" stroke="#F3EEE6" stroke-width="7"/><path d="M350 66v92M290 112h120" stroke="#F3EEE6" stroke-width="5"/>` +
      '<rect x="150" y="78" width="62" height="74" rx="2" fill="#F5EFE4" stroke="#7A5B3C" stroke-width="6"/>' + blob(181, 112, 22, 26, '#C99C7E') + blob(181, 112, 26, 30, '#E9DCCB') +
      // the bedside table with its lamp and a book (blurred)
      '<rect x="338" y="176" width="52" height="46" rx="3" fill="#8A6643"/><rect x="338" y="176" width="52" height="8" fill="#9C7650"/>' +
      '<path d="M352 176v-22h24v22" fill="#E9E2D2"/><path d="M346 156l10-26h16l10 26z" fill="#F4E2B8"/>' + blob(380, 172, 12, 6, '#6A4FA0') +
      // the bed: headboard, pillow, blanket, its front face; a laptop on it (blurred)
      '<rect x="404" y="122" width="122" height="78" rx="6" fill="#7B5A3A"/>' +
      '<path d="M398 186h132l78 112H322z" fill="#7393B3"/><path d="M322 298h286v34H322z" fill="#5E7C9A"/>' +
      '<path d="M414 176h96l6 18H408z" fill="#F4F1EA"/>' + blob(470, 238, 38, 18, '#3B4048') + blob(470, 236, 44, 22, '#8EA2B7') +
      // a rug by the door (the camera knows no rugs: his tick)
      '<ellipse cx="170" cy="362" rx="98" ry="26" fill="#B5543C"/><ellipse cx="170" cy="362" rx="74" ry="17" fill="none" stroke="#E7B36A" stroke-width="5"/>' +
      // a chair in the way
      '<path d="M232 228h62v58h-62z" fill="#6B4A2E"/><path d="M240 236h46M240 250h46M240 264h46" stroke="#8B6544" stroke-width="5"/>' +
      '<path d="M222 286h82l6 16h-94z" fill="#7C5636"/><path d="M226 302v44M302 302v44M238 302v30M290 302v30" stroke="#5A3D25" stroke-width="7" stroke-linecap="round"/>' +
      // a bag on the floor by the bed (a personal thing: blurred)
      blob(352, 352, 26, 22, '#2F4F3E') + blob(352, 350, 30, 26, '#6E8A6A') +
      // a cat on the path
      '<ellipse cx="300" cy="372" rx="30" ry="14" fill="#5B5550"/><circle cx="268" cy="360" r="12" fill="#5B5550"/><path d="M259 352l3-12 7 8zM272 349l6-10 3 12z" fill="#5B5550"/>' +
      '<path d="M330 370c16-4 22-16 18-26" stroke="#5B5550" stroke-width="6" fill="none" stroke-linecap="round"/>' +
      (o.dim ? '<rect width="640" height="400" fill="#10141F" opacity=".34"/><ellipse cx="364" cy="150" rx="60" ry="44" fill="#FFE9B0" opacity=".14"/>' : ''));
  }

  window.R10PIC = Object.freeze({ thermo, room });
}());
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
