# tests/test_r91_h_batter.py -- R9.1 builder H, row 257 (docs/plans/r9-1-kitchen-camera.md v9.1.2
# 4.6, D9, D14; ROWS.md): the dosa or idli batter fermentation check on the home laptop. A check
# every 5 minutes (3 looks 1 s apart, the stream closed between) for up to 16 hours: the batter's
# top line between his marks (lightness only, so the grey night picture works), the rise since the
# session began (0-300 %), bubble events just under the top line, the trend (least squares over
# the last 2 hours); "Your batter has doubled." at his target; the morning brief's line (D14).
# Made-up jars (H's jar_scenes.py over I0's scenes.py) with a stand-in measure that gives F's
# numbers by name (tests/r91_h_fakes.py). A rise is a measure, never a verdict on the food.
from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

import pytest
import r91_fakes as K
import r91_h_fakes as H

from jarvis.coach.home import MAX_ASKS, MeasureAsk
from jarvis.coach.home import batter as B
from jarvis.coach.home.kitchen_words import BATTER_DOUBLED, NOT_IN_VIEW, verdict_hits
from jarvis.coach.usecases import parse_tally

J = H.load("jar_scenes")


def _setup(jar: Any, *, target: int = 100) -> dict[str, Any]:
    part = K.part("batter", every_s=300, target=target)
    return {"session": part.model_dump(mode="json"), "slot": H.jar_setup(jar).for_part(part)}


def _night(jar: Any, hours: float, *, target: int = 100, seen: Any = None,
           measure: Any = None) -> Any:  # fmt: skip
    return H.drive(B.make(), jar.frame, _setup(jar, target=target),
                   H.check_times(hours * 3600.0), seen=seen, measure=measure)  # fmt: skip


def _texts(view: Any) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


# ---- the rise, the trend and the bubbles, on made-up jars ----------------------------------------
@pytest.mark.parametrize("look", [0, 1, 5], ids=["plain", "dim-warm", "grey-night"])
def test_each_reading_is_within_10_percent_of_the_jars_height(look: int) -> None:
    jar = J.batter(3 + look, hours=3.0, look=J.JARS[look])
    errors: list[float] = []

    def seen(t: float, s: Any) -> None:
        if s.top is not None and s.fresh:
            errors.append(abs(s.top - jar.level(t)) / (jar.bottom - jar.top))

    _night(jar, 3.0, seen=seen)
    assert len(errors) >= 3 * 30 and max(errors) <= 0.10, max(errors)


def test_the_rise_is_measured_from_where_the_batter_began_up_to_300_percent() -> None:
    jar = J.batter(3, hours=3.0, peak=1.5)
    s = _night(jar, 3.0)
    tally = B.make().summary(s)["tally"]
    assert tally is not None and abs(tally["rise"] - 150) <= 12, tally
    assert parse_tally("batter", tally) is not None
    assert 0 <= tally["rise"] <= 300 and isinstance(tally["rise"], int)


def test_the_same_frames_give_the_same_trend_to_the_last_digit() -> None:
    jar = J.batter(4, hours=2.0)
    a = B.make().summary(_night(jar, 2.0))["tally"]
    b = B.make().summary(_night(jar, 2.0))["tally"]
    assert a == b and a is not None and a["per_hour"] != 0.0


def test_a_level_that_wobbles_changes_the_trend_the_control_the_eval_needs() -> None:
    jar = J.batter(4, hours=2.0)
    a = B.make().summary(_night(jar, 2.0, measure=H.HMeasure(jitter=0.02, seed=1)))["tally"]
    b = B.make().summary(_night(jar, 2.0, measure=H.HMeasure(jitter=0.02, seed=2)))["tally"]
    assert a != b


def test_the_trend_is_the_least_squares_rise_an_hour_over_the_last_two_hours() -> None:
    rule = B.make()
    s = B.JarState(first=0, last=0, start=0.6, bottom=0.8)
    for n in range(73):  # a steady 10 % an hour for 4 hours, then flat for 2
        at = n * 300
        s = B._with_reading(s, at, min(40.0, at / 360.0))  # noqa: SLF001
    assert B.trend(s.readings, s.last) == rule.summary(s)["tally"]["per_hour"]
    assert abs(B.trend(s.readings[:37], 36 * 300) - 10.0) < 0.05  # rising: 10 % an hour
    assert abs(B.trend(s.readings, 72 * 300)) < 0.05  # flat over the last two hours


def test_bubble_events_are_counted_with_precision_of_at_least_0_8() -> None:
    jar = J.batter(5, hours=2.0)
    tp = fp = 0
    last: dict[str, Any] = {}

    def seen(t: float, s: Any) -> None:
        nonlocal tp, fp
        if s.in_check > 1 and s.events:
            if jar.changed(last["t"], t):
                tp += 1
            else:
                fp += 1
        last["t"] = t

    _night(jar, 2.0, seen=seen)
    assert tp >= 5 and tp / (tp + fp) >= 0.8, (tp, fp)


def test_a_look_it_is_not_sure_of_is_skipped_never_guessed() -> None:
    rule = B.make()
    jar = J.batter(3)
    setup = _setup(jar)
    s = None
    for at, lv, sure in ((0, 0.40, 0.9), (1, 0.41, 0.9), (2, 0.42, 0.9), (300, 0.99, 0.2)):
        r = {"task": "measure", "at": at, "data": {"regions": {"jar": {"level": lv, "sure": sure}}},
             "setup": setup}  # fmt: skip
        s = rule.on_result(r, s)
    assert s is not None and len(s.readings) == 1
    assert {"kind": "paused", "why": NOT_IN_VIEW} in rule.summary(s)["view"]


