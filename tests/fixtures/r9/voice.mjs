// tests/fixtures/r9/voice.mjs -- R9 I0 seam S16's harness (row 400, G58): console-voice-safety.js's speak() with a
// fake browser voice. Synthetic lines only. ASCII only.
//   spoken(lines, voiceOn) -> {said: [text], answers: [bool]}   what the fake speechSynthesis was handed
export async function spoken(lines, voiceOn) {
  const said = [];
  globalThis.window = { speechSynthesis: { cancel() {}, speak(u) { said.push(u.text); } },
    SpeechSynthesisUtterance: class { constructor(t) { this.text = t; } } };
  try {
    const V = await import(new URL('../../../src/jarvis/api/static/console-voice-safety.js', import.meta.url).href);
    const answers = lines.map((t) => V.speak(t, { voice: voiceOn }));
    return { said, answers };
  } finally {
    delete globalThis.window;
  }
}
//   lines() -> [text]   the module's SAFETY_LINES
export async function lines() {
  const V = await import(new URL('../../../src/jarvis/api/static/console-voice-safety.js', import.meta.url).href);
  return [...V.SAFETY_LINES];
}
