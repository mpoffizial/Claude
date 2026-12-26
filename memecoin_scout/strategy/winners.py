"""
Look back: how did coins start that became big?

Takes heavily traded Solana memecoins of the last 180 days and replays their
price history. This shows how much time there was to find them early. It can
not show how likely a coin is to win, because the countless coins that died
are missing from the list.
"""

from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np

from memecoin_scout.data.geckoterminal import GeckoTerminal
from memecoin_scout.data.launches import LAUNCHPAD_SUPPLY
from memecoin_scout.utils import Clock, fmt_age, fmt_usd

HOUR, DAY = 3600, 86400
BIG = 1_000_000                     # dollars market cap a coin must have reached
MIN_LIQUIDITY = 0.001               # share of the market cap that must be in the pool
MARKS = (1, 6, 24, 72)              # hours after the start
HOURLY_CANDLES = 1000               # the first 41 days in detail, after that daily


@dataclass
class Winner:
    name: str
    mcap_at: dict                   # hours after the start -> market cap
    hours_to_big: float             # until $1M was reached for the first time
    hours_to_peak: float
    peak: float


def replay(name: str, start: float, hourly: list, daily: list) -> Optional[Winner]:
    """Market cap milestones from candles. None if the coin never became big."""
    end_of_detail = hourly[-1][0] if hourly else start
    closes = [(ts + HOUR, close) for ts, _, _, _, close, _ in hourly if ts + HOUR > start]
    closes += [(ts + DAY, close) for ts, _, _, _, close, _ in daily if ts > end_of_detail]
    path = [((ts - start) / HOUR, close * LAUNCHPAD_SUPPLY) for ts, close in closes]
    big = [age for age, mcap in path if mcap >= BIG]
    if not big:
        return None
    peak_age, peak = max(path, key=lambda point: point[1])
    # Quiet hours have no candle, so take the last price known at that time
    mcap_at = {
        mark: [mcap for age, mcap in path if age <= mark + 0.5][-1]
        for mark in MARKS if path[0][0] <= mark + 0.5 and path[-1][0] >= mark
    }
    return Winner(name, mcap_at, big[0], peak_age, peak)


async def study(gecko: GeckoTerminal, clock: Clock, pages: int, progress: Callable) -> list:
    now = clock.now()

    async def insist(method: Callable, *arguments) -> list:
        """The free limit is easily hit. Waiting is better than losing a coin."""
        for _ in range(10):
            rows = await method(*arguments)
            if rows or gecko.healthy:
                return rows
            await clock.sleep(20)
        return []

    pools: dict = {}
    for page in range(1, pages + 1):
        found = await insist(gecko.top_pools, page)
        for duration in ("24h", "6h"):
            found += await insist(gecko.trending_pools, duration, page)
        for pool in found:
            if _is_memecoin(pool, now):
                known = pools.get(pool["mint"])
                if known is None or pool["created_at"] < known["created_at"]:
                    pools[pool["mint"]] = pool
        progress(f"Suche große Coins, Seite {page} von {pages}: {len(pools)} gefunden")

    winners = []
    for number, pool in enumerate(pools.values(), 1):
        start = pool["created_at"]
        hourly = await insist(
            gecko.candles, pool["pool"], "hour", HOURLY_CANDLES,
            min(now, start + HOURLY_CANDLES * HOUR),
        )
        daily = []
        if now - start > HOURLY_CANDLES * HOUR:
            daily = await insist(gecko.candles, pool["pool"], "day", 180)
        winner = replay(pool["name"], start, hourly, daily)
        if winner:
            winners.append(winner)
        progress(f"Lade Kursverlauf {number} von {len(pools)}")
    return winners


def _is_memecoin(pool: dict, now: float) -> bool:
    """
    Coins from launchpads have a supply of one billion. Others are not comparable.
    Seen live: "worth" 3.6 billion dollars with 0.3 million in the pool. Real coins
    have a hundredth of their value or more in there.
    """
    if not (pool["mint"] and pool["created_at"] and pool["price"] and pool["fdv"]):
        return False
    if (pool["liquidity"] or 0) < MIN_LIQUIDITY * pool["fdv"]:
        return False
    supply = pool["fdv"] / pool["price"]
    age = now - pool["created_at"]
    return (
        0.9 <= supply / LAUNCHPAD_SUPPLY <= 1.1
        and 3 * DAY <= age <= 180 * DAY
        and pool["fdv"] >= BIG / 5
    )


def describe(winners: list) -> str:
    if len(winners) < 5:
        return "Zu wenige große Coins gefunden, bitte später noch einmal versuchen."

    def middle(values: list, show: Callable) -> str:
        low, median, high = np.quantile(values, [0.25, 0.5, 0.75])
        return f"{show(median):>9}   (mittlere Hälfte: {show(low)} bis {show(high)})"

    def hours(value: float) -> str:
        return fmt_age(value * HOUR)

    lines = [
        f"SO STARTETEN {len(winners)} COINS, DIE ÜBER {fmt_usd(BIG)} WERT WURDEN", "=" * 74,
        "Zeit gerechnet ab dem Handelsstart an der Börse, typischer Coin (Median):", "",
    ]
    for mark in MARKS:
        values = [w.mcap_at[mark] for w in winners if mark in w.mcap_at]
        if values:
            lines.append(f"  Marktwert nach {mark:>2} h:        {middle(values, fmt_usd)}")
    to_big = [w.hours_to_big for w in winners]
    late = np.mean([value > 24 for value in to_big])
    growth = [w.peak / w.mcap_at[24] for w in winners if 24 in w.mcap_at]
    lines += [
        f"  Zeit bis {fmt_usd(BIG)}:           {middle(to_big, hours)}",
        f"  Zeit bis zum Höchststand:   {middle([w.hours_to_peak for w in winners], hours)}",
    ]
    if growth:
        lines.append(
            f"  Vom Kurs nach 24 h bis zum Höchststand: "
            f"{middle(growth, lambda value: f'{value:.1f}x').strip()}"
        )
    lines += [
        "",
        f"  {late * 100:.0f} % brauchten länger als einen Tag bis {fmt_usd(BIG)}.",
        "",
        "Achtung: Das ist ein Rückblick auf Gewinner. Auf jeden davon kommen Hunderte Coins,",
        "die genauso anfingen und wertlos wurden. Die Zahlen zeigen, wann man suchen muss,",
        "nicht, wie wahrscheinlich ein Gewinn ist.",
        "",
        f"  {'Coin':<28}{'nach 1 h':>10}{'nach 24 h':>11}{'Höchststand':>13}{'erreicht nach':>15}",
    ]
    for w in sorted(winners, key=lambda winner: winner.peak, reverse=True)[:25]:
        lines.append(
            f"  {w.name[:26]:<28}{fmt_usd(w.mcap_at.get(1)):>10}{fmt_usd(w.mcap_at.get(24)):>11}"
            f"{fmt_usd(w.peak):>13}{hours(w.hours_to_peak):>15}"
        )
    return "\n".join(lines)
