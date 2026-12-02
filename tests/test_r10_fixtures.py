# tests/test_r10_fixtures.py -- R10 I0 seam S13 (docs/plans/r10-care.md v10.0.1 section 8): the
# shared fixtures and fakes the builders start on. The seeded generator gives the same picture for
# the same seed; the tuning and held-out seeds never meet (ADD G88); the six skin tones are six;
# Node, no NumPy (the 3.11 job has none). The fakes keep what the real ports would: nothing for a
# person without their yes, nothing before Confirm, skin only through the view token.
from __future__ import annotations

import re
from typing import Any

import pytest
from r10_fakes import (
    FIXTURES,
    PID,
    UID,
    VIEW,
    FakePeople,
    FakeReadings,
    FakeSkin,
    care_app,
    care_store,
    person,
    run_node,
    tally,
)

from jarvis.coach.care import models as M
from jarvis.coach.care.consent import NoConsent
from jarvis.coach.care.ports import Refused
from jarvis.coach.usecases import CARE_USES, parse_tally
from jarvis.faces.consent import ConsentRejected

SEEDS = FIXTURES / "seeds.mjs"


def test_the_seeds_are_deterministic_and_the_splits_never_meet() -> None:
    got: dict[str, Any] = run_node(SEEDS, "mod.selfCheck")
    assert got["same"] and got["differs"] and got["apart"] and got["unique"]
    assert got["splits"] == ["tuning", "held-out"]
    assert got["rngFirst"][0] == got["rngFirst"][1]  # the same seed, the same first number
    assert got["first"] == [1000 + 7 * 400, 5000 + 7 * 400]  # skin's own block in each split
    tones = got["tones"]
    assert len(tones) == 6 and len({tuple(t) for t in tones}) == 6
    assert sum(tones[0]) > sum(tones[-1])  # light to dark


@pytest.mark.parametrize(
    ("call", "args"),
    [("mod.seeds", ["nope", "tuning", 3]), ("mod.seeds", ["skin", "both", 3]),
     ("mod.seeds", ["skin", "tuning", 401]), ("mod.splitOf", [12])],
)  # fmt: skip
def test_a_seed_from_neither_split_or_a_kind_unknown_is_refused(call: str, args: list[Any]) -> None:
    with pytest.raises(Exception):  # noqa: B017 - Node exits non-zero
        run_node(SEEDS, call, *args)


def test_no_r10_fixture_imports_numpy() -> None:
    numpy = re.compile(r"^\s*(?:import|from)\s+numpy\b", re.M)
    for path in [*sorted(FIXTURES.glob("*")), FIXTURES.parents[1] / "r10_fakes.py"]:
        text = path.read_text("utf-8")
        assert not numpy.search(text) and text.isascii(), path.name
    assert {p.suffix for p in FIXTURES.glob("*")} == {".mjs"}  # Node only (3.11 has no NumPy)


def test_every_made_up_tally_fits_its_check() -> None:
    for use in CARE_USES:
        assert parse_tally(use, tally(use)) is not None, use


async def test_the_fakes_keep_only_what_the_real_ports_would() -> None:
    store = care_store()
    people, readings, skin = FakePeople(store), FakeReadings(store), FakeSkin(store)
    with pytest.raises(ConsentRejected):
        await people.add(UID, {"name": "Amma", "age_group": "adult", "given_by": "self",
                               "consent_version": "cc1", "confirm": False})  # fmt: skip
    added = await people.add(UID, {"name": "Amma", "age_group": "adult", "given_by": "self",
                                   "consent_version": "cc1", "confirm": True})  # fmt: skip
    with pytest.raises(NoConsent):
        await readings.keep(UID, {"use": "thermo", "who": PID, "tally": tally("thermo"),
                                  "confirmed": True})  # fmt: skip
    with pytest.raises(M.Dropped):
        await readings.keep(UID, {"use": "thermo", "who": added.id, "tally": tally("thermo"),
                                  "confirmed": False})  # fmt: skip
    kept = await readings.keep(UID, {"use": "thermo", "who": added.id, "tally": tally("thermo"),
                                     "confirmed": True})  # fmt: skip
    assert [r.id for r in await readings.list(UID, added.id, 7)] == [kept.id]
    with pytest.raises(Refused):
        await skin.list(UID, added.id, "guess")
    assert await skin.open(UID, added.id) == VIEW and skin.opened == [(UID, added.id)]
    await skin.keep(UID, added.id, VIEW, {"tally": tally("skin")})
    assert len(await skin.list(UID, added.id, VIEW)) == 1
    assert await people.remove(UID, added.id) == 3  # a reading, a skin result, the person


def test_care_app_wires_every_fake_and_leaves_none_as_asked() -> None:
    app = care_app()
    assert all(getattr(app, p) is not None for p in
               ("people", "readings", "bands", "checklist", "skin", "mask"))  # fmt: skip
    assert care_app(skin=None).skin is None and app.mask is not None and not app.mask.live()
    assert person(age="baby_under_3m").given_by == "parent_guardian"
