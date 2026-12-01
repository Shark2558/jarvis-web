# src/jarvis/meals/dishes.py
"""R9 builder A (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D3, D5, row 241; ports
`StarterDishes` and `DishSuggestions`): the starter dishes and the dish library's server half.

- `StarterList` reads `data/starter_dishes.json` once: common dishes of India's regional kitchens
  (North, South including Kerala, East including Odisha and Bengal, West), each with its name,
  aliases, food groups (shares of the raw weight, summing to 1) and a starter recipe in raw grams
  per serving, every ingredient a food of the USDA subset R11 ships (`tests/test_r9_a_meals.py`
  checks each). `find(name)` by name or alias, any case. A name made of dishes ("Rice, dal and
  cabbage thoran") is read as its parts (`parts`, `grams`, `groups`) only when EVERY part is a
  starter dish: a part JARVIS doesn't know is never guessed. A broken file is an empty list (logged
  by class), never a crash.
- `DishLibrary` is the phone's suggestions' server half over `DishStore`: `pages(uid)` (read once a
  session; the vote runs on the phone, `console-coach-dish.js`), `learn(uid, name, print_, link)`
  (a CONFIRMED photo's fingerprint; a one-part starter name gets its `starter:<id>` link when the
  pane gave none) and `forget(uid, name)`. A dish's name is his own words: data, never
  instructions. Logs carry counts only: never a name or a fingerprint.
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Any

from jarvis.helpers.kitchen.models import NAME_MAX, clean
from jarvis.logging import get_logger
from jarvis.meals.models import FOOD_GROUPS, Dish, DishPage, Fingerprint
from jarvis.meals.ports import StarterDish
from jarvis.meals.store import DishStore

log = get_logger(__name__)

DATA = Path(__file__).with_name("data") / "starter_dishes.json"
FILE_MAX = 200_000  # bytes: the bundled list is about 25 KB
STARTERS_MAX = 200
PARTS_MAX = 6
GRAMS_MAX = 2_000  # raw grams of one ingredient in one serving
STARTER_ID = re.compile(r"^[a-z0-9_]{2,40}$")  # the id in a dish's `starter:<id>` link
_PARTS = re.compile(r"\s*(?:,|&|\+|\band\b|\bwith\b)\s*", re.IGNORECASE)


def name_key(name: str) -> str:
    """A dish name compared in any case and spacing."""
    return " ".join(str(name).split()).casefold()


def split_name(name: str) -> tuple[str, ...]:
    """'Rice, dal and cabbage thoran' -> ('Rice', 'dal', 'cabbage thoran'); at most PARTS_MAX."""
    bits = tuple(b for b in (p.strip() for p in _PARTS.split(str(name))) if b)
    return bits if 0 < len(bits) <= PARTS_MAX else ()


def _groups(raw: object) -> Mapping[str, float]:
    if not isinstance(raw, dict) or not raw or any(g not in FOOD_GROUPS for g in raw):
        raise ValueError("groups")
    shares = {str(g): float(v) for g, v in raw.items()}
    if any(not 0 < v <= 1 for v in shares.values()) or abs(sum(shares.values()) - 1) > 0.011:
        raise ValueError("groups add up to 1")
    return MappingProxyType(shares)


def _grams(raw: object) -> Mapping[str, int]:
    if not isinstance(raw, dict) or not raw:
        raise ValueError("grams")
    out: dict[str, int] = {}
    for k, v in raw.items():
        if not isinstance(v, int) or isinstance(v, bool) or not 0 < v <= GRAMS_MAX:
            raise ValueError("grams")
        out[clean(k, NAME_MAX)] = v
    return MappingProxyType(out)


def _dish(raw: Any) -> StarterDish:
    if not isinstance(raw, dict) or not STARTER_ID.match(str(raw.get("id", ""))):
        raise ValueError("id")
    aliases = raw.get("aliases") or []
    if not isinstance(aliases, list):
        raise ValueError("aliases")
    return StarterDish(
        id=str(raw["id"]),
        name=clean(raw.get("name"), NAME_MAX),
        aliases=tuple(clean(a, NAME_MAX) for a in aliases),
        groups=_groups(raw.get("groups")),
        grams=_grams(raw.get("grams")),
    )


def _read(path: Path) -> tuple[StarterDish, ...]:
    try:
        blob = path.read_bytes()
        if len(blob) > FILE_MAX:
            raise ValueError("too large")
        raw = json.loads(blob.decode("utf-8"))
        rows = raw.get("dishes") if isinstance(raw, dict) else None
        if not isinstance(rows, list):
            raise ValueError("no dishes")
        return tuple(_dish(r) for r in rows[:STARTERS_MAX])
    except (OSError, ValueError) as exc:
        log.error("starter dishes unreadable", extra={"error": type(exc).__name__})
        return ()


class StarterList:
    """`StarterDishes` over the JSON file (read once, on first use)."""

    def __init__(self, path: Path = DATA) -> None:
        self.path = path
        self._all: tuple[StarterDish, ...] | None = None
        self._by: Mapping[str, StarterDish] = MappingProxyType({})

    def all(self) -> Sequence[StarterDish]:
        if self._all is None:
            found = _read(self.path)
            by: dict[str, StarterDish] = {}
            for d in found:
                for n in (d.name, *d.aliases):
                    by.setdefault(name_key(n), d)
            self._all, self._by = found, MappingProxyType(by)
        return self._all

    def find(self, name: str) -> StarterDish | None:
        self.all()
        return self._by.get(name_key(name)) if isinstance(name, str) else None

    def parts(self, name: str) -> tuple[StarterDish, ...] | None:
        """The starter dishes a name is made of (one, or each of its parts); None when any part is
        not a starter dish."""
        whole = self.find(name)
        if whole is not None:
            return (whole,)
        bits = split_name(name)
        found = [self.find(b) for b in bits]
        if len(bits) < 2 or any(f is None for f in found):
            return None
        return tuple(f for f in found if f is not None)

    def grams(self, name: str) -> Mapping[str, int] | None:
        """The raw grams of one serving of every part together."""
        parts = self.parts(name)
        if parts is None:
            return None
        out: dict[str, int] = {}
        for p in parts:
            for ing, g in p.grams.items():
                out[ing] = out.get(ing, 0) + g
        return MappingProxyType(out)

    def groups(self, name: str) -> Mapping[str, float] | None:
        """Every part's food groups, weighted by its raw grams a serving."""
        parts = self.parts(name)
        if parts is None:
            return None
        weight = {p.id: sum(p.grams.values()) for p in parts}
        total = sum(weight.values())
        out: dict[str, float] = {}
        for p in parts:
            for g, share in p.groups.items():
                out[g] = out.get(g, 0.0) + share * weight[p.id] / total
        return MappingProxyType({g: round(out[g], 4) for g in FOOD_GROUPS if g in out})

    def link(self, name: str) -> str | None:
        """`starter:<id>` for a name that is ONE starter dish."""
        found = self.find(name)
        return f"starter:{found.id}" if found is not None else None


class DishLibrary:
    """`DishSuggestions` over the sealed dish library."""

    def __init__(self, store: DishStore, starters: StarterList | None = None) -> None:
        self.store, self.starters = store, starters

    async def pages(self, uid: str) -> Sequence[DishPage]:
        return await self.store.pages(uid)

    async def learn(self, uid: str, name: str, print_: Fingerprint, link: str | None) -> Dish:
        """A CONFIRMED photo's fingerprint joins the dish he named (his correction wins)."""
        named = clean(name, NAME_MAX)
        if link is None and self.starters is not None:
            link = self.starters.link(named)
        dish = await self.store.learn(uid, named, print_, link)
        log.info("dish learned", extra={"prints": len(dish.prints)})
        return dish

    async def forget(self, uid: str, name: str) -> bool:
        gone = await self.store.forget(uid, name)
        log.info("dish forgotten", extra={"gone": gone})
        return gone


__all__ = ["DATA", "PARTS_MAX", "DishLibrary", "StarterList", "name_key", "split_name"]
