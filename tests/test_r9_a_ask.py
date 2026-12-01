# tests/test_r9_a_ask.py -- R9 builder A (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D4, ADR-66;
# the owner's answer of 1 Dec 2026): "Ask Claude about this dish". The ₹ card comes first (its
# price from the price table and the brain that would answer, about ₹0.03 on the fast brain), his
# monthly limit is asked before the card, No-AI and "no seeing brain" refuse, a look needs the
# card's one-use token, only the one photo and fixed words reach the brain (R11.1's eyes, the real
# `BrainEyes` on a mock provider), the reply is a suggestion in a fixed form or "I couldn't tell",
# and the photo is kept nowhere: not in the store, a log or the audit (the route, end to end).
from __future__ import annotations

import base64
import logging
from dataclasses import dataclass, field
from typing import Any, ClassVar

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r9_fakes import UID, Clock, stores

from jarvis.billing.service import BudgetReached
from jarvis.config import Settings
from jarvis.llm.base import ImageBlock, TextBlock
from jarvis.llm.brains import BrainRegistry, BrainSpec
from jarvis.llm.mock_provider import MockProvider
from jarvis.llm.router import ModelTier
from jarvis.meals import words
from jarvis.meals.ask import (
    ASK,
    CARD_TTL_S,
    OUT_TOKENS,
    SEAL_WORDS,
    SYSTEMS,
    CardStale,
    DishAsk,
    answer_of,
    rupees_up,
)
from jarvis.meals.dishes import StarterList
from jarvis.picture.eyes import BrainEyes, CantLook, Glance
from jarvis.storage.audit import DocAuditLog
from jarvis.tools.audit import AuditLog

TOKEN = "r9-a-ask-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
PHOTO = b"\xff\xd8\xff\xe0" + bytes(range(256)) * 40 + b"R9A-PHOTO-MARK" + b"\xff\xd9"
TIERS = {ModelTier.FAST: "claude-haiku-5-5", ModelTier.BALANCED: "claude-sonnet-5-5",
         ModelTier.STRONG: "claude-opus-5-5"}  # fmt: skip
ANSWER = '{"dishes": ["masala dosa", "Set dosa"]}'


@dataclass
class Seeing(MockProvider):
    vision: ClassVar[bool] = True


@dataclass
class Billing:
    log: list[str] = field(default_factory=list)
    refuse: bool = False

    async def ensure_allowed(self, uid: str, spec: BrainSpec) -> None:
        self.log.append(f"admit:{spec.id}")
        if self.refuse:
            raise BudgetReached(limit_inr=3000, used_inr=3001.0, free_brain=False)

    async def record(self, uid: str, brain_id: str, cost_usd: float) -> float:
        self.log.append(f"record:{brain_id}")
        return cost_usd * 95.24

    async def inr(self, usd: float) -> float:
        return usd * 95.24


class Mode:
    def __init__(self, value: str = "ai") -> None:
        self.value = value

    async def load(self, uid: str) -> str:
        return self.value


@dataclass
class Eyes:
    """A stand-in for R11.1's eyes: what it was asked, and a scripted reply."""

    reply: str = ANSWER
    cant: CantLook | None = None
    looks: list[tuple[str, str, ImageBlock, int]] = field(default_factory=list)

    async def state(self, uid: str) -> CantLook | None:
        return self.cant

    async def look(
        self, uid: str, system: str, ask: str, picture: ImageBlock, *, max_tokens: int
    ) -> Glance:
        self.looks.append((system, ask, picture, max_tokens))
        return Glance(self.reply, 0.0003)


def _registry(provider: MockProvider | None = None, tiers: dict[ModelTier, str] | None = None
              ) -> BrainRegistry:  # fmt: skip
    spec = BrainSpec("claude", "Claude", provider or Seeing(), tiers or TIERS)
    return BrainRegistry([spec], default_id="claude")


def _ask(eyes: Any = None, *, billing: Billing | None = None, registry: Any = "default",
         clock: Clock | None = None, **kw: Any) -> DishAsk:  # fmt: skip
    reg = _registry() if registry == "default" else registry
    bill = Billing() if billing is None else billing
    return DishAsk(eyes or Eyes(), brains=lambda: reg, billing=lambda: bill,
                   starters=StarterList(), clock=clock or (lambda: 1000.0), **kw)  # fmt: skip


