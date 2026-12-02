# src/jarvis/coach/kitchen/sessions.py
"""R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.8, D6, D7, D11; seam S8's `Sessions`
port): his kitchen camera sessions, in the cloud. Cloud only; it never reaches the laptop but
through the coach part (`push`, I1's `HomeLive.push`), and never any home device.

- **Start** `{use, slot, list_no?, recipe?, target?}` (nothing else): each coach runs for its own
  length (`LENGTH_S`, D6: tiffin and lid clips one check, about 2 minutes to be done; prep 1 hour;
  boil-over and cooking steps 2 hours; the batter 16 hours). A tiffin check takes its list's own
  box; prep needs the recipe's prep spots; **cooking steps always start boil-over watch on the
  same pot** (D11), and a watch on another pot is refused in plain words. Starting a running
  boil-over watch again on its pot is **"Keep watching"**: an hour more (at most `KEEP_MAX_S`
  ahead).
  At most `MAX_HOME_USES` (4) coaches run at once: the laptop runs no more.
- **The gate** (I1 wires it, `Gate`): may this camera look now for this coach and slot? Its own
  plain words when not ("The kitchen camera hasn't passed the no-cloud check yet.", a room marked
  "never", a slot not set up on the laptop), raised as `Refused` (the route shows them).
- **Stop** ends one coach; stopping boil-over ends cooking steps too (they run together). R9.1 I1:
  a stopped session is ENDED (its `until` now), not forgotten, so the laptop stops it while its
  last tally (prep's Done, the watch's minutes) is still taken for the join's short grace.
- **His answers** `{use, part, answer}` (E's screen: `part` a place's id, "c4", "b1", "k3", "s6",
  "i6"): tiffin "there" or "missing", lid clips "shut" or "open", prep ticks "there" and unticks
  "missing"; kept in memory for the screen and counted (`asked`); prep's count as corrections.
- **"Not boiling over"** (`dismiss`): counted per watch (the live false-alert count); `amend`
  writes the count into the watch's tally when the laptop sends it (`dismissed`), before it is
  kept (and, R9.1 I1, prep's ticks and unticks through builder G's `prep.fold_answers`). The
  warning itself is never silenced: the laptop decides when the pot is clear.

Every change pushes the coach part at once. His words are never read here: lists and recipes are
referred to by number and id only.
"""

from __future__ import annotations

import re
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import Any

from jarvis.coach.home.prep import fold_answers
from jarvis.coach.kitchen.models import RECIPE_ID, KitchenCamera, Session
from jarvis.coach.kitchen.ports import Refused
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.home.ports import KITCHEN_SESSION_USES, MAX_HOME_USES, MAX_SLOT, CoachReport
from jarvis.logging import get_logger

log = get_logger(__name__)

LENGTH_S: dict[str, int] = {  # D6
    "tiffin": 120,
    "latch": 120,
    "prep": 3600,
    "boil-over": 7200,
    "cook-steps": 7200,
    "batter": 16 * 3600,
}
KEEP_WATCHING_S = 3600  # "Keep watching" adds an hour
KEEP_MAX_S = 3 * 3600  # ... never more than this ahead
ANSWERS: dict[str, frozenset[str]] = {
    "tiffin": frozenset({"there", "missing"}),
    "latch": frozenset({"shut", "open"}),
    "prep": frozenset({"there", "missing"}),  # his tick ("there") and untick: corrections
}
# the places E's screen names (`part`): compartments c1-c8, beside spots b1-b4, clips k1-k6, prep
# spots s1-s8 and prep ingredients without a spot i1-i8; a bare number is the coach's first kind
PLACES: dict[str, dict[str, int]] = {
    "tiffin": {"c": 8, "b": 4},
    "latch": {"k": 6},
    "prep": {"s": 8, "i": 8},
}
KEYS = frozenset({"use", "slot", "list_no", "recipe", "target"})
NO_LIST = "Make a tiffin list first: Helpers, then Kitchen, then Tiffin lists."
NO_SPOTS = "Give this recipe its prep spots first."
FULL = "Four kitchen coaches are running: stop one first."
OTHER_POT = "Boil-over watch is on pot {n}: cooking steps watch the same pot."
NO_CHECK = "There is no {what} to answer just now."
NO_WATCH = "Boil-over watch isn't running."
WHAT = {"tiffin": "tiffin check", "latch": "lid clip check", "prep": "prep checklist"}
Gate = Callable[[str, str, int], Awaitable[str | None]]
Push = Callable[[str], Awaitable[None]]


@dataclass(frozen=True)
class _Ask:
    use: str
    slot: int | None
    list_no: int | None
    recipe: str | None
    target: int


def _int(raw: Mapping[str, Any], key: str) -> int | None:
    v = raw.get(key)
    if v is None:
        return None
    if not isinstance(v, int) or isinstance(v, bool):
        raise ValueError(key)
    return v


