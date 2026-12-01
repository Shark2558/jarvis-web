# src/jarvis/meals/ask.py
"""R9 I0 stub, builder A's from then on (docs/plans/r9-kitchen.md v9.0.1 section 4.4, D4, ADR-66;
port `PaidLook`): "Ask Claude about this dish" (and the fridge seal's optional look, row 255).

`price(uid, kind)` gives the ₹ card (about ₹0.03 a tap on the fast brain, up to about ₹1 on a
larger one, from `jarvis.llm.pricing`) and a one-use token; it refuses with R11.1's `CantLook`
when No-AI is on, the monthly limit is reached or no seeing, non-training brain is set.
`ask(uid, kind, jpeg, token)` sends that ONE photo, only with that token, through R11.1's
`jarvis.picture.eyes.Eyes` (admitted, metered, the limit first, no tools, no conversation, fixed
instructions asking for at most 3 dish names in a fixed reply form); anything else in the reply is
`COULDNT_TELL`. The answer is a suggestion he confirms. The photo is held for the call alone and
is never written to a store, a log or the audit (A's test checks all three).

I0: every call raises `NotBuilt` (its route answers 501).
"""

from __future__ import annotations

from jarvis.meals.ports import AskKind, NotBuilt, PaidAnswer, PaidPrice
from jarvis.picture.eyes import Eyes

NAMES_MAX = 3


class DishAsk:
    """`PaidLook` over R11.1's picture path."""

    def __init__(self, eyes: Eyes) -> None:
        self.eyes = eyes

    async def price(self, uid: str, kind: AskKind) -> PaidPrice:
        raise NotBuilt()

    async def ask(self, uid: str, kind: AskKind, jpeg: bytes, token: str) -> PaidAnswer:
        raise NotBuilt()


__all__ = ["NAMES_MAX", "DishAsk"]
