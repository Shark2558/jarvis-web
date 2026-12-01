// src/jarvis/api/static/console-coach-plate.js -- R9 builder A, row 245 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.4, D9; ADR-65, ADR-67): the balanced-plate composition coach. Use case `plate`: the tasks measure (its `bands`
// mode: the plate's colour shares) and quality, one photo on his tap after he confirmed his dishes (the Kitchen pane:
// JarvisVision.still(['measure', 'quality'], photo, {uses: ['plate'], setup: {mode: 'bands', box, dishes, ...}})).
// What it does: each confirmed dish's food groups come from the starter list (STARTERS, the plate table's groups; a
// name like "Rice, dal and cabbage thoran" is read as its parts) or from his own answer (setup.groups); a dish with
// neither is not guessed: it is listed and asked. The photo's colour bands are shared out among the dishes whose
// usual colours they are (by portion where two dishes share a colour), so the split follows what the photo shows;
// with no colour of his dishes in it (or no measure at all) the split follows his dishes and portions. The five
// groups are compared with ICMR-NIN's "My Plate for the Day" (GUIDE, its source named on the card), as a picture of
// his plate, never advice. His drag always wins (setup.edits): the groups he set keep his numbers and the others move
// so the five add up to 100.
// Its setup (plain data on every Result, r.setup):
//   mode 'bands', box {x, y, w, h}     for the measure task (its region of the photo: his plate)
//   dishes  [{name, portion}]          his CONFIRMED dishes (portion 0.25..4, 1 when not given)
//   groups  {name: {group: share}}     his answers for dishes not on the starter list
//   edits   {group: per cent}          his drag on the card's sliders
//   saved   true                       his Save tap: only then is a tally kept
// Its view widgets: tip {text} (a dish to ask about) or line {text} (the comparison); bar {n, word, group, guide}
// for each of the five groups; line {text} (the source; "a picture of your plate"). Its tally: PlateTally
// (jarvis.coach.usecases), ONLY after Save. A use case, held to the guard (tests/r7_jsguard.py): Results in, a view
// and a tally out; it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). ASCII only.
const GROUPS = Object.freeze(['veg_fruit', 'cereals', 'pulses_meat', 'milk_curd', 'fats']);
const LABELS = Object.freeze({ veg_fruit: 'Vegetables and fruit', cereals: 'Cereals and millets',
  pulses_meat: 'Pulses, egg, meat, fish', milk_curd: 'Milk and curd', fats: 'Nuts, seeds, fats, oils' });
const SAID = Object.freeze({ veg_fruit: 'vegetables and fruit', cereals: 'cereals and millets',
  pulses_meat: 'pulses, egg, meat and fish', milk_curd: 'milk and curd', fats: 'nuts, seeds, fats and oils' });
