"""
New coins as they are created.

PumpPortal pushes Pump.fun launches within about a second (free, no key), but
only about half of them. The Pump.fun list has all of them, plus social links.
"""

import asyncio
import json
import logging
from typing import Callable, Optional

import aiohttp

from memecoin_scout.data.http import Api
from memecoin_scout.models import Launch
from memecoin_scout.utils import Clock, as_dict, as_list, clean_text, is_mint, num

logger = logging.getLogger(__name__)

LAUNCHPAD_SUPPLY = 1_000_000_000    # Pump.fun and its clones mint one billion coins


def parse_stream_launch(message: dict, now: float) -> Optional[Launch]:
    mint = message.get("mint")
    if message.get("txType") != "create" or not is_mint(mint):
        return None
    dev_tokens = num(message.get("initialBuy"))
    pair = message.get("bondingCurveKey")
    return Launch(
        mint=mint,
        name=clean_text(message.get("name")),
        symbol=clean_text(message.get("symbol"), 16),
        source="pumpportal",
        created_at=now,
        creator=str(message.get("traderPublicKey") or ""),
        dev_pct=None if dev_tokens is None else dev_tokens / LAUNCHPAD_SUPPLY * 100,
        pair=pair if is_mint(pair) else "",
    )


def parse_listed_coin(row: dict) -> Optional[Launch]:
    mint = row.get("mint")
    if not is_mint(mint):
        return None
    created_ms = num(row.get("created_timestamp"))
    pair = row.get("bonding_curve")
    return Launch(
        mint=mint,
        name=clean_text(row.get("name")),
        symbol=clean_text(row.get("symbol"), 16),
        source="pumpfun",
        created_at=None if created_ms is None else created_ms / 1000,
        creator=str(row.get("creator") or ""),
        twitter=str(row.get("twitter") or ""),
        telegram=str(row.get("telegram") or ""),
        website=str(row.get("website") or ""),
        pair=pair if is_mint(pair) else "",
    )


class PumpPortalStream:
    """Live stream of launches and migrations. Reconnects on its own."""

    SILENCE_LIMIT = 120     # real seconds without any message before reconnecting

    def __init__(
        self,
        url: str,
        session: aiohttp.ClientSession,
        clock: Clock,
        on_launch: Callable[[Launch], None],
        on_migration: Callable[[str], None],
    ):
        self._url = url
        self._session = session
        self._clock = clock
        self._on_launch = on_launch
        self._on_migration = on_migration
        self.connected = False
        self.last_error = ""

    @property
    def status(self) -> str:
        if self.connected:
            return "ok"
        return f"gestört ({self.last_error})" if self.last_error else "wartet"

    async def run(self) -> None:
        delay = 1.0
        while True:
            try:
                async with self._session.ws_connect(self._url, heartbeat=30) as ws:
                    # The two free subscriptions; trade streams would need a paid key
                    await ws.send_json({"method": "subscribeNewToken"})
                    await ws.send_json({"method": "subscribeMigration"})
                    self.connected, delay = True, 1.0
                    while True:
                        message = await ws.receive(timeout=self.SILENCE_LIMIT)
                        if message.type != aiohttp.WSMsgType.TEXT:
                            break
                        self._handle(message.data)
                self.last_error = "Verbindung beendet"
            except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as error:
                self.last_error = type(error).__name__
            if self.connected:
                logger.warning("PumpPortal-Stream getrennt (%s), verbinde neu", self.last_error)
            self.connected = False
            await self._clock.sleep(delay)
            delay = min(delay * 2, 60.0)

    def _handle(self, data: str) -> None:
        try:
            message = as_dict(json.loads(data))
        except json.JSONDecodeError:
            return
        if message.get("txType") == "migrate" and is_mint(message.get("mint")):
            self._on_migration(message["mint"])
            return
        launch = parse_stream_launch(message, self._clock.now())
        if launch:
            self._on_launch(launch)


class PumpFunList:
    """Newest coins from the Pump.fun website API, about 60 per minute. Unofficial."""

    def __init__(self, api: Api):
        self._api = api

    async def newest(self, limit: int = 100) -> list:
        rows = await self._api.get(
            "/coins/search-unrestricted",
            {
                "limit": limit,
                "offset": 0,
                "sort": "created_timestamp",
                "order": "DESC",
                "includeNsfw": "false",
            },
        )
        launches = (parse_listed_coin(as_dict(row)) for row in as_list(rows))
        return [launch for launch in launches if launch]
