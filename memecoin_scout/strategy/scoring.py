"""
From raw data to features, and from features to a score of 0 to 100.

The weights are a starting point from published studies and a short live test
(see README). They are not proven. The learning module measures every feature
against real outcomes and takes over only if it does better.
"""

import math
from typing import Optional

from memecoin_scout.config import CandidateConfig
from memecoin_scout.data.trends import Topic
from memecoin_scout.models import Coin, ScoreCard
from memecoin_scout.strategy.narratives import Narrative
from memecoin_scout.utils import log_ramp, ramp

# feature -> German label for reports
FEATURES = {
    "buyers_h1": "verschiedene Käufer (1 h)",
    "buyers_per_min": "neue Käufer pro Minute",
    "buyer_seller_ratio": "Käufer je Verkäufer",
    "acceleration": "Tempo: letzte 5 min gegen 1 h",
    "awakening": "Tempo: letzte Stunde gegen 24 h",
    "usd_per_buyer": "Volumen je Käufer ($)",
    "trades_per_trader": "Trades je Wallet (Bots)",
    "turnover_h1": "Stundenvolumen / Marktwert",
    "mcap": "Marktwert ($)",
    "age_min": "Alter (min)",
    "change_m5": "Kurs 5 min (%)",
    "change_h1": "Kurs 1 h (%)",
    "peak_share": "Kurs gegen bisheriges Hoch",
    "top10_pct": "Anteil Top 10 (%)",
    "max_holder_pct": "größte Wallet (%)",
    "dev_pct": "Anteil Ersteller (%)",
    "insider_pct": "Anteil Insider (%)",
    "holders": "Anzahl Halter",
    "holders_per_buyer": "Halter je Käufer",
    "twin_wallets": "große Halter mit gleichem Guthaben",
    "empty_wallets_pct": "leere Wallets unter Haltern (%)",
    "rug_score": "RugCheck-Risiko",
    "telegram": "Telegram verlinkt",
    "twitter": "X/Twitter verlinkt",
    "website": "Website verlinkt",
    "boosted": "DexScreener-Werbung",
    "narrative": "Stärke der Themenwelle",
    "external_trend": "Trend außerhalb von Krypto",
    "theme_share": "Anteil am Volumen des Themas",
    "meta_heat": "Thema gewinnt gerade",
    "copies": "Coins mit gleichem Namen",
    "earlier_copies": "Vorgänger mit gleichem Namen und Links",
    "creator_launches": "frühere Coins des Erstellers",
    "creator_wins": "Gewinner des Erstellers",
    "proven_wallets": "Gewinner-Wallets unter den Haltern",
    "migrated": "schon an der Börse",
}


def _ratio(a: Optional[float], b: Optional[float]) -> Optional[float]:
    return None if a is None or b is None else (a + 1) / (b + 1)