# ---- the ₹ card first --------------------------------------------------------------------------
async def test_the_card_shows_the_price_in_rupees_from_the_price_table_and_the_brain() -> None:
    card = await _ask().price(UID, "dish")
    usd = (1_700 * 0.10 + 150 * 0.50) / 1e6  # Claude Haiku 5.5 at the price table's figures
    assert card.rupees == rupees_up(usd * 95.24) == "₹0.03"
    assert "Claude" in card.words and "About ₹0.03" in card.words
    assert "never learns" in card.words and "not kept" in card.words and len(card.token) >= 24
    assert words.scan([card.words]) == []
    seal = await _ask().price(UID, "gasket")
    assert "door seal" in seal.words and seal.token != card.token
    assert rupees_up(0.0) == "₹0.00" and rupees_up(1.001) == "₹1.01"  # rounded UP, never down


async def test_a_brain_with_no_price_is_priced_at_the_dearest_and_says_up_to() -> None:
    reg = _registry(tiers={t: "custom-vision-1" for t in ModelTier})
    card = await _ask(registry=reg).price(UID, "dish")
    assert "Up to ₹" in card.words and card.rupees != "₹0.00"


async def test_his_monthly_limit_is_asked_before_the_card() -> None:
    billing, eyes = Billing(refuse=True), Eyes()
    with pytest.raises(CantLook) as err:
        await _ask(eyes, billing=billing).price(UID, "dish")
    assert err.value.why == "limit" and "₹3,000" in str(err.value)
    assert billing.log == ["admit:claude"] and eyes.looks == []
    no_billing = DishAsk(Eyes(), brains=_registry, billing=lambda: None)
    with pytest.raises(CantLook, match="can't be checked"):  # fail closed: no card
        await no_billing.price(UID, "dish")


async def test_no_ai_and_no_seeing_brain_refuse_before_anything_is_spent() -> None:
    billing = Billing()
    off = Eyes(cant=CantLook("no_ai", "AI is off."))
    with pytest.raises(CantLook, match="AI is off"):
        await _ask(off, billing=billing).price(UID, "dish")
    blind = _registry(provider=MockProvider())  # it can't see a picture
    with pytest.raises(CantLook) as err:
        await _ask(billing=billing, registry=blind).price(UID, "dish")
    assert err.value.why == "blind" and billing.log == []
    with pytest.raises(ValueError):
        await _ask().price(UID, "wardrobe")  # type: ignore[arg-type]


# ---- one look, only with the card's token ------------------------------------------------------
async def test_a_look_needs_the_token_of_the_card_he_saw_once() -> None:
    now = [1000.0]
    eyes = Eyes()
    asker = _ask(eyes, clock=lambda: now[0])
    for token in ("", "made-up", None):
        with pytest.raises(CardStale):
            await asker.ask(UID, "dish", PHOTO, token)  # type: ignore[arg-type]
    card = await asker.price(UID, "dish")
    with pytest.raises(CardStale):
        await asker.ask("someone-else", "dish", PHOTO, card.token)  # not his card
    card = await asker.price(UID, "dish")
    with pytest.raises(CardStale):
        await asker.ask(UID, "gasket", PHOTO, card.token)  # another kind's card
    card = await asker.price(UID, "dish")
    got = await asker.ask(UID, "dish", PHOTO, card.token)
    assert got.names == ("Masala dosa", "Set dosa") and len(eyes.looks) == 1
    with pytest.raises(CardStale):
        await asker.ask(UID, "dish", PHOTO, card.token)  # used once
    card = await asker.price(UID, "dish")
    now[0] += CARD_TTL_S + 1
    with pytest.raises(CardStale):
        await asker.ask(UID, "dish", PHOTO, card.token)  # too old
    assert len(eyes.looks) == 1


