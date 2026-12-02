# tests/test_r10_b_batter_target.py -- R10 builder B, R9.1 follow-up 2 (docs/plans/r10-care.md section
# 7.4 item 2; Q4, answered "go with the defaults" at the approval stop, 3 Dec 2026): the batter's
# target. The laptop's kitchen page says he chooses when he is told (+50 % to +200 %), and the server
# takes a `target` (50..200, `BATTER_TARGET`), but the console's Batter rise Start sent none, so it
# was always 100 %. Now a small target choice sits on the Batter rise row (Doubled, the default;
# +50 %; +150 %; +200 %), the console's own select (`minput`), sent with Start; "doubled" (100) when
# he picks nothing. The part stays under 800 lines; the laptop page's sentence is unchanged.
# ruff: noqa: E501 -- JavaScript lines quoted word for word
from __future__ import annotations

import json
import re
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from jarvis.coach.kitchen.models import BATTER_TARGET
from jarvis.coach.kitchen.sessions import Sessions
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

ROOT = Path(__file__).resolve().parents[1]
PART = ROOT / "src" / "jarvis" / "api" / "static" / "console-coach-kitchen-camera.js"
PAGE = ROOT / "src" / "jarvis" / "homebridge" / "static" / "kitchen.js"
CHOICES = [[100, "Doubled"], [50, "+50 %"], [150, "+150 %"], [200, "+200 %"]]
HARNESS = r"""
const [path, calls] = JSON.parse(process.argv[1]);
globalThis.document = { addEventListener() {}, dispatchEvent() { return true; } };
globalThis.window = { addEventListener() {}, speechSynthesis: { cancel() {}, speak() {} } };
const mod = await import(path);
const out = { targets: mod.TARGETS, args: calls.map(([id, choice]) => mod.startArgs(id, choice === null ? undefined : choice)) };
process.stdout.write(JSON.stringify(out));
"""


def _node(calls: list[list[Any]]) -> Any:
    exe = shutil.which("node")
    if exe is None:
        pytest.skip("node is not installed")
    done = subprocess.run(
        [exe, "--input-type=module", "-e", HARNESS, json.dumps([PART.as_uri(), calls])],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    return json.loads(done.stdout)


def _code() -> str:
    return re.sub(r"//[^\n]*", "", PART.read_text("utf-8"))


def test_start_sends_the_chosen_target_and_doubled_when_he_picks_nothing() -> None:
    got = _node(
        [
            ["batter", None],
            ["batter", ""],
            ["batter", "50"],
            ["batter", "150"],
            ["batter", "200"],
            ["batter", "100"],
            ["batter", "75"],
            ["batter", "300"],
            ["boil-over", "150"],
            ["tiffin", None],
        ]
    )
    assert got["targets"] == CHOICES  # Doubled first: the default
    assert got["args"] == [
        {"target": 100},
        {"target": 100},
        {"target": 50},
        {"target": 150},
        {"target": 200},
        {"target": 100},
        {"target": 100},
        {"target": 100},  # not one of his choices: doubled
        None,
        None,  # no other coach takes a target
    ]


def test_every_choice_is_one_the_server_takes_and_it_keeps_it_with_the_session() -> None:
    assert all(BATTER_TARGET[0] <= n <= BATTER_TARGET[1] for n, _ in CHOICES)
    now = 1_764_570_600.0
    store = KitchenCameraStore(
        MemoryDocs(), Keyring(bytes(range(32))), now=lambda: datetime.fromtimestamp(now, UTC)
    )

    async def ok(uid: str, use: str, slot: int) -> str | None:
        return None

    import asyncio

    async def run() -> tuple[int, int]:
        s = Sessions(store, gate=ok, now=lambda: now)
        chosen = await s.start("owner", {"use": "batter", "slot": 1, "target": 150})
        await s.stop("owner", "batter")
        plain = await s.start("owner", {"use": "batter", "slot": 1})
        return chosen.target, plain.target

    assert asyncio.run(run()) == (150, 100)


def test_the_batter_row_holds_the_choice_in_the_consoles_own_select_sent_with_start() -> None:
    code = _code()
    tap = code[code.index("function tap(") :].split("\n}\n", 1)[0]
    assert "startArgs(id," in tap and "start(id" in tap  # the row's own Start sends it
    built = code[code.index("function build(") :].split("\n}\n", 1)[0]
    assert (
        "mk('select', 'minput')" in built and "TARGETS" in built
    )  # the console's control, no new look
    assert "'Batter rise target'" in code  # its accessible name
    assert len(PART.read_text("utf-8").splitlines()) < 800 and PART.read_text("utf-8").isascii()


def test_the_laptop_pages_sentence_is_unchanged() -> None:
    assert (
        "You choose when I tell you (+50 % to +200 %) when you start the batter coach in JARVIS."
        in PAGE.read_text("utf-8")
    )
