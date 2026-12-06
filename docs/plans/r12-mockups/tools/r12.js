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