@pytest.mark.parametrize(("target", "says"), [(100, BATTER_DOUBLED), (150, None)])
def test_it_says_so_at_his_target_and_never_calls_a_150_percent_rise_doubled(
    target: int, says: str | None
) -> None:
    jar = J.batter(3, hours=3.0, peak=1.6)
    s = _night(jar, 3.0, target=target)
    texts = _texts(B.make().summary(s)["view"])
    if says:
        assert says in texts
    else:
        assert BATTER_DOUBLED not in texts and any("target" in t for t in texts)
    assert all(verdict_hits(t) == [] for t in texts)


def test_it_asks_only_inside_his_jar_and_nothing_without_a_setup() -> None:
    jar = J.batter(3)
    rule = B.make()
    asks = list(rule.measure_asks(None, _setup(jar)))
    assert 0 < len(asks) <= MAX_ASKS and all(isinstance(a, MeasureAsk) and a.ok() for a in asks)
    x, y, w, h = J.JAR
    assert all(x - 1e-9 <= a.box[0] and a.box[0] + a.box[2] <= x + w + 1e-9 for a in asks)
    assert all(y - 1e-9 <= a.box[1] and a.box[1] + a.box[3] <= y + h + 1e-9 for a in asks)
    assert list(rule.measure_asks(None, None)) == []
    assert B.make().summary(None)["tally"] is None


# ---- through the real runtime: checks every 5 minutes, hourly tallies ----------------------------
async def test_through_the_runtime_a_check_every_5_minutes_and_a_tally_every_hour() -> None:
    jar = J.batter(3, hours=2.0)
    w = H.world(jar.frame, H.jar_setup(jar))
    w.rt.apply(K.coach(1, K.part("batter", every_s=300, until=K.WALL0 + 7200.0)))
    await H.run_for(w, 2 * 3600.0 + 30)
    starts = w.src.read_at[::3]
    assert len(starts) >= 23 and all(abs((b - a) - 300.0) < 3.0
                                     for a, b in zip(starts, starts[1:], strict=False))  # fmt: skip
    tallies = [e.tally for e in w.sink.events if e.tally is not None]
    assert len(tallies) >= 2 and all(parse_tally("batter", t) for t in tallies)
    assert all(e.who == "me" for e in w.sink.events) and w.rt.refused == 0
    wire = "\n".join(e.model_dump_json() for e in w.sink.events)
    assert '"box"' not in wire and '"level"' not in wire and '"jar"' not in wire


# ---- the morning brief's batter line (D14) -------------------------------------------------------
class _Results:
    def __init__(self, items: list[dict[str, Any]]) -> None:
        self.items = items

    async def list(self, uid: str, *, days: int = 7, who: str | None = None) -> list[Any]:
        return [i for i in self.items if who in (None, i["who"])]


NOW = datetime(2026, 12, 3, 6, 30, tzinfo=UTC)


def _kept(ended: datetime, rise: int, hours: float) -> dict[str, Any]:
    end = int(ended.timestamp())
    tally = {"started_at": end - int(hours * 3600), "ended_at": end, "rise": rise,
             "bubbles": 40, "hours": hours, "per_hour": 1.0}  # fmt: skip
    return {"use": "batter", "who": "me", "kept_at": ended.isoformat(), "tally": tally}


async def test_the_brief_says_the_batters_rise_when_a_session_ran_in_the_last_12_hours() -> None:
    from jarvis.helpers.kitchen.brief import BatterLine

    line = BatterLine(_Results([_kept(datetime(2026, 12, 3, 5, 0, tzinfo=UTC), 85, 9.0)]),
                      now=lambda: NOW)  # fmt: skip
    assert await line.line("u1", date(2026, 12, 3)) == "Batter: up 85 % in 9 hours."
    old = BatterLine(_Results([_kept(datetime(2026, 12, 2, 10, 0, tzinfo=UTC), 85, 9.0)]),
                     now=lambda: NOW)  # fmt: skip
    assert await old.line("u1", date(2026, 12, 3)) is None
    none = BatterLine(_Results([]), now=lambda: NOW)
    assert await none.line("u1", date(2026, 12, 3)) is None


async def test_the_brief_keeps_its_other_lines_when_the_batter_line_fails() -> None:
    from jarvis.helpers.kitchen.brief import KitchenBrief

    class Broken:
        async def line(self, uid: str, day: date) -> str | None:
            raise RuntimeError("down")

    class Spend:
        class store:  # noqa: N801
            sealed = False

    brief = KitchenBrief(Spend(), batter=Broken())  # type: ignore[arg-type]
    assert list(await brief.lines("u1", UTC, date(2026, 12, 3))) == []

    class One:
        async def line(self, uid: str, day: date) -> str | None:
            return "Batter: up 85 % in 9 hours."

    brief = KitchenBrief(Spend(), batter=One())  # type: ignore[arg-type]
    assert list(await brief.lines("u1", UTC, date(2026, 12, 3))) == ["Batter: up 85 % in 9 hours."]


def test_the_batter_line_reads_plainly() -> None:
    assert B.batter_line(85, 9.0) == "Batter: up 85 % in 9 hours."
    assert B.batter_line(40, 1.0) == "Batter: up 40 % in 1 hour."
    assert B.batter_line(5, 0.5) == "Batter: up 5 % in 30 minutes."
    assert verdict_hits(B.batter_line(300, 16.0)) == []