def _ask(raw: Mapping[str, Any]) -> _Ask:
    if not isinstance(raw, Mapping) or set(raw) - KEYS:
        raise ValueError("only a session's own fields")
    use = raw.get("use")
    if use not in KITCHEN_SESSION_USES:
        raise ValueError("use")
    recipe = raw.get("recipe")
    if recipe is not None and not (isinstance(recipe, str) and _recipe_ok(recipe)):
        raise ValueError("recipe")
    target = _int(raw, "target")
    return _Ask(str(use), _int(raw, "slot"), _int(raw, "list_no"), recipe,
                100 if target is None else target)  # fmt: skip


def _place(use: str, part: object) -> str:
    """A place's id for `use` ("c4"), from E's id or a bare number; else ValueError."""
    kinds = PLACES[use]
    if isinstance(part, int) and not isinstance(part, bool):
        part = f"{next(iter(kinds))}{part}"
    m = re.fullmatch(r"([a-z])([1-9])", part) if isinstance(part, str) else None
    if m is None or m.group(1) not in kinds or not 1 <= int(m.group(2)) <= kinds[m.group(1)]:
        raise ValueError("part")
    return str(part)


def _recipe_ok(recipe: str) -> bool:
    return re.fullmatch(RECIPE_ID, recipe) is not None


def _running(doc: KitchenCamera, now: float) -> dict[str, Session]:
    return {s.use: s for s in doc.sessions if s.until > now}


