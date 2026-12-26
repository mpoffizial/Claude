"""
What goes viral outside of crypto?

Big winners such as Moo Deng, Chill Guy or the Nietzschean Penguin were
internet memes first and coins second. These sources are free and need no key.
(Reddit closed its free access in 2026 and is therefore missing.)
"""

import logging
import re
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import Optional
from xml.etree import ElementTree

from memecoin_scout.data.http import Api
from memecoin_scout.names import name_keys, words
from memecoin_scout.utils import as_dict, as_list, clean_text, log_ramp, num, ramp

logger = logging.getLogger(__name__)

MAX_MEME_AGE = 21 * 86400       # older entries are no longer news

# Text in quotes. The apostrophes in "It's" or "Season's" are none.
_QUOTED = re.compile(r"(?<!\w)[\"'“‘«]([^\"“”«»]{3,40}?)[\"'”’»](?!\w)")
_SPORTS = re.compile(r"\s(vs?\.?|[-–])\s", re.IGNORECASE)        # "everton vs sunderland"
_BRACKETS = re.compile(r"\s*\([^)]*\)")


@dataclass
class Topic:
    label: str
    source: str
    weight: float           # 0 to 1: how strong and how meme-like
    seen_at: float
    alerted_at: float = 0.0
    alerted_volume: float = 0.0         # hourly volume of the coin in the last alert

    @property
    def is_name(self) -> bool:
        """Short enough to search for. Whole headlines find nothing."""
        return len(self.label.split()) <= 4

    def matches(self, name: str, symbol: str) -> bool:
        """Is this coin named after the topic?"""
        parts, own = words(self.label), words(name)
        joined = "".join(parts)
        if not parts or (len(parts) == 1 and len(joined) < 4 and not joined.isdigit()):
            return False
        if joined in name_keys(name, symbol) or (len(parts) >= 2 and set(parts) <= set(own)):
            return True
        # Headlines mention the name somewhere: "Clint Eastwood dies at 96"
        return len(own) >= 2 and len("".join(own)) >= 8 and (
            f" {' '.join(own)} " in f" {' '.join(parts)} "
        )


def _topic(label: str, source: str, weight: float, now: float) -> Topic:
    """Short names such as "Lion" fit countless coins, so they count less."""
    letters = sum(1 if ch.isascii() else 2 for ch in "".join(words(label)))
    return Topic(clean_text(label, 60), source, weight * ramp(letters, 1, 8), now)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _rss_items(xml: Optional[str]) -> list:
    """RSS items as dicts of tag name -> text, namespaces removed."""
    if not xml:
        return []
    try:
        root = ElementTree.fromstring(xml)
    except ElementTree.ParseError:
        logger.debug("Unreadable RSS feed")
        return []
    return [
        {_local(child.tag): (child.text or "").strip() for child in item}
        for item in root.iter()
        if _local(item.tag) == "item"
    ]


def parse_traffic(text: str) -> float:
    """'5000+', '200K+' or '1M+' as a number."""
    match = re.match(r"([\d.,]+)\s*([KM]?)", text or "")
    if not match:
        return 0.0
    value = num(match.group(1).replace(",", ""), 0.0)
    return value * {"K": 1e3, "M": 1e6}.get(match.group(2), 1)


def parse_google_trends(xml: Optional[str], now: float) -> list:
    """Most searches are about today's sports fixtures, which never become a coin."""
    topics = []
    for item in _rss_items(xml):
        title = clean_text(item.get("title"), 60)
        weight = 0.7 * log_ramp(parse_traffic(item.get("approx_traffic", "")), 500, 200_000)
        if title and weight and not _SPORTS.search(title):
            topics.append(_topic(title, "Google Trends", weight, now))
    return topics


def parse_bluesky(answer: Optional[dict], now: float) -> list:
    topics = []
    for entry in map(as_dict, as_list(as_dict(answer).get("trends"))):
        title = clean_text(entry.get("displayName") or entry.get("topic"), 80)
        if title:
            posts = num(entry.get("postCount"), 0.0)
            topics.append(_topic(title, "Bluesky", 0.3 + 0.3 * ramp(posts, 0, 20_000), now))
    return topics


def parse_knowyourmeme(xml: Optional[str], now: float, titles_are_memes: bool) -> list:
    """The entry feeds list memes by name; news headlines put the name in quotes."""
    topics = []
    for item in _rss_items(xml):
        if _age(item.get("pubDate"), now) > MAX_MEME_AGE:
            continue
        title = clean_text(item.get("title"), 120)
        # "Gnome Floyd / Gnoyd" has two names, and "Giga (Slang)" is just "Giga"
        names = title.split(" / ") if titles_are_memes else _QUOTED.findall(title)
        for name in (_BRACKETS.sub("", name).strip() for name in names):
            if name:
                topics.append(_topic(name, "KnowYourMeme", 1.0, now))
    return topics


def _age(date: Optional[str], now: float) -> float:
    try:
        return now - parsedate_to_datetime(date).timestamp()
    except (TypeError, ValueError):
        return 0.0


class TrendSources:
    def __init__(self, google: Api, bluesky: Api, knowyourmeme: Api, regions: tuple):
        self._google = google
        self._bluesky = bluesky
        self._kym = knowyourmeme
        self._regions = regions

    async def collect(self, now: float) -> list:
        topics = []
        for region in self._regions:
            xml = await self._google.get("/trending/rss", {"geo": region}, text=True)
            topics += parse_google_trends(xml, now)
        answer = await self._bluesky.get(
            "/xrpc/app.bsky.unspecced.getTrends", {"limit": 25}
        )
        topics += parse_bluesky(answer, now)
        # First everything people just submitted, then what the editors confirmed
        for path, titles_are_memes in (
            ("/memes/all.rss", True), ("/memes.rss", True), ("/newsfeed.rss", False),
        ):
            xml = await self._kym.get(path, text=True)
            topics += parse_knowyourmeme(xml, now, titles_are_memes)
        return topics
