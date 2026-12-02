# tests/test_r10_i1_parts.py -- R10 I1 (the Workshop's decision, 3 Dec 2026; I0-SEAMS.md S1/S2
# contract line): the nebuliser's parts work on the phone. While MASK_LIVE is False (the mask is his
# checklist), the use case asks only `measure`, so a part's photo with nobody in it reaches the module
# through the REAL engine (R8: a use case that asks `pose` is told a photo's Result only through a
# body it holds) and a part is recognised from its own photo; the live `pose` path waits behind
# MASK_LIVE for a future re-tune (the registry, the module and the gate held together).
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from jarvis.coach.care.nebuliser import MASK_LIVE
from jarvis.coach.usecases import BY_ID

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "r10"
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
SCRIPT = """
const base = %s, S = await import(new URL('skin.mjs', base)), P = await import(new URL('parts.mjs', base));
const { V } = await S.engine({ base: %s, pose: () => [] });
await S.load(V, 'console-coach-nebuliser.js', %s);
const ORDER = ['green', 'light_green', 'yellow_green', 'yellow', 'orange', 'red', 'pink', 'purple', 'brown', 'dark', 'white', 'cream', 'other'];
const k = P.kit(5101), refs = { parts: [], mask: [] }, box = P.CORNERS, white_box = P.SURFACE_BOX;
for (const part of P.PARTS) { // the pane's set-up: each part's own measure runs, kept as numbers
  const img = P.partPhoto(k, part, { seed: 7 });
  const b = await V.run('measure', img, { setup: { box, white_box, mode: 'bands' } });
  const m = await V.run('measure', img, { setup: { box, white_box, mode: 'mean' } });
  const by = new Map(b.data.shares.map((x) => [x.band, x.share]));
  refs.parts.push({ part, shares: ORDER.map((x) => by.get(x) || 0), lab: [m.data.lab.l, m.data.lab.a, m.data.lab.b] });
}
const base2 = { who: 'me', gate: 'checklist', refs, ticks: { parts: [], joins: 0 } }, out = {};
for (const [name, shown] of [['cup', 'cup'], ['empty', null]]) {
  V.reset('nebuliser'); // a fresh session, and NO look at a person first
  const img = P.partPhoto(k, shown, { seed: 11 });
  for (const mode of ['bands', 'mean']) await V.still(['measure'], img, { uses: ['nebuliser'], setup: { ...base2, step: 'part', part: 'cup', mode, box, white_box } });
  const items = (V.tally('nebuliser').view.find((w) => w.kind === 'checklist') || { items: [] }).items;
  out[name] = items.map((i) => [i.text, i.ok]);
}
process.stdout.write(JSON.stringify(out));
"""


def _run() -> dict[str, list[list[object]]]:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    static = json.dumps(STATIC.as_uri() + "/")
    script = SCRIPT % (json.dumps(FIX.as_uri() + "/"), "undefined", "undefined")
    done = subprocess.run([node, "--input-type=module", "-e", script], capture_output=True, text=True,
                          timeout=120, check=False)  # fmt: skip
    assert done.returncode == 0, done.stderr[-2000:] + static
    return json.loads(done.stdout)  # type: ignore[no-any-return]


def test_a_part_with_nobody_in_view_is_recognised_through_the_real_engine() -> None:
    out = _run()
    cup = [ok for t, ok in out["cup"] if str(t).startswith("The cup")]
    assert cup == [True], out  # the cup's own photo: seen, no person needed
    empty = [ok for t, ok in out["empty"] if str(t).startswith("The cup")]
    assert empty and empty[0] is not True, out  # an empty surface is never "seen"


def test_the_live_pose_path_waits_behind_mask_live() -> None:
    js = (STATIC / "console-coach-nebuliser.js").read_text(encoding="utf-8")
    live = re.search(r"const LIVE = (true|false);", js)
    assert (
        live is not None and (live.group(1) == "true") is MASK_LIVE
    )  # held equal to the eval's answer
    want = ("pose", "measure") if MASK_LIVE else ("measure",)
    entry = BY_ID["nebuliser"]
    assert entry.tasks == want and entry.mode == ("live" if MASK_LIVE else "still")
    assert "tasks: LIVE ? ['pose', 'measure'] : ['measure']" in js
