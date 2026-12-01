# tests/r9_fakes.py -- R9 I0 seam S15 (docs/plans/r9-kitchen.md v9.0.1 section 8): the R9 tests'
# shared fakes. `run_node(module, call, *args)` imports one console ES module (or a fixture in
# tests/fixtures/r9/) in Node and returns what `call(...args)` gives, as JSON; the synthetic photos,
# fingerprints, label texts and Results are tests/fixtures/r9/images.mjs, dishes.mjs, labels.mjs
# and results.mjs; still.mjs drives the real port core's still(). A clock, a made-up key, the
# stores on MemoryDocs, and small builders for a meal, a fingerprint, a product and a container.
# Builders add their own fakes beside this file. Nothing here is a real person's data.
from __future__ import annotations

import base64
import json
import random
import shutil
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from jarvis.keyring import Keyring
from jarvis.meals.store import DishStore, MealStore, ProductStore
from jarvis.storage.docs import MemoryDocs

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
FIXTURES = ROOT / "tests" / "fixtures" / "r9"
KEY = bytes(range(41, 73))  # a made-up token key: never a real one
OTHER_KEY = bytes(range(9, 41))
UID = "owner-r9"
NOON_IST = datetime(2026, 12, 1, 6, 30, tzinfo=UTC)  # 1 Dec 2026, 12:00 IST
SESSION = "cs_0123456789ab"
_RUN = """
const [path, call, args] = JSON.parse(process.argv[1]);
const mod = await import(path);
const fixtures = {};
for (const name of %(names)s) fixtures[name] = await import(%(base)s + name + '.mjs');
const fn = call.split('.').reduce((o, k) => o[k], { mod, ...fixtures });
const made = (a) => a.$fixture.split('.').reduce((o, k) => o[k], fixtures)(...(a.args || []));
const out = await fn(...args.map((a) => (a && a.$fixture ? made(a) : a)));
process.stdout.write(JSON.stringify(out === undefined ? null : out));
"""
FIXTURE_NAMES = ("results", "dishes", "labels", "images", "still", "voice")


@dataclass
class Clock:
    at: datetime = NOON_IST

    def __call__(self) -> datetime:
        return self.at


def run_node(module: str | Path, call: str, *args: Any) -> Any:
    """`call` is `mod.<export>` (the module) or `<fixture>.<fn>` (results, dishes, labels, images,
    still); an argument `{"$fixture": "dishes.library", "args": [...]}` is that fixture's result.
    Raises RuntimeError without Node."""
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is not installed")
    path = module if isinstance(module, Path) else STATIC / module
    base = json.dumps(FIXTURES.resolve().as_uri() + "/")
    script = _RUN % {"names": json.dumps(list(FIXTURE_NAMES)), "base": base}
    done = subprocess.run(
        [
            node,
            "--input-type=module",
            "-e",
            script,
            json.dumps([path.resolve().as_uri(), call, list(args)]),
        ],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    return json.loads(done.stdout)


def stores(
    docs: MemoryDocs | None = None, *, key: bytes | None = KEY, clock: Clock | None = None
) -> tuple[MealStore, DishStore, ProductStore]:
    """The three R9 stores on one MemoryDocs (no key: each answers "off")."""
    d, ring, now = docs if docs is not None else MemoryDocs(), Keyring(key) if key else None, clock
    at = now or Clock()
    return (
        MealStore(d, ring, now=at),
        DishStore(d, ring, now=at),
        ProductStore(d, ring, now=at),
    )


def meal(**over: Any) -> dict[str, Any]:
    """A confirmed meal (`MealIn`), made up: two dishes in his words, one with rough values."""
    base: dict[str, Any] = {
        "at": "2026-12-01T12:00:00+05:30",
        "slot": "lunch",
        "dishes": [
            {"name": "Sambar rice", "portion": 1.5, "source": "starter",
             "values": {"kcal": 420.0, "protein": 12.5, "fat": 9.0, "carbohydrate": 70.0,
                        "fibre": 6.0, "sodium": 640.0}},
            {"name": "Beans thoran", "portion": 1.0, "source": "own"},
        ],
        "plate": {"veg_fruit": 35, "cereals": 40, "pulses_meat": 15, "milk_curd": 5, "fats": 5},
    }  # fmt: skip
    return {**base, **over}


def fingerprint(seed: int = 1) -> dict[str, str]:
    """A made-up fingerprint shaped like R13's embed task's (1,280 bytes as base64)."""
    rnd = random.Random(seed)
    raw = bytes(rnd.randrange(256) for _ in range(1280))
    return {"v": base64.b64encode(raw).decode(), "model": "mnv2-int8-1"}


def product(**over: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "name": "Masala oats",
        "barcode": "8901234567890",
        "per": "g",
        "per_100": {"energy_kcal": 380.0, "protein_g": 11.0, "sodium_mg": 820.0},
        "serve": 40.0,
        "per_serve": {"energy_kcal": 152.0, "protein_g": 4.4, "sodium_mg": 328.0},
    }
    return {**base, **over}


def container(slot: int = 1, **over: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "slot": slot,
        "name": "Steel bottle",
        "ml": 750.0,
        "box": {"x": 0.3, "y": 0.1, "w": 0.4, "h": 0.8},
        "empty": 0.05,
        "full": 0.9,
    }
    return {**base, **over}


__all__ = [
    "FIXTURES",
    "KEY",
    "NOON_IST",
    "OTHER_KEY",
    "SESSION",
    "STATIC",
    "UID",
    "Clock",
    "container",
    "fingerprint",
    "meal",
    "product",
    "run_node",
    "stores",
]
