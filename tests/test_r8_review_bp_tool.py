# tests/test_r8_review_bp_tool.py
"""R8 review (MEDIUM, health safety; D7, ADR-51): the brain's `coach_results` handed over a
confirmed blood-pressure reading as bare numbers, although its own contract says "a
blood-pressure reading only with the published category and its source". Bare numbers leave the
model to categorise (or diagnose) them itself. Each reading now carries the same words the pane
shows (`jarvis.coach.bp.reading_view`): above 180/120 the American Heart Association's own steps
first (112 named), then the category line with its source, and the not-medical note; never a
diagnosis or a dose (the not-medical scan reads them)."""

from __future__ import annotations

import base64
from datetime import UTC, datetime
from typing import Any

from pydantic import SecretStr

from jarvis.coach.bp import NOT_MEDICAL, SEVERE_STEPS, BpProposal, category_of
from jarvis.coach.store import BP_USE, CoachStore
from jarvis.coach.tools import results_tool
from jarvis.coach.words import medical_hits
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs
from jarvis.tools.context import tool_context

UID = "u1"
ROOT_KEY = bytes(range(91, 123))
KEY = SecretStr(base64.b64encode(ROOT_KEY).decode())
NOW = datetime(2026, 11, 30, 6, 30, tzinfo=UTC)


async def names(uid: str) -> dict[str, str]:
    return {"me": "you"}


def reading(top: int, bottom: int) -> dict[str, Any]:
    return {"systolic": top, "diastolic": bottom, "pulse": 72, "taken_at": 1764480000,
            "source": "camera"}  # fmt: skip


async def _results(*tallies: dict[str, Any]) -> list[dict[str, Any]]:
    store = CoachStore(MemoryDocs(), Keyring(ROOT_KEY), now=lambda: NOW)
    for t in tallies:
        await store.keep(UID, BP_USE, "me", "cs_0123456789ab", t)
    tool = results_tool(store, names)
    with tool_context(f"{UID}:s1"):
        out = await tool.run({"use": BP_USE, "days": 7})
    return list(out["results"])


async def test_review_a_reading_goes_to_the_brain_with_its_category_and_source() -> None:
    (item,) = await _results(reading(128, 82))
    assert item["tally"]["systolic"] == 128  # the numbers as kept
    shown = item["shown"]
    assert "American Heart Association" in shown["category"]
    assert shown["steps"] is None and shown["note"] == NOT_MEDICAL
    row = category_of(BpProposal(systolic=128, diastolic=82, pulse=72))
    assert row is not None and shown["category"].startswith(row.name)
    added = [shown["category"].replace(row.name, "", 1), shown["note"]]  # the published name aside
    assert [w for w in added if medical_hits(w)] == []  # nothing JARVIS adds is medical


async def test_review_above_180_over_120_the_steps_come_first() -> None:
    (item,) = await _results(reading(186, 104))
    shown = item["shown"]
    assert list(shown)[0] == "steps" and shown["steps"] == SEVERE_STEPS
    assert "112" in shown["steps"] and "American Heart Association" in shown["steps"]


async def test_review_other_coaches_results_carry_no_reading_words() -> None:
    store = CoachStore(MemoryDocs(), Keyring(ROOT_KEY), now=lambda: NOW)
    tally = {"started_at": 1764480000, "ended_at": 1764480060, "targets": 20, "hits": 18,
             "best_ms": 310, "mean_ms": 480, "score": 81}  # fmt: skip
    await store.keep(UID, "reaction-game", "me", "cs_0123456789ab", tally)
    with tool_context(f"{UID}:s1"):
        out = await results_tool(store, names).run({"days": 7})
    assert "shown" not in out["results"][0]
