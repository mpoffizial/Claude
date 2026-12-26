"""
Narratives: which topics are exploding right now, and which coin leads them?

Thousands of people watch TikTok, X and the news all day to launch the next
matching coin within minutes. That makes the launch stream itself the fastest
trend sensor there is: if many different creators suddenly launch the same
topic, something is going viral. External trends (Google, Bluesky,
KnowYourMeme) confirm it or point to coins that existed long before.
"""

import heapq
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Optional, Union

from memecoin_scout.config import NarrativeConfig
from memecoin_scout.data.trends import Topic
from memecoin_scout.names import name_keys, spelling, words
from memecoin_scout.utils import ramp

# Launched every day anyway. Ignored until their normal rate has been learned.
EVERGREEN = frozenset(
    "trump donald melania elon musk grok pepe doge dog cat frog bonk shib wojak chad "
    "baby bitcoin moon bull money america usa maga".split()
)

MIN_EXPECTED = 0.25         # floor for the normal rate per window
WARM_UP_HOURS = 1           # before this nothing is known about the normal rate
COLD_START_HOURS = 3        # before this it is only a rough guess
BUCKET_SECONDS = 600


@dataclass
class Narrative:
    """A topic that is being launched far more often than normal."""

    core: str               # spelling that identifies the topic
    label: str
    first_seen: float
    last_hot: float
    keys: set
    # Values at the peak of the wave
    surprise: float = 0.0
    launches: int = 0       # different creators within the window
    expected: float = MIN_EXPECTED      # normal number for the same window
    topic: Optional[Topic] = None
    # What the user was already told
    announced: bool = False
    alerted_at: float = 0.0
    alerted_volume: float = 0.0         # hourly volume of the coin in the last alert

    @property
    def strength(self) -> float:
        """0 to 1. Five creators of an unusual topic reach about 0.25."""
        return min(1.0, self.surprise / 40)

    @property
    def factor(self) -> float:
        return self.launches / self.expected

    def matches(self, name: str, symbol: str) -> bool:
        # One shared fragment is not enough: "Moo Cow" is not "Moo Deng"
        keys = name_keys(name, symbol)
        return self.core in keys or len(self.keys & keys) >= 2


@dataclass
class _Launch:
    ts: float
    mint: str
    creator: str
    name: str
    keys: frozenset
    links: str
    recent: bool = True     # still inside the window


