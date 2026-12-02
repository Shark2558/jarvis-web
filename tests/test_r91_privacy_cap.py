# tests/test_r91_privacy_cap.py -- R9.1, after pull request #54's first checks (2 Dec 2026): the
# Privacy screen draws at most MAX_CARDS rows (console-privacy.js), a guard against a damaged or
# hostile answer. R9.1's two kitchen rows brought the server's real list to that cap, so any row
# after them (R18's call rows once the call desk is linked, the next release's rows) was silently
# left off the screen. The cap must stay well above the rows the server can send.
from __future__ import annotations

import base64
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from jarvis.api import create_app
from jarvis.config import Settings
from jarvis.llm.mock_provider import MockProvider
from jarvis.memory.inmemory import InMemorySessionStore

STATIC = Path(__file__).resolve().parents[1] / "src" / "jarvis" / "api" / "static"
KEY = SecretStr(base64.b64encode(bytes(range(91, 123))).decode())  # a made-up token key
HEADROOM = 30  # room for the next releases' rows before the cap is reached again


def _console_cap() -> int:
    js = (STATIC / "console-privacy.js").read_text(encoding="utf-8")
    found = re.search(r"const MAX_CARDS = (\d+);", js)
    assert found is not None, "console-privacy.js no longer names MAX_CARDS"
    return int(found.group(1))


@asynccontextmanager
async def _running(s: Settings) -> AsyncIterator[tuple[FastAPI, AsyncClient]]:
    app = create_app(s, provider=MockProvider(), store=InMemorySessionStore())
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield app, c


async def test_the_privacy_screen_draws_every_row_the_server_can_send(settings: Settings) -> None:
    sealed = settings.model_copy(update={"token_key": KEY})
    async with _running(sealed) as (app, _):
        rows = len(list(app.state.privacy.registry.ids()))
    cap = _console_cap()
    assert rows + HEADROOM <= cap, (
        f"the server registers {rows} Privacy rows; the screen draws at most {cap}: raise "
        f"MAX_CARDS in console-privacy.js so at least {HEADROOM} more rows fit"
    )


def test_the_console_still_caps_the_rows_it_draws() -> None:
    js = (STATIC / "console-privacy.js").read_text(encoding="utf-8")
    assert "arr(d.categories).slice(0, MAX_CARDS)" in js
    assert _console_cap() <= 200  # still a cap against a damaged or hostile answer
