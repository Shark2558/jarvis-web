Version v10.0.1 · 7 Dec 2026, 06:27 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 hotfix 1 (v10.0.1): the combined security and code review

Branch `hotfix-v10.0.1-review`, from `2bea7af` (the builder's `hotfix-v10.0.1` head: 15 commits on
`main` @ `880111e`, v10.0.0). One reviewer with a fresh context read `git diff 880111e..HEAD` (58
files) against the hotfix's brief, the R10 seams (`I0-SEAMS.md`), R10's own review
(`REVIEW.md`, its LOWs 13 to 16 above all) and the project's non-negotiables. Security first, then
correctness, then quality. Every finding fixed here had a test written red first; then the one
final check pass (section 3).

**Verdict:** approve after the fix below. No CRITICAL, no HIGH. **1 MEDIUM fixed** (G119 could
delete a readings day that opens with the right key), **1 LOW fixed** with it, and **6 LOW left**
with their reasons, one of them for the owner's decision (the skin audit's wording, ADR-77).

## 1. Findings

| # | Severity | Where (base `2bea7af`) | What | Fix | Test (red first) |
|---|---|---|---|---|---|
| 1 | MEDIUM | `src/jarvis/coach/care/store.py` (`drop_readings`, `whole=True`, from `forget_person`) | **G119 deleted readable days.** Once his own Care record opened, removing a person deleted any readings day that "won't open" whole. In the store's terms that also meant a day that decrypts and authenticates with the right key but holds a reading this version doesn't read: a later release's check after a roll-back, or an older reading after a later, stricter rule (`Reading` forbids extra keys, its use must be one of the five checks Care keeps as readings, its tally must fit). Such a day is readable data, and it held everyone's readings for that day, his own included | A day goes whole only when its seal won't open at all with the proven key (no seal, or it fails authentication: `CareStore._shut`), so nobody can read it. A day that opens but doesn't fit this version stays, as before the hotfix | `tests/test_v10_0_1_review.py::test_a_day_that_opens_but_holds_a_later_check_is_never_deleted_whole` (red: 5 counted, the day deleted) |
| 2 | LOW | the same path | The whole-day delete rebuilt the document's path from the `day` field written in clear beside the seal, so a shut day with that field missing or changed was never deleted (0, silently), and a garbled clear count raised | The day goes by its own document id (`CareStore._drop_day`); its count is read only when it is a whole number | `::test_a_sealed_shut_day_goes_by_its_own_id_whatever_its_day_field_says` (red: the day left in place); `::test_a_day_with_no_seal_at_all_goes_whole_too`, `::test_one_readings_delete_never_deletes_a_shut_day` (guards) |
| 3 | LOW | `forget_person`'s key proof (G119) | The proof shows the live key opens his own Care record as last written, not that it sealed every day. One narrow sequence still deletes data that another key could read: the token key is replaced (JARVIS has no key rotation: every record carries `tk1`), his Care record is first written after that, and then a person is removed; the days sealed under the old key go whole. They matter only if the old key is ever put back | **Left**: R14's backup canary reports a changed key the next morning (`key_changed`), and after a key change nothing else JARVIS sealed opens either (the vault, notes, Care), so restoring the key is the first step; a stronger proof needs a key fingerprint on each day, a format change for a later release | — |
| 4 | LOW (for the owner) | `src/jarvis/coach/care/skin.py` (`_record`) | ADR-77 promised that each skin open, keep and delete names whose skin it was. G121 keeps whose only as the keyed reference inside the entry's hashed arguments, so the console's Activity list shows "skin tracking opened" with no name. Before, it showed "me" or a `cp_` id (an id he couldn't read as a name either). Whose is still provable for "Me" and the people still in Care: the `care` key gives each one's reference, and the entry's argument hash matches only one of them. Nothing in the console does that for him today. The audit stays append-only: only new entries change, the chain verifies (`::test_g121_the_skin_audit_names_nobody_in_clear`), and entries written since 3 Dec still say "skin tracking opened: me" | **Left for his decision**: keep it this way (privacy first), or a later small change where the Activity list shows "Me" or the person's name for these entries, worked out on the server with the `care` key and never stored | — |
| 5 | LOW | the passkey check for `care_open` (R10, not this hotfix) | A pending passkey check stores its binding as a plain SHA-256 of the owner, the purpose and the target, so while a skin open is in flight (it works for 2 minutes; it is deleted when used, or swept once it has expired) "me" could be guessed from it, as the audit's hash could before G121 | **Left**: outside this hotfix; the same shape serves every passkey purpose; a keyed binding is a change to the permissions module for a later release | — |
| 6 | LOW | G121's move | A v1 skin record that won't open can't be moved without being opened, so it keeps whose in its id until Privacy's skin delete or the person's removal deletes it (both still do: `::test_g121_an_old_record_is_swept_and_removed_with_its_person`). Backups taken before the move keep the old layout until they expire | **Left**: never overwriting a record that won't open is the store's rule; no such record is expected | — |
| 7 | LOW | `console-coach-care.js` (`whoLine`), R10 code | Right after adding a person the pane picks them before Care's data has reloaded; read in the code (not reproduced), a check started in that moment would throw, as `whoLine` reads the person's name. So the nebuliser's new ticks line (item 3 of the hotfix) shows only when the pane holds no Care data for "Me" (a person's check stops at the name first); the line is true when it shows, and its screenshots were taken with that state forced | **Left**: a moment's race in R10's pane, outside the screens this hotfix changed; nothing is kept or sent | — |
| 8 | LOW | the visual gate (the builder's note) | The open "Every reading" table (R8's table, unchanged) trips the gate's run-together probe because its cells touch by design, so the new "reading-delete" state is gated on its question box only | **Left**: the screenshots show no run-together text; the probe's rule for tables is the gate's own question | — |

