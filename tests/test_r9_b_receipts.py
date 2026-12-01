# tests/test_r9_b_receipts.py -- R9 builder B, row 175's receipts half (docs/plans/r9-kitchen.md
# v9.0.1 sections 2.1, 4.5, D12; ROWS.md: "Receipts read from email like parcels."): the item names
# of R11's authenticated grocery mails (jarvis.helpers.kitchen.receipts.item_lines, items_of) and
# the unticked proposals of the last 7 days (jarvis.helpers.kitchen.receipt_items.ReceiptItems,
# the port `ReceiptLines`), and the proposals route once B's port is wired.
#   - names only: never a price, a quantity, a pack size, a card, an address or a phone number;
#     totals, fees, payments, greetings and an injected instruction are never items;
#   - only a mail of the fixed merchants that Gmail vouched for, never a cancelled order's;
#   - read only when he switched receipts on and his permission rows allow it (fail closed), with
#     one kind-only audit line; Google not linked offers nothing;
#   - nothing is kept: the store holds after the read exactly what it held before;
#   - what his pantry already has is left out; newest mail first; deduplicated.
# Synthetic mails only (tests/r9_fakes_b.py and R11's tests/fixtures/r11 receipts).
from __future__ import annotations

import logging
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r9_fakes import KEY, UID, Clock, stores
from r9_fakes_b import BIGBASKET, BLINKIT, INJECTED, SPOOFED, ZEPTO_CANCELLED, FakeGoogle, FakeReads
from r11_fakes_d import eml

from jarvis.config import Settings
from jarvis.helpers.kitchen.models import Kitchen
from jarvis.helpers.kitchen.receipt_items import DAYS, JOB, ReceiptItems
from jarvis.helpers.kitchen.receipts import MERCHANTS, item_lines, items_of
from jarvis.helpers.kitchen.store import KitchenStore, SpendStore
from jarvis.keyring import Keyring
from jarvis.meals.ports import Proposal, ReceiptLines
from jarvis.storage.docs import MemoryDocs

TZ = "Asia/Kolkata"
TOKEN = "r9-b-receipts-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


# ---- item lines: names only ----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("merchant", "text", "names"),
    [
        ("bigbasket", "Items: Toor dal 1 kg, Onions 2 kg, Tomatoes 1 kg\nOrder Total: Rs. 1,234.50",
         ("Toor dal", "Onions", "Tomatoes")),
        ("blinkit", "Order ID: BLK-7788\nMilk 1 L, Curd 400 g, Bread\nGrand Total: ₹456",
         ("Milk", "Curd", "Bread")),
        ("Blinkit", "Your order summary\nAmul Taaza Toned Milk (500 ml) × 2   ₹56\nBrown Bread"
         "\n₹ 40"
         "\nItem total ₹96", ("Amul Taaza Toned Milk", "Brown Bread")),
        ("zepto", "1. Ragi flour 500 g   Qty: 2   Rs 120\n2. Coconut oil 1 L   Qty 1   Rs 210",
         ("Ragi flour", "Coconut oil")),
        ("jiomart", "Items\nSugar 1 kg ₹ 48\nsugar 1 kg ₹ 48\nSUGAR ₹ 48", ("Sugar",)),
        ("instamart", "Instamart order IM-3030 delivered in 9 minutes.\nTotal paid: ₹300", ()),
        ("bigbasket", "Hello,\nThanks for shopping!\nDelivery fee ₹ 25\nDiscount -₹ 10\n"
         "You saved ₹ 30\nPaid by card ending 1111.", ()),
        ("nobody", "Items: Rice 1 kg, Dal ₹ 90", ()),  # not a merchant of the fixed list
    ],
)  # fmt: skip
def test_the_item_names_of_one_receipt_are_names_only(
    merchant: str, text: str, names: tuple[str, ...]
) -> None:
    assert item_lines(text, merchant) == names


def test_a_name_never_holds_a_price_a_card_an_address_or_a_phone() -> None:
    body = (
        "Your order summary\nPaneer 200 g ₹ 90\nPayment: Credit card 4111 1111 1111 1111\n"
        "Deliver to: 12 Main Road, Some Nagar, Phone 98765 43210\nCustomer care: help@shop.example"
        "\nItems: Card holder gift 1 pcs, Visit www.shop.example ₹ 1"
    )
    got = item_lines(body, "blinkit")
    assert got == ("Paneer",)
    for name in got:
        assert not any(ch.isdigit() for ch in name) and "₹" not in name and "@" not in name


def test_an_injected_instruction_is_never_an_item() -> None:
    got = items_of(INJECTED, tz=TZ)
    assert got is not None and got[2] == ("Rice",)
    r11 = items_of(eml("d_receipt_injected.eml"), tz=TZ)
    assert r11 is not None and r11[2] == ()


