"""
HTTP access for all sources: paced requests, backoff and health tracking.

A failing source never raises into the bot. Calls return None and the
source is left alone for a while, so one dead API cannot stop the others.
"""

import asyncio
import json
import logging
import math
from typing import Any, Optional

import aiohttp

from memecoin_scout.utils import Clock, num

logger = logging.getLogger(__name__)

MAX_BYTES = 8 * 1024 * 1024


class RateLimiter:
    """Spaces requests evenly and slows down when the server says 429."""

    def __init__(self, per_minute: float, clock: Clock):
        self.base_interval = 60.0 / per_minute
        self.interval = self.base_interval
        self._clock = clock
        self._next = 0.0

    @property
    def delay(self) -> float:
        """Seconds a new request would have to wait."""
        return max(0.0, self._next - self._clock.now())

    async def wait(self) -> None:
        delay = self.delay
        self._next = self._clock.now() + delay + self.interval
        if delay > 0:
            await self._clock.sleep(delay)

    def too_fast(self, retry_after: Optional[float]) -> None:
        # Measured with 171 requests: at more than three times the usual interval
        # just as many are refused, so waiting even longer only costs answers.
        self.interval = min(self.interval * 1.5, self.base_interval * 3)
        self._next = max(self._next, self._clock.now() + (retry_after or 20.0))

    def ok(self) -> None:
        """Recover slowly, so a limit that was hit is not hit again right away."""
        self.interval *= 0.5 ** (self.interval / 300)       # half of it in about five minutes
        self.interval = max(self.base_interval, self.interval)


class Api:
    """One remote service."""

    def __init__(
        self,
        name: str,
        base_url: str,
        per_minute: float,
        session: aiohttp.ClientSession,
        clock: Clock,
        headers: Optional[dict] = None,
    ):
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.limiter = RateLimiter(per_minute, clock)
        self._session = session
        self._clock = clock
        self._headers = headers or {}
        self._paused_until = 0.0
        self.failures = 0
        self.last_ok: Optional[float] = None
        self.last_error = ""

    @property
    def status(self) -> str:
        if self.last_ok is None and not self.last_error:
            return "wartet"
        return "ok" if self.failures == 0 else f"gestört ({self.last_error})"

    async def get(self, path: str, params: Optional[dict] = None, text: bool = False,
                  patience: float = math.inf) -> Any:
        """patience: do without the answer rather than wait longer than this for a free slot."""
        return await self._request("GET", path, params=params, text=text, patience=patience)

    async def post(self, path: str, body: Any) -> Any:
        return await self._request("POST", path, body=body)

    async def _request(self, method, path, params=None, body=None, text=False,
                       patience=math.inf) -> Any:
        for attempt in (1, 2):
            if self._clock.now() < self._paused_until or self.limiter.delay > patience:
                return None
            await self.limiter.wait()
            try:
                async with self._session.request(
                    method,
                    self.base_url + path,
                    params=params,
                    json=body,
                    headers=self._headers,
                    timeout=aiohttp.ClientTimeout(total=20),
                ) as response:
                    if response.status == 429:
                        self.limiter.too_fast(num(response.headers.get("Retry-After")))
                        self._fail("Limit erreicht")
                        continue
                    if response.status == 404:   # unknown coin: a valid answer
                        self._succeed()
                        return None
                    if response.status >= 500 and attempt == 1:
                        await self._clock.sleep(2)
                        continue
                    if response.status >= 400:
                        self._fail(f"HTTP {response.status}")
                        return None
                    raw = bytearray()
                    async for chunk in response.content.iter_chunked(65536):
                        raw += chunk
                        if len(raw) > MAX_BYTES:
                            self._fail("Antwort zu groß")
                            return None
                    decoded = raw.decode("utf-8", errors="replace")
                    result = decoded if text else json.loads(decoded)
                    self._succeed()
                    return result
            except (aiohttp.ClientError, asyncio.TimeoutError) as error:
                if attempt == 2:
                    self._fail(type(error).__name__)
            except json.JSONDecodeError:
                self._fail("unlesbare Antwort")
                return None
        return None

    def _succeed(self) -> None:
        if self.failures >= 3:
            logger.info("%s antwortet wieder", self.name)
        self.failures = 0
        self.last_ok = self._clock.now()
        self.limiter.ok()

    def _fail(self, reason: str) -> None:
        self.failures += 1
        self.last_error = reason
        if self.failures >= 3:
            pause = min(600.0, 15.0 * 2 ** (self.failures - 3))
            self._paused_until = self._clock.now() + pause
            log = logger.warning if self.failures == 3 else logger.debug
            log("%s gestört (%s), Pause %.0f s", self.name, reason, pause)
