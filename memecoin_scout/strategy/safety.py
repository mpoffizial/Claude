"""
Scam filter. A coin with a single knock-out reason never triggers an alert,
no matter how good its score is.
"""

from memecoin_scout.config import SafetyConfig
from memecoin_scout.models import Coin


def knock_outs(coin: Coin, config: SafetyConfig, earlier_copies: int = 0) -> list:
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
        if (market.buys_h1 or 0) >= 40 and market.sells_h1 == 0:
            reasons.append("Niemand hat bisher verkauft (Verkauf evtl. gesperrt)")
        elif (market.buyers_h1 or 0) >= 100 and market.sellers_h1 is not None and (
            market.sellers_h1 < config.min_seller_share * market.buyers_h1
        ):
            # Real crowds take profits. Here a few wallets do all the selling.
            reasons.append(
                f"Vorgetäuschter Handel: {market.buyers_h1:.0f} Käufer, "
                f"aber nur {market.sellers_h1:.0f} Verkäufer"
            )
        if (market.trades_per_trader or 0) > config.max_trades_per_trader:
            reasons.append(
                f"Vorgetäuschter Handel: {market.trades_per_trader:.0f} Trades je Wallet in 1 h"
            )
        if data.holders is not None:
            first_hour = coin.created_at is not None and market.ts - coin.created_at < 3600
            if (market.buyers_h1 or 0) >= 100 and (
                data.holders < config.min_holders_per_buyer * market.buyers_h1
            ):
                reasons.append(
                    f"Fast alle verkaufen sofort wieder: {market.buyers_h1:.0f} Käufer, "
                    f"aber nur {data.holders:.0f} Halter"
                )
            elif first_hour and market.on_curve and market.buys_h1 is not None and (
                data.holders > config.max_holders_per_buy * max(market.buys_h1, 50)
            ):
                reasons.append(
                    f"Vorgetäuschte Halter: {data.holders:.0f} Halter bei nur "
                    f"{market.buys_h1:.0f} Käufen"
                )
        if not market.on_curve:
            if market.liquidity is not None and market.liquidity < config.min_dex_liquidity_usd:
                reasons.append(f"Zu wenig Liquidität (${market.liquidity:.0f})")
            if data.lp_locked_pct is not None and data.lp_locked_pct < config.min_lp_locked_pct:
                reasons.append(f"Liquidität abziehbar (nur {data.lp_locked_pct:.0f} % gesperrt)")

    if coin.migrated_at and coin.created_at:
        seconds = coin.migrated_at - coin.created_at
        if seconds < config.min_graduation_seconds:
            reasons.append(f"In {seconds:.0f} s an die Börse gekauft (meist vom Ersteller selbst)")

    if earlier_copies > config.max_earlier_copies:
        reasons.append(
            f"Serie: schon {earlier_copies} Coins mit gleichem Namen und gleichen Links"
        )
    return reasons
