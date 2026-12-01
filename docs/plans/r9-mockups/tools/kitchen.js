// docs/plans/r9-mockups/tools/kitchen.js -- the R9 kitchen panes' shared pieces, drawn with the console's own classes
// (.hp-row, .hp-sec, .vt-card, .vt-chip, .tiles, .seg, .vopt, .vrange, .btn.sact) and tools/r9-common.css: the Camera
// panel's Kitchen pane (the photo coaches' picker, a coach's head row, "Is this right?", the paid question, "can't
// read"), and the Helpers panel's Kitchen tab (meals today, the plate, the pantry). Fixed example data for Tue 1 Dec 2026,
// 13:24 IST. Mockups only: nothing here is product code. Needs tools/deck.js (window.R9) and tools/pics.js (R9PIC).
(function () {
  'use strict';
  const { icon, promise, chip, btn } = window.R9;
  const PIC = window.R9PIC;
  const RUPEE = '₹';

  // ---- small builders ------------------------------------------------------------------------------------------
  const seg = (name, opts, sel, cls) => `<div class="seg${cls ? ' ' + cls : ''}" role="radiogroup" aria-label="${name}">` +
    opts.map((o, i) => `<input class="opt-in" type="radio" name="r9-${name}" id="r9-${name}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r9-${name}-${i}">${o}</label>`).join('') + '</div>';
  const opt = (type, name, id, title, sub, right, on) => `<label class="vopt" for="${id}"><input class="vin" type="${type}" name="${name}" id="${id}"${on ? ' checked' : ''}>` +
    `<span class="vlab"><b>${title}</b>${sub ? `<small>${sub}</small>` : ''}</span>${right || '<span></span>'}</label>`;
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;
  const big = (pre, value, unit) => `<div class="r8-big">${pre ? `<span>${pre}</span>` : ''}<b>${value}</b><span>${unit}</span></div>`;
  const USDA = 'US reference values (USDA FoodData Central); Indian recipes differ.';
  const src = (more) => `<p class="r9-src"><b>${USDA}</b>${more ? ' ' + more : ''}</p>`;

  // ---- Camera -> Kitchen ---------------------------------------------------------------------------------------
  const COACHES = [
    ['Meals and labels', [
      ['Log a meal', 'Your plate: the dish, the portion, about the calories'],
      ['Plate check', 'Your plate’s shares against the ICMR-NIN guide'],
      ['Scan a label', 'A pack’s nutrition table and best-before date'],
    ]],
    ['Pantry and shopping', [
      ['Fridge or pantry photo', 'Proposes what to add to your pantry; you tick'],
      ['Basket mix', 'Your grocery basket by food group'],
      ['What’s in this jar?', 'Hold a jar up; JARVIS says what it is', 'Live · spoken'],
    ]],
    ['Measure and check', [
      ['Fill level', 'How much is left in a bottle you set up'],
      ['Ripeness', 'Banana, mango, papaya, tomato: when to eat it'],
      ['Trim yield', 'How much of a bunch of greens you kept'],
      ['Browning', 'Cut fruit: how brown, and minutes since cut'],
      ['Door seal check', 'The fridge door’s rubber: cracks, gaps, mould'],
    ]],
  ];
  /** The picker: every photo coach, in three groups (the Desk pane's Sessions list: .hp-sec, .hp-row.r8-sess, Start). */
  function picker(first) {
    const rows = COACHES.map(([group, list], gi) => `<section class="hp-sec r8-add" id="r9-grp-${gi}"><h3 class="hp-h">${group}</h3>` +
      list.map(([name, what, tag]) => `<div class="hp-row r8-sess"><div class="hp-txt"><b>${name}${tag ? chip('', tag) : ''}</b><small>${what}</small></div>` +
        `<div class="hp-acts">${btn('Start', '', ` aria-label="Start ${name.replace(/"/g, '')}"`)}</div></div>`).join('') + '</section>').join('');
    const lead = first
      ? '<p class="bnote">First time here. Suggestions learn from your own meals; until you have logged five, they come from a starter list for your cuisines (Kerala, Odia), set in Helpers, Kitchen.</p>'
      : `<div class="r9-today"><p class="snote">Today: 3 meals, about 1,280 kcal.</p>${btn('Open in Helpers')}</div>`;
    return `<div class="r9-kit">${promise('Pictures stay on this device.', 'Every coach is free and looks here, then drops the picture. Only what you confirm is kept, as words and numbers.')}` +
      `${lead}${rows}</div>`;
  }
  /** A coach's head row: Back and the coach's name (the Workout session's head). live: the camera is on. */
  const head = (title, live) => `<div class="r9-head${live ? ' r9-live' : ''}">${btn(icon('back') + 'Back', 'r9-back')}<h3 class="r9-title">${title}</h3></div>`;
  const coachPromise = (where) => promise(`The picture stays on this ${where || 'phone'}.`, 'It is looked at here, then dropped. Only what you confirm is kept.');

  /** Taking the photo: the live view inside its corners, the big button, the other ways in. */
  function takePhoto(title, pic, hint, status) {
    return `<div class="r9-stage">${pic}<div class="r9-corners" aria-hidden="true"><i></i><i></i><i></i><i></i></div>` +
      `<div class="r9-cap"><span>${icon('eye')}Live view · on this phone only</span></div></div>` +
      `<p class="r9-hint">${hint}</p><p class="snote" role="status">${status}</p>` +
      `<div class="r9-ctl">${btn(icon('shutter') + 'Take the photo', 'primary')}${btn(icon('image') + 'Choose a photo')}${btn('Type it instead')}</div>`;
  }

  const DISHES = [
    ['Rice, dal and cabbage thoran', 'You logged it 14 times · last on Sunday'],
    ['Rice, sambar and beans thoran', '9 times'],
    ['Rice, dalma and saga bhaja', '6 times'],
    ['Rice, moru curry and avial', '4 times'],
    ['Chapati, dal and mixed vegetables', '3 times'],
  ];
  /** "Is this right?" for a meal: the photo it looked at, the top 5 from his own meals, the portion, the numbers. */
  function mealCheck(where) {
    const opts = DISHES.map(([t, s], i) => opt('radio', 'r9-dish', `r9-dish-${i}`, t, s, '', i === 0)).join('');
    return '<section class="vt-card r8-card r9-check" aria-labelledby="r9cT"><div class="rhead"><h3 class="k nw" id="r9cT">Is this right?</h3>' + chip('', 'Lunch · 13:24') + '</div>' +
      `<div class="r9-shot"><span class="r9-thumb">${PIC.plate()}</span><p><b>Looked at on this ${where || 'phone'}.</b>The photo is dropped when you confirm. Only the dish, the portion and the numbers are kept.</p></div>` +
      `<fieldset class="r9-fs"><legend class="hp-h">The dish · your own meals first</legend><div class="vlist">${opts}</div></fieldset>` +
      `<fieldset class="r9-fs"><legend class="hp-h">Portion</legend>${seg('portion', ['Half', 'Usual', 'Large', 'Double'], 1, 'r9-four')}` +
      '<p class="sfine">Your usual: 1½ cups of rice, a bowl of dal, half a cup of thoran.</p></fieldset>' +
      `<div class="r9-nutr" role="status"><h4 class="hp-h">About, for this portion</h4>${tiles([['650', 'kcal'], ['22 g', 'Protein'], ['106 g', 'Carbs'], ['15 g', 'Fat']])}${src('A rough guide from the dish and the portion, not a measurement.')}</div>` +
      `<div class="sacts">${btn('Confirm', 'primary')}${btn('Correct')}${btn('Retake')}</div></section>`;
  }
  /** The optional paid question, as a button that says what it costs and what leaves the device. */
  const askButton = (note) => `<div class="r9-ask">${btn(icon('send') + `Ask Claude about this dish · about ${RUPEE}2`)}` +
    `<p class="sfine">${note || 'Optional. The photo is sent once, for this answer only, and not kept.'}</p></div>`;
  /** The confirm step before the paid question (confirm before commit: it spends and a picture leaves the phone). */
  const askConfirm = () => '<section class="vt-card r8-card r8-warn" id="r9-askbox" role="alertdialog" aria-labelledby="r9aT" aria-describedby="r9aD">' +
    `<div class="rhead"><h3 class="k nw" id="r9aT">Send this photo to Claude?</h3>${chip('amber', 'About ' + RUPEE + '2')}</div>` +
    '<ul class="r9-facts" id="r9aD"><li>The photo leaves this phone once, for this one answer.</li>' +
    '<li>It is not kept. JARVIS keeps only the answer: the dish and its parts, for you to confirm.</li>' +
    `<li>About ${RUPEE}2, counted in Vitals like any reply. Pictures sent from this phone today: 0.</li></ul>` +
    `<div class="sacts">${btn('Send once · about ' + RUPEE + '2', 'primary')}${btn('Cancel')}</div></section>`;
  /** When a photo can't be read: the cause next to the photo, numbered fixes, the ways on. */
  function cantRead(o) {
    return `<section class="vt-card r8-card r8-warn" role="status" aria-labelledby="r9eT"><div class="rhead"><h3 class="k nw" id="r9eT">${o.title}</h3>${chip('amber', o.why)}</div>` +
      `<div class="r9-shot"><span class="r9-thumb">${o.pic}</span><p><b>${o.lead}</b>${o.cause}</p></div>` +
      `<ol class="r9-tips">${o.tips.map((t) => `<li>${t}</li>`).join('')}</ol>${o.extra || ''}` +
      `<div class="sacts">${o.acts.map((a, i) => btn(a, i === 0 ? 'primary' : '')).join('')}</div>` +
      `<p class="sfine">${o.fine || 'Nothing was kept from this photo.'}</p></section>`;
  }

  // ---- Helpers -> Kitchen --------------------------------------------------------------------------------------
  const nb = (t) => t.replace(/ (\d+) (g|kcal)/g, ' $1\u00a0$2').replace(/(protein|carbs|fat) /g, '$1\u00a0'); // a number stays with its unit
  const MEALS = [
    ['Puttu and kadala curry', '08:10 · Breakfast · usual portion · from a photo', nb('About 480 kcal · protein 17 g · carbs 78 g · fat 11 g'), 'breakfast'],
    ['Tea with milk, 2 biscuits', '11:05 · Snack · small · typed', nb('About 150 kcal · protein 3 g · carbs 24 g · fat 4 g'), 'the snack'],
    ['Rice, dal and cabbage thoran', '13:24 · Lunch · usual portion · from a photo', nb('About 650 kcal · protein 22 g · carbs 106 g · fat 15 g'), 'lunch'],
  ];
  /** Meals today: each meal, then the day so far, with the honest label. empty: nothing logged yet. */
  function mealsToday(empty) {
    if (empty) {
      return '<section class="hp-sec" id="r9-meals"><h3 class="hp-h">Meals today</h3><p class="sfine hp-empty">Nothing logged today. Take a photo of your plate, or type what you ate.</p>' +
        `<div class="sacts">${btn('Log a meal', 'primary')}${btn('Type a meal')}</div>` +
        '<p class="sfine">A meal photo opens Camera, Kitchen. The picture stays on your phone; only the dish, the portion and the numbers come here.</p></section>';
    }
    const rows = MEALS.map(([dish, when, nums, short]) => `<div class="hp-row r9-meal"><div class="hp-txt"><b>${dish}</b><small>${when}</small><small>${nums}</small></div>` +
      `<div class="hp-acts">${btn('Edit', '', ` aria-label="Edit ${short}"`)}</div></div>`).join('');
    return `<section class="hp-sec" id="r9-meals"><h3 class="hp-h">Meals today</h3>${rows}` +
      '<section class="vt-card r8-card" aria-labelledby="r9dT"><div class="rhead"><h3 class="k nw" id="r9dT">Today so far</h3>' + chip('', '3 meals') + '</div>' +
      `${big('About', '1,280', 'kcal')}${tiles([['42 g', 'Protein'], ['208 g', 'Carbs'], ['30 g', 'Fat']])}${src('No targets: this shows what you ate, not what you should.')}</section>` +
      `<div class="sacts">${btn('Log a meal', 'primary')}${btn('Type a meal')}</div></section>`;
  }
  const SHARES = [ // [id, group, yours, guide, swatch]
    ['veg', 'Vegetables and fruit', 25, 42, 'veg'],
    ['cer', 'Cereals and millets', 48, 21, 'cer'],
    ['pro', 'Pulses, egg, meat, fish', 15, 7, 'pro'],
    ['dai', 'Milk and curd', 8, 25, 'dai'],
    ['fat', 'Nuts, seeds, fats, oils', 4, 5, 'fat'],
  ];
  /** The plate: his plate's shares against "My Plate for the Day" (ICMR-NIN), with sliders to fix the split. */
  function plateCard() {
    const rows = SHARES.map(([id, name, mine, guide, sw]) => `<div class="r9-share"><label class="r9-sl" for="r9-sh-${id}"><i class="r9-sw ${sw}" aria-hidden="true"></i><span>${name}</span>` +
      `<b>${mine} % <em>· guide ${guide} %</em></b></label><div class="r9-range"><input class="vrange" type="range" id="r9-sh-${id}" min="0" max="100" step="1" value="${mine}" ` +
      `aria-valuetext="${mine} percent; the guide says ${guide} percent"><i class="r9-mark" style="left:calc(8px + (100% - 16px) * ${guide / 100})" aria-hidden="true"></i></div></div>`).join('');
    return '<section class="vt-card r8-card r9-plate" id="r9-plate" aria-labelledby="r9pT"><div class="rhead"><h3 class="k nw" id="r9pT">Plate balance</h3>' + chip('', 'Lunch · 13:24') + '</div>' +
      '<p class="r8-lead">More rice, fewer vegetables and less curd than the guide’s day.</p>' +
      `<div class="r9-shares">${rows}</div>` +
      '<p class="r9-key"><span><i aria-hidden="true"></i>the guide’s share</span><span>Your share is the slider</span></p>' +
      '<p class="sfine">Shares by weight, as the photo shows them. Move a slider if the photo got it wrong; the others move so the five add up to 100&nbsp;%.</p>' +
      '<p class="r9-src"><b>Guide: “My Plate for the Day”, ICMR-NIN (Dietary Guidelines for Indians, 2024).</b> A whole day’s food for about 2,000 kcal, by raw weight; cooked rice and dal weigh more. A direction for the day, not a rule for one plate.</p>' +
      `<div class="sacts">${btn('Save', 'primary')}${btn('Back to the photo’s')}</div></section>`;
  }
  const PANTRY = [ // [name, small, chip status, chip word]
    ['Milk · toned, 500 ml', 'Added today from a photo · the date read on the pack', 'amber', 'Use soon · best before 3 Dec'],
    ['Toor dal', 'About a quarter of 1 kg left · photo, 13:24', 'amber', 'Running low'],
    ['Eggs', '4 left · photo, 13:24', 'amber', 'Running low'],
    ['Curd', 'About half a tub · photo, 13:24'],
    ['Tomatoes', 'About 6 · photo, 13:24'],
    ['Butter · 100 g', 'From its barcode · photo, 13:24'],
    ['Coriander', '1 bunch · photo, 13:24'],
    ['Rice', 'Added 20 Nov'],
    ['Onions', 'Added 20 Nov'],
  ];
  /** The pantry (R11's section) with R9's markers and the photo way in. empty: nothing in it yet. */
  function pantry(empty) {
    const add = '<label class="hp-field"><span class="snote">Add to your pantry</span><input class="minput" type="text" placeholder="rice, toor dal, onions" autocomplete="off"></label>';
    if (empty) {
      return '<section class="hp-sec" id="r9-pantry"><h3 class="hp-h">Pantry</h3><p class="sfine hp-empty">Nothing yet. Add what you have, or tell JARVIS “add rice and dal to my pantry”.</p>' +
        `${add}<div class="sacts">${btn('Add')}${btn(icon('shutter') + 'Take a pantry photo', 'primary')}</div>` +
        '<p class="sfine">Photograph a fridge shelf or a pantry rack: JARVIS proposes what it sees, reads on the packs and finds by barcode, and you tick what to add. The picture stays on your phone.</p></section>';
    }
    const rows = PANTRY.map(([name, sub, st, word]) => `<div class="hp-row r8-sess"><div class="hp-txt"><b>${name}${word ? chip(st, word) : ''}</b><small>${sub}</small></div>` +
      `<div class="hp-acts">${btn('Remove', '', ` aria-label="Remove ${name.split(' ·')[0]}"`)}</div></div>`).join('');
    return '<section class="hp-sec" id="r9-pantry"><h3 class="hp-h">Pantry</h3>' +
      `<div class="r9-sum">${chip('amber', '2 running low')}${chip('amber', '1 to use soon')}${chip('', '9 items')}</div>` +
      '<p class="sfine">Running low: a photo shows a quarter or less, or 4 or fewer. Use soon: the best-before date read on the pack is 3 days away or less.</p>' +
      `${rows}${add}<div class="sacts">${btn('Add')}${btn(icon('shutter') + 'Take a pantry photo')}</div></section>`;
  }
  /** The rest of R11's Kitchen tab, as today, so the new sections are seen in place (headings only). */
  const rest = () => '<section class="hp-sec"><h3 class="hp-h">Your tastes</h3><label class="hp-field"><span class="snote">Diet</span><select class="minput"><option>Vegetarian with eggs</option></select></label>' +
    '<label class="hp-field"><span class="snote">Cuisines you like</span><input class="minput" type="text" value="Kerala, Odia" autocomplete="off"></label></section>' +
    '<section class="hp-sec"><h3 class="hp-h">Saved recipes</h3><p class="sfine hp-empty">No saved recipes yet. Ask JARVIS “what can I cook?” and say “save it”.</p>' +
    '<p class="snote">Nutrition data: USDA FoodData Central.</p></section>';
  const kitchenTab = (parts) => `<div class="hp-kitchen r9-pan"><p class="sfine hp-note" role="status"></p>${parts.join('')}</div>`;

  window.R9K = Object.freeze({ seg, opt, tiles, big, src, picker, head, coachPromise, takePhoto, mealCheck, askButton, askConfirm,
    cantRead, mealsToday, plateCard, pantry, rest, kitchenTab, USDA, RUPEE });
}());
