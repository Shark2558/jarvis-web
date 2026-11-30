---
page: pg_card_c90
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "src/jarvis/api/static/console-dock-edit.css": "a36392b0171bd5b8"
  "src/jarvis/api/static/console-dock-edit.js": "3da71d0031f4b3cf"
  "src/jarvis/api/static/console-dock-layout.js": "7f9a91bea0f39aab"
  "src/jarvis/api/static/console-dock.js": "f5738a58b6190dad"
  "tests/browser/test_dock_fit.py": "17bb768fc1ae0d15"
  "tests/browser/test_r8_dock_edit.py": "cf37a84cc5f465ac"
  "tests/test_r8_i_dock.py": "78c69cf9e8f5bf43"
---
## In plain words
The bar of the console is yours to arrange. You move any item to where you want it, take the ones you rarely use off the bar into More and put them back later, or hide the bar altogether. Chat always stays, because it is how you talk to JARVIS. The layout is kept in this browser only, so your laptop and your phone each keep their own bar, and nothing about it goes to JARVIS's server. Until you change something, the bar is exactly the one JARVIS ships.

## Example (made up)
On your laptop you right-click the bar and choose Edit the bar. You drag Camera next to Brief, and the line under the toolbar says "Camera is 3rd now, between Brief and Approvals." You press the × on Media: "Media is off the bar: it waits in More, with Put back." You press Done. A week later you open More, press Put back beside Media, and it returns to the place it shipped in. Your phone's bar never changed.

## How it works
The ways in add no new button to the bar: a right-click on the bar, a long-press on a touch screen, Ctrl with Shift and the full-stop key, or the line "The bar" in the Appearance menu (`src/jarvis/api/static/console-dock-edit.js`).
On a laptop the bar is edited where it is: drag an item, or click it for Move left, Move right and Move to More, with Shift and the arrow keys for the same moves and Delete to take an item off; the toolbar holds Hide the bar, Reset to default with an Undo, and Done (`src/jarvis/api/static/console-dock-edit.js`).
On a phone the same editor opens as a list in a sheet, the top of the list being the left of the bar (`src/jarvis/api/static/console-dock-edit.js`).
A line under the toolbar says each change in plain words, such as where an item now sits and which items moved into More for lack of room (`src/jarvis/api/static/console-dock-edit.js`).
The layout is three things: the order of the items on the bar, the items in More, and whether the bar is hidden (`src/jarvis/api/static/console-dock-layout.js`).
That model drops an item the console no longer has, puts a tab from a later release at the end of the bar so nothing is lost, and keeps Chat on the bar whatever the saved layout says (`src/jarvis/api/static/console-dock-layout.js`).
A saved layout it can't read gives the shipped bar (`src/jarvis/api/static/console-dock-layout.js`).
Only the editor reads and writes the layout, in this browser's own storage, and a bar that matches the shipped one is never written at all (`src/jarvis/api/static/console-dock-edit.js`).
`src/jarvis/api/static/console-dock.js` only draws what the editor hands it: your order, More with your removed items and Put back beside each, and a hidden bar with a slim handle that a click, or Ctrl with the full-stop key, brings back.
Its looks come from `src/jarvis/api/static/console-dock-edit.css`, loaded only once you edit or have a saved layout.
`tests/test_r8_i_dock.py` and `tests/browser/test_r8_dock_edit.py` check the rules, including that the untouched bar stays the shipped one, and `tests/browser/test_dock_fit.py` checks it still fits every screen.

## What it costs
Nothing: no rupees and no AI. The editor asks the server nothing, and the layout lives in your browser's own storage (`src/jarvis/api/static/console-dock-edit.js`).

## When it fails
A layout this browser can't read gives the shipped bar, and the unreadable copy is cleared (`src/jarvis/api/static/console-dock-edit.js`). If the browser won't keep the change, the editor says so in plain words, and the shipped bar comes back next time (`src/jarvis/api/static/console-dock-edit.js`). Chat can't be taken off: its × is dimmed and says why (`src/jarvis/api/static/console-dock-edit.js`). Each device keeps its own layout, so a new device starts with the shipped bar (`src/jarvis/api/static/console-dock-layout.js`).
