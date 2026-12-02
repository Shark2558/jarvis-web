---
page: pg_card_c97
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  "evals/r9/basket_jar.py": "163e0e13248ca984"
  "evals/r9/labels.py": "082dcc1bbe2269dd"
  "evals/r9/pantry.py": "6d27cb30fa7de829"
  "src/jarvis/api/static/console-coach-basket.js": "577ee6a9de86cde1"
  "src/jarvis/api/static/console-coach-fridge.js": "15ad68f7452fda23"
  "src/jarvis/api/static/console-coach-jar.js": "9624941aed3ffef7"
  "src/jarvis/api/static/console-coach-label.js": "9d691b01825f4d73"
  "src/jarvis/helpers/kitchen/brief.py": "2a9e1af5cf49441b"
  "src/jarvis/helpers/kitchen/models.py": "2613a5568ffd7516"
  "src/jarvis/helpers/kitchen/part.py": "80ae8597bb460a2d"
  "src/jarvis/helpers/kitchen/receipt_items.py": "af2ebed63e523272"
  "src/jarvis/helpers/kitchen/receipts.py": "d0ecdb07b603b244"
  "src/jarvis/helpers/kitchen/stock.py": "102ec28df6b22776"
  "src/jarvis/helpers/nudges/expiry.py": "eb9de3d4d1f04ec9"
  "src/jarvis/meals/groups.py": "6ceb254f2d420245"
  "src/jarvis/meals/products.py": "fe085efcce98a2d2"
  "tests/test_r9_b_fridge.py": "11cf0fe72d18646b"
  "tests/test_r9_b_label.py": "7ef7a4ae44c6fd35"
  "tests/test_r9_b_receipts.py": "0344fb5dcb446198"
  "tests/test_r9_b_stock.py": "3f0331cff093c910"
  "tests/test_r9_d_coaches.py": "9c814a13a97c1642"
---
## In plain words
This is the kitchen's work with packets, your pantry and your shopping, all looked at on your phone. Point it at a packet's nutrition table and it reads the numbers for you to confirm or correct (`src/jarvis/api/static/console-coach-label.js`). Photograph a fridge shelf and it lists what it read or recognised, for you to tick into your pantry (`src/jarvis/api/static/console-coach-fridge.js`). Each pantry item may carry how much is left and a best-before day, so your morning brief names what is running low and what is near its date (`src/jarvis/helpers/kitchen/stock.py`). A basket photo shows the share of each food group you bought (`src/jarvis/api/static/console-coach-basket.js`), and the jar helper reads a jar's label aloud, or says it can't (`src/jarvis/api/static/console-coach-jar.js`).

## Example (made up)
Meera scans a packet of biscuits: the card shows 480 kcal per 100 g and 96 kcal per serve of 20 g, and she corrects protein from 6.0 to 6.5 before Confirm. She photographs her fridge door: the phone proposes milk, read on the pack with its best-before day, curd, and bananas it saw; she ticks all three and taps Add. On Tuesday she logs a dal cooked from her saved recipe, and her toor dal goes from 1,000 g to 850 g. Next morning her brief names rice as running low and the milk as near its date. In the evening she holds up a jar and hears "The label says: Sambar Powder."

## How it works
The label coach reads the table's rows by name, mends misreadings, decides which column is per weight and which per serve from the header's own words, else from the serving size and the columns' ratio, else marks every row to check, turns kJ into kcal and keeps grams and milligrams apart; with too few rows read it says it can't read the label (`src/jarvis/api/static/console-coach-label.js`). A product you confirm is held to what a printed table can say: per serve must match the per-weight column times the serve, an energy over {{fact:src/jarvis/meals/products.py:KCAL_100_MAX}} kcal in the per-weight column or a gram row over {{fact:src/jarvis/meals/products.py:G_100_MAX}} g there is refused, asking you to check its unit on the pack, and a barcode must hold its check digit (`checked`, `gs1_ok`). `CheckedProductStore` keeps it sealed, found again by its barcode, asking no product database (`src/jarvis/meals/products.py`). The fridge coach proposes what the words on packs name (your pantry, your products and a starter list), barcodes of products you scanned and the few foods the object model knows, each with how it was found; an ingredients list, a price or a weight is never an item, and nothing is ticked for you (`src/jarvis/api/static/console-coach-fridge.js`). `ReceiptItems` offers the item names of your last {{fact:src/jarvis/helpers/kitchen/receipt_items.py:DAYS}} days of grocery mails as unticked proposals, at most {{fact:src/jarvis/helpers/kitchen/receipt_items.py:PROPOSALS_MAX}}, only when receipts are on and your permission rows allow the read, and keeps nothing (`item_lines`). `PantryStock` sets a level or grams and a best-before day per pantry name, takes a cooked recipe's ingredients down by their grams times the portion or one level step, and warns at or below a share of {{fact:src/jarvis/helpers/kitchen/stock.py:LOW_SHARE}} and from {{fact:src/jarvis/helpers/kitchen/stock.py:SOON_DAYS}} days before best-before (`src/jarvis/helpers/kitchen/stock.py`). `StockLine` gives the brief its first kitchen line, at most {{fact:src/jarvis/helpers/kitchen/stock.py:NAMES_IN_LINE}} names a kind (`KitchenBrief`), then R9.1's batter line (`BatterLine`); `ExpiryNudger` sends the optional nudge at most once a day inside its hours, once you switch it on (`src/jarvis/helpers/nudges/expiry.py`). The basket coach maps each item to a food group with the key the server holds in `GroupKey`, asks about an unknown one and lets your ticks win (`src/jarvis/api/static/console-coach-basket.js`). The jar helper says a label's main words on the first clear read, only a look when no label is read, and after a few unclear reads says it can't read it; it never says the wake word and keeps nothing (`src/jarvis/api/static/console-coach-jar.js`).

## What it costs
Nothing: labels, photos and the jar are read on your phone with fixed rules, and the jar speaks in the browser's own voice (`src/jarvis/api/static/console-coach-jar.js`). No product database is asked (`src/jarvis/meals/products.py`). The receipts' items come from the free mail read R11 already makes, within {{fact:src/jarvis/helpers/kitchen/receipt_items.py:BUDGET_S}} seconds a read (`ReceiptItems`).

## When it fails
A label it can't read, from glare, dark, blur or no table, says so and asks you to retake it or type it (`src/jarvis/api/static/console-coach-label.js`). A product that doesn't fit a printed table is refused in the pack's own words, the row, its column and what to check, never a field's key (`ProductRefused`). Words on a shelf have no boxes, so a best-before day goes with the item read just before it, for you to check (`src/jarvis/api/static/console-coach-fridge.js`). With receipts off, a permission row on Ask first or Never, or Google not linked, no receipt items are offered, and every merchant's item format is Unverified until a real receipt arrives (`src/jarvis/helpers/kitchen/receipt_items.py`). Without the token key no stock is kept and no expiry nudge runs (`StockLine`).