const APART = 10; // points from the guide's share before the card says "more" or "less"
const COLOUR_MIN = 0.15; // the photo's share his dishes' colours must reach before the colours are used
const DISHES_MAX = 12;
const SERVING_G = 150; // a dish he named the groups of: a serving's raw grams, for sharing out by portion
const PORTION_MIN = 0.25, PORTION_MAX = 4;
const WORDS = Object.freeze([
  'Compared with "My Plate for the Day" (ICMR-National Institute of Nutrition, Dietary Guidelines for Indians, 2024).',
  'A picture of your plate, never medical advice.',
  "Close to the guide's day.",
  "than the guide's day.",
  'Shares of your plate as its colours show them, about. The guide counts a whole day by raw weight: a direction for the day, not a rule for one plate.',
  'Shares from your dishes and portions, about: the photo did not show their colours. The guide counts a whole day by raw weight.',
  'Which food group is it? Tell JARVIS once and the plate counts it:',
  'Confirm your dishes first: the plate is read from them.',
  'more',
  'less',
]);
const [SOURCE, NOT_MEDICAL, CLOSE, THAN, BY_COLOUR, BY_PORTION, ASK, FIRST, MORE, LESS] = WORDS;
// ICMR-NIN's "My Plate for the Day" (2,000 kcal), whole per cents of a day's raw weight (jarvis.meals.data.plate_table)
const GUIDE = Object.freeze(/*GUIDE-BEGIN*/{"veg_fruit":42,"cereals":21,"pulses_meat":7,"milk_curd":25,"fats":5}/*GUIDE-END*/);
// The starter list (jarvis.meals.data.starter_dishes.json): k its name and aliases (lower case), g its groups, b its
// usual colour bands, w its raw grams a serving (tests/test_r9_a_meals.py keeps them equal)
const STARTERS = Object.freeze(/*STARTERS-BEGIN*/[
  {"k":["rice","steamed rice","white rice","plain rice","chawal","choru","annam","bhaat","bhata"],"g":{"cereals":1.0},"b":["white"],"w":75},
  {"k":["chapati","roti","phulka","chapathi"],"g":{"cereals":0.95,"fats":0.05},"b":["cream","brown"],"w":74},
  {"k":["paratha","plain paratha","parantha"],"g":{"cereals":0.86,"fats":0.14},"b":["brown","cream"],"w":70},
  {"k":["aloo paratha","potato paratha"],"g":{"veg_fruit":0.51,"cereals":0.42,"fats":0.07},"b":["brown","cream"],"w":143},
  {"k":["puri","poori","luchi"],"g":{"cereals":0.81,"fats":0.19},"b":["brown","yellow"],"w":62},
  {"k":["naan","butter naan"],"g":{"cereals":0.84,"milk_curd":0.1,"fats":0.06},"b":["cream","brown"],"w":96},
  {"k":["parotta","porotta","malabar parotta","kerala parotta"],"g":{"cereals":0.88,"fats":0.12},"b":["cream","brown"],"w":80},
  {"k":["jeera rice","cumin rice"],"g":{"cereals":0.94,"fats":0.06},"b":["white"],"w":82},
  {"k":["curd rice","thayir sadam","mosaranna","daddojanam"],"g":{"veg_fruit":0.01,"cereals":0.36,"milk_curd":0.61,"fats":0.02},"b":["white"],"w":166},
  {"k":["lemon rice","chitranna","pulihora"],"g":{"veg_fruit":0.11,"cereals":0.73,"fats":0.16},"b":["yellow"],"w":97},
  {"k":["vegetable pulao","pulao","pulav","veg pulao"],"g":{"veg_fruit":0.5,"cereals":0.47,"fats":0.03},"b":["white","cream"],"w":150},
  {"k":["vegetable biryani","veg biryani"],"g":{"veg_fruit":0.52,"cereals":0.35,"milk_curd":0.09,"fats":0.04},"b":["yellow","orange"],"w":213},
  {"k":["chicken biryani","biryani","biriyani"],"g":{"veg_fruit":0.22,"cereals":0.27,"pulses_meat":0.36,"milk_curd":0.11,"fats":0.04},"b":["yellow","orange","brown"],"w":275},
  {"k":["khichdi","khichuri","khechudi","kichadi"],"g":{"cereals":0.63,"pulses_meat":0.31,"fats":0.06},"b":["yellow"],"w":82},
  {"k":["pakhala","pakhala bhata","panta bhat","pazhankanji"],"g":{"veg_fruit":0.02,"cereals":0.59,"milk_curd":0.39},"b":["white"],"w":128},
  {"k":["idli","idly","iddli"],"g":{"cereals":0.75,"pulses_meat":0.25},"b":["white"],"w":80},
  {"k":["dosa","plain dosa","dosai"],"g":{"cereals":0.7,"pulses_meat":0.23,"fats":0.07},"b":["cream","brown"],"w":86},
  {"k":["masala dosa","masala dosai"],"g":{"veg_fruit":0.53,"cereals":0.32,"pulses_meat":0.11,"fats":0.04},"b":["brown","yellow"],"w":190},
  {"k":["uttapam","uthappam","oothappam"],"g":{"veg_fruit":0.29,"cereals":0.49,"pulses_meat":0.17,"fats":0.05},"b":["cream"],"w":121},
  {"k":["upma","rava upma","uppumavu","uppittu"],"g":{"veg_fruit":0.28,"cereals":0.61,"pulses_meat":0.04,"fats":0.07},"b":["cream","white"],"w":83},
  {"k":["poha","kanda poha","aval","chuda"],"g":{"veg_fruit":0.38,"cereals":0.48,"fats":0.14},"b":["yellow"],"w":106},
  {"k":["puttu","steam cake"],"g":{"cereals":0.75,"fats":0.25},"b":["white"],"w":80},
  {"k":["appam","palappam","vellayappam"],"g":{"cereals":0.75,"fats":0.25},"b":["white","cream"],"w":85},
  {"k":["idiyappam","string hoppers","nool puttu","sevai"],"g":{"cereals":0.86,"fats":0.14},"b":["white"],"w":70},
  {"k":["ven pongal","pongal","khara pongal"],"g":{"cereals":0.6,"pulses_meat":0.24,"fats":0.16},"b":["cream","white"],"w":85},
  {"k":["ragi mudde","ragi ball","ragi kali"],"g":{"cereals":1.0},"b":["brown","dark"],"w":70},
  {"k":["bhakri","jowar bhakri","jowar roti","jolada rotti","bajra roti"],"g":{"cereals":0.95,"fats":0.05},"b":["cream","brown"],"w":63},
  {"k":["thepla","methi thepla"],"g":{"cereals":0.77,"milk_curd":0.15,"fats":0.08},"b":["cream","brown"],"w":67},
  {"k":["dal","dal fry","toor dal","arhar dal","paruppu","pappu","daal"],"g":{"veg_fruit":0.51,"pulses_meat":0.43,"fats":0.06},"b":["yellow"],"w":71},
  {"k":["dal tadka","tadka dal","dal tarka"],"g":{"veg_fruit":0.48,"pulses_meat":0.43,"fats":0.09},"b":["yellow","orange"],"w":70},
  {"k":["moong dal","pesarapappu","mung dal","muger dal"],"g":{"veg_fruit":0.42,"pulses_meat":0.51,"fats":0.07},"b":["yellow"],"w":59},
  {"k":["masoor dal","musur dal","red lentil dal"],"g":{"veg_fruit":0.42,"pulses_meat":0.51,"fats":0.07},"b":["yellow","orange"],"w":59},
  {"k":["sambar","sambhar","sambaar","kuzhambu"],"g":{"veg_fruit":0.77,"pulses_meat":0.2,"fats":0.03},"b":["orange","brown"],"w":124},
  {"k":["rasam","saaru","chaaru"],"g":{"veg_fruit":0.78,"pulses_meat":0.18,"fats":0.04},"b":["red","orange"],"w":59},
  {"k":["dalma","dalama"],"g":{"veg_fruit":0.7,"pulses_meat":0.26,"fats":0.04},"b":["yellow"],"w":115},
  {"k":["cholar dal","chholar dal","chana dal"],"g":{"veg_fruit":0.07,"pulses_meat":0.65,"fats":0.28},"b":["yellow"],"w":49},
  {"k":["rajma","rajma masala","kidney beans curry"],"g":{"veg_fruit":0.61,"pulses_meat":0.34,"fats":0.05},"b":["red","brown"],"w":117},
  {"k":["chole","chana masala","chhole","chickpea curry"],"g":{"veg_fruit":0.54,"pulses_meat":0.4,"fats":0.06},"b":["brown","orange"],"w":101},
  {"k":["kadala curry","kadala","black chana curry"],"g":{"veg_fruit":0.33,"pulses_meat":0.44,"fats":0.23},"b":["brown"],"w":91},
  {"k":["kadhi","kadhi chawal","gujarati kadhi"],"g":{"pulses_meat":0.13,"milk_curd":0.84,"fats":0.03},"b":["yellow"],"w":119},
  {"k":["misal pav","misal","usal"],"g":{"veg_fruit":0.24,"cereals":0.35,"pulses_meat":0.36,"fats":0.05},"b":["orange","red"],"w":168},
  {"k":["dhokla","khaman"],"g":{"pulses_meat":0.93,"fats":0.07},"b":["yellow"],"w":59},
  {"k":["medu vada","vada","uzhunnu vada","vadai","garelu"],"g":{"veg_fruit":0.09,"pulses_meat":0.73,"fats":0.18},"b":["brown"],"w":55},
  {"k":["avial","aviyal"],"g":{"veg_fruit":0.7,"milk_curd":0.12,"fats":0.18},"b":["cream","yellow"],"w":165},
  {"k":["thoran","cabbage thoran","beans thoran","poriyal","palya"],"g":{"veg_fruit":0.81,"fats":0.19},"b":["light_green","yellow_green"],"w":100},
  {"k":["olan"],"g":{"veg_fruit":0.51,"pulses_meat":0.13,"fats":0.36},"b":["cream","white"],"w":118},
  {"k":["erissery","erisseri"],"g":{"veg_fruit":0.58,"pulses_meat":0.19,"fats":0.23},"b":["orange","yellow"],"w":104},
  {"k":["moru curry","pulissery","mor kuzhambu","majjige huli"],"g":{"milk_curd":0.84,"fats":0.16},"b":["yellow"],"w":120},
  {"k":["vegetable stew","ishtu","stew"],"g":{"veg_fruit":0.64,"fats":0.36},"b":["white","cream"],"w":179},
  {"k":["palak paneer","saag paneer","spinach paneer"],"g":{"veg_fruit":0.66,"milk_curd":0.26,"fats":0.08},"b":["green"],"w":195},
  {"k":["paneer butter masala","paneer makhani","paneer masala","shahi paneer"],"g":{"veg_fruit":0.35,"milk_curd":0.46,"fats":0.19},"b":["orange"],"w":173},
  {"k":["aloo gobi","gobi aloo","cauliflower potato"],"g":{"veg_fruit":0.97,"fats":0.03},"b":["yellow"],"w":187},
  {"k":["aloo sabzi","potato curry","aloo bhaji","batata bhaji","alu tarkari"],"g":{"veg_fruit":0.96,"fats":0.04},"b":["yellow"],"w":161},
  {"k":["bhindi masala","bhindi","okra fry","vendakka","bhendi"],"g":{"veg_fruit":0.94,"fats":0.06},"b":["green","yellow_green"],"w":127},
  {"k":["baingan bharta","begun bharta","baigana bharta"],"g":{"veg_fruit":0.96,"fats":0.04},"b":["brown"],"w":166},
  {"k":["mixed vegetables","mixed veg","mix veg","sabzi"],"g":{"veg_fruit":0.96,"fats":0.04},"b":["orange","yellow"],"w":166},
  {"k":["saga bhaja","saag bhaja","greens stir-fry","cheera thoran"],"g":{"veg_fruit":0.95,"fats":0.05},"b":["green"],"w":109},
  {"k":["santula"],"g":{"veg_fruit":0.98,"fats":0.02},"b":["cream","yellow"],"w":133},
  {"k":["aloo posto","alu posto","aloo poshto"],"g":{"veg_fruit":0.85,"fats":0.15},"b":["cream","white"],"w":141},
  {"k":["shukto","sukto"],"g":{"veg_fruit":0.78,"milk_curd":0.19,"fats":0.03},"b":["cream"],"w":154},
  {"k":["pav bhaji","bhaji pav"],"g":{"veg_fruit":0.72,"cereals":0.23,"fats":0.05},"b":["orange","red"],"w":257},
  {"k":["egg curry","mutta curry","anda curry","dimer jhol","anda tarkari"],"g":{"veg_fruit":0.43,"pulses_meat":0.53,"fats":0.04},"b":["orange"],"w":188},
  {"k":["omelette","egg omelette","omlet"],"g":{"veg_fruit":0.15,"pulses_meat":0.81,"fats":0.04},"b":["yellow"],"w":123},
  {"k":["chicken curry","chicken masala","kozhi curry","murgh curry","chicken kosha"],"g":{"veg_fruit":0.41,"pulses_meat":0.55,"fats":0.04},"b":["orange","brown"],"w":216},
  {"k":["mutton curry","mutton kosha","lamb curry","gosht"],"g":{"veg_fruit":0.21,"pulses_meat":0.63,"milk_curd":0.11,"fats":0.05},"b":["brown"],"w":190},
  {"k":["fish curry","meen curry","machher jhol","machha jhola","fish masala"],"g":{"veg_fruit":0.25,"pulses_meat":0.62,"fats":0.13},"b":["red","orange"],"w":161},
  {"k":["fish fry","meen varuthathu","machha bhaja","macher bhaja","tawa fish"],"g":{"pulses_meat":0.93,"fats":0.07},"b":["brown","red"],"w":111},
  {"k":["prawn curry","chemmeen curry","chingri malai curry","prawn masala"],"g":{"veg_fruit":0.11,"pulses_meat":0.57,"fats":0.32},"b":["orange"],"w":176},
  {"k":["curd","dahi","yogurt","thayir","doi","mosaru"],"g":{"milk_curd":1.0},"b":["white"],"w":100},
  {"k":["raita","cucumber raita","pachadi"],"g":{"veg_fruit":0.29,"milk_curd":0.71},"b":["white"],"w":140},
  {"k":["buttermilk","chaas","moru","sambharam","majjiga","ghol"],"g":{"milk_curd":1.0},"b":["white"],"w":200},
  {"k":["green salad","salad","kachumber"],"g":{"veg_fruit":1.0},"b":["green","red"],"w":145},
  {"k":["banana","kela","pazham","kadali"],"g":{"veg_fruit":1.0},"b":["yellow"],"w":100},
  {"k":["fruit bowl","fruit salad","mixed fruit","fruits"],"g":{"veg_fruit":1.0},"b":["orange","red","yellow"],"w":160},
  {"k":["samosa","singara"],"g":{"veg_fruit":0.59,"cereals":0.29,"fats":0.12},"b":["brown","cream"],"w":102},
  {"k":["pakora","pakoda","bhajji","bajji","bhaji"],"g":{"veg_fruit":0.5,"pulses_meat":0.38,"fats":0.12},"b":["brown","orange"],"w":80},
  {"k":["papad","pappadam","papadum","appalam"],"g":{"pulses_meat":0.77,"fats":0.23},"b":["cream","yellow"],"w":13},
  {"k":["payasam","kheer","paayasam","payesh","kheeri"],"g":{"veg_fruit":0.02,"cereals":0.09,"milk_curd":0.85,"fats":0.04},"b":["cream","white"],"w":191},
  {"k":["tea with milk","tea","chai","chaya"],"g":{"milk_curd":1.0},"b":["brown","cream"],"w":70},
  {"k":["filter coffee","coffee","kaapi"],"g":{"milk_curd":1.0},"b":["brown"],"w":112}
]/*STARTERS-END*/);
const PARTS = /\s*(?:,|&|\+|\band\b|\bwith\b)\s*/i;

