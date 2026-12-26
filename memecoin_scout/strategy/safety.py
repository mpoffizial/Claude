"""
Scam filter. A coin with a single knock-out reason never triggers an alert,
no matter how good its score is.
"""

from typing import Iterator, Optional

from memecoin_scout.config import SafetyConfig
from memecoin_scout.models import Coin, Market

# Knock-out reasons that can only be seen in the number of different buyers and sellers
CROWD_SIGNS = ("Vorgetäuschter Handel", "Die meisten verkaufen sofort wieder")


def knock_outs(coin: Coin, config: SafetyConfig) -> list:
    """Reasons why this coin must not be alerted. Empty list means passed."""
    reasons = []
    data, market = coin.safety, coin.market

    if data is None or not (data.rugcheck_ok or data.onchain_ok):
        return ["Sicherheitsprüfung nicht möglich"]

    if data.mint_authority:
        reasons.append("Ersteller kann beliebig neue Coins drucken")
    if data.freeze_authority:
        reasons.append("Ersteller kann Wallets einfrieren")
    reasons += data.dangerous_extensions
    if data.rugged:
        reasons.append("RugCheck: bereits als Betrug erkannt")
    reasons += data.danger_flags

    for value, limit, text in (
        (data.top10_pct, config.max_top10_pct, "Top 10 halten"),
        (data.max_holder_pct, config.max_single_holder_pct, "Eine Wallet hält"),
        (data.dev_pct, config.max_dev_pct, "Ersteller hält"),
        (data.insider_pct, config.max_insider_pct, "Insider halten"),
    ):
        if value is not None and value > limit:
            reasons.append(f"{text} {value:.0f} %")

    if (data.twin_wallets or 0) > config.max_twin_wallets:
        reasons.append(f"Bot-Farm: {data.twin_wallets} große Halter mit exakt gleichem Guthaben")

    if market is not None:
        reasons += _staged_trading(market, config)
        if data.holders is not None:
            reasons += _strange_holders(data.holders, market, coin.age(market.ts), config)
        if market.buyers_h1 is None:
            # Missing numbers are no all-clear: what the last ones have shown still counts
            reasons += [reason for reason in coin.blocks if reason.startswith(CROWD_SIGNS)]
        if market.on_curve:
            if data.top10_pct is not None and data.top10_pct < config.min_top10_pct:
                reasons.append(f"Alles schon verkauft (Top 10 halten {data.top10_pct:.1f} %)")
        else:
            if market.liquidity is not None and market.liquidity < config.min_dex_liquidity_usd:
                reasons.append(f"Zu wenig Liquidität (${market.liquidity:.0f})")
            if data.lp_locked_pct is not None and data.lp_locked_pct < config.min_lp_locked_pct:
                reasons.append(f"Liquidität abziehbar (nur {data.lp_locked_pct:.0f} % gesperrt)")

    if coin.migrated_at and coin.created_at:
        seconds = coin.migrated_at - coin.created_at
        if seconds < config.min_graduation_seconds:
            reasons.append(f"In {seconds:.0f} s an die Börse gekauft (meist vom Ersteller selbst)")
    return reasons


def _staged_trading(market: Market, config: SafetyConfig) -> Iterator[str]:
    """Real crowds take profits. Here nobody can, or a few wallets do all the selling."""
    buyers, sellers = market.buyers_h1 or 0, market.sellers_h1
    if (market.buys_h1 or 0) >= 40 and market.sells_h1 == 0:
        yield "Niemand hat bisher verkauft (Verkauf evtl. gesperrt)"
    elif buyers >= 100 and sellers is not None and sellers < config.min_seller_share * buyers:
        yield f"Vorgetäuschter Handel: {buyers:.0f} Käufer, aber nur {sellers:.0f} Verkäufer"
    trades = market.trades_per_trader or 0
    if trades > config.max_trades_per_trader:
        yield f"Vorgetäuschter Handel: {trades:.0f} Trades je Wallet in 1 h"


def _strange_holders(holders: float, market: Market, age: Optional[float],
                     config: SafetyConfig) -> Iterator[str]:
    """Do the number of holders and the number of buyers belong together?"""
    buyers = market.buyers_h1 or 0
    if buyers >= 100 and holders < config.min_holders_per_buyer * buyers:
        yield (f"Die meisten verkaufen sofort wieder: {buyers:.0f} Käufer, "
               f"aber nur {holders:.0f} Halter")
        return
    # Only the first hour contains every purchase, and only if the coin stayed on the curve.
    # DexScreener's count is up to a minute old, which is too much right after the launch.
    complete = market.on_curve and age is not None and age < 3600
    if complete and (market.buyers_h1 is not None or age > 180):
        buys = max(market.buys_h1 or 0, buyers)
        if holders > config.max_holders_per_buy * max(buys, 50):
            yield f"Vorgetäuschte Halter: {holders:.0f} Halter bei nur {buys:.0f} Käufen"