def test_only_an_authenticated_merchant_mail_offers_items_and_never_a_cancelled_order() -> None:
    assert items_of(SPOOFED, tz=TZ) is None  # Gmail didn't vouch for it
    assert items_of(ZEPTO_CANCELLED, tz=TZ) is None
    for name in ("d_receipt_unknown_sender.eml", "d_receipt_unaligned.eml",
                 "d_receipt_swiggy_food.eml", "d_receipt_zepto_cancelled.eml"):  # fmt: skip
        assert items_of(eml(name), tz=TZ) is None, name
    got = items_of(eml("d_receipt_bigbasket_nov.eml"), tz=TZ)
    assert got is not None and got[0].key == "bigbasket" and got[1].isoformat() == "2026-11-03"
    assert got[2] == ("Toor dal", "Onions", "Tomatoes")
    blinkit = items_of(eml("d_receipt_blinkit_nov.eml"), tz=TZ)
    assert blinkit is not None and blinkit[2] == ("Milk", "Curd", "Bread")
    assert all(m.key for m in MERCHANTS)


# ---- the proposals: read only when allowed, nothing kept ----------------------------------------
async def _rig(
    *, on: bool = True, ok: bool = True, linked: bool = True, pantry: tuple[str, ...] = ()
) -> tuple[ReceiptItems, FakeGoogle, FakeReads, MemoryDocs]:
    docs, ring = MemoryDocs(), Keyring(KEY)
    spend = SpendStore(docs, ring, now=Clock())
    await spend.set_scan(UID, lambda s: s.model_copy(update={"on": on}))
    kitchen = KitchenStore(docs, ring, now=Clock())
    await kitchen.change(UID, lambda _: Kitchen(pantry=pantry))
    google = FakeGoogle([BIGBASKET, BLINKIT, ZEPTO_CANCELLED, SPOOFED], fail=set(), linked=linked)
    reads = FakeReads(ok=ok)
    items = ReceiptItems(spend, google=google, reads=reads, kitchen=kitchen, tz=TZ)  # type: ignore[arg-type]
    return items, google, reads, docs


async def test_the_last_seven_days_items_are_offered_newest_first_without_his_pantry(
    caplog: pytest.LogCaptureFixture,
) -> None:
    items, google, reads, docs = await _rig(pantry=("onion", "brown bread"))
    port: ReceiptLines = items
    before = (docs.sets, docs.deletes)
    with caplog.at_level(logging.DEBUG):
        got = await port.proposals(UID)
    names = ["Amul Taaza Toned Milk", "Fresh Onion", "Toor dal", "Tomatoes"]  # Onions: his
    assert [p.name for p in got] == names
    assert got[0] == Proposal("Amul Taaza Toned Milk", "Blinkit", "2026-12-01")
    assert {p.merchant for p in got} == {"Blinkit", "BigBasket"}
    assert f"newer_than:{DAYS}d" in str(google.asked[0][1])
    assert reads.asked == [(UID, ("gmail_search", "spend_month"), JOB)]
    assert reads.lines == [("gmail_search", JOB, "executed", "")]
    assert (docs.sets, docs.deletes) == before  # nothing kept: not a name, not a count
    for rec in caplog.records:
        text = rec.getMessage() + str(vars(rec))
        assert "Toor" not in text and "Blinkit" not in text


@pytest.mark.parametrize(
    "rig", [{"on": False}, {"ok": False}, {"linked": False}], ids=["off", "refused", "unlinked"]
)
async def test_without_his_switch_his_rows_or_google_nothing_is_offered(
    rig: dict[str, Any],
) -> None:
    items, google, reads, _ = await _rig(**rig)
    assert await items.proposals(UID) == ()
    if not rig.get("linked", True):
        assert reads.lines == [("gmail_search", JOB, "error", "not linked")]
    else:
        assert google.asked == []  # no read at all


async def test_no_key_no_google_or_no_governed_path_offers_nothing() -> None:
    docs = MemoryDocs()
    unsealed = ReceiptItems(SpendStore(docs, None, now=Clock()), google=FakeGoogle([]),  # type: ignore[arg-type]
                            reads=FakeReads())  # type: ignore[arg-type]  # fmt: skip
    assert await unsealed.proposals(UID) == ()
    spend = SpendStore(docs, Keyring(KEY), now=Clock())
    await spend.set_scan(UID, lambda s: s.model_copy(update={"on": True}))
    assert await ReceiptItems(spend, google=None, reads=FakeReads()).proposals(UID) == ()  # type: ignore[arg-type]
    assert (
        await ReceiptItems(spend, google=FakeGoogle([BIGBASKET]), reads=None).proposals(UID) == ()
    )  # type: ignore[arg-type]


async def test_a_mail_that_fails_to_read_never_hides_the_others() -> None:
    items, google, _, _ = await _rig()
    google.fail.add("bk1")
    assert [p.name for p in await items.proposals(UID)] == ["Toor dal", "Onions", "Tomatoes"]


def test_the_proposals_route_answers_from_the_port(settings: Settings) -> None:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes

    class Port:
        def item_lines(self, text: str, merchant: str) -> tuple[str, ...]:
            return item_lines(text, merchant)

        async def proposals(self, uid: str) -> tuple[Proposal, ...]:
            return (Proposal("Toor dal", "BigBasket", "2026-11-30"),)

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    meals, dishes, products = stores()
    app.state.kitchen_vision = KitchenVisionApp(meals, dishes, products, receipts=Port(),
                                                now=Clock())  # fmt: skip
    with TestClient(app) as c:
        got = c.get("/v1/kitchen/proposals", headers=AUTH)
    assert got.status_code == 200
    assert got.json() == {"proposals": [{"name": "Toor dal", "merchant": "BigBasket",
                                         "day": "2026-11-30"}]}  # fmt: skip