const key = (s) => String(s).split(/\s+/).filter(Boolean).join(' ').toLowerCase();
const find = (name) => STARTERS.find((d) => d.k.includes(key(name))) || null;
const atOf = (r) => (Number.isInteger(r && r.at) ? r.at : 0);
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const of = (o, k) => { const hit = Object.entries(o && typeof o === 'object' ? o : {}).find((e) => e.at(0) === k); return hit ? hit.at(1) : undefined; };
const num = (o, k) => { const v = Number(of(o, k)); return Number.isFinite(v) ? v : 0; };

function groupsOk(g) { // his answer for a dish: shares of the five groups, at least one above 0
  const got = GROUPS.map((k) => [k, Math.max(0, num(g, k))]).filter((e) => e.at(1) > 0);
  const sum = got.reduce((a, e) => a + e.at(1), 0);
  return sum ? Object.fromEntries(got.map(([k, v]) => [k, v / sum])) : null;
}
/** A confirmed dish as parts with groups, colours and raw grams; null when JARVIS doesn't know it (it asks). */
function partsOf(name, given) {
  const his = groupsOk(of(given, name));
  if (his) return [{ g: his, b: [], w: SERVING_G }];
  const whole = find(name);
  if (whole) return [{ g: whole.g, b: whole.b, w: whole.w }];
  const bits = String(name).split(PARTS).filter(Boolean);
  const found = bits.map(find);
  return bits.length > 1 && found.every(Boolean) ? found.map((d) => ({ g: d.g, b: d.b, w: d.w })) : null;
}
function dishesOf(setup) {
  const raw = setup && Array.isArray(setup.dishes) ? setup.dishes.slice(0, DISHES_MAX) : [];
  return raw.filter((d) => d && typeof d.name === 'string' && d.name.trim()).map((d) => {
    const p = Number(d.portion);
    return { name: d.name.trim().slice(0, 60), portion: Number.isFinite(p) ? clamp(p, PORTION_MIN, PORTION_MAX) : 1 };
  });
}
function bandsOf(r) { // the measure task's colour shares: Map band -> share
  if (!r || r.task !== 'measure' || !r.ok || !Array.isArray(r.data.shares)) return null;
  return new Map(r.data.shares.filter((x) => x && typeof x.band === 'string' && Number.isFinite(x.share))
    .map((x) => [x.band, x.share]));
}