class Sessions:
    """The `Sessions` port (`jarvis.coach.kitchen.ports`)."""

    def __init__(
        self,
        store: KitchenCameraStore,
        *,
        gate: Gate,
        push: Push | None = None,
        now: Callable[[], float] = time.time,
    ) -> None:
        self._store = store
        self._gate = gate
        self._push = push
        self._now = now
        self._answers: dict[tuple[str, str], dict[str, str]] = {}
        self._ticks: dict[str, tuple[int, int]] = {}  # uid -> his prep (ticks, unticks)
        self._dismissed: dict[str, tuple[float, int]] = {}  # uid -> (the watch's start, taps)

    async def _pushed(self, uid: str) -> None:
        if self._push is None:
            return
        try:
            await self._push(uid)
        except Exception as exc:  # noqa: BLE001 - the laptop catches up at its next heartbeat
            log.warning("the kitchen sessions were not pushed", extra={"error": type(exc).__name__})

    # ---- start and stop ------------------------------------------------------------------------
    async def start(self, uid: str, raw: Mapping[str, Any]) -> Session:
        ask = _ask(raw)
        doc = await self._store.get(uid)
        slot = self._slot(ask, doc)
        why = await self._gate(uid, ask.use, slot)
        if why:
            raise Refused(why)
        now = self._now()

        def change(cur: KitchenCamera) -> tuple[KitchenCamera, Session]:
            return self._started(cur, ask, slot, now)

        got = await self._store.change(uid, change)
        if ask.use == "prep":
            self._ticks.pop(uid, None)  # a new checklist: his ticks start again
        await self._pushed(uid)
        return got

    @staticmethod
    def _slot(ask: _Ask, doc: KitchenCamera) -> int:
        if ask.use == "tiffin":
            found = doc.list_n(ask.list_no)
            if found is None:
                raise Refused(NO_LIST)
            return found.box
        if ask.slot is None or not 1 <= ask.slot <= MAX_SLOT:
            raise ValueError("slot")
        if ask.use == "prep":
            plan = doc.plan(ask.recipe)
            if ask.recipe is not None and (plan is None or not any(plan.spots)):
                raise Refused(NO_SPOTS)
        return ask.slot

    def _started(self, cur: KitchenCamera, ask: _Ask, slot: int,
                 now: float) -> tuple[KitchenCamera, Session]:  # fmt: skip
        running = _running(cur, now)
        old = running.get(ask.use)
        if ask.use == "boil-over" and old is not None and old.slot == slot:
            until = min(now + KEEP_MAX_S, old.until + KEEP_WATCHING_S)  # Keep watching
            new = old.model_copy(update={"until": until})
            return self._put(cur, now, new), new
        session = Session(
            use=ask.use,  # type: ignore[arg-type]
            slot=slot,
            started=now,
            until=now + LENGTH_S[ask.use],
            list_no=ask.list_no if ask.use == "tiffin" else None,
            recipe=ask.recipe if ask.use in ("prep", "cook-steps") else None,
            target=ask.target,
        )
        sessions = [session]
        if ask.use == "cook-steps":  # always with boil-over watch on the same pot (D11)
            watch = running.get("boil-over")
            if watch is not None and watch.slot != slot:
                raise Refused(OTHER_POT.format(n=watch.slot))
            if watch is None or watch.until < session.until:
                start = watch.started if watch is not None else now
                sessions.append(Session(use="boil-over", slot=slot, started=start,
                                        until=session.until))  # fmt: skip
        others = {u for u in running if u not in {s.use for s in sessions}}
        if len(others) + len(sessions) > MAX_HOME_USES:
            raise Refused(FULL)
        out = cur
        for s in sessions:
            out = self._put(out, now, s)
        return out, session

    @staticmethod
    def _put(cur: KitchenCamera, now: float, session: Session) -> KitchenCamera:
        kept = tuple(s for s in cur.sessions if s.use != session.use and s.until > now)
        return cur.model_copy(update={"sessions": (*kept, session)})

    async def stop(self, uid: str, use: str) -> bool:
        if use not in KITCHEN_SESSION_USES:
            raise ValueError("use")
        now = self._now()
        gone = {use, "cook-steps"} if use == "boil-over" else {use}

        def change(cur: KitchenCamera) -> tuple[KitchenCamera | None, bool]:
            running = _running(cur, now)
            if use not in running:
                return None, False
            kept = tuple(  # ended now (none that started this very moment: nothing to keep)
                s.model_copy(update={"until": now}) if s.use in gone else s
                for s in cur.sessions if s.until > now and not (s.use in gone and now <= s.started)
            )  # fmt: skip
            return cur.model_copy(update={"sessions": kept}), True

        stopped = await self._store.change(uid, change)
        if stopped:
            await self._pushed(uid)
        return bool(stopped)

    async def end_all(self, uid: str) -> int:
        """R10 (plan 7.4 item 3, R9.1's D6): "cameras off" ends every running session at once, as
        Stop ends one (each ended now), so "Allow cameras again" never starts one looking again.
        The number ended; the laptop is told once."""
        now = self._now()

        def change(cur: KitchenCamera) -> tuple[KitchenCamera | None, int]:
            running = _running(cur, now)
            if not running:
                return None, 0
            kept = tuple(  # ended now (none that started this very moment: nothing to keep)
                s.model_copy(update={"until": now}) if s.use in running else s
                for s in cur.sessions
                if s.until > now and not (s.use in running and now <= s.started)
            )  # fmt: skip
            return cur.model_copy(update={"sessions": kept}), len(running)

        ended = int(await self._store.change(uid, change) or 0)
        if ended:
            await self._pushed(uid)
        return ended

    # ---- his answers ---------------------------------------------------------------------------
    async def answer(self, uid: str, raw: Mapping[str, Any]) -> dict[str, Any]:
        """{use, part, answer}: `part` a place's id ("c4", "b1", "k3", "s6", "i6") or its number."""
        if not isinstance(raw, Mapping) or set(raw) != {"use", "part", "answer"}:
            raise ValueError("only an answer's own fields")
        use, answer = raw.get("use"), raw.get("answer")
        if use not in ANSWERS or answer not in ANSWERS[str(use)]:
            raise ValueError("answer")
        place = _place(str(use), raw.get("part"))
        doc = await self._store.get(uid)
        if not any(s.use == use for s in doc.sessions):
            raise Refused(NO_CHECK.format(what=WHAT[str(use)]))
        book = self._answers.setdefault((uid, str(use)), {})
        book[place] = str(answer)
        if use == "prep":
            ticks, unticks = self._ticks.get(uid, (0, 0))
            self._ticks[uid] = (ticks + (answer == "there"), unticks + (answer == "missing"))
        return {"use": use, "part": raw.get("part"), "answer": answer, "asked": len(book)}

    def answers(self, uid: str, use: str) -> dict[str, str]:
        """His answers to the newest check of a coach (for the screen)."""
        return dict(self._answers.get((uid, use), {}))

    # ---- his "Not boiling over" ----------------------------------------------------------------
    async def dismiss(self, uid: str, raw: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(raw, Mapping) or set(raw) - {"use"}:
            raise ValueError("only boil-over watch is dismissed")
        if raw.get("use", "boil-over") != "boil-over":
            raise ValueError("only boil-over watch is dismissed")
        doc = await self._store.get(uid)
        watch = _running(doc, self._now()).get("boil-over")
        if watch is None:
            raise Refused(NO_WATCH)
        started, taps = self._dismissed.get(uid, (watch.started, 0))
        taps = taps + 1 if started == watch.started else 1
        self._dismissed[uid] = (watch.started, taps)
        return {"dismissed": taps}

    def amend(self, uid: str, report: CoachReport) -> CoachReport:
        """The laptop's tally with what only the cloud knows (I1: before the report is kept): the
        boil-over watch's "Not boiling over" taps (`dismissed`), prep's ticks and unticks
        (`corrected`). Any other report is returned as it is."""
        if report.tally is None:
            return report
        if report.use == "prep":
            ticks, unticks = self._ticks.pop(uid, (0, 0))
            folded = fold_answers(report.tally, ticks, unticks)  # builder G's (R9.1 I1)
            folded["corrected"] = min(500, int(folded["corrected"]))
            return report.model_copy(update={"tally": folded})
        if report.use != "boil-over":
            return report
        _, taps = self._dismissed.pop(uid, (0.0, 0))
        laptop = report.tally.get("dismissed")
        count = max(taps, laptop if isinstance(laptop, int) else 0)
        return report.model_copy(update={"tally": {**report.tally, "dismissed": min(500, count)}})


__all__ = ["KEEP_MAX_S", "KEEP_WATCHING_S", "LENGTH_S", "Gate", "Push", "Sessions"]
