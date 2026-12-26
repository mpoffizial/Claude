"""Small helpers shared by all modules."""

import asyncio
import math
import re
import time
import unicodedata
from typing import Any, Optional

_BASE58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_MINT_RE = re.compile(rf"^[{_BASE58}]{{32,44}}$")


class Clock:
    """Wall clock. Can run faster than real time, which the end-to-end test uses."""

    def __init__(self, speed: float = 1.0):
        self.speed = speed
        self._start = time.time()
        self._t0 = time.monotonic()

    def now(self) -> float:
        if self.speed == 1.0:
            return time.time()
        return self._start + (time.monotonic() - self._t0) * self.speed

    async def sleep(self, seconds: float) -> None:
        await asyncio.sleep(max(0.0, seconds) / self.speed)


def is_mint(value: Any) -> bool:
    """True for something that looks like a Solana address."""
    return isinstance(value, str) and bool(_MINT_RE.match(value))


def base58(raw: bytes) -> str:
    """32 bytes from the chain as a readable Solana address."""
    number, text = int.from_bytes(raw, "big"), ""
    while number:
        number, digit = divmod(number, 58)
        text = _BASE58[digit] + text
    return "1" * (len(raw) - len(raw.lstrip(b"\0"))) + text


def base58_bytes(address: str) -> bytes:
    """The other way round."""
    number = 0
    for char in address:
        number = number * 58 + _BASE58.index(char)
    return number.to_bytes(32, "big")


def num(value: Any, default: Optional[float] = None) -> Optional[float]:
    """Parse API numbers, which arrive as numbers, strings or null."""
    try:
        result = float(value)
    except (TypeError, ValueError):
        return default
    return result if math.isfinite(result) else default


def as_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def as_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def ramp(x: Optional[float], start: float, end: float) -> Optional[float]:
    """0 at start, 1 at end, linear in between. Works in both directions."""
    if x is None:
        return None
    return min(1.0, max(0.0, (x - start) / (end - start)))


def log_ramp(x: Optional[float], start: float, end: float) -> Optional[float]:
    if x is None:
        return None
    return ramp(math.log(max(x, 1e-9)), math.log(start), math.log(end))


def clean_text(value: Any, limit: int = 40) -> str:
    """
    Coin names are written by strangers. Drop control characters, terminal
    escapes and text-direction tricks before they reach a screen or a message.
    """
    text = "".join(
        ch if unicodedata.category(ch)[0] != "C" else " " for ch in str(value or "")
    )
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def fmt_usd(value: Optional[float]) -> str:
    if value is None:
        return "?"
    for size, unit in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(value) >= size:
            return f"${value / size:.1f}{unit}"
    return f"${value:.0f}"


def fmt_age(seconds: Optional[float]) -> str:
    if seconds is None:
        return "?"
    minutes = seconds / 60
    if minutes < 90:
        return f"{minutes:.0f} min"
    if minutes < 60 * 48:
        return f"{minutes / 60:.0f} h"
    return f"{minutes / 1440:.0f} Tage"
