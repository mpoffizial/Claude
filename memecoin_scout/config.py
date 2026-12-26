"""
Configuration for the Memecoin Scout.
All endpoints, rate limits, thresholds and alert settings live here.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path


def load_env_file(path: str = ".env") -> None:
    """Load KEY=VALUE lines into the environment. Existing variables win."""
    file = Path(path)
    if not file.is_file():
        return
    for line in file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.split(" #", 1)[0].strip().strip("'\"")
        if value:
            os.environ.setdefault(key.strip(), value)


@dataclass
class SourceConfig:
    """Free endpoints. Requests per minute stay below the published limits."""

    pumpportal_ws: str = "wss://pumpportal.fun/api/data"
    pumpfun_url: str = "https://frontend-api-v3.pump.fun"
    dexscreener_url: str = "https://api.dexscreener.com"
    geckoterminal_url: str = "https://api.geckoterminal.com/api/v2"
    rugcheck_url: str = "https://api.rugcheck.xyz"
    solana_rpc_url: str = field(
        default_factory=lambda: os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
    )
    google_trends_url: str = "https://trends.google.com"
    bluesky_url: str = "https://public.api.bsky.app"
    knowyourmeme_url: str = "https://knowyourmeme.com"
    telegram_url: str = "https://api.telegram.org"

    dexscreener_rpm: float = 200        # official limit: 300 (tokens, search)
    dexscreener_lists_rpm: float = 40   # official limit: 60 (profiles, boosts, metas)
    geckoterminal_rpm: float = 5        # measured; the documentation promises more
    pumpfun_rpm: float = 20
    rugcheck_rpm: float = 25
    solana_rpc_rpm: float = 120         # official limit: 240
    trends_rpm: float = 20

    google_trends_regions: tuple = ("US", "GB", "CA", "AU", "IN", "DE")


@dataclass
class NarrativeConfig:
    """When does a topic count as a new narrative?"""

    window_minutes: float = 30
    history_hours: float = 24
    min_creators: int = 5               # different creators launching the same topic
    min_surprise: float = 10.0          # log-likelihood ratio against the normal rate
    active_hours: float = 6             # a narrative stays "hot" this long after its last burst


@dataclass
class CandidateConfig:
    """Cheap first filter. Only coins that pass it get the expensive deep check."""

    min_mcap_usd: float = 8_000
    max_mcap_usd: float = 3_000_000     # above this it is no longer early
    min_volume_h1_usd: float = 5_000    # proportionally less in the first five minutes
    min_buys_h1: int = 40
    min_trades_m5: int = 5              # must still be trading right now
    max_drop_h1_pct: float = -50        # already crashing
    awakening_min_age_hours: float = 24
    awakening_factor: float = 4.0       # last hour against the average hour before
    recheck_minutes: float = 5          # very young coins are checked more often
    max_watch_hours: float = 6          # stop re-evaluating fresh coins after this


@dataclass
class SafetyConfig:
    """Knock-out limits. One hit is enough to never send an alert."""

    max_top10_pct: float = 45
    min_top10_pct: float = 2            # on a bonding curve; less means everyone has sold again
    max_single_holder_pct: float = 15
    max_dev_pct: float = 15
    max_insider_pct: float = 30
    max_twin_wallets: int = 4           # more big holders with equal balances are one person
    min_dex_liquidity_usd: float = 3_000
    min_lp_locked_pct: float = 50
    min_graduation_seconds: float = 60  # faster means one buyer bought the whole curve
    min_seller_share: float = 0.12      # fewer sellers per buyer means staged trading
    max_trades_per_trader: float = 8    # more trades per wallet and hour are made by bots
    min_holders_per_buyer: float = 0.5  # fewer means that most buyers sold right away
    max_holders_per_buy: float = 2      # more means that most holders got the coin as a gift


@dataclass
class OutcomeConfig:
    """How success is measured. Used for the report and for learning."""

    winner_multiple: float = 5.0        # "winner" = at least 5x ...
    horizon_hours: float = 24           # ... within 24 hours
    follow_days: float = 7              # alerted coins are followed this long
    reaction_seconds: float = 60        # entry price = price one minute after the signal
    trailing_stop: float = 0.3          # warn, and sell in the report, this far below the peak
    cost_per_side: float = 0.03         # fees and slippage per buy or sell


@dataclass
class LearningConfig:
    min_samples: int = 400              # settled candidates before a model is trained
    min_winners: int = 30
    min_test_winners: int = 10
    test_share: float = 0.3             # newest 30 % are never used for training
    retrain_hours: float = 12


@dataclass
class AlertConfig:
    max_per_day: int = 24               # only about this many, the best of all coins of a day
    min_score: float = 50               # never fewer points than this
    min_score_at_start: float = 55      # while there are too few coins to compare with
    raise_per_alert: float = 1          # points more for every alert of the last hour
    take_off: tuple = (2.5, 8)          # a rise since the first check that is reported as well,
    take_off_min_score: float = 25      # with at least this many points
    max_take_offs_per_hour: int = 3     # young coins only, old ones count as max_per_day
    min_data_share: float = 0.6         # share of the score that rests on real data
    theme_cooldown_hours: float = 3     # one alert per theme, unless a much bigger coin appears
    milestones: tuple = (2, 5, 10, 25, 50, 100)
    telegram_token: str = field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    telegram_chat_id: str = field(default_factory=lambda: os.getenv("TELEGRAM_CHAT_ID", ""))


@dataclass
class ScoutConfig:
    data_dir: str = "memecoin_data"
    dashboard: bool = True
    sources: SourceConfig = field(default_factory=SourceConfig)
    narrative: NarrativeConfig = field(default_factory=NarrativeConfig)
    candidate: CandidateConfig = field(default_factory=CandidateConfig)
    safety: SafetyConfig = field(default_factory=SafetyConfig)
    outcome: OutcomeConfig = field(default_factory=OutcomeConfig)
    learning: LearningConfig = field(default_factory=LearningConfig)
    alerts: AlertConfig = field(default_factory=AlertConfig)

    @property
    def db_path(self) -> str:
        return str(Path(self.data_dir) / "scout.db")