def build_features(
    coin: Coin,
    now: float,
    narrative: Optional[Narrative] = None,
    topic: Optional[Topic] = None,
    theme_share: Optional[float] = None,
    meta_heat: float = 0.0,
    copies: int = 0,
    earlier_copies: int = 0,
    creator_launches: Optional[int] = None,
    creator_wins: Optional[int] = None,
) -> dict:
    """Everything known at this moment. None means unknown."""
    m, s = coin.market, coin.safety
    age = coin.age(now)
    minutes = None if age is None else age / 60

    # Prefer unique wallets; plain trade counts are easy to inflate
    buyers, sellers = m.buyers_h1, m.sellers_h1
    ratio = _ratio(buyers, sellers) if buyers is not None else _ratio(m.buys_h1, m.sells_h1)

    acceleration = None
    if minutes is not None and minutes >= 20 and m.volume_h1:
        acceleration = (m.volume_m5 or 0) * 12 / m.volume_h1
    awakening = None
    if minutes is not None and minutes >= 24 * 60 and m.volume_h24:
        before = max(m.volume_h24 - (m.volume_h1 or 0), 0) / 23
        awakening = (m.volume_h1 or 0) / max(before, 50.0)

    pace, crowd = None, buyers
    holders = s.holders if s else None
    if crowd is None and holders is not None and m.on_curve and age is not None and age < 3600:
        crowd = min(holders, m.buys_h1 or 0)    # nearly the same for a coin this young
    if crowd is not None:
        # Buyers are counted per pool, and the pool on the exchange is younger than the coin.
        # If neither age is known, they had the whole hour.
        pool = None if m.pair_created_at is None else (now - m.pair_created_at) / 60
        span = max(min([60, *(known for known in (minutes, pool) if known is not None)]), 1)
        pace = crowd / span
        if m.buys_h1:       # a coin that woke up ten minutes ago did not need the whole hour
            pace = max(pace, crowd * (m.buys_m5 or 0) / m.buys_h1 / min(span, 5))

    dev_pct = s.dev_pct if s and s.dev_pct is not None else coin.dev_pct
    return {
        "buyers_h1": buyers,
        "buyers_per_min": pace,
        "buyer_seller_ratio": ratio,
        "acceleration": acceleration,
        "awakening": awakening,
        "usd_per_buyer": None if not crowd else (m.volume_h1 or 0) / crowd,
        "trades_per_trader": m.trades_per_trader,
        "turnover_h1": None if not m.mcap else (m.volume_h1 or 0) / m.mcap,
        "mcap": m.mcap,
        "age_min": minutes,
        "change_m5": m.change_m5,
        "change_h1": m.change_h1,
        "peak_share": m.mcap / coin.peak_mcap if m.mcap and coin.peak_mcap else None,
        "top10_pct": s.top10_pct if s else None,
        "max_holder_pct": s.max_holder_pct if s else None,
        "dev_pct": dev_pct,
        "insider_pct": s.insider_pct if s else None,
        "holders": holders,
        "holders_per_buyer": None if holders is None or not buyers else holders / buyers,
        "twin_wallets": s.twin_wallets if s else None,
        "empty_wallets_pct": s.empty_wallets_pct if s else None,
        "rug_score": s.rug_score if s else None,
        "telegram": float(bool(coin.telegram)),
        "twitter": float(bool(coin.twitter)),
        "website": float(bool(coin.website)),
        "boosted": float(m.boosted),
        "narrative": narrative.strength if narrative else 0.0,
        "external_trend": topic.weight if topic else 0.0,
        "theme_share": theme_share,
        "meta_heat": meta_heat,
        "copies": float(copies),
        "earlier_copies": float(earlier_copies),
        "creator_launches": creator_launches,
        "creator_wins": creator_wins,
        "proven_wallets": coin.proven_wallets,
        "migrated": float(not m.on_curve),
    }


def is_candidate(coin: Coin, now: float, config: CandidateConfig) -> bool:
    """Cheap traction filter on market data alone."""
    m = coin.market
    if m is None or m.mcap is None:
        return False
    if not config.min_mcap_usd <= m.mcap <= config.max_mcap_usd:
        return False
    age = coin.age(now)
    # Nobody can expect the same volume after one minute as after five
    so_far = 1.0 if age is None else min(1.0, max(age, 60) / 300)
    if (m.volume_h1 or 0) < config.min_volume_h1_usd * so_far:
        return False
    if (m.buys_h1 or 0) < config.min_buys_h1:
        return False
    if (m.buys_m5 or 0) + (m.sells_m5 or 0) < config.min_trades_m5:
        return False
    if (m.change_h1 or 0) < config.max_drop_h1_pct:
        return False
    if age is not None and age > config.awakening_min_age_hours * 3600:
        awakening = build_features(coin, now)["awakening"] or 0
        return awakening >= config.awakening_factor
    return True


NEUTRAL = 0.35      # an unknown value counts as a below-average one, not as zero
TINY_BUYS = 35      # dollars per buyer; so little is spent by bot farms, not by people


def _tiny_buys(f: dict) -> bool:
    """Suspicious, except in the first minutes when a coin costs next to nothing."""
    young = f["age_min"] is not None and f["age_min"] < 10
    return f["usd_per_buyer"] is not None and f["usd_per_buyer"] < TINY_BUYS and not young


