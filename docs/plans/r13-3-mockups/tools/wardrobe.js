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
