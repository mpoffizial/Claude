"""
What became of a coin after the signal?

Measured the way a careful buyer would have felt it: entry one minute after
the signal, a price only counts if the next check a minute later was no lower,
and fees and slippage are deducted.
"""

from dataclasses import dataclass
from typing import Optional

from memecoin_scout.config import OutcomeConfig

MAX_ENTRY_DELAY = 10 * 60
MAX_GAP = 90 * 60           # longer gaps mean the bot was offline
MIN_GAP = 55                # reported coins are checked more often, which must not help them


@dataclass
class Outcome:
    max_multiple: float     # best price that lasted, relative to the entry
    end_multiple: float     # price at the end of the period
    exit_return: float      # profit of the simple selling rule, 0.5 = +50 %


def measure(path: list, signal_ts: float, config: OutcomeConfig) -> Optional[Outcome]:
    """
    path holds (timestamp, price), oldest first; a price of zero means that the
    pool was emptied. None if the bot missed too much.
    """
    start = signal_ts + config.reaction_seconds
    end = signal_ts + config.horizon_hours * 3600
    times: list = []
    prices: list = []
    for ts, price in path:
        if start <= ts <= end and (not times or ts - times[-1] >= MIN_GAP):
            times.append(ts)
            prices.append(price)
    if not times or times[0] > start + MAX_ENTRY_DELAY:
        return None
    times.append(end)
    if any(later - earlier > MAX_GAP for earlier, later in zip(times, times[1:])):
        return None
    if prices[0] <= 0:      # gone before anyone could react
        return Outcome(1.0, 0.0, -1.0)
    multiples = [price / prices[0] for price in prices]
    lasting = [min(pair) for pair in zip(multiples, multiples[1:])] or multiples
    return Outcome(
        max_multiple=max([1.0] + lasting),
        end_multiple=multiples[-1],
        exit_return=simple_exit(lasting, config.trailing_stop, config.cost_per_side),
    )


def simple_exit(multiples: list, stop: float, cost: float) -> float:
    """
    Sell half at 2x and the rest once the price is so far below its peak, or at
    the end of the period. Sells happen at the price seen then, not at the limit.
    """
    cash, position, peak = 0.0, 1.0, 1.0
    last = multiples[-1]
    for multiple in multiples:
        peak = max(peak, multiple)
        if multiple <= peak * (1 - stop):
            last = multiple
            break
        if position == 1.0 and multiple >= 2:
            cash, position = multiple / 2, 0.5
    return (cash + position * last) * (1 - cost) / (1 + cost) - 1
