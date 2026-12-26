"""Data structures passed between the modules."""

from dataclasses import dataclass, field
from typing import Optional

# Bonding curves of the launchpads, as DexScreener and GeckoTerminal call them
CURVES = {
    "pumpfun", "launchlab", "raydiumlaunchlab", "meteoradbc", "moonshot", "moonit", "boopfun",
}


DEAD_VOLUME = 300       # dollars per hour; below this nobody trades the coin any more
EMPTY_POOL = 500        # dollars; with less in the pool nobody can sell anything


def is_curve(dex: str) -> bool:
    return dex.replace("-", "") in CURVES


@dataclass
class Launch:
    """A coin as first reported by one of the discovery sources."""

    mint: str
    name: str
    symbol: str
    source: str
    created_at: Optional[float] = None
    creator: str = ""
    dev_pct: Optional[float] = None     # share of supply the creator bought at launch
    twitter: str = ""
    telegram: str = ""
    website: str = ""
    pair: str = ""


@dataclass
class Market:
    """One market snapshot. None means "not reported", never zero."""

    mint: str
    pair: str
    dex: str
    ts: float
    price: float
    price_sol: Optional[float] = None   # only if the coin is traded against SOL
    mcap: Optional[float] = None
    liquidity: Optional[float] = None
    volume_m5: Optional[float] = None
    volume_h1: Optional[float] = None
    volume_h24: Optional[float] = None
    buys_m5: Optional[float] = None
    sells_m5: Optional[float] = None
    buys_h1: Optional[float] = None
    sells_h1: Optional[float] = None
    change_m5: Optional[float] = None
    change_h1: Optional[float] = None
    pair_created_at: Optional[float] = None
    coin_created_at: Optional[float] = None     # only known if all its pools were asked for
    name: str = ""
    symbol: str = ""
    twitter: str = ""
    telegram: str = ""
    website: str = ""
    boosted: bool = False
    # Unique wallets, only GeckoTerminal reports them
    buyers_h1: Optional[float] = None
    sellers_h1: Optional[float] = None

    @property
    def on_curve(self) -> bool:
        """Still on the launchpad's bonding curve, so there is no pool to drain yet."""
        return is_curve(self.dex)

    @property
    def on_chain(self) -> bool:
        """The chain can be asked for the current price, without DexScreener's delay."""
        return bool(self.pair and self.price_sol) and (self.on_curve or self.dex == "pumpswap")

    def move_to(self, price_sol: float) -> None:
        """Correct everything that depends on the price once a newer one is known."""
        factor = price_sol / self.price_sol
        self.price, self.price_sol = self.price * factor, price_sol
        if self.mcap is not None:
            self.mcap *= factor
        if self.change_m5 is not None:
            self.change_m5 = (100 + self.change_m5) * factor - 100
        if self.change_h1 is not None:
            self.change_h1 = (100 + self.change_h1) * factor - 100

    @property
    def trades_per_trader(self) -> Optional[float]:
        """Trades of the last hour per wallet. Bots that fake volume trade all the time."""
        if self.buyers_h1 is None or self.sellers_h1 is None:
            return None
        trades = (self.buys_h1 or 0) + (self.sells_h1 or 0)
        return trades / max(self.buyers_h1, self.sellers_h1, 1)

    @property
    def drained(self) -> bool:
        """
        The money was pulled out of the pool. Whatever price is shown now, even a
        hundredfold one, is a leftover at which nobody can sell.
        """
        return not self.on_curve and self.liquidity is not None and self.liquidity < EMPTY_POOL


@dataclass
class SafetyData:
    """Raw facts from RugCheck and the Solana chain. None means unknown."""

    rugcheck_ok: bool = False
    onchain_ok: bool = False
    mint_authority: Optional[bool] = None
    freeze_authority: Optional[bool] = None
    dangerous_extensions: list = field(default_factory=list)
    rugged: bool = False
    rug_score: Optional[float] = None
    danger_flags: list = field(default_factory=list)        # complete sentences
    top10_pct: Optional[float] = None
    max_holder_pct: Optional[float] = None
    dev_pct: Optional[float] = None
    insider_pct: Optional[float] = None
    holders: Optional[float] = None
    top_wallets: list = field(default_factory=list)         # biggest holders, no pools
    twin_wallets: Optional[int] = None      # so many of them own exactly the same amount of SOL
    empty_wallets_pct: Optional[float] = None   # share of them that own hardly any SOL
    lp_locked_pct: Optional[float] = None


@dataclass
class ScoreCard:
    points: float                       # result of the hand-made point system
    score: float                        # what alerts use; includes the model once it is active
    parts: dict                         # category -> (points, maximum)
    reasons: list                       # what speaks for the coin
    concerns: list                      # what speaks against it
    data_share: float                   # share of the score that rests on real data
    win_probability: Optional[float] = None


@dataclass
class Coin:
    """Everything the scout knows about a coin it is currently watching."""

    mint: str
    name: str
    symbol: str
    source: str
    first_seen: float
    created_at: Optional[float] = None
    creator: str = ""
    dev_pct: Optional[float] = None
    twitter: str = ""
    telegram: str = ""
    website: str = ""
    pair: str = ""
    migrated_at: Optional[float] = None

    watched_since: float = 0.0          # start of this observation, not of the coin
    next_check: float = 0.0             # next market lookup
    live_checked: float = 0.0           # last look at its bonding curve on the chain
    market: Optional[Market] = None
    peak_mcap: float = 0.0              # highest market cap seen so far

    # Set once the coin shows enough traction to be examined closely
    candidate_since: Optional[float] = None
    evaluate_until: float = 0.0         # prolonged whenever the coin is found again
    next_deep_check: float = 0.0
    examined_at: float = 0.0            # end of the last check, infinite during a check
    snapshot_id: Optional[int] = None
    first_mcap: Optional[float] = None  # market cap at the first check it passed
    took_off: bool = False              # it has multiplied since then
    safety: Optional[SafetyData] = None
    safety_ts: float = 0.0
    blocks: list = field(default_factory=list)      # knock-out reasons
    card: Optional[ScoreCard] = None
    proven_wallets: Optional[int] = None

    proposal: Optional[tuple] = None    # (time, price): will be reported if the price holds

    # Set once the user was alerted
    alerted_at: Optional[float] = None
    alert_price: Optional[float] = None
    alert_liquidity: Optional[float] = None
    alert_peak: float = 1.0             # highest multiple since the alert
    milestone: float = 1.0              # last multiple the user was told about
    crash_warned: bool = False

    @property
    def links(self) -> str:
        return " ".join(link for link in (self.twitter, self.telegram, self.website) if link)

    def age(self, now: float) -> Optional[float]:
        return None if self.created_at is None else max(0.0, now - self.created_at)
