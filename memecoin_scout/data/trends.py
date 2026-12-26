"""
What goes viral outside of crypto?

Big winners such as Moo Deng, Chill Guy or the Nietzschean Penguin were
internet memes first and coins second. These sources are free and need no key.
(Reddit closed its free access in 2026 and is therefore missing.)
"""

import logging
import re
from dataclasses import dataclass
from typing import Optional
from xml.etree import ElementTree

from memecoin_scout.data.http import Api
from memecoin_scout.names import name_keys, words
from memecoin_scout.utils import as_dict, as_list, clean_text, num, ramp

logger = logging.getLogger(__name__)

_QUOTED = re.compile(r"[\"'“‘«]([^\"'“”‘’«»]{3,40})[\"'”’»]")


@dataclass
class Topic:
    label: str
    source: str
    weight: float           # 0 to 1: how strong and how meme-like
    seen_at: float
    alerted_at: float = 0.0
    alerted_volume: float = 0.0         # hourly volume of the coin in the last alert

    def matches(self, name: str, symbol: str) -> bool:
        """Is this coin named after the topic?"""
        parts = words(self.label)
        joined = "".join(parts)
        if not parts or (len(parts) == 1 and len(joined) < 4 and not joined.isdigit()):
            return False
        return joined in name_keys(name, symbol) or (
            len(parts) >= 2 and set(parts) <= set(words(name))
        )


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
    topics = []
    for item in _rss_items(xml):
        title = clean_text(item.get("title"), 60)
        if title:
            traffic = parse_traffic(item.get("approx_traffic", ""))
            topics.append(Topic(title, "Google Trends", 0.5 + 0.3 * ramp(traffic, 0, 50_000), now))
    return topics


def parse_bluesky(answer: Optional[dict], now: float) -> list:
    topics = []
    for entry in map(as_dict, as_list(as_dict(answer).get("trends"))):
        title = clean_text(entry.get("displayName") or entry.get("topic"), 60)
        if title:
            posts = num(entry.get("postCount"), 0.0)
            topics.append(Topic(title, "Bluesky", 0.3 + 0.3 * ramp(posts, 0, 20_000), now))
    return topics


def parse_knowyourmeme(xml: Optional[str], now: float, titles_are_memes: bool) -> list:
    """The entry feed lists memes by name; news headlines put the name in quotes."""
    topics = []
    for item in _rss_items(xml):
        title = clean_text(item.get("title"), 120)
        names = [title] if titles_are_memes else _QUOTED.findall(title)
        topics += [Topic(clean_text(name, 60), "KnowYourMeme", 1.0, now) for name in names if name]
    return topics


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
        for path, titles_are_memes in (("/memes.rss", True), ("/newsfeed.rss", False)):
            xml = await self._kym.get(path, text=True)
            topics += parse_knowyourmeme(xml, now, titles_are_memes)
        return topics