def score_coin(f: dict, narrative: Optional[Narrative] = None,
               topic: Optional[Topic] = None) -> ScoreCard:
    """Transparent point system. Every reason names the number behind it."""
    parts: dict = {}
    known = 0.0

    def add(part: str, maximum: float, value: Optional[float]) -> float:
        nonlocal known
        if value is not None:
            known += maximum
        points = maximum * (NEUTRAL if value is None else value)
        have, total = parts.get(part, (0.0, 0.0))
        parts[part] = (have + points, total + maximum)
        return points

    # Demand: a crowd of small buyers beats a few big ones. In the first half of the
    # live test this separated the risers better than anything else, in the second half
    # it did not. More data has to decide, see learning.py. The ranges are those of real
    # candidates; what every candidate has does not help to choose between them.
    # Bots rush into every new coin, so its crowd must be bigger to stand out.
    new = f["awakening"] is None
    add("Nachfrage", 16, log_ramp(f["buyers_per_min"], *((10, 250) if new else (5, 100))))
    add("Nachfrage", 6, ramp(f["buyer_seller_ratio"], 1.0, 2.0))
    if not new:
        tempo = ramp(f["awakening"], 3, 12)
    elif f["acceleration"] is not None:
        tempo = ramp(f["acceleration"], 0.8, 2.0)
    else:
        tempo = ramp(f["change_m5"], 0, 100)
    add("Nachfrage", 6, tempo)
    small = log_ramp(f["usd_per_buyer"], *((150, 40) if new else (400, 80)))
    add("Nachfrage", 12, 0.0 if _tiny_buys(f) else small)
    add("Nachfrage", 6, ramp(f["trades_per_trader"], 4, 1))

    # Distribution: the scam filter stops the bad cases, the rest makes little difference
    add("Verteilung", 4, ramp(f["top10_pct"], 35, 12))
    add("Verteilung", 2, ramp(f["dev_pct"], 8, 1))
    add("Verteilung", 2, ramp(f["max_holder_pct"], 8, 2))
    add("Verteilung", 2, ramp(f["insider_pct"], 15, 0))

    # Theme: is it exploding, among coin creators or in the outside world?
    # Followers get little, because the money usually ends up in the leading coin.
    lead = 0.3 + 0.7 * (ramp(f["theme_share"], 0.1, 0.5) or 0.0)
    add("Trend", 18, max(f["narrative"], f["external_trend"]) * lead)
    add("Trend", 3, min(f["narrative"], f["external_trend"]))
    add("Trend", 4, f["meta_heat"])

    add("Community", 1, f["telegram"])      # used to matter, but new coins hardly have one
    add("Community", 2, f["twitter"])
    add("Community", 2, f["website"])

    wallets = f["proven_wallets"]
    add("Historie", 3, None if wallets is None else ramp(wallets, 0, 3))
    wins = f["creator_wins"]
    add("Historie", 3, None if wins is None else float(wins >= 1))

    # Most coins peak within minutes after the crowd arrives, so being early is half the game
    start = ramp(f["age_min"], 45, 5) if new else ramp(f["awakening"], 4, 12)
    add("Luft nach oben", 4, start)
    add("Luft nach oben", 4, log_ramp(f["mcap"], 500_000, 10_000))

    reasons, concerns, penalty = _explain(f, narrative, topic)
    total = max(0.0, min(100.0, sum(points for points, _ in parts.values()) - penalty))
    return ScoreCard(
        points=total,
        score=total,
        parts=parts,
        reasons=reasons,
        concerns=concerns,
        data_share=known / sum(maximum for _, maximum in parts.values()),
    )


