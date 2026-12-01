// tests/fixtures/r9/pantry_b.mjs -- R9 builder B, row 175 (docs/plans/r9-kitchen.md 2.1, 4.5, section 8): made-up fridge
// and shelf photos as the tasks would report them (objects: COCO's few foods and containers; text: the words on the
// packs, one OCR line each, an ingredients list among them; code: barcodes), with what each holds that those tasks CAN
// find (findable), what they can't or mustn't name (beyond: an ingredient on a pack's list, an unlabelled bottle, a
// fruit seen below the score), what his pantry already has (already) and the best-before days printed (dated).
// Regional words across India's cuisines (north, south incl. Kerala, east incl. Odisha and Bengal, west); never a real
// person's kitchen or a real product. ASCII only.
//   cases() -> [{id, results, setup: {pantry, products, receipts}, findable: [name], beyond: [name], already: [name],
//               dated: {name: 'YYYY-MM-DD'}}]
import { code, objects, text } from './results.mjs';
import { ean } from './labels_b.mjs';

const BUTTER = ean('890765432101');
const lines = (...l) => l.join('\n');
const setup = (o) => Object.assign({ pantry: [], products: [], receipts: [] }, o || {});

const SCENES = [
  { id: 'shelf', results: [
    text(lines('AMUL TAAZA', 'Toned Milk 500 ml', 'Best before 03/12/26', 'TOOR DAL 1 kg', 'Premium Unpolished',
      'Sona Masoori RICE 5 kg', 'Fresh ONIONS')),
    objects([['banana', 0.82], ['banana', 0.77], ['bottle', 0.71], ['refrigerator', 0.6]]), code(BUTTER)],
  setup: setup({ pantry: ['Rice', 'Onions'], products: [{ barcode: BUTTER, name: 'Butter 100 g' }] }),
  findable: ['Milk', 'Toor dal', 'Butter 100 g', 'Bananas'], beyond: ['Bottle', 'Refrigerator'],
  already: ['Rice', 'Onions'], dated: { Milk: '2026-12-03' } },
  { id: 'ingredients-list', results: [text(lines('YUMMY Masala Noodles', 'INGREDIENTS: Wheat flour, palm oil, salt, sugar,',
    'spices and condiments, onion powder', 'Net Wt 280 g   MRP Rs 56', 'Use by 15 Jan 2027'))],
  setup: setup(), findable: ['Noodles'], beyond: ['Wheat flour', 'Oil', 'Salt', 'Sugar', 'Onion'], already: [],
  dated: { Noodles: '2027-01-15' } },
  { id: 'fruit-bowl', results: [objects([['banana', 0.9], ['apple', 0.7], ['orange', 0.4], ['carrot', 0.6],
    ['broccoli', 0.55], ['person', 0.9], ['bowl', 0.8]])],
  setup: setup(), findable: ['Bananas', 'Apples', 'Carrots', 'Broccoli'], beyond: ['Oranges', 'Person', 'Bowl'],
  already: [], dated: {} },
  { id: 'glare', results: [text('', 0), objects([['bottle', 0.8], ['bottle', 0.7], ['cup', 0.6]])], setup: setup(),
    findable: [], beyond: ['Bottle', 'Cup'], already: [], dated: {} },
  { id: 'receipts', results: [objects([])], setup: setup({ pantry: ['Rice'], receipts: ['Toor Dal', 'Coconut oil', 'Rice'] }),
    findable: ['Toor Dal', 'Coconut oil'], beyond: [], already: ['Rice'], dated: {} },
  { id: 'his-names', results: [text(lines('Fresh DAHI 400 g', 'Farm TOMATOES 1 kg', 'Kolam rice'))],
    setup: setup({ pantry: ['curd', 'Tomatoes', 'Kolam rice'] }), findable: [], beyond: [],
    already: ['curd', 'Tomatoes', 'Kolam rice'], dated: {} },
  { id: 'barcodes', results: [code(ean('890111222333')), code('8901234567891')],
    setup: setup({ products: [{ barcode: BUTTER, name: 'Butter 100 g' }] }), findable: [], beyond: ['Butter 100 g'],
    already: [], dated: {}, unknownCodes: 1 },
  { id: 'regional', results: [text(lines('Kerala MATTA RICE', 'Puttu Podi 1 kg', 'Pure COCONUT OIL 1 L', 'Kachi Ghani',
    'MUSTARD OIL', 'PANCH PHORON 100 g', 'Poppy Seeds (Posto)', 'Besan 500 g', 'Kokum'))],
  setup: setup(), findable: ['Matta rice', 'Puttu podi', 'Coconut oil', 'Mustard oil', 'Panch phoron', 'Poppy seeds',
    'Besan', 'Kokum'], beyond: ['Oil', 'Rice'], already: [], dated: {} },
  { id: 'north-west', results: [text(lines('RAJMA Chitra 500 g', 'Bajra Flour', 'Organic JAGGERY powder',
    'Sabudana 250 g', 'Best before 3 months from packing'))],
  setup: setup(), findable: ['Rajma', 'Bajra flour', 'Jaggery', 'Sabudana'], beyond: [], already: [], dated: {} },
  { id: 'plurals', results: [text(lines('GREEN PEAS frozen', 'Potatoes 2 kg', 'Farm Eggs 6 pcs', 'Exp 06/2027'))],
    setup: setup(), findable: ['Green peas', 'Potatoes', 'Eggs'], beyond: [], already: [], dated: { Eggs: '2027-06-30' } },
];

export function cases() {
  return SCENES.map((s) => Object.assign({ unknownCodes: 0 }, s));
}
