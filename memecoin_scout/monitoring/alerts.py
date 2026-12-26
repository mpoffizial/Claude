"""
Messages to the user, on the console and optionally on the phone via Telegram.

Texts are built once as Telegram HTML; the console gets a plain version. Links
are only ever built from verified coin addresses, never from what a coin's
creator wrote.
"""

import asyncio
import html
import logging
import re
from typing import Callable, Optional

from memecoin_scout.data.http import Api
from memecoin_scout.models import Coin
from memecoin_scout.strategy.narratives import Narrative
from memecoin_scout.utils import Clock, as_dict, fmt_age, fmt_usd

logger = logging.getLogger(__name__)

DISCLAIMER = "Kein Kaufsignal. Die meisten Meme-Coins fallen auf fast null."


def _links(mint: str) -> str:
    links = [("DexScreener", f"https://dexscreener.com/solana/{mint}")]
    if mint.endswith("pump"):
        links.append(("Pump.fun", f"https://pump.fun/coin/{mint}"))
    links.append(("RugCheck", f"https://rugcheck.xyz/tokens/{mint}"))
    return " · ".join(f'<a href="{url}">{label}</a>' for label, url in links)


def _title(coin: Coin) -> str:
    return html.escape(f"{coin.name or '(ohne Namen)'} (${coin.symbol})")


def alert_message(coin: Coin, kind: str, now: float, base_rate: Optional[float] = None) -> str:
    m, card = coin.market, coin.card
    lines = [
        f"🚀 <b>{kind}: {_title(coin)}</b>",
        f"Punkte {card.score:.0f}/100 · Alter {fmt_age(coin.age(now))}"
        f" · Marktwert {fmt_usd(m.mcap)}",
        f"Volumen 1 h {fmt_usd(m.volume_h1)} · Liquidität "
        + ("noch auf der Bonding Curve" if m.on_curve else fmt_usd(m.liquidity)),
    ]
    if card.win_probability is not None and base_rate:
        lines.append(
            f"Lernmodell: {card.win_probability * 100:.0f} % Chance auf einen großen Anstieg "
            f"(Durchschnitt {base_rate * 100:.0f} %)"
        )
    lines += ["", *(f"✅ {html.escape(reason)}" for reason in card.reasons)]
    lines += [f"⚠️ {html.escape(concern)}" for concern in card.concerns]
    lines += ["", _links(coin.mint), f"<code>{coin.mint}</code>", f"<i>{DISCLAIMER}</i>"]
    return "\n".join(lines)


def milestone_message(coin: Coin, multiple: float) -> str:
    return (
        f"📈 <b>{_title(coin)}: {multiple:.1f}x seit der Meldung</b>\n"
        f"Marktwert jetzt {fmt_usd(coin.market.mcap)}\n{_links(coin.mint)}"
    )


def crash_message(coin: Coin, reason: str) -> str:
    return (
        f"🔻 <b>{_title(coin)}: {html.escape(reason)}</b>\n"
        f"Marktwert jetzt {fmt_usd(coin.market.mcap)}\n{_links(coin.mint)}"
    )


def wave_message(narrative: Narrative, coins: list) -> str:
    """A topic takes off, even if no coin has passed all checks yet."""
    lines = [
        f"🌊 <b>Neue Themenwelle: {html.escape(narrative.label)}</b>",
        f"{narrative.launches} verschiedene Ersteller haben dazu in 30 min einen Coin gestartet, "
        f"{narrative.factor:.0f}x mehr als normal.",
    ]
    if narrative.topic:
        lines.append(f"Trendet auch bei {html.escape(narrative.topic.source)}.")
    lines += ["", "Stärkste Coins bisher:"]
    for coin in coins:
        state = f"geprüft, {coin.card.score:.0f} Punkte" if coin.card else "noch nicht geprüft"
        lines.append(
            f"• {_title(coin)}: Marktwert {fmt_usd(coin.market.mcap)}, "
            f"Volumen 1 h {fmt_usd(coin.market.volume_h1)}, {state}\n{_links(coin.mint)}"
        )
    lines.append(f"<i>{DISCLAIMER}</i>")
    return "\n".join(lines)


def to_plain(text: str) -> str:
    """Console version: no tags, one link per line."""
    text = text.replace(" · <a", "\n<a")
    text = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r"\2: \1", text)
    return html.unescape(re.sub(r"<[^>]+>", "", text))


class Notifier:
    """Prints every message and queues it for Telegram, so a slow phone never blocks."""

    def __init__(self, telegram: Api, token: str, chat_id: str, clock: Clock,
                 echo: Callable[[str], None]):
        self._api = telegram
        self.token = token
        self.chat_id = chat_id
        self._clock = clock
        self._queue: asyncio.Queue = asyncio.Queue()
        self.echo = echo

    @property
    def telegram_active(self) -> bool:
        return bool(self.token and self.chat_id)

    def send(self, text: str) -> None:
        self.echo(to_plain(text))
        if self.telegram_active:
            self._queue.put_nowait(text)

    async def run(self) -> None:
        while True:
            text = await self._queue.get()
            for attempt in range(6):
                if await self.deliver(text):
                    break
                await self._clock.sleep(10 * 2 ** attempt)
            else:
                logger.warning("Telegram-Nachricht konnte nicht zugestellt werden")

    async def deliver(self, text: str) -> bool:
        answer = await self._api.post(f"/bot{self.token}/sendMessage", {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "HTML",
            "link_preview_options": {"is_disabled": True},
        })
        return as_dict(answer).get("ok") is True

    async def chats(self) -> list:
        """(id, name) of everyone who wrote to the bot lately. For the setup."""
        answer = await self._api.get(f"/bot{self.token}/getUpdates")
        found = {}
        for update in map(as_dict, as_dict(answer).get("result") or []):
            chat = as_dict(as_dict(update.get("message")).get("chat"))
            if chat.get("id"):
                found[chat["id"]] = chat.get("first_name") or chat.get("title") or "?"
        return list(found.items())