class NarrativeTracker:
    def __init__(self, config: NarrativeConfig):
        self._window = config.window_minutes * 60
        self._history = config.history_hours * 3600
        self._config = config
        # Heaps ordered by time, because lists report launches late and in any order
        self._recent: list = []                             # launches inside the window
        self._older: list = []                              # launches before it, up to 24 h
        self._creators: dict = defaultdict(Counter)         # key -> creators inside the window
        self._older_count: Counter = Counter()              # key -> launches before the window
        self._index: dict = defaultdict(dict)               # key -> {mint: launch}
        self._known: dict = {}                              # mint -> launch
        self._buckets: Counter = Counter()                  # 10-minute slot -> launches
        self._topics: dict = {}                             # joined words -> Topic
        self._metas: list = []
        self.winner_words: dict = {}                        # key -> how much more often it won
        self.narratives: list = []

    # -- input ---------------------------------------------------------------

    def add_launch(self, mint: str, name: str, symbol: str, creator: str, ts: float,
                   links: str = "") -> None:
        if mint in self._known:
            launch = self._known[mint]
            launch.links = launch.links or links        # the stream does not know them
            return
        launch = _Launch(ts, mint, creator or mint, name, name_keys(name, symbol), links)
        self._known[mint] = launch
        self._buckets[int(ts // BUCKET_SECONDS)] += 1
        heapq.heappush(self._recent, (ts, mint, launch))
        for key in launch.keys:
            self._creators[key][launch.creator] += 1
            self._index[key][mint] = launch

    def add_topics(self, topics: list) -> None:
        for topic in topics:
            key = "".join(words(topic.label))
            known = self._topics.setdefault(key, topic) if key else topic
            known.seen_at = topic.seen_at
            if topic.weight > known.weight:
                known.weight, known.source = topic.weight, topic.source

    def set_metas(self, metas: list) -> None:
        self._metas = metas

    # -- detection -----------------------------------------------------------

    @property
    def observed(self) -> float:
        """
        Seconds of launches known from the last 24 h. Only time the bot was
        online counts, otherwise a gap would look like a quiet market. Lists of
        active coins add a few older launches, so nearly empty slots do not count.
        """
        few = max(self._buckets.values(), default=0) / 10
        return sum(count > few for count in self._buckets.values()) * BUCKET_SECONDS

    @property
    def warm_up_minutes(self) -> float:
        """Minutes until the first narratives can be recognised."""
        return max(0.0, WARM_UP_HOURS * 60 - self.observed / 60)

    def update(self, now: float) -> list:
        """Recompute the active narratives. Call every few seconds."""
        self._expire(now)
        if self.warm_up_minutes > 0:
            return self.narratives
        cold = self.observed < COLD_START_HOURS * 3600
        needed = self._config.min_creators * (2 if cold else 1)

        hot = []
        for key, creators in self._creators.items():
            if len(creators) < needed or (cold and key in EVERGREEN):
                continue
            people = self._people(key)
            surprise, _ = self._surprise(key, people)
            if people >= needed and surprise >= self._config.min_surprise:
                hot.append((surprise, len(key), key))
        for _, _, key in sorted(hot, reverse=True):
            group = self._group_for(key)
            if group is None:
                group = Narrative(key, key, now, now, set())
                self.narratives.append(group)
            group.keys.add(key)
            group.last_hot = now

        limit = now - self._config.active_hours * 3600
        self.narratives = [n for n in self.narratives if n.last_hot >= limit]
        for narrative in self.narratives:
            if narrative.last_hot == now:
                self._refine(narrative)
            narrative.topic = self.match_topic(narrative.label, "")
        self.narratives.sort(key=lambda n: (n.last_hot, n.surprise), reverse=True)
        return self.narratives

    def _people(self, key: str) -> int:
        """
        How many different people launched this topic within the window? Seen live: one
        person faked a wave with 29 wallets, but always used the same links. In real
        waves nearly everyone links something else.
        """
        launches = [launch for launch in self._coins(key).values() if launch.recent]
        origins = {launch.links or launch.creator for launch in launches}
        return min(len(self._creators.get(key, ())), len(origins))

    def _surprise(self, key: str, count: int) -> tuple:
        """Log-likelihood ratio of the current count against the normal rate."""
        windows = max(1.0, (self.observed - self._window) / self._window)
        expected = max(MIN_EXPECTED, (self._older_count[key] + 0.5) / windows)
        if count <= expected:
            return 0.0, expected
        return count * math.log(count / expected) - (count - expected), expected

    def _group_for(self, key: str) -> Optional[Narrative]:
        """moo, deng and moodeng are one story if the same launches cause the wave."""
        creators = self._creators[key].keys()
        for narrative in self.narratives:
            if key in narrative.keys:
                return narrative
            shared = creators & self._creators.get(narrative.core, {}).keys()
            if len(shared) >= 0.6 * len(creators):
                return narrative
        return None

    def _refine(self, narrative: Narrative) -> None:
        """Name the story after its most specific spelling that covers the wave."""
        sizes = {key: self._people(key) for key in narrative.keys}
        largest = max(sizes.values())
        core = max((k for k in sizes if sizes[k] >= 0.5 * largest), key=lambda k: (len(k), k))
        surprise, expected = self._surprise(core, sizes[core])
        if core != narrative.core or surprise > narrative.surprise:
            narrative.core, narrative.surprise = core, surprise
            narrative.launches, narrative.expected = sizes[core], expected
        spellings = Counter(spelling(core, coin.name) for coin in self._coins(core).values())
        del spellings[""]       # the topic only appears in the symbol
        narrative.label = spellings.most_common(1)[0][0] if spellings else core

    def _expire(self, now: float) -> None:
        while self._recent and self._recent[0][0] < now - self._window:
            entry = heapq.heappop(self._recent)
            launch = entry[2]
            launch.recent = False
            for key in launch.keys:
                creators = self._creators[key]
                creators[launch.creator] -= 1
                if creators[launch.creator] <= 0:
                    del creators[launch.creator]
                if not creators:
                    del self._creators[key]
                self._older_count[key] += 1
            heapq.heappush(self._older, entry)
        while self._older and self._older[0][0] < now - self._history:
            launch = heapq.heappop(self._older)[2]
            self._known.pop(launch.mint, None)
            slot = int(launch.ts // BUCKET_SECONDS)
            self._buckets[slot] -= 1
            if self._buckets[slot] <= 0:
                del self._buckets[slot]
            for key in launch.keys:
                self._older_count[key] -= 1
                if self._older_count[key] <= 0:
                    del self._older_count[key]
                self._index[key].pop(launch.mint, None)
                if not self._index[key]:
                    del self._index[key]
        for key, topic in list(self._topics.items()):
            if topic.seen_at < now - 48 * 3600:
                del self._topics[key]

    # -- lookups -------------------------------------------------------------

    def _coins(self, key: str) -> dict:
        return self._index.get(key, {})

    def match(self, name: str, symbol: str) -> Optional[Narrative]:
        found = [n for n in self.narratives if n.matches(name, symbol)]
        return max(found, key=lambda n: n.strength, default=None)

    def match_topic(self, name: str, symbol: str) -> Optional[Topic]:
        found = [t for t in self._topics.values() if t.matches(name, symbol)]
        return max(found, key=lambda t: t.weight, default=None)

    def theme(self, name: str, symbol: str) -> Union[Narrative, Topic, None]:
        """The story a coin belongs to. Launch waves say more than outside trends."""
        return self.match(name, symbol) or self.match_topic(name, symbol)

    def topics(self) -> list:
        return sorted(self._topics.values(), key=lambda t: t.weight, reverse=True)

    def copies(self, mint: str, name: str) -> int:
        """Other coins of the last 24 h with exactly the same name."""
        same = self._coins("".join(words(name)))
        return len(same) - (mint in same)

    def earlier_copies(self, mint: str, name: str) -> int:
        """Coins launched before this one with exactly the same name and links."""
        same = self._coins("".join(words(name)))
        own = same.get(mint)
        if own is None or not own.links:
            return 0
        return sum(other.links == own.links and other.ts < own.ts for other in same.values())

    def meta_heat(self, name: str, symbol: str) -> float:
        """0 to 1: does the coin belong to a theme that is winning at the moment?"""
        parts = {word.rstrip("s") for word in words(name) + words(symbol)}
        heat = 0.0
        for meta in self._metas:
            if parts & {word.rstrip("s") for word in words(meta["name"])}:
                heat = max(heat, ramp(max(meta["change_h6"], meta["change_h24"]), 5, 60))
        lifts = [self.winner_words.get(key, 1.0) for key in name_keys(name, symbol)]
        return max(heat, ramp(max(lifts, default=1.0), 1, 5))