/** Each part's share of the plate: the colours it claims (shared by mass among the parts claiming the same colour);
 *  a part whose colour isn't seen keeps its share of the mass; by mass alone when his dishes' colours are too few. */
function sharesOf(parts, bands) {
  const total = parts.reduce((a, p) => a + p.mass, 0), byMass = parts.map((p) => p.mass / total);
  if (!bands) return { shares: byMass, colour: false };
  const claim = new Map([...bands.keys()].map((band) => [band,
    parts.filter((p) => p.b.includes(band)).reduce((a, p) => a + p.mass, 0)]));
  const area = parts.map((p) => [...bands.entries()]
    .reduce((a, [band, share]) => a + (p.b.includes(band) ? share * p.mass / claim.get(band) : 0), 0));
  const seen = area.reduce((a, b) => a + b, 0);
  if (seen < COLOUR_MIN) return { shares: byMass, colour: false };
  const unseen = byMass.reduce((a, m, i) => a + (area.at(i) > 0 ? 0 : m), 0);
  return { shares: area.map((x, i) => (x > 0 ? (x / seen) * (1 - unseen) : byMass.at(i))), colour: true };
}
function wholes(fr) { // Map group -> fraction  ->  {group: whole per cent}, adding up to 100 (largest remainder)
  const raw = GROUPS.map((g) => (fr.get(g) || 0) * 100), floors = raw.map(Math.floor);
  const short = 100 - floors.reduce((a, b) => a + b, 0);
  const order = raw.map((v, i) => [v - Math.floor(v), i]).sort((a, b) => b.at(0) - a.at(0) || a.at(1) - b.at(1));
  const plus = (i) => { const rank = order.findIndex((o) => o.at(1) === i); return rank < short ? 1 : 0; };
  return Object.fromEntries(GROUPS.map((g, i) => [g, floors.at(i) + plus(i)]));
}
function split(s) { // {pct, colour, unlisted} or null when no confirmed dish is known
  const parts = [], unlisted = [];
  s.dishes.forEach((d) => {
    const ps = partsOf(d.name, s.given);
    if (!ps) { unlisted.push(d.name); return; }
    ps.forEach((p) => parts.push({ g: p.g, b: p.b, mass: d.portion * p.w })); // raw grams of his portion
  });
  if (!parts.length) return null;
  const { shares, colour } = sharesOf(parts, s.bands);
  const fr = new Map(GROUPS.map((g) => [g, parts.reduce((a, p, i) => a + shares.at(i) * num(p.g, g), 0)]));
  return { pct: wholes(fr), colour, unlisted };
}
/** His drag wins: the groups he set keep his numbers (scaled down only past 100) and the others share the rest in
 *  their own proportions. */