@pytest.mark.parametrize(
    "bad", [b"\x89PNG\r\n\x1a\n" + b"0" * 64, b"", b"\xff\xd8\xff" + b"0" * 1_048_577]
)
async def test_only_one_jpeg_is_sent(bad: bytes) -> None:
    eyes = Eyes()
    asker = _ask(eyes)
    with pytest.raises(ValueError):
        await asker.ask(UID, "dish", bad, (await asker.price(UID, "dish")).token)
    assert eyes.looks == []


async def test_only_the_one_photo_and_fixed_words_reach_a_seeing_brain() -> None:
    provider = Seeing()
    provider.script(ANSWER)
    billing = Billing()
    reg = _registry(provider)
    eyes = BrainEyes(brains=lambda: reg, billing=lambda: billing, mode=lambda: Mode())
    asker = DishAsk(eyes, brains=lambda: reg, billing=lambda: billing, starters=StarterList())
    got = await asker.ask(UID, "dish", PHOTO, (await asker.price(UID, "dish")).token)
    assert got.names == ("Masala dosa", "Set dosa")
    (call,) = provider.calls
    assert call.system == SYSTEMS["dish"] and call.tools in (None, [])
    (message,) = call.messages
    assert [type(b) for b in message.content] == [TextBlock, ImageBlock]
    assert message.content[0].text == ASK and message.content[1].data == PHOTO  # type: ignore[union-attr]
    assert call.max_tokens == OUT_TOKENS
    assert billing.log == ["admit:claude", "admit:claude", "record:claude"]  # the card, the look


async def test_a_card_priced_on_one_brain_never_sends_to_another() -> None:
    """R9 review: the ₹ card names a price for ONE brain. If the brain that would look changes
    before he taps Send (a dearer default chosen meanwhile), the card is stale: he sees the new
    price first, and nothing is sent or spent on the old card."""
    fast, dear = Seeing(), Seeing()
    fast.script(ANSWER)
    dear.script(ANSWER)
    cheap = BrainRegistry([BrainSpec("claude", "Claude", fast, TIERS)], default_id="claude")
    opus = {t: "claude-opus-5-5" for t in ModelTier}
    dearer = BrainRegistry(
        [BrainSpec("claude", "Claude", fast, TIERS), BrainSpec("opus", "Opus", dear, opus)],
        default_id="opus",
    )
    now: list[BrainRegistry] = [cheap]
    billing = Billing()
    eyes = BrainEyes(brains=lambda: now[0], billing=lambda: billing, mode=lambda: Mode())
    asker = DishAsk(eyes, brains=lambda: now[0], billing=lambda: billing)
    card = await asker.price(UID, "dish")
    assert card.rupees == "₹0.03"
    now[0] = dearer  # he picks a dearer default brain before tapping Send
    with pytest.raises(CardStale):
        await asker.ask(UID, "dish", PHOTO, card.token)
    assert fast.calls == [] and dear.calls == [] and "record:opus" not in billing.log
    again = await asker.price(UID, "dish")  # the new card shows the dearer price first
    assert again.rupees != card.rupees
    got = await asker.ask(UID, "dish", PHOTO, again.token)
    assert got.names and len(dear.calls) == 1 and fast.calls == []


async def test_the_limit_reached_after_the_card_still_stops_the_look() -> None:
    provider = Seeing()
    billing = Billing()
    reg = _registry(provider)
    eyes = BrainEyes(brains=lambda: reg, billing=lambda: billing, mode=lambda: Mode())
    asker = DishAsk(eyes, brains=lambda: reg, billing=lambda: billing)
    card = await asker.price(UID, "dish")
    billing.refuse = True
    with pytest.raises(CantLook) as err:
        await asker.ask(UID, "dish", PHOTO, card.token)
    assert err.value.why == "limit" and provider.calls == []


