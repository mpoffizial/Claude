"""
Live view in the terminal (needs the package "rich").
"""

import time

from rich import box
from rich.console import Group
from rich.table import Table
from rich.text import Text

from memecoin_scout.models import DEAD_VOLUME
from memecoin_scout.utils import clean_text, fmt_age, fmt_usd


def render(scout) -> Group:
    now = scout.clock.now()
    return Group(
        _header(scout, now), _candidates(scout, now), _narratives(scout, now),
        _alerts(scout), _sources(scout),
    )


def _table(title: str, *columns: str) -> Table:
    """A leading '>' aligns a column to the right."""
    table = Table(title=title, title_justify="left", title_style="bold", expand=True,
                  box=box.SIMPLE_HEAD, padding=(0, 1))
    for column in columns:
        numeric, name = column.startswith(">"), column.lstrip(">")
        table.add_column(name, justify="right" if numeric else "left", no_wrap=True,
                         min_width=max(len(name), 7 if numeric else 0))
    return table


def _header(scout, now: float) -> Text:
    text = Text()
    text.append(" Memecoin Scout ", style="bold black on yellow")
    text.append(
        f"  läuft seit {fmt_age(now - scout.started_at)} · {scout.launches_seen} neue Coins"
        f" · {len(scout.coins)} unter Beobachtung · {scout.examined} genau geprüft"
        f" · Meldung ab {scout.threshold(now):.0f} Punkten"
    )
    return text


def _candidates(scout, now: float) -> Table:
    table = _table("Beste Kandidaten", ">Punkte", "Coin", ">Alter", ">Wert", ">Vol. 1 h",
                   ">Käufer", "Thema", ">Seit Meldung (max.)")
    coins = [
        coin for coin in scout.coins.values()
        if coin.card and coin.market and not coin.blocks
        and (coin.alerted_at or (coin.market.volume_h1 or 0) >= DEAD_VOLUME)
    ]
    coins.sort(key=lambda coin: coin.card.score, reverse=True)
    for coin in coins[:12]:
        market = coin.market
        theme = scout.tracker.theme(coin.name, coin.symbol)
        alerted = ""
        if coin.alert_price:
            alerted = f"{market.price / coin.alert_price:.1f}x ({coin.alert_peak:.1f}x)"
        # Text(...) keeps coin names from being read as rich markup
        table.add_row(
            f"{coin.card.score:.0f}", Text(clean_text(coin.name, 26)), fmt_age(coin.age(now)),
            fmt_usd(market.mcap), fmt_usd(market.volume_h1),
            "?" if market.buyers_h1 is None else f"{market.buyers_h1:.0f}",
            Text(theme.label if theme else ""), alerted,
        )
    return table


def _narratives(scout, now: float) -> Table:
    table = _table("Themenwellen", "Thema", ">Launches in 30 min", ">Gegen normal",
                   "Trendet auch bei", ">Seit")
    for narrative in scout.tracker.narratives[:6]:
        table.add_row(
            Text(narrative.label), str(narrative.launches), f"{narrative.factor:.0f}x",
            narrative.topic.source if narrative.topic else "",
            fmt_age(now - narrative.first_seen),
        )
    if scout.tracker.warm_up_minutes > 0:
        table.caption = (
            f"Lernt noch, was normal ist: bereit in {scout.tracker.warm_up_minutes:.0f} min"
        )
    return table


def _alerts(scout) -> Table:
    table = _table("Letzte Meldungen", "Zeit", "Art", "Coin", ">Punkte", ">Jetzt", ">Höchstens")
    for row in scout.storage.alerts()[:5]:
        table.add_row(
            time.strftime("%d.%m. %H:%M", time.localtime(row["ts"])), row["kind"],
            Text(clean_text(row["name"], 30)), f"{row['score']:.0f}",
            f"{row['last_multiple']:.1f}x", f"{row['peak_multiple']:.1f}x",
        )
    return table


def _sources(scout) -> Text:
    text = Text("Quellen: ")
    for name, status in scout.source_status():
        style = {"ok": "green", "wartet": "dim"}.get(status, "red")
        text.append(f"{name} {status}  ", style=style)
    return text