function rebalance(pct, edits) {
  const mine = new Map(GROUPS.filter((g) => Number.isFinite(Number(of(edits, g))) && of(edits, g) !== null)
    .map((g) => [g, clamp(num(edits, g), 0, 100)]));
  if (!mine.size) return null;
  const fixed = [...mine.values()].reduce((a, b) => a + b, 0);
  const rest = GROUPS.filter((g) => !mine.has(g)), left = Math.max(0, 100 - fixed);
  const them = rest.reduce((a, g) => a + num(pct, g), 0);
  return wholes(new Map(GROUPS.map((g) => [g, mine.has(g)
    ? (fixed > 100 ? mine.get(g) / fixed * 100 : mine.get(g)) / 100
    : (them ? num(pct, g) / them : 1 / rest.length) * left / 100])));
}
function compare(pct) { // "More cereals and millets, less vegetables and fruit, and less milk and curd than the guide's day."
  const gap = (g) => num(pct, g) - num(GUIDE, g);
  const by = (sign, word) => GROUPS.filter((g) => sign * gap(g) >= APART)
    .sort((a, b) => Math.abs(gap(b)) - Math.abs(gap(a))).map((g) => word + ' ' + of(SAID, g));
  const said = [...by(1, MORE), ...by(-1, LESS)];
  if (!said.length) return CLOSE;
  const list = said.length < 3 ? said.join(', and ') : said.slice(0, -1).join(', ') + ', and ' + said.at(-1);
  return list.charAt(0).toUpperCase() + list.slice(1) + ' ' + THAN;
}