Also left as the builder left it: R10's LOW 15 (the photo way reads the phone's tilt while its
camera is open, not only after a tap; only the level in degrees is used). `ruff format --check`
would reformat 7 files, all `main`'s own and untouched here (CI runs `ruff check`, clean).

**Read and found sound** (no change): G121's move is one Firestore transaction (both reads, then the
merged write and the old record's delete), so a crash leaves either the old record or the new one;
it is idempotent (a second device, or the morning sweep racing the skin door, finds nothing left to
move); the AAD binds the reference and the sealed `who` must give the same reference, so a record
moved to another person's place never opens; a person's removal, Privacy's skin delete, the counts,
the export and the sweep cover old and new records; no log line, field or document id names the
person; the audit's hashed arguments are no longer guessable. G119's own-record proof comes first,
and a wrong key deletes nothing. G120: the side photo is blurred before it is drawn, only the
blurred copy is drawn, the photo is never shown when the blur can't run, and the photo and its copy
go on Confirm, Retake, Back and a change of way; the raw photo is read only by the on-device
measure. The reading's Delete asks first with the check's own question and buttons, and nothing is
sent before yes. Kit 0.4.1: a 0.4.0 kit is reported older, and `-Update` has no version gate, so it
runs from 0.4.0. The docstring, the version pins (every one reads 10.0.1), the guide's live wording and the Book's
rewrites match the code, in plain words, with no private data.

## 2. Contract lines, the guide and the Book

**Contract line:** S2's G119 row (`I0-SEAMS.md` v10.0.6) says a day goes whole only when its seal
won't open, by its own document id. **The guide v10.0.4:** C104's sentence, its edition note and
change-log row. **The Book:** C104's page and the coach module's narration line; every page whose
cited file changed (C87, C104, C108, the coach module, the planned chapter) was read again and
stamped, then the narration.

## 3. The one final check pass

Run once each, after the fixes, never two heavy runs at once (`flock /tmp/jarvis-heavy.lock`),
their outputs kept outside the repository.

| Check | Result |
|---|---|
| Unit suite, whole, Python 3.12 with coverage (`/tmp/venv-12`, `pytest -q --cov=jarvis` as CI runs it; `pytest-xdist` isn't installed, so one process), head `847d2c81` (every fix and restamp; later commits are this file) | **23,984 passed, 0 failed, 183 skipped** (40 min 44 s) |
| Coverage | **95.17 %** of 121,023 statements (5,851 missed); `scripts/coverage_floor.py`: floor 95 %, passes; ECC's target 80 %. `coach/care/store.py` 90 % (89 % at R10's review), `coach/care/skin.py` 100 % |
| `ruff check src tests evals scripts` | clean (ruff 0.17.6) |
| `ruff format --check src tests evals scripts` | every file this hotfix and this review changed is formatted; 7 files would be reformatted, all `main`'s own (the same 7 on `main`) |
| `mypy src` | 1 error, the baseline (`memory/redis_store.py:67`), nothing new (1,198 files) |
| Mock evals (`evals/run_all_mock.py`, `/tmp/venv-b`, Python 3.11) | **69 of 69 suites passed**, every negative control failing its suite as meant; R10's six gated suites pass, skin's door and audit checks included (`skin:door`, 7 checks) |
| Docs | `scripts/check_doc_versions.py`: all 39 documents versioned; `scripts/arch_coverage.py`: OK (74 packages and modules, 199 console modules, 2 Scheduler jobs, 36 outside services, 149 Firestore collections); after the restamp (5 pages, then the coach narration), `pages --check` and `--narration-check`: **197 pages, 28 narrations, 0 problems**; CI's book build (`python -m jarvis.buildbook.gen --check`): two builds byte-identical, 197 pages written; the PR title `v10.0.1 · R10 hotfix 1 — the kit 0.4.1, a reading's Delete asks first, three privacy gaps closed · Mark XXVIII`: OK |
| Browser (`JARVIS_BROWSER_TESTS=1`, `/tmp/venv-c`, Playwright 1.63.0, `-m browser`), head `847d2c81`: R10's three files (`test_r10_care_pane`, the hotfix's only changed browser file, `test_r10_i1_scenes`, `test_r10_i1_smoke`) | **51 passed** (9 min 52 s) |
| `tests/test_r131_i1_ci.py` and the 26 unit files that read `tests/browser` | **1,240 passed** |
| Screens | **300** screenshots outside the repository: the Care pane's visual-gate states, 390 × 844 and 1920 × 1080, Night and Day, and 12 more of the three changed states the gate doesn't save. Looked at: a reading's question sits under its own row with the check's red Delete and Keep it, the row's Delete hidden while it asks; the bed's side photo before and after the taps is the blurred copy with "Faces and personal things are blurred on this screen." beneath; the no-blur message with Retake and the two ways; the nebuliser's ticks line (that state forced, row 7). The console's own components and colours throughout, nothing cut or run together |

## 4. Left for the owner and the Workshop

1. **The skin audit's wording** (row 4): keep "skin tracking opened" with whose only in the hashed
   arguments, or have the Activity list show whose for him, worked out with the `care` key.
2. **The private design document**: its G119, G121 and ADR-77 rows describe R10 as first built;
   they are the Workshop's to update.
3. **Not verified live:** his phone and home are the live proof; the skin move's real Firestore
   transaction (no Care test runs on the emulator); Python 3.11 and the whole browser suite run on
   GitHub.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 7 Dec 2026, 06:27 IST | R10 | First edition: the review of R10 hotfix 1 (v10.0.1): 1 MEDIUM and 1 LOW fixed red first (G119), 6 LOW left with reasons; the guide v10.0.4 and the Book; the one final check pass | 🛠 Mark XXVIII |