@pytest.mark.parametrize(
    ("kind", "reply", "names", "said"),
    [
        ("dish", '{"dishes": ["Idly", "uttapam"]}', ("Idli", "Uttapam"), "Claude suggests"),
        ("dish", '```json\n{"dishes": ["Appam"]}\n```', ("Appam",), "Claude suggests"),
        ("dish", '{"dishes": ["Rice 2 cups", "http://x.example", "", 7]}', (), words.COULDNT_TELL),
        ("dish", '{"dishes": []}', (), words.COULDNT_TELL),
        ("dish", '{"dishes": ["Dosa"], "advice": "eat less"}', (), words.COULDNT_TELL),
        ("dish", "It looks like a dosa to me.", (), words.COULDNT_TELL),
        ("dish", '{"dishes": ["a", "b", "c", "d", "e"]}', ("a", "b", "c"), "Claude suggests"),
        ("gasket", '{"seal": "tear"}', (), SEAL_WORDS["tear"]),
        ("gasket", '{"seal": "unsure"}', (), words.COULDNT_TELL),
        ("gasket", '{"seal": "fine", "x": 1}', (), words.COULDNT_TELL),
    ],
)
def test_the_answer_is_a_suggestion_in_the_fixed_form_or_i_couldnt_tell(
    kind: str, reply: str, names: tuple[str, ...], said: str
) -> None:
    got = answer_of(kind, reply, StarterList())
    assert got.names == names and said in got.words
    assert words.scan([got.words]) == []


def test_every_word_the_check_says_passes_the_kitchen_scan() -> None:
    from jarvis.meals import ask

    said = [ask.DISH_WORDS, ask.CHECK, *SEAL_WORDS.values(), *ask.CARD_WORDS.values(),
            ask.CARD_TAIL, str(CardStale())]  # fmt: skip
    assert words.scan(said) == []


# ---- the photo is kept nowhere (the route, end to end) -----------------------------------------
def test_the_photo_is_never_written_to_the_store_a_log_or_the_audit(
    settings: Settings, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes
    from jarvis.storage.docs import MemoryDocs

    audited: list[Any] = []

    async def spy(self: Any, **kw: Any) -> None:
        audited.append(kw)

    monkeypatch.setattr(AuditLog, "append", spy)
    monkeypatch.setattr(DocAuditLog, "append", spy)
    provider = Seeing()
    provider.script(ANSWER)
    billing = Billing()
    reg = _registry(provider)
    eyes = BrainEyes(brains=lambda: reg, billing=lambda: billing, mode=lambda: Mode())
    asker = DishAsk(eyes, brains=lambda: reg, billing=lambda: billing, starters=StarterList())
    docs = MemoryDocs()
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    app.state.kitchen_vision = KitchenVisionApp(*stores(docs), ask=asker, now=Clock())
    with caplog.at_level(logging.DEBUG), TestClient(app) as c:
        card = c.get("/v1/kitchen/ask", params={"kind": "dish"}, headers=AUTH).json()
        assert card["rupees"] == "₹0.03" and card["token"]
        got = c.post("/v1/kitchen/ask", params={"kind": "dish", "token": card["token"]},
                     headers={**AUTH, "content-type": "image/jpeg"}, content=PHOTO)  # fmt: skip
        assert got.status_code == 200 and got.json()["names"] == ["Masala dosa", "Set dosa"]
        again = c.post("/v1/kitchen/ask", params={"kind": "dish", "token": card["token"]},
                       headers={**AUTH, "content-type": "image/jpeg"}, content=PHOTO)  # fmt: skip
        assert again.status_code == 422  # the card was used: no second look
    assert len(provider.calls) == 1
    assert docs.sets == 0 and docs.log == []  # nothing written: no store, no audit document
    logged = " ".join(r.getMessage() + repr(r.__dict__) for r in caplog.records)
    for mark in (b"R9A-PHOTO-MARK", base64.b64encode(PHOTO)[:40], PHOTO[:64].hex().encode()):
        assert mark.decode() not in logged
    assert audited == []
    assert not any(isinstance(v, bytes | ImageBlock) for v in vars(asker).values())


def test_cant_look_reaches_the_card_as_its_own_words(settings: Settings) -> None:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    app.state.kitchen_vision = KitchenVisionApp(
        *stores(), ask=_ask(billing=Billing(refuse=True)), now=Clock()
    )
    with TestClient(app) as c:
        got = c.get("/v1/kitchen/ask", params={"kind": "dish"}, headers=AUTH)
    assert got.status_code == 409 and got.json()["error"] == "cant_look"
    assert "monthly limit" in got.json()["detail"] or "₹" in got.json()["detail"]