function onResult(r, state) {
  const at = atOf(r), setup = (r && r.setup) || {};
  const s = Object.assign({ began: at, at, bands: null, dishes: [], given: {}, edits: null, saved: false }, state || {},
    { at: Math.max((state && state.at) || 0, at) });
  if (!s.began) s.began = at;
  const bands = bandsOf(r);
  if (bands) s.bands = bands;
  const dishes = dishesOf(setup);
  if (dishes.length) s.dishes = dishes;
  if (setup.groups && typeof setup.groups === 'object') s.given = setup.groups;
  if (setup.edits && typeof setup.edits === 'object') s.edits = setup.edits;
  if (setup.saved === true) s.saved = true;
  return s;
}

function summary(s) {
  const got = s && s.dishes.length ? split(s) : null;
  if (!got) {
    const ask = s && s.dishes.length ? [{ kind: 'tip', text: ASK + ' ' + s.dishes.map((d) => d.name).join(', ') }] : [];
    return { view: ask.length ? ask : [{ kind: 'tip', text: FIRST }], tally: null };
  }
  const edited = rebalance(got.pct, s.edits), pct = edited || got.pct;
  const head = got.unlisted.length ? { kind: 'tip', text: ASK + ' ' + got.unlisted.join(', ') } : { kind: 'line', text: compare(pct) };
  const bars = GROUPS.map((g) => ({ kind: 'bar', n: num(pct, g), word: of(LABELS, g), group: g, guide: num(GUIDE, g) }));
  const view = [head, ...bars, { kind: 'line', text: SOURCE }, { kind: 'line', text: (got.colour ? BY_COLOUR : BY_PORTION) + ' ' + NOT_MEDICAL }];
  const tally = s.saved && s.began ? Object.assign({ started_at: s.began, ended_at: Math.max(s.began, s.at) }, pct,
    { edited: !!edited, unlisted: got.unlisted.length }) : null;
  return { view, tally };
}

JarvisVision.use({ id: 'plate', tasks: ['measure', 'quality'], onResult, summary });