def _explain(f: dict, narrative: Optional[Narrative], topic: Optional[Topic]) -> tuple:
    """Readable pros and cons, plus point deductions for clear warning signs."""
    pros, cons, penalty = [], [], 0.0
    share, copies = f["theme_share"], int(f["copies"])

    if narrative:
        pros.append(
            f"Thema „{narrative.label}“: bis zu {narrative.launches} Launches in 30 min, "
            f"{narrative.factor:.0f}x mehr als normal"
        )
    if topic:
        pros.append(f"Passt zum aktuellen Trend „{topic.label}“ ({topic.source})")
    if share is not None and copies and share >= 0.4:
        pros.append(f"Führender Coin des Themas ({share * 100:.0f} % des Volumens)")
    elif share is not None and share < 0.1:
        cons.append(f"Nur Mitläufer im Thema ({share * 100:.0f} % des Volumens)")
        penalty += 8
    if f["earlier_copies"] >= 4:
        # No deduction: two of the five biggest risers of the live test were such a restart
        cons.append(
            f"Serie: schon {f['earlier_copies']:.0f} Coins mit gleichem Namen und gleichen Links"
        )
    elif copies >= 5 and not narrative and not topic:
        cons.append(f"{copies} weitere Coins mit gleichem Namen")
        penalty += 4
    if f["meta_heat"] >= 0.5:
        pros.append("Themenbereich gewinnt gerade stark")

    if f["buyers_h1"] is not None:
        minutes = min(f["age_min"] or 60, 60)
        text = f"{f['buyers_h1']:.0f} verschiedene Käufer in {minutes:.0f} min"
        strong = (f["buyers_per_min"] or 0) >= 20
        (pros if strong else cons).append(text)
    else:
        cons.append("Zahl der Käufer nicht abrufbar, der Handel kann vorgetäuscht sein")
    ratio = f["buyer_seller_ratio"]
    if ratio is not None and ratio >= 1.4:
        pros.append(f"{ratio:.1f} Käufer je Verkäufer")
    elif ratio is not None and ratio < 0.9:
        cons.append("Mehr Verkäufer als Käufer")
        penalty += 4
    if f["awakening"] is not None and f["awakening"] >= 4:
        pros.append(f"Erwacht: {f['awakening']:.0f}x mehr Volumen als im Tagesschnitt")
    if f["trades_per_trader"] is not None and f["trades_per_trader"] >= 5:
        cons.append(f"{f['trades_per_trader']:.0f} Trades je Wallet, Verdacht auf Bots")
        penalty += 6
    if _tiny_buys(f):
        cons.append(f"Nur ${f['usd_per_buyer']:.0f} je Käufer, Verdacht auf Bot-Farm")
        penalty += 10
    elif f["usd_per_buyer"] is not None and f["usd_per_buyer"] <= 70:
        pros.append(f"Viele kleine Käufer (im Schnitt ${f['usd_per_buyer']:.0f})")
    elif f["usd_per_buyer"] is not None and f["usd_per_buyer"] >= 250:
        cons.append(f"Eher wenige große Käufer (im Schnitt ${f['usd_per_buyer']:.0f})")

    if f["top10_pct"] is not None:
        text = f"Top 10 halten {f['top10_pct']:.0f} %"
        (pros if f["top10_pct"] <= 22 else cons).append(text)
    if f["dev_pct"] is not None and f["dev_pct"] >= 5:
        cons.append(f"Ersteller hält {f['dev_pct']:.0f} %")
    if not f["telegram"] and not f["twitter"]:
        cons.append("Weder X noch Telegram verlinkt")
        penalty += 4
    if f["creator_wins"]:
        pros.append("Ersteller hatte schon einen Gewinner-Coin")
    elif (f["creator_launches"] or 0) >= 5:
        cons.append(f"Ersteller hat schon {f['creator_launches']:.0f} Coins ohne Erfolg gestartet")
        penalty += 3
    if f["proven_wallets"]:
        pros.append(f"{f['proven_wallets']:.0f} Wallets aus früheren Gewinnern sind drin")
    if f["change_h1"] is not None and f["change_h1"] >= 500:
        cons.append(f"In 1 h schon +{f['change_h1']:.0f} %, hohes Rückschlagrisiko")
    return pros, cons, penalty


def feature_value(name: str, value: Optional[float]) -> float:
    """Transform for the model: heavy-tailed values on a log scale."""
    if value is None:
        return math.nan
    if name in ("change_m5", "change_h1"):
        return math.copysign(math.log1p(min(abs(value), 5000) / 10), value)
    return math.log1p(max(value, 0.0))
