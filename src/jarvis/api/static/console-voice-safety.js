// src/jarvis/api/static/console-voice-safety.js -- R9 I0 seam S16 (docs/plans/r9-kitchen.md v9.0.2, row 400, the
// owner's G58 answer of 1 Dec 2026; frozen: a change needs a contract line in docs/plans/r9-integration/I0-SEAMS.md).
// The ONE way a pane speaks a coach's words through the browser's own voice (no cloud, Rs 0). A line is spoken when
// his Voice switch is on; a SAFETY line is spoken even with Voice off, because he may not be able to read the screen
// (upside down in a handstand; at the stove for R9.1's boil-over). A line is a safety line only when it is in
// SAFETY_LINES, word for word: a caller can't mark any other line as safety, and a use case never reaches this module
// (only the panes import it). The list grows only by a contract line. R9.1 I0 (seam S12, docs/plans/r9-1-kitchen-
// camera.md v9.1.1 4.7; contract line in docs/plans/r9-1-integration/I0-SEAMS.md) adds the boil-over warning and the
// lost-pot line; src/jarvis/coach/home/kitchen_words.py holds the same list in Python (a test keeps them equal).
//   SAFETY_LINES                         the lines spoken even with Voice off
//   isSafety(text) -> bool               the line is in SAFETY_LINES
//   shouldSpeak(text, voiceOn) -> bool   voiceOn, or a safety line (pure: the rule the panes' tests pin)
//   speak(text, {voice}) -> bool         says the line (at most 120 characters) when shouldSpeak; false when not said
// Loaded by the Kitchen pane (console-coach-kitchen.js) and, from R9 builder E's change, the Workout pane
// (console-coach-workout.js), whose own speak() calls this one. It reads no camera, sends nothing, keeps nothing.
// ASCII source.
export const SAFETY_LINES = Object.freeze([
  'Come down now.', // R8.1 handstand: past his hold's limit
  'Come down now. Confirm a wall or a spotter first.', // R8.1 handstand: up with no wall or spotter confirmed
  'I cannot see you. Come down safely.', // R8.1 handstand: lost from view while upside down
  'Your pot may boil over. Check the stove.', // R9.1 row 249 boil-over: spoken and pushed (D7)
  "I can't see the pot now. Please watch it yourself.", // R9.1 row 249: the screen lost the pot's views (D8)
]);
const MAX = 120;

export function isSafety(text) {
  return typeof text === 'string' && SAFETY_LINES.includes(text);
}

export function shouldSpeak(text, voiceOn) {
  return voiceOn === true || isSafety(text);
}

export function speak(text, opts) {
  const line = typeof text === 'string' ? text : String(text);
  const voiceOn = !!(opts && opts.voice === true);
  if (!line || !shouldSpeak(line, voiceOn)) return false;
  const w = typeof window === 'undefined' ? null : window;
  const ss = w && w.speechSynthesis;
  if (!ss || typeof w.SpeechSynthesisUtterance !== 'function') return false;
  try {
    ss.cancel();
    ss.speak(new w.SpeechSynthesisUtterance(line.slice(0, MAX)));
    return true;
  } catch (_) {
    return false;
  }
}
