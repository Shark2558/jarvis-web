// kit/kit.js -- made by tools/kit.py from tools/deck.js, tools/wardrobe.js; edit those, never this file.
// docs/plans/r13-3-mockups/tools/deck.js -- R13.3's copy of R10's deck stand-in (docs/plans/r10-mockups/tools/deck.js on
// r10-mockups, itself R9.1's, R9's and R8's): top bar, 24-hour ruler, rails, the 2D Core, floating panels, the dock (laptop)
// or tab bar (phone). It only draws markup with the console's own classes (kit/kit.css styles it), with fixed example
// numbers: nothing here is product code. R13.3 changes: the date and time (Mon 7 Dec 2026, 18:40, an evening at home); the
// laptop frame is 1440 x 900 (the Conversation panel moves left to fit, opts.chatAt); the Camera panel's eight tabs as
// they are on main (R10's Care is the eighth); the Helpers panel's six tabs as they are (Wardrobe the sixth).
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
  const CLOCK = '18:40', DATE = 'Mon Dec 07 2026';
  const NOW_H = Number(CLOCK.slice(0, 2)) + Number(CLOCK.slice(3)) / 60;
  const promise = (bold, rest) => `<p class="r8-promise">${icon('eye')}<span><b>${bold}</b> ${rest}</span></p>`;
  function panel(p) {
    const style = P.v === 'laptop' && !p.full ? ` style="left:${p.x}px;top:${p.y}px;width:${p.w}px;${p.h ? 'height:' + p.h + 'px' : ''}"` : '';
    const acts = p.full || p.bare ? '' : `<div class="pacts">${p.edit ? `<button class="pbtn" type="button" aria-label="New conversation">${icon('edit')}</button>` : ''}<button class="pbtn grip" type="button" aria-label="Move ${esc(p.title)} panel with arrow keys">${icon('grip')}</button><button class="pbtn" type="button" aria-label="Close ${esc(p.title)} panel">${icon('close', 1.8)}</button></div>`;
    const head = p.head || `<svg class="pico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[p.icon] || ''}</svg><h2 id="t-${p.id}">${esc(p.title)}</h2><span class="pmeta${p.metaCls ? ' ' + p.metaCls : ''}">${esc(p.meta || '')}</span>${acts}`;
    return `<section class="panel card${p.front ? ' front' : ''}${p.full ? ' r8-full' : ''}${p.cls ? ' ' + p.cls : ''}" id="p-${p.id}" aria-labelledby="t-${p.id}"${style}><header class="ptitle">${head}</header><div class="pbody${p.flush ? ' flush' : ''}"${p.bodyId ? ` id="${p.bodyId}"` : ''}>${p.body}</div></section>`;
  }
  const chat = (at) => panel({ id: 'chat', title: 'Conversation', icon: 'chat', edit: true, x: (at && at.x) || 1238, y: (at && at.y) || 92, w: (at && at.w) || 437, h: (at && at.h) || 680, flush: true,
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
      `<div class="pair"><div class="ri"><span class="k nw">Events 5m</span><span class="v">3</span></div><div class="ri"><span class="k nw">Last</span><span class="v">${CLOCK.slice(0, 3)}39</span></div></div></div>` +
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
      `<div class="deck">${topbar(false, opts.alert)}${ruler()}${rails()}${stage(opts.log, opts.alert)}</div>` + (opts.noChat ? '' : chat(opts.chatAt)) + opts.panels.map(panel).join('') +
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
    return '<p class="sfine hp-status">Reminders are checked every 5 minutes. Last run 18:35.</p>' +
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
// docs/plans/r13-3-mockups/tools/wardrobe.js -- the R13.3 screens (mockups only; nothing here is product code). Helpers ->
// Wardrobe as R13 and R13.1 built it (its sections in their order, short, with made-up pieces) plus the plan's four new
// places: the whose-wardrobe picker (D14), Plan ahead (Trips, Capsules, Kits: D4-D8), Repair and care (D11), Wear and
// review (Before you buy, Repeated gaps, Wear and cost, Unused pieces: D9, D10, D12, D13), and Settings' Household
// wardrobes row; Camera -> Wardrobe with its sixth step, Before you buy, and Add pieces' Whose? row. Markup is the
// console's own: the Helpers frame's builders (console-helpers.js row, section, empty, toggle) as their HTML, the tab's
// own (btn sact in sacts, label.hp-field, .minput, .hp-grid, .hp-form, label.wd-tick, .wd-plan, .wd-flows, .wd-chips,
// .cam-stage), the console's .seg, .vlist/.vopt/.vin, .fstmt (Faces' statement), .lerr, .bnote and the confirm dialog
// .bdialog. Every fixed line is the R13.3 plan's (docs/plans/r13-3-wardrobe-extras.md v13.3.1, section 6.2). The people
// (Meera, an adult; Kiran, a child), the pieces, the shops, the trips and the numbers are made up.
(function () {
  'use strict';
  const R = window.R9;
  const { P, esc, icon, sw, helpersFrame, camFrame, laptop, phone, scrollTo } = R;

  // ---- the console's builders, as HTML ------------------------------------------------------------------------------------
  const row = (title, sub, acts) => `<div class="hp-row"><div class="hp-txt"><b>${title}</b>${sub ? `<small>${sub}</small>` : ''}</div>` +
    (acts ? `<div class="hp-acts">${acts}</div>` : '') + '</div>';
  const h3 = (t, cls, id) => `<h3 class="hp-h${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''}>${t}</h3>`;
  const sec = (title, inner, id, cls) => `<section class="hp-sec${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''}>${h3(title)}${inner}</section>`;
  const empty = (t) => `<p class="sfine hp-empty">${t}</p>`;
  const fine = (t, cls, id) => `<p class="sfine${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''}>${t}</p>`;
  const snote = (t, cls, id) => `<p class="snote${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''}>${t}</p>`;
  const B = (label, cls, extra) => `<button class="btn sact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${label}</button>`;
  const Bp = (label, on) => B(label, on ? 'primary' : '', ` aria-pressed="${on ? 'true' : 'false'}"`); // R13's pressed()
  const acts = (...b) => `<div class="sacts">${b.filter(Boolean).join('')}</div>`;
  const field = (label, control, cls) => `<label class="hp-field${cls ? ' ' + cls : ''}"><span class="snote">${label}</span>${control}</label>`;
  const input = (val, type, extra) => `<input class="minput" type="${type || 'text'}" value="${esc(val || '')}"${extra || ''}>`;
  const select = (opts, sel) => `<select class="minput">${opts.map((o, i) => `<option${i === (sel || 0) ? ' selected' : ''}>${o}</option>`).join('')}</select>`;
  const grid = (...f) => `<div class="hp-grid">${f.join('')}</div>`;
  const tick = (label, on) => `<label class="hp-field wd-tick"><span class="snote">${label}</span><input type="checkbox"${on ? ' checked' : ''}></label>`;
  let segN = 0;
  const seg = (name, opts, sel, cls) => { segN += 1;
    return `<div class="seg${cls ? ' ' + cls : ''}" role="radiogroup" aria-label="${esc(name)}">` +
      opts.map((o, i) => `<input class="opt-in" type="radio" name="x-seg${segN}" id="x-seg${segN}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="x-seg${segN}-${i}">${o}</label>`).join('') + '</div>'; };
  const fs = (legend, inner) => `<fieldset class="x-fs"><legend class="snote">${legend}</legend>${inner}</fieldset>`;
  const vopt = (title, sub, on, cls, extra) => `<label class="vopt${cls ? ' ' + cls : ''}"><input class="vin" type="checkbox"${on ? ' checked' : ''}${extra || ''}><span class="vlab"><b>${title}</b>${sub ? `<small>${sub}</small>` : ''}</span></label>`;
  const vlist = (...o) => `<div class="vlist">${o.join('')}</div>`;
  const open = (inner, id) => `<div class="hp-form x-open"${id ? ` id="${id}"` : ''}>${inner}</div>`;
  const plan = (inner) => `<div class="wd-plan x-day">${inner}</div>`;

  // ---- the plan's fixed lines (6.2) -------------------------------------------------------------------------------------
  const L = Object.freeze({
    tripNothing: 'A trip list changes nothing in your wardrobe until you tap Move packed pieces.',
    town: 'The town’s name is sent to Open-Meteo to find it; nothing else is sent.',
    om: 'Weather data by Open-Meteo.com (CC BY 4.0)',
    notOut: 'The forecast isn’t out yet: pick the weather you expect.',
    drawers: 'Base layers, underwear and socks come from your drawers and aren’t counted.',
    phoneOnly: 'The photo stays on this phone and is gone when you leave this step.',
    noShops: 'JARVIS compares with what you own; it never looks up shops or prices.',
    leftOut: 'If it can’t be worn, it is left out of every outfit, kit and trip until you mark it fixed.',
    noArchive: 'Nothing is archived unless you choose it.',
    privateStay: 'Private basics stay in their own wardrobe: they are never shared.',
    onlyHere: (n) => `${n}’s wardrobe is seen only here, on your console: never by the AI, Telegram or an alert.`,
    readThis: (n) => `Read this to ${n}. ${n} ticks it.`,
    nothingKept: (n) => `Nothing is kept for ${n} until this is ticked and saved.`,
  });

  // ---- R13's and R13.1's sections as built (short), so the new places sit where the plan puts them ----------------------
  const note = '<p class="sfine hp-note" role="status"></p>';
  const needs = (who) => sec('Needs a check', who === 'Kiran' ? empty('Nothing waits for a check.') : empty('Nothing waits for a check.'));
  const today = (who) => who === 'Kiran'
    ? sec('Today and tomorrow', row('Kiran’s plans are made by hand', 'The calendar is yours; Kiran has no outfit alerts.', B('Plan tomorrow')) +
      plan(row('Tomorrow · school', 'planned by hand') + row('Top: School uniform shirt', '') + row('Bottom: School uniform shorts', '') + row('Shoes: Black school shoes', '')))
    : sec('Today and tomorrow', fine('Weather for your home area: rain likely from 15:00. Weather data by Open-Meteo.com (CC BY 4.0)') +
      plan(row('Tomorrow · 10:00 · business casual', '') + row('Top: Light blue shirt', '') + row('Bottom: Navy chinos', '') + row('Shoes: Brown dress shoes', '') +
        fine('Business casual for your 10:00 event. Light blue goes with navy.') + acts(B('Wearing it'), B('Done for today'), B('Show in 3D'))));
  const tryon = (who) => sec('Try it on', who === 'Kiran' ? fine('Kiran’s looks show as a checklist: a figure for family members comes later.')
    : row('Your figure', 'From your six measurements. Approximate.', B('Open')));
  const laundry = (members) => sec('Laundry', row('In the basket (3)', 'Navy polo, Black shorts, ' + (members ? 'Kiran’s School uniform shirt' : 'Grey gym T-shirt')) + acts(B('Start a wash with these')) +
    fine('JARVIS prepares the laundry and reminds you; it never orders, pays, calls or sends a message.'));
  const pieces = (who) => who === 'Kiran'
    ? sec('Pieces', row('42 pieces, 35 ready', 'Pieces in the laundry are still yours and counted.') + row('Tops', '12 owned, 10 ready') + row('Bottoms', '9 owned, 8 ready'))
    : sec('Pieces', row('148 pieces, 121 ready', '2 wait for a quick check. Pieces in the laundry are still yours and counted.') +
      row('Tops', '38 owned, 31 ready') + row('Bottoms', '21 owned, 18 ready') + row('Footwear', '9 owned, 7 ready') +
      row('Private basics', '24 pieces are hidden: shown only here, after a tap.', sw(false, 'Show private basics')));
  const labels = () => sec('Labels', row('A sheet of 24 QR labels', 'Numbers and codes only: stick one on each of two identical pieces.', B('Download the sheet')));
  const settings = (members) => sec('Settings', row('Outfits from a calendar', 'One calendar is chosen: plans are made from its events.', B('Choose a calendar')) +
    row('Household wardrobes', members ? 'Meera and Kiran, each with their own yes.' : 'Only you. Add someone at home, with their own yes.', B(members ? 'Open' : 'Add someone')), 'x-settings');

  // ---- the new places ----------------------------------------------------------------------------------------------------
  const PEOPLE = ['Me', 'Meera', 'Kiran'];
  function whose(sel) {
    const who = PEOPLE[sel];
    return `<section class="hp-sec x-whose" id="x-whose">${h3('Whose wardrobe')}${seg('Whose wardrobe', PEOPLE, sel, 'x-three')}` +
      fine(sel ? L.onlyHere(who) : 'Meera’s and Kiran’s wardrobes are seen only here, on your console.') + '</section>';
  }
  function planAhead(who, inner) {
    if (who === 'Kiran') {
      return sec('Plan ahead', h3('Trips', 'x-sub') + empty('No trip for Kiran yet.') + acts(B('New trip')) +
        h3('Kits', 'x-sub') + row('School PE kit', 'A T-shirt, shorts, socks, sports shoes', B('Fill')) + acts(B('New kit')), 'x-plan');
    }
    return sec('Plan ahead', inner || (h3('Trips', 'x-sub') +
      row('Munnar · Sat 12 – Mon 14 Dec', '3 days · you · cool, rain likely on Sunday · packed 5 of 14', B('Open')) + acts(B('New trip')) +
      h3('Capsules', 'x-sub') + row('Weekend', '9 pieces · 3 occasions · 21 looks', B('Open')) + acts(B('New capsule')) +
      h3('Kits', 'x-sub') + row('Gym', 'A T-shirt, shorts, socks, sneakers + towel, water bottle', B('Fill')) +
      row('Swim', 'Swimwear, slippers + towel', B('Fill')) + acts(B('New kit'))), 'x-plan');
  }
  const careRows = () =>
    row('Black dress shoes · Needs repair', 'Sole coming off · at Sharp Shoe Care since 2 Dec · due Wed 9 Dec · left out of outfits', B('Back and fixed') + B('Change')) +
    row('Brown belt · Needs repair', 'Buckle broken · cobbler: Sharp Shoe Care since 7 Dec · due Thu 10 Dec · left out of outfits', B('Back and fixed') + B('Change')) +
    row('Navy blazer · still wearable', 'Loose button · fix at home', B('Done'));
  const repair = (inner) => sec('Repair and care', inner || (careRows() + fine(L.leftOut)), 'x-care');
  const review = (inner) => sec('Wear and review', inner || (row('Before you buy', 'Do you already own something like it?', B('Check')) +
    row('Repeated gaps', '2 in the last 30 days', B('Open')) + row('Wear and cost', '12 pieces with a price', B('Open')) +
    row('Unused pieces', '3 to review', B('Open'))), 'x-review');

  function tab(o) { // the whole tab, in the plan's order
    const who = o.who || 'Me';
    return `<div class="hp-paused" role="status" hidden></div><div>${note}${o.members ? whose(PEOPLE.indexOf(who)) : ''}` +
      needs(who) + today(who) + tryon(who) + planAhead(who, o.plan) + laundry(o.members) + (who === 'Kiran' ? '' : repair(o.care)) + pieces(who) +
      (o.pieces || '') + (who === 'Kiran' ? '' : review(o.review)) + labels() + settings(o.members) + (o.settings || '') + '</div>';
  }

  // ---- screen 2: trips ---------------------------------------------------------------------------------------------------
  const CODES = ['Casual', 'Smart casual', 'Business casual', 'Business formal', 'Festive', 'Sport', 'Okay to stain (Holi)'];
  function tripNew(st) {
    const place = st === 'place'
      ? h3('Pick the town', 'x-sub') + row('Munnar', 'Kerala, India · Asia/Kolkata', B('This one', 'primary')) +
        row('Munnar Colony', 'Tamil Nadu, India · Asia/Kolkata', B('This one')) + row('Home', 'Your home area, as your weather uses', B('This one')) + fine(L.town)
      : '';
    const cal = st === 'calendar'
      ? h3('From your calendar', 'x-sub', 'x-cal') + fine('All-day events longer than a day, in the next 60 days. The title is shown while you look and never kept.') +
        row('Sat 12 – Mon 14 Dec', 'Munnar weekend', B('Use these dates', 'primary')) + row('Thu 24 – Sun 27 Dec', 'Christmas at home', B('Use these dates'))
      : row('From your calendar', 'Fill the dates from a multi-day event on the calendar you chose for outfits.', B('Show'));
    return open(h3('New trip') + field('Name', input('Munnar')) + grid(field('Where', input('Munnar')), `<div class="sacts">${B('Find the town')}</div>`) +
      (st === 'new' ? fine(L.town) : '') + place +
      grid(field('From', input('2026-12-12', 'date')), field('To', input('2026-12-14', 'date'))) + cal +
      h3('Each day', 'x-sub') + grid(field('Sat 12 Dec', select(CODES, 0)), field('Sun 13 Dec', select(CODES, 4))) + grid(field('Mon 14 Dec', select(CODES, 0))) +
      fine('Sunday: a wedding, so festive.') +
      grid(field('Spare basics', select(['None', '1 of each', '2 of each'], 1)), tick('Laundry on the trip', false)) +
      fs('Add kits', vlist(vopt('Gym', 'A T-shirt, shorts, socks, sneakers + towel, water bottle', false), vopt('Swim', 'Swimwear, slippers + towel', false))) +
      field('Your own lines (one a line)', '<textarea class="minput" rows="2">Phone charger\nUmbrella</textarea>') +
      acts(B('Make the list', 'primary'), B('Cancel')) + fine(L.tripNothing), 'x-trip');
  }
  const weatherRows = (far) => far
    ? row('Thu 24 Dec · casual', 'Assumed: cold, no rain, because the forecast isn’t out yet.') + row('Fri 25 Dec · festive', 'Assumed: cold, no rain') +
      row('Sat 26 – Sun 27 Dec · casual', 'Assumed: cold, no rain')
    : row('Sat 12 Dec · casual', '24° / 15° · cool · rain unlikely (10 %)') + row('Sun 13 Dec · festive (a wedding)', '22° / 14° · cool · rain likely (70 %)') +
      row('Mon 14 Dec · casual', '25° / 15° · cool · rain unlikely (20 %)') + fine(L.om + ' · checked today at 18:31');
  function tripDays() {
    return h3('Day by day', 'x-sub') +
      plan(row('Sat 12 Dec · casual', 'cool') + row('Top: Olive T-shirt', '') + row('Bottom: Blue jeans', '') + row('Shoes: White sneakers', '') + row('Outer: Grey hoodie', 'cool evening') +
        fine('Casual. Olive goes with blue. Cool by evening: a layer.')) +
      plan(row('Sun 13 Dec · festive (a wedding)', 'rain likely') + row('Top: Cream kurta', '') + row('Bottom: White mundu', '') + row('Shoes: Brown sandals', 'rain-ok') +
        row('Outer: Rain jacket', 'rain likely') + fine('Festive for the wedding, the set worn whole. Rain likely: rain-ok sandals and a rain layer.')) +
      plan(row('Mon 14 Dec · casual', 'cool') + row('Top: Navy polo', 'wash first: in the basket') + row('Bottom: Blue jeans', 'again (reusable)') +
        row('Shoes: White sneakers', 'again (reusable)') + row('Outer: Grey hoodie', 'again (reusable)') + fine('Casual. Navy goes with blue; jeans, sneakers and the hoodie are reused.'));
  }
  function tripPack() {
    const wf = (t) => `<span class="x-warn">${t}</span>`;
    return h3('Pack these: 9 pieces', 'x-sub', 'x-pack') + fine('Each piece once, with the days it is worn.') +
      vlist(vopt('Blue jeans', 'days 1 and 3', true), vopt('White sneakers', 'days 1 and 3', true), vopt('Grey hoodie', 'days 1, 2 evening and 3', true),
        vopt('Olive T-shirt', 'day 1', true), vopt('Cream kurta', 'day 2 · with its mundu, as a set', true), vopt('White mundu', 'day 2', false),
        vopt('Brown sandals', 'day 2', false), vopt('Rain jacket', 'day 2', false), vopt('Navy polo', 'day 3 · ' + wf('wash first: it is in the basket'), false)) +
      row('Private basics', 'Underwear 4 · vests 4 · socks 3 pairs (3 days and 1 spare; socks for the sneaker days)') +
      h3('Your own lines', 'x-sub') + vlist(vopt('Phone charger', '', false), vopt('Umbrella', '', false)) +
      `<p class="x-count">Packed 5 of 9 pieces and 0 of 2 of your lines.</p>` +
      acts(B('Move packed pieces to Travel bag', 'primary'), B('Change the trip'), B('Delete the trip')) +
      fine('Moving writes “seen in Travel bag” for the 5 ticked pieces; nothing else changes.');
  }
  function tripView(st) {
    if (st === 'far') {
      return open(h3('Delhi · Thu 24 – Sun 27 Dec') + fine('You · 4 days · laundry on the trip: no · 1 spare') +
        snote(L.notOut, 'warn', 'x-far') + fs('Weather you expect', seg('Weather you expect', ['Hot', 'Warm', 'Cool', 'Cold'], 3, 'x-four')) +
        fs('Rain', seg('Rain', ['Rain likely', 'No rain'], 1, 'two')) + acts(B('Use this', 'primary')) +
        fine('JARVIS looks up the forecast again when you open this trip within 16 days of it.') + h3('Each day', 'x-sub') + weatherRows(true), 'x-trip');
    }
    return open(h3('Munnar · Sat 12 – Mon 14 Dec') + fine('You · 3 days · laundry on the trip: no · 1 spare') + weatherRows(false) +
      (st === 'packing' ? tripPack() : tripDays() + h3('Pack these: 9 pieces', 'x-sub') + fine('Scroll on for the list and your ticks.')), 'x-trip');
  }

  // ---- screen 3: capsules ------------------------------------------------------------------------------------------------
  function capsule(st) {
    if (st === 'pick') {
      return open(h3('New capsule') + field('Name', input('Weekend')) + fine('Pick 2 to 20 pieces. ' + L.drawers) +
        vlist(vopt('White shirt', 'Ready', true), vopt('Light blue shirt', 'Ready', true), vopt('Pink shirt', 'Ready', true), vopt('Olive T-shirt', 'Ready', true),
          vopt('Navy chinos', 'Ready', true), vopt('Khaki chinos', 'In the laundry', true), vopt('Blue jeans', 'Ready', true), vopt('Brown dress shoes', 'Ready', true),
          vopt('Brown belt', 'Needs repair', true), vopt('White sneakers', 'Ready', false), vopt('Grey hoodie', 'Ready', false)) +
        fs('Occasions to cover', vlist(vopt('Casual', '', true), vopt('Smart casual', '', true), vopt('Business casual', '', true), vopt('Business formal', '', false))) +
        acts(B('Count the looks', 'primary'), B('Cancel')), 'x-cap');
    }
    const after = st === 'after';
    return open(h3('Weekend · ' + (after ? '10' : '9') + ' pieces') +
      (after ? snote('Adding White sneakers unlocked 14 casual looks.', 'ok', 'x-unlock') : '') +
      row('Casual', after ? '14 looks · 12 ready now' : 'Not covered: needs casual shoes (sneakers, sandals or slippers)') +
      row('Smart casual', after ? '24 looks · 16 ready now' : '12 looks · 8 ready now') +
      row('Business casual', after ? '9 looks · 0 ready now: the belt needs a repair' : '6 looks · 0 ready now: the belt needs a repair') +
      fine('Ready now leaves out the Khaki chinos (in the laundry) and the Brown belt (needs a repair). ' + L.drawers) +
      (after ? '' : h3('What would help', 'x-sub', 'x-help') + row('White sneakers', 'Yours, ready · adds 14 casual, 12 smart casual and 3 business casual looks', B('Add to the capsule', 'primary')) +
        row('Brown sandals', 'Yours, in the laundry · adds 6 casual looks', B('Add to the capsule')) + row('Tan boots', 'Yours, ready · adds 6 smart casual looks', B('Add to the capsule'))) +
      h3('Each piece’s looks', 'x-sub') + row('Navy chinos', 'in ' + (after ? '19' : '9') + ' looks') + row('Light blue shirt', 'in ' + (after ? '12' : '6') + ' looks') +
      row('Olive T-shirt', after ? 'in 8 looks' : 'in no look yet: needs casual shoes') + row('Pink shirt', 'in ' + (after ? '6' : '3') + ' looks') +
      acts(B('Change the pieces'), B('Delete the capsule')), 'x-cap');
  }

  // ---- screen 4: kits ----------------------------------------------------------------------------------------------------
  function kits(st) {
    if (st === 'list') {
      return h3('Trips', 'x-sub') + row('Munnar · Sat 12 – Mon 14 Dec', '3 days · you · packed 5 of 14', B('Open')) + acts(B('New trip')) +
        h3('Kits', 'x-sub', 'x-kits') + row('Gym', 'A T-shirt, shorts, socks, sneakers + towel, water bottle', B('Fill') + B('Change')) +
        row('Swim', 'Swimwear, slippers + towel', B('Fill') + B('Change')) + acts(B('New kit')) +
        h3('Starters', 'x-sub') + fine('Copy one and change it to suit you.') + row('Yoga', 'A T-shirt, joggers + mat, towel', B('Copy')) +
        row('Cricket', 'A white T-shirt, white trousers, sneakers, a cap + kit bag', B('Copy')) + row('Overnight bag', 'A T-shirt, underwear, socks, sleepwear + toothbrush, charger', B('Copy')) +
        row('Office bag', 'A spare shirt + charger, ID card', B('Copy'));
    }
    if (st === 'edit') {
      const line = (what, n, pref) => grid(field('What', select([what, 'Any top', 'Any shoes', 'Shorts', 'Socks (pair)', 'Sneakers (pair)', 'T-shirt'], 0)),
        field('How many', select(['1', '2', '3'], n - 1)), field('Prefer', select([pref, 'Any occasion', 'Sport', 'Travel', 'Casual'], 0)));
      return open(h3('Change the kit: Gym') + field('Name', input('Gym')) + line('T-shirt', 1, 'Sport') + line('Shorts', 1, 'Sport') + line('Socks (pair)', 1, 'Sport') +
        line('Sneakers (pair)', 1, 'Sport') + acts(B('Add a line')) + field('Your own lines (one a line)', '<textarea class="minput" rows="2">Towel\nWater bottle</textarea>') +
        acts(B('Save', 'primary'), B('Cancel'), B('Delete the kit')), 'x-kit');
    }
    return open(h3('Gym kit · today') +
      row('T-shirt: Grey gym T-shirt', 'Ready · Drawer 2 · last worn 5 days ago') +
      row('Shorts: wash first', '<span class="x-warn">Black shorts is in the basket.</span> Navy shorts needs a repair.') +
      row('Socks: White ankle socks', 'Ready · the pair · Sock drawer') + row('Sneakers: White sneakers', 'Ready · the pair · Shoe rack') +
      vlist(vopt('Towel', 'your line', false), vopt('Water bottle', 'your line', false)) +
      snote('Wash first: Black shorts (in the basket).', 'warn') + acts(B('Wearing these', 'primary'), B('Fill again')) +
      fine('Wearing these starts one wear for the ready pieces, as “I’m wearing …” does.'), 'x-kit');
  }

  // ---- screen 5: before you buy ------------------------------------------------------------------------------------------
  const KINDS = ['Belt', 'Shirt', 'T-shirt', 'Trousers', 'Jeans', 'Shoes', 'Sneakers', 'Watch', 'Kurta'];
  const buyRows = (photo) => snote('You own 2 black belts.', 'ok') +
    row('Black leather belt', (photo ? 'Looks most like it · ' : '') + 'Ready · Drawer 2 · worn 14 times, last 3 days ago · ₹107 a wear') +
    row('Black reversible belt', (photo ? 'Looks a little like it · ' : '') + 'Needs repair: buckle broken · worn 6 times, last 7 weeks ago') +
    h3('Other belts', 'x-sub') + row('Brown belt', 'Needs repair · Drawer 2 · worn 21 times, last 2 weeks ago') +
    row('Tan woven belt', 'Ready · Drawer 2 · worn 3 times, last 4 months ago') + fine(L.noShops);
  function buyTyped(st) {
    return open(h3('Before you buy') + grid(field('What kind', select(KINDS, 0)), field('Colour', select(['Black', 'Charcoal', 'Brown', 'Tan', 'Navy'], 0)), field('A detail (optional)', select(['Any', 'Buckle', 'Strap'], 0))) +
      acts(B('Check', 'primary')) + (st === 'typed' ? buyRows(false) : ''), 'x-buy');
  }
  const FLOWS = [['add', 'Add pieces'], ['laundry', 'To laundry'], ['clean', 'Back clean'], ['find', 'Find'], ['label', 'Read a label'], ['buy', 'Before you buy']];
  const INTRO = 'JARVIS looks on this phone. A photo of a piece is kept only when you press Save, cropped to the piece, after a check for a person or a face that can miss: look before you save.';
  const flows = (sel) => `<div class="sacts wd-flows" id="x-flows" role="group" aria-label="What to do">${FLOWS.map(([id, t]) => Bp(t, id === sel)).join('')}</div>`;
  // the drawn stand-in for the camera's photo: a black belt on a shop counter (no photo, no person, no brand)
  const BELT = '<svg class="x-photo" viewBox="0 0 520 300" role="img" aria-label="A black belt on a shop counter (a drawing)">' +
    '<rect width="520" height="300" fill="#8a6b4f"/><rect y="0" width="520" height="70" fill="#d9d2c5"/><rect y="64" width="520" height="10" fill="#6d533c"/>' +
    '<rect x="380" y="18" width="110" height="40" rx="4" fill="#bfb6a6"/><rect x="30" y="20" width="90" height="36" rx="4" fill="#c9c1b2"/>' +
    '<path d="M40 190 C140 120 300 120 420 175" stroke="#151515" stroke-width="30" fill="none" stroke-linecap="round"/>' +
    '<path d="M60 194 C150 136 290 136 400 180" stroke="#2a2a2a" stroke-width="3" fill="none" stroke-dasharray="6 7"/>' +
    '<rect x="410" y="150" width="54" height="48" rx="6" fill="none" stroke="#b9b9b9" stroke-width="8"/><rect x="432" y="168" width="34" height="8" rx="3" fill="#b9b9b9"/>' +
    '<circle cx="118" cy="168" r="4" fill="#3a3a3a"/><circle cx="150" cy="156" r="4" fill="#3a3a3a"/><circle cx="182" cy="149" r="4" fill="#3a3a3a"/></svg>';
  function camBuy(st) {
    const result = st === 'camera-result';
    const card = `<section class="hp-sec wd-card" id="x-buycard">${h3('Before you buy')}` +
      fine('What kind is it?') + `<div class="sacts wd-chips" role="group" aria-label="What kind of piece">${KINDS.slice(0, 7).map((k) => Bp(k, k === 'Belt')).join('')}</div>` +
      fine('Colour: black (suggested)') + (result ? '' : acts(B('Check what I own', 'primary'), B('Retake'))) +
      (result ? h3('What you own', 'x-sub') + buyRows(true) + acts(B('Check another')) : '') + fine(L.phoneOnly) + '</section>';
    return `<p class="sfine">${INTRO}</p>${flows('buy')}<div class="cam-stage">${BELT}<p class="sfine x-cap">Looked at on this phone only.</p></div>` +
      `<p class="snote" role="status">${result ? 'Compared on this phone with the looks you saved.' : 'Tap what kind it is, then Check what I own.'}</p><div class="wd-scan">${card}</div>`;
  }

  // ---- screen 6: repeated gaps -------------------------------------------------------------------------------------------
  function gaps() {
    return open(h3('Repeated gaps · the last 30 days') +
      row('Shoes for business formal · 4 days', 'Temporary: your only black dress shoes are at Sharp Shoe Care since 2 Dec, due Wed 9 Dec. You own them: nothing to buy.', B('See the repair')) +
      row('A rain layer for outdoor days · 3 days', 'Absent: you own no rainwear, and rain was likely on these days.', B('Before you buy')) +
      row('A belt for business casual · 3 days', 'Temporary: Brown belt needs a repair; Black reversible belt needs a repair.', B('See the repairs')) +
      fine('Not repeated yet: 1 (3 days in 30 make a gap repeated).') +
      fine('Counted from the outfits JARVIS suggested or planned for you; kept as counts only, for 90 days.'), 'x-gaps');
  }

  // ---- screen 7: repair and care -----------------------------------------------------------------------------------------
  function careNew() {
    return h3('Brown belt', 'x-sub') + row('Ready · Drawer 2', 'Worn 10 times · last 3 days ago') +
      open(h3('Needs repair or care') + grid(field('What’s wrong', select(['Buckle', 'Strap', 'Button', 'Seam', 'Zip', 'Hole', 'Stain', 'Sole', 'Heel', 'Polish', 'Other'], 0)),
        field('A note (optional)', input('The pin snapped'))) +
        fs('Can it still be worn?', seg('Can it still be worn?', ['Yes, still wearable', 'No, leave it out'], 1, 'two')) +
        grid(field('Next step', select(['Cobbler', 'Fix at home', 'Tailor', 'Dry-clean', 'Watch repair', 'Replace', 'Retire'], 0)), field('Where (optional)', input('Sharp Shoe Care'))) +
        grid(field('Took it on', input('2026-12-07', 'date')), field('Due back', input('2026-12-10', 'date'))) +
        acts(B('Save', 'primary'), B('Cancel')) + fine(L.leftOut) +
        fine('A photo of the problem, if you like: in Camera, Wardrobe, scan the belt and save its Detail photo.'), 'x-carenew');
  }
  function careFixed() {
    return careRows().replace(B('Back and fixed') + B('Change'), B('Back and fixed', 'primary') + B('Change')) +
      open(h3('Black dress shoes: back and fixed') + field('Where it goes', select(['Shoe rack', 'Wardrobe shelf', 'Travel bag'], 0)) +
        acts(B('Back and fixed', 'primary'), B('Cancel')) + snote('It will be Ready again and in your outfits.'), 'x-fixed');
  }

  // ---- screen 8: wear and cost -------------------------------------------------------------------------------------------
  function wear() {
    return open(h3('Wear and cost') + fs('Sort by', seg('Sort by', ['Most worn', 'Least worn', 'Cost per wear'], 2, 'x-three')) +
      row('Navy blazer', '₹6,500 · worn 4 times · last 12 days ago · ₹1,625 a wear') + row('Cream kurta', '₹1,800 · not worn yet') +
      row('Black dress shoes', '₹4,200 · worn 21 times · last 9 days ago · ₹200 a wear') + row('Brown belt', '₹2,000 · worn 10 times · last 3 days ago · ₹200 a wear') +
      row('Black leather belt', '₹1,500 · worn 14 times · last 3 days ago · ₹107 a wear') + row('White sneakers', '₹3,000 · worn 30 times · yesterday · ₹100 a wear') +
      fine('Wears are counted since you added each piece. A price is yours to type: it is shown only here and in your own chat.'), 'x-wear');
  }
  function price() {
    return h3('Brown belt', 'x-sub') + row('Ready · Drawer 2', 'Worn 10 times · last 3 days ago · counted since you added it on 18 Nov') +
      open(h3('Price paid') + grid(field('Price paid (₹)', input('2000', 'text', ' inputmode="numeric"')), field('Month bought (optional)', input('2025-06', 'month'))) +
        acts(B('Save the price', 'primary'), B('Clear it')) + snote('₹200 a wear: ₹2,000 over 10 wears.', 'ok'), 'x-price');
  }

  // ---- screen 9: unused pieces -------------------------------------------------------------------------------------------
  function unused(st) {
    const four = (first) => acts(first || B('Wear it this week'), B('Store for the season'), B('Review for donation'), B('Keep'));
    return open(h3('Unused pieces') + fine(L.noArchive) +
      (st === 'donate' ? snote('That needs your OK: the card is waiting in the chat.', '', 'x-card') : '') +
      row('Pink shirt', 'Not worn for 7 months (since 2 May) · casual, work') + four() +
      row('Grey sweater', 'A winter piece: not worn last winter (December to February)') + four() +
      row('Maroon festive kurta', 'Festive: not worn for 14 months (since Onam 2025)') +
      acts(B('Keep for festivals', 'primary'), B('Wear it this week'), B('Review for donation')) +
      fine('Rain pieces are judged only after a monsoon without a wear, and winter pieces only after a winter.'), 'x-unused');
  }

  // ---- screen 10: household ----------------------------------------------------------------------------------------------
  const ADULT = (n) => `${n} agreed that JARVIS may keep a list of their clothes, where they are, what they wore and their outfit plans on my account; never a photo of them; they can ask me to delete it at any time.`;
  const CHILD = (n) => `${n} is under 18 and I am their parent or legal guardian (or have their parent’s agreement); JARVIS keeps a list of their clothes, where they are, what they wore and their outfit plans, never a photo of them.`;
  function household(st) {
    const child = st === 'child', n = child ? 'Kiran' : 'Meera', bad = st === 'refused';
    const yes = `<div class="x-yes" id="x-yes">${h3(child ? 'A parent’s or guardian’s yes' : n + '’s own yes', 'x-sub')}` +
      fine(child ? 'Read this, then tick it as Kiran’s parent or legal guardian.' : L.readThis(n)) + `<p class="fstmt">${child ? CHILD(n) : ADULT(n)}</p>` +
      vlist(vopt(child ? 'I confirm this' : n + ' agrees', child ? 'Parent or legal guardian' : 'Ticked by ' + n, !bad, 'x-tick' + (bad ? ' x-bad' : ''), bad ? ' aria-invalid="true" aria-describedby="x-err"' : '')) +
      (bad ? `<p class="lerr" id="x-err" role="alert">Tick the statement first: JARVIS keeps nothing for ${n} without ${n}’s yes.</p>` : '') +
      vlist(vopt('Photos of ' + n + '’s pieces', 'Optional: off unless ' + (child ? 'you tick it as the parent' : n + ' ticks it') + '. Never a photo of ' + n + '.', false)) + '</div>';
    return open(h3('Add someone') + grid(field('Name', input(n)), field('Relation', select(['Family', 'Friend', 'Helper', 'Other'], 0))) +
      fs('Age group (never a birth date)', seg('Age group', ['Adult', 'Child'], child ? 1 : 0, 'two')) + yes +
      (bad ? '<p class="bnote x-rules">An adult agrees for themselves; a parent or guardian can’t agree for them. A child’s yes is a parent’s or legal guardian’s.</p>' : '') +
      acts(B('Save', 'primary'), B('Cancel')) + fine(L.nothingKept(n)) + fine(L.onlyHere(n)) + fine(L.privateStay), 'x-house');
  }
  function camWhose() {
    const chips = (label, opts, sel) => `<div class="sacts wd-chips" role="group" aria-label="${label}">${opts.map((k) => Bp(k, k === sel)).join('')}</div>`;
    const PHOTO = '<svg class="x-photo" viewBox="0 0 520 300" role="img" aria-label="A folded school shirt on a bed (a drawing)"><rect width="520" height="300" fill="#c8c3d8"/>' +
      '<rect x="150" y="70" width="220" height="170" rx="10" fill="#f4f4f0"/><path d="M230 70 L260 110 L290 70" fill="none" stroke="#c9c9c2" stroke-width="6"/>' +
      '<rect x="252" y="112" width="16" height="120" fill="#e8e8e2"/><circle cx="260" cy="135" r="4" fill="#b8b8b0"/><circle cx="260" cy="170" r="4" fill="#b8b8b0"/><circle cx="260" cy="205" r="4" fill="#b8b8b0"/></svg>';
    const card = `<section class="hp-sec wd-card" id="x-whosecard">${h3('Piece 1 of 1')}` + fine('A new piece: whose is it?') + chips('Whose piece', ['Me', 'Meera', 'Kiran', 'Shared'], 'Kiran') +
      fine('What kind is it?') + chips('What kind of piece', ['Shirt', 'T-shirt', 'School uniform', 'Shorts', 'Socks', 'Shoes'], 'School uniform') +
      fine('Colour: white (suggested)') + acts(B('Save as a new piece', 'primary')) +
      fine('Shared pieces appear in everyone’s outfits; private basics are never shared.') + '</section>';
    return `<p class="sfine">${INTRO}</p>${flows('add')}<div class="cam-stage">${PHOTO}</div><p class="snote" role="status">1 piece found.</p><div class="wd-scan">${card}</div>`;
  }
  const hoodie = h3('Grey hoodie', 'x-sub', 'x-hoodie') + row('Ready · Wardrobe shelf', 'Worn 9 times · last 2 weeks ago') +
    acts(B('Archive'), B('Remove'), B('Move to someone else’s wardrobe', '', ' aria-haspopup="dialog"'));
  const transferDlg = '<div class="x-scrim" aria-hidden="true"></div><dialog class="bdialog x-dlg" open role="alertdialog" aria-labelledby="x-dlg-h" aria-describedby="x-dlg-p">' +
    '<h2 id="x-dlg-h">Move Grey hoodie to Kiran’s wardrobe?</h2><p class="strong" id="x-dlg-p">It leaves your outfits, counts and kits and joins Kiran’s. Its history goes with it.</p>' +
    '<p>You can move it back the same way.</p><div class="actions"><button class="btn" type="button">Keep it mine</button><button class="btn primary" type="button">Move to Kiran</button></div></dialog>';

  // ---- the screens: each state's panel, the element to scroll to, an overlay ------------------------------------------------
  const H = (body, scroll, extra) => ({ panel: 'helpers', body: helpersFrame('wardrobe', body), scroll, extra });
  const C = (body, scroll) => ({ panel: 'camera', body: camFrame('wardrobe', body), scroll });
  const SCREENS = {
    'wardrobe-home': {
      plan: () => H(tab({}), 'x-plan'),
      review: () => H(tab({}), 'x-care'),
      household: () => H(tab({ members: true }), null),
      member: () => H(tab({ members: true, who: 'Kiran' }), null),
    },
    trips: {
      new: () => H(tab({ plan: tripNew('new') }), 'x-plan'),
      place: () => H(tab({ plan: tripNew('place') }), 'x-plan'),
      calendar: () => H(tab({ plan: tripNew('calendar') }), 'x-cal'),
      list: () => H(tab({ plan: tripView('list') }), 'x-plan'),
      packing: () => H(tab({ plan: tripView('packing') }), 'x-pack'),
      far: () => H(tab({ plan: tripView('far') }), 'x-plan'),
    },
    capsule: {
      pick: () => H(tab({ plan: capsule('pick') }), 'x-plan'),
      result: () => H(tab({ plan: capsule('result') }), 'x-plan'),
      after: () => H(tab({ plan: capsule('after') }), 'x-plan'),
    },
    kits: {
      list: () => H(tab({ plan: kits('list') }), 'x-plan'),
      fill: () => H(tab({ plan: kits('list').replace(/<h3 class="hp-h x-sub">Starters[\s\S]*$/, '') + kits('fill') }), 'x-kit'),
      edit: () => H(tab({ plan: kits('edit') }), 'x-plan'),
    },
    'before-you-buy': {
      typed: () => H(tab({ review: buyTyped('typed') }), 'x-review'),
      camera: () => C(camBuy('camera'), 'x-flows'),
      'camera-result': () => C(camBuy('camera-result'), 'x-buycard'),
    },
    gaps: { gaps: () => H(tab({ review: gaps() }), 'x-review') },
    repair: {
      new: () => H(tab({ pieces: careNew() }), 'x-carenew'),
      queue: () => H(tab({}), 'x-care'),
      fixed: () => H(tab({ care: careFixed() + fine(L.leftOut) }), 'x-care'),
    },
    wear: {
      wear: () => H(tab({ review: wear() }), 'x-review'),
      price: () => H(tab({ pieces: price() }), 'x-price'),
    },
    unused: {
      unused: () => H(tab({ review: unused('unused') }), 'x-review'),
      donate: () => H(tab({ review: unused('donate') }), 'x-review'),
    },
    household: {
      add: () => H(tab({ settings: household('add') }), 'x-house'),
      child: () => H(tab({ members: true, settings: household('child') }), 'x-house'),
      refused: () => H(tab({ settings: household('refused') }), 'x-yes'),
      whose: () => C(camWhose(), 'x-whosecard'),
      transfer: () => { const s = H(tab({ members: true, pieces: hoodie }), 'x-hoodie'); s.extra = transferDlg; return s; },
    },
  };

  /** Draw one state of one screen (the page's name; the state from ?st=), on the phone or the 1440 x 900 laptop. */
  function run(page) {
    const states = SCREENS[page];
    const names = Object.keys(states);
    const st = names.includes(P.st) ? P.st : names[0];
    const s = states[st]();
    const panel = s.panel === 'camera'
      ? { id: 'camera', title: 'Camera', icon: 'camera', meta: '', bodyId: 'cameraBody', body: s.body }
      : { id: 'helpers', title: 'Helpers', icon: 'helpers', meta: '', bodyId: 'helpersBody', body: s.body };
    if (P.v === 'phone') phone({ panel, alarm: s.extra || '' });
    else laptop({ panels: [Object.assign(panel, { front: true, x: 480, y: 96, w: 470, h: 706 })], chatAt: { x: 990, y: 92, w: 420, h: 640 },
      log: s.panel === 'camera' ? 'Camera, Wardrobe open' : 'Helpers, Wardrobe open', alarm: s.extra || '' });
    requestAnimationFrame(() => { if (s.scroll) scrollTo(s.scroll, 6); });
  }
  window.R133 = Object.freeze({ run, SCREENS, L });
}());
