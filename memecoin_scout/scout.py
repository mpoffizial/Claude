"""
The scout: connects discovery, traction filter, deep check, alerts and learning.

  launch stream / lists / trend search
        -> new and reported coins: live price from the chain every five seconds
        -> market data every minute at first, then less often
        -> cheap traction filter (most coins end here)
        -> deep check: unique buyers, holders, scam filter, score
        -> alert, then follow the coin and measure what became of it
"""

import asyncio
import json
import logging
import math
from dataclasses import asdict
from typing import Awaitable, Callable, Iterable, Optional

import aiohttp

from memecoin_scout.config import ScoutConfig
from memecoin_scout.data.chain import Chain
from memecoin_scout.data.dexscreener import MAX_ADDRESSES, DexScreener
from memecoin_scout.data.geckoterminal import MAX_POOLS, GeckoTerminal, pool_to_launch
from memecoin_scout.data.http import Api
from memecoin_scout.data.launches import LAUNCHPAD_SUPPLY, PumpFunList, PumpPortalStream
from memecoin_scout.data.safety_sources import SafetySources, merge_onchain
from memecoin_scout.data.trends import TrendSources
from memecoin_scout.models import DEAD_VOLUME, Coin, Launch, Market, SafetyData
from memecoin_scout.monitoring.alerts import (
    Notifier, alert_message, crash_message, milestone_message, wave_message,
)
from memecoin_scout.storage import DAY, Storage
from memecoin_scout.strategy import learning
from memecoin_scout.strategy.narratives import NarrativeTracker
from memecoin_scout.strategy.outcomes import measure
from memecoin_scout.strategy.safety import knock_outs
from memecoin_scout.strategy.scoring import build_features, is_candidate, score_coin
from memecoin_scout.utils import Clock

logger = logging.getLogger(__name__)

MINUTE, HOUR = 60, 3600
LIVE_WATCH = 10 * MINUTE        # new coins are watched on the chain itself for so long
CONFIRM = 25                    # seconds an early report waits to see whether the price holds
HOLDS = 0.85                    # this share of it must be left all the time
SAFETY_FRESH = 1 * MINUTE       # RugCheck data must be this new for young coins and alerts
SAFETY_MAX_AGE = 15 * MINUTE    # and this new for all others
WAVE_STRENGTH = 0.75            # themes this strong are reported on their own
SEARCH_DELAYS = (0, 1 * HOUR, 3 * HOUR, 6 * HOUR)
TAKE_OFF = "HEBT AB"
# Fields a later source may add if the first one did not know them
FILL_IN = ("name", "symbol", "created_at", "creator", "dev_pct",
           "twitter", "telegram", "website", "pair")


class Scout:
    def __init__(self, config: ScoutConfig, session: aiohttp.ClientSession, storage: Storage,
                 clock: Clock, echo: Callable[[str], None] = print):
        self.config = config
        self.clock = clock
        self.storage = storage
        s = config.sources

        def api(name: str, url: str, per_minute: float, **headers) -> Api:
            return Api(name, url, per_minute, session, clock, headers)

        dex = api("DexScreener", s.dexscreener_url, s.dexscreener_rpm)
        dex_lists = api("DexScreener-Listen", s.dexscreener_url, s.dexscreener_lists_rpm)
        gecko = api("GeckoTerminal", s.geckoterminal_url, s.geckoterminal_rpm,
                    Accept="application/json;version=20230302")
        pumpfun = api("Pump.fun", s.pumpfun_url, s.pumpfun_rpm)
        rugcheck = api("RugCheck", s.rugcheck_url, s.rugcheck_rpm)
        rpc = api("Solana", s.solana_rpc_url, s.solana_rpc_rpm)
        google = api("Google Trends", s.google_trends_url, s.trends_rpm)
        bluesky = api("Bluesky", s.bluesky_url, s.trends_rpm)
        knowyourmeme = api("KnowYourMeme", s.knowyourmeme_url, s.trends_rpm)
        telegram = api("Telegram", s.telegram_url, 20)
        self._apis = [dex, dex_lists, gecko, pumpfun, rugcheck, rpc, google, bluesky, knowyourmeme]

        self.dex = DexScreener(dex, dex_lists, clock)
        self.gecko = GeckoTerminal(gecko)
        self.pumpfun = PumpFunList(pumpfun)
        self.chain = Chain(rpc)
        self.safety = SafetySources(rugcheck, self.chain)
        self.trends = TrendSources(google, bluesky, knowyourmeme, s.google_trends_regions)
        self.stream = PumpPortalStream(
            s.pumpportal_ws, session, clock, self.discover, self.on_migration
        )
        self.notifier = Notifier(
            telegram, config.alerts.telegram_token, config.alerts.telegram_chat_id, clock, echo
        )
        if self.notifier.telegram_active:
            self._apis.append(telegram)

        self.tracker = NarrativeTracker(config.narrative)
        self.coins: dict = {}               # mint -> Coin under observation
        self.ignored: dict = {}             # mint -> do not pick up again before
        self.started_at = clock.now()
        self.launches_seen = 0
        self.sol_usd: Optional[float] = None
        self.model: Optional[learning.Model] = None
        self.proven: set = set()            # wallets with a good record
        self._searched: dict = {}           # query -> (first seen, searches done, last search)
        self._trained_at = storage.get_meta("trained_at", 0.0)
        self._restore()

    # -- life cycle ----------------------------------------------------------

    async def run(self, *extra: tuple) -> None:
        """Run for good. extra: further (seconds, step) pairs, such as the screen."""
        await asyncio.gather(*(self._every(seconds, step) for seconds, step in (
            (5, self.stream.run),       # these two only return after an error
            (5, self.notifier.run),
            (2, self.refresh_markets),
            (5, self.watch_live),
            (5, self.examine_new),
            (30, self.examine_again),
            (10, self.update_narratives),
            (10, self.search_trends),
            (15, self.poll_pumpfun),
            (90, self.poll_promoted),
            (120, self.poll_trending),
            (300, self.poll_trends),
            (600, self.housekeeping),
            *extra,
        )))

    async def _every(self, seconds: float, step: Callable[[], Awaitable[None]]) -> None:
        """Repeat a step for good. One bad answer must never stop the bot."""
        while True:
            try:
                await step()
            except Exception:
                logger.exception("Fehler in %s", step.__name__)
            await self.clock.sleep(seconds)

    def _restore(self) -> None:
        """Continue after a restart: known launches, open measurements and alerts."""
        now = self.clock.now()
        # Replay the launches, so running waves are recognised without a new warm-up
        replayed = 0.0
        for row in self.storage.launches_since(now - self.config.narrative.history_hours * HOUR):
            if row["created_at"] - replayed > 5 * MINUTE:
                replayed = row["created_at"]
                self.tracker.update(replayed)
            self.tracker.add_launch(
                row["mint"], row["name"], row["symbol"], row["creator"], row["created_at"],
                row["links"],
            )
            if row["created_at"] > now - HOUR:      # still young enough to take off
                self.discover(Launch(row["mint"], row["name"], row["symbol"], "restart"))
        for narrative in self.tracker.update(now):
            narrative.announced = True

        for row in self.storage.open_rows("snapshots"):
            coin = self.coins.get(row["mint"]) or self.storage.load_coin(row["mint"])
            if coin:
                coin.candidate_since, coin.snapshot_id = row["ts"], row["id"]
                if not json.loads(row["blocks"]):
                    coin.first_mcap = json.loads(row["features"]).get("mcap")
                coin.evaluate_until = row["ts"] + self.config.candidate.max_watch_hours * HOUR
                self.coins[coin.mint] = coin
        for row in reversed(self.storage.alerts(now - self.config.outcome.follow_days * DAY)):
            coin = self.coins.get(row["mint"]) or self.storage.load_coin(row["mint"])
            if coin:
                coin.candidate_since = coin.candidate_since or row["ts"]
                coin.alerted_at, coin.alert_price = row["ts"], row["price"]
                coin.alert_liquidity = row["liquidity"]
                coin.alert_peak, coin.milestone = row["peak_multiple"], row["milestone"]
                coin.crash_warned = self._crashed(row["last_multiple"], row["peak_multiple"])
                self.coins[coin.mint] = coin
                theme = self.tracker.theme(coin.name, coin.symbol)
                if theme:
                    theme.alerted_at, theme.alerted_volume = row["ts"], math.inf
        model = self.storage.get_meta("model")
        self.model = learning.Model(**model) if model else None
        self._refresh_knowledge(now)

    @property
    def examined(self) -> int:
        """Coins under observation that showed enough demand for a deep check."""
        return sum(coin.card is not None for coin in self.coins.values())

    def source_status(self) -> list:
        return [("PumpPortal", self.stream.status)] + [(a.name, a.status) for a in self._apis]

    # -- discovery -----------------------------------------------------------

    def discover(self, launch: Launch) -> Optional[Coin]:
        """Take a coin under observation or add details to a known one."""
        now = self.clock.now()
        coin = self.coins.get(launch.mint)
        if coin is None:
            if self.ignored.get(launch.mint, 0) > now:
                return None
            coin = self.storage.load_coin(launch.mint)
            if coin is None:
                coin = Coin(launch.mint, "", "", launch.source, first_seen=now)
                self.launches_seen += 1
            coin.watched_since = coin.next_check = now
            self.coins[launch.mint] = coin
        changed = False
        for name in FILL_IN:
            value = getattr(launch, name)
            if getattr(coin, name) in (None, "") and value not in (None, ""):
                setattr(coin, name, value)
                changed = True
        if changed:
            self.storage.save_coin(coin)
        if launch.created_at and now - launch.created_at < HOUR:
            self.tracker.add_launch(
                coin.mint, coin.name, coin.symbol, coin.creator, launch.created_at, coin.links
            )
        return coin

    def on_migration(self, mint: str) -> None:
        """The coin sold out its bonding curve and now trades on an exchange."""
        coin = self._rediscover(Launch(mint, "", "", "migration"))
        # Without the true launch time the speed of the graduation would be wrong
        if coin and coin.created_at and coin.migrated_at is None and (
            coin.market is None or coin.market.on_curve
        ):
            coin.migrated_at = self.clock.now()
            self.storage.save_coin(coin)

    def _rediscover(self, launch: Launch) -> Optional[Coin]:
        """A coin shows up in a list of active coins, so examine it (again)."""
        now = self.clock.now()
        coin = self.discover(launch)
        if coin:
            coin.next_check = min(coin.next_check, now)
            if coin.candidate_since:
                coin.evaluate_until = max(coin.evaluate_until, now + HOUR)
        return coin

    async def poll_pumpfun(self) -> None:
        for launch in await self.pumpfun.newest():
            self.discover(launch)

    async def poll_trending(self) -> None:
        for pool in await self.gecko.trending_pools("5m"):
            launch = pool_to_launch(pool)
            if launch:
                self._rediscover(launch)

    async def poll_promoted(self) -> None:
        for mint in await self.dex.promoted_mints():
            self._rediscover(Launch(mint, "", "", "dexscreener"))
        metas = await self.dex.trending_metas()
        if metas:
            self.tracker.set_metas(metas)

    async def poll_trends(self) -> None:
        self.tracker.add_topics(await self.trends.collect(self.clock.now()))

    async def search_trends(self) -> None:
        """
        Trend first, coin second: look up what is going viral right now. This
        also finds coins that existed for weeks before their topic took off.
        """
        now = self.clock.now()
        choices = []
        for narrative in self.tracker.narratives:
            _, _, last = self._searched.get(narrative.label, (now, 0, 0))
            if now - last >= HOUR / 2:
                choices.append((1 + narrative.strength, narrative.label, narrative.matches))
        for topic in self.tracker.topics():
            first, done, _ = self._searched.get(topic.label, (now, 0, 0))
            if topic.is_name and done < len(SEARCH_DELAYS) and now - first >= SEARCH_DELAYS[done]:
                choices.append((topic.weight, topic.label, topic.matches))
        if not choices:
            return
        _, query, matches = max(choices, key=lambda choice: choice[0])
        if await self._search(query, matches):
            first, done, _ = self._searched.get(query, (now, 0, 0))
            self._searched[query] = (first, done + 1, now)

    async def _search(self, query: str, matches: Callable[[str, str], bool]) -> bool:
        """Observe all active coins of a theme. False if DexScreener did not answer."""
        markets = await self.dex.search(query)
        for market in (markets or {}).values():
            active = (market.volume_h1 or 0) >= self.config.candidate.min_volume_h1_usd / 5
            if active and matches(market.name, market.symbol):
                coin = self._rediscover(Launch(
                    market.mint, market.name, market.symbol, "trend_search", pair=market.pair
                ))
                if coin:
                    self.apply_market(coin, market)
        return markets is not None

    # -- market data ---------------------------------------------------------

    async def watch_live(self) -> None:
        """
        Notice on the chain itself when people start to buy a new coin, and what happens
        to a coin that is about to be reported or just was. DexScreener would only be asked
        again after half a minute, and then answers with old prices.
        """
        if self.sol_usd is None:        # known as soon as DexScreener has answered once
            return
        now = self.clock.now()
        due = [coin for coin in self.coins.values() if self._live_check_due(coin, now)]
        prices = await self.chain.prices({coin.mint: coin.pair for coin in due})
        enough = self.config.candidate.min_mcap_usd / LAUNCHPAD_SUPPLY / self.sol_usd
        wanted = []
        for coin in due:
            coin.live_checked, price = now, prices.get(coin.mint, 0)
            coin.peak_mcap = max(coin.peak_mcap, price * self.sol_usd * LAUNCHPAD_SUPPLY)
            if coin.proposal:
                if price and coin.market.on_chain:
                    coin.market.move_to(price)
                self._confirm(coin, now)
            elif coin.alerted_at is None:
                if price >= enough:
                    wanted.append(coin)
            elif price and coin.market.on_chain:
                coin.market.move_to(price)
                self._follow_alert(coin)
        for start in range(0, len(wanted), MAX_ADDRESSES):
            await self._refresh_batch(wanted[start:start + MAX_ADDRESSES], live=True)

    @staticmethod
    def _live_check_due(coin: Coin, now: float) -> bool:
        if coin.proposal:
            return True
        if coin.alerted_at:
            return bool(coin.market and coin.market.on_chain) and now - coin.alerted_at < HOUR
        if coin.candidate_since or coin.created_at is None or not coin.pair:
            return False
        if coin.market and not coin.market.on_curve:
            return False
        age = now - coin.created_at
        return age < LIVE_WATCH and now - coin.live_checked >= age / 20

    async def _update_prices(self, markets: Iterable[Market]) -> None:
        """
        DexScreener's prices are up to a minute old. A new coin can double or collapse
        in that time, but the chain has the real price.
        """
        markets = [market for market in markets if market.on_chain]
        prices = await self.chain.prices({market.mint: market.pair for market in markets})
        for market in markets:
            if market.mint in prices:
                market.move_to(prices[market.mint])

    async def refresh_markets(self) -> None:
        now = self.clock.now()
        due = sorted(
            (coin for coin in self.coins.values() if coin.next_check <= now),
            key=lambda coin: (coin.candidate_since is None, coin.next_check),
        )[:10 * MAX_ADDRESSES]
        await asyncio.gather(*(
            self._refresh_batch(due[i:i + MAX_ADDRESSES])
            for i in range(0, len(due), MAX_ADDRESSES)
        ))

    async def _refresh_batch(self, batch: list, live: bool = False) -> None:
        markets = await self.dex.markets([coin.mint for coin in batch])
        if markets is None:
            for coin in batch:
                coin.next_check = self.clock.now() + 20
            return
        for coin in batch:
            if self._is_side_pool(coin, markets.get(coin.mint)):
                markets[coin.mint] = await self.dex.best_pool(coin.mint)
        found = [(coin, markets.get(coin.mint)) for coin in batch]
        await self._update_prices(
            market for coin, market in found if market and (live or coin.candidate_since)
        )
        for coin, market in found:
            self.apply_market(coin, market)

    @staticmethod
    def _is_side_pool(coin: Coin, market: Optional[Market]) -> bool:
        """
        For some coins DexScreener answers with a dead pool on the side and its absurd
        price, although all the trading happens in the pool we know. A real move to an
        exchange looks different: the new pool is not a curve, and it is full of money.
        """
        return bool(
            market and coin.pair and market.pair != coin.pair
            and (market.on_curve or market.drained)
        )

    def apply_market(self, coin: Coin, market: Optional[Market]) -> None:
        now = self.clock.now()
        if market is None:
            # DexScreener lists brand-new coins with a delay and forgets dead ones
            if coin.snapshot_id and coin.market:
                self.storage.add_price(coin.mint, now, coin.market.price)
        else:
            self._update_facts(coin, market, now)
            if coin.snapshot_id or coin.alerted_at:
                self.storage.add_price(coin.mint, now, market.price)
            if coin.alerted_at:
                self._follow_alert(coin)
            elif coin.candidate_since is None and is_candidate(coin, now, self.config.candidate):
                coin.candidate_since = now
                coin.evaluate_until = now + self.config.candidate.max_watch_hours * HOUR
            elif not coin.took_off and not coin.blocks and self._takes_off(coin):
                coin.took_off, coin.next_deep_check = True, 0.0
                coin.evaluate_until = max(coin.evaluate_until, now + HOUR)
        if coin.candidate_since is None and self._give_up(coin, now):
            return
        coin.next_check = now + self._interval(coin, now)

    def _update_facts(self, coin: Coin, market: Market, now: float) -> None:
        before = coin.market
        if before is not None and market.buyers_h1 is None:     # refreshed in the deep check
            market.buyers_h1, market.sellers_h1 = before.buyers_h1, before.sellers_h1
        if market.drained:
            market.price = market.mcap = 0.0
        elif market.price_sol:
            self.sol_usd = market.price / market.price_sol
        coin.market = market
        coin.peak_mcap = max(coin.peak_mcap, market.mcap or 0)
        changed = before is None or market.pair != coin.pair
        if before and before.on_curve and not market.on_curve and coin.migrated_at is None:
            coin.migrated_at, changed = now, True
        if coin.created_at is None:
            coin.created_at = market.coin_created_at or market.pair_created_at
        coin.pair = market.pair or coin.pair
        for name in ("name", "symbol", "twitter", "telegram", "website"):
            if not getattr(coin, name) and getattr(market, name):
                setattr(coin, name, getattr(market, name))
                changed = True
        if changed:
            self.storage.save_coin(coin)

    def _give_up(self, coin: Coin, now: float) -> bool:
        """Stop watching coins without a chance. They are found again if they wake up."""
        watched, market = now - coin.watched_since, coin.market
        too_big = market is not None and (market.mcap or 0) > self.config.candidate.max_mcap_usd
        too_long = watched > self.config.candidate.max_watch_hours * HOUR
        dead = watched > HOUR / 2 and (market is None or (market.volume_h1 or 0) < DEAD_VOLUME)
        if too_big:     # big coins are always in the lists of active coins
            self.ignored[coin.mint] = now + 6 * HOUR
        if too_big or too_long or dead:
            self.coins.pop(coin.mint, None)
            return True
        return False

    @staticmethod
    def _interval(coin: Coin, now: float) -> float:
        """Seconds until the next price check: often at first, then ever less."""
        if coin.candidate_since is None:
            return min(max(MINUTE / 2, 0.15 * (now - coin.watched_since)), HOUR / 2)
        since = now - max(coin.candidate_since, coin.alerted_at or 0)
        if since > 6 * HOUR and coin.market and (coin.market.volume_h1 or 0) < DEAD_VOLUME:
            return HOUR
        if since < HOUR and coin.alerted_at:
            return MINUTE / 2
        for limit, interval in (
            (1 * HOUR, 1 * MINUTE), (6 * HOUR, 3 * MINUTE), (24 * HOUR, 10 * MINUTE),
        ):
            if since < limit:
                return interval
        return HOUR / 2

    # -- themes --------------------------------------------------------------

    async def update_narratives(self) -> None:
        now = self.clock.now()
        for narrative in self.tracker.update(now):
            if narrative.strength < WAVE_STRENGTH or narrative.announced:
                continue
            # Wait until money follows the topic. Before that there is nothing to look at.
            coins = [
                coin for coin in self._coins_of(narrative)
                if (coin.market.mcap or 0) >= self.config.candidate.min_mcap_usd
            ]
            if coins:
                narrative.announced = True
                self.notifier.send(wave_message(narrative, coins[:3]))
        self.storage.commit()

    def _coins_of(self, theme) -> list:
        """Coins of a theme without the known scams, the busiest first."""
        coins = [
            coin for coin in self.coins.values()
            if coin.market and not coin.blocks and theme.matches(coin.name, coin.symbol)
        ]
        return sorted(coins, key=lambda coin: coin.market.volume_h1 or 0, reverse=True)

    # -- deep check ----------------------------------------------------------

    async def examine_new(self) -> None:
        """First check, as soon as a coin shows demand or takes off. Here every minute counts."""
        await self._examine_all(coin for coin in self._due() if self._urgent(coin))

    async def examine_again(self) -> None:
        """Repeated checks are bundled, because GeckoTerminal allows few requests."""
        await self._examine_all(coin for coin in self._due() if not self._urgent(coin))

    @staticmethod
    def _urgent(coin: Coin) -> bool:
        return coin.snapshot_id is None or (coin.took_off and coin.next_deep_check == 0)

    def _due(self) -> list:
        now = self.clock.now()
        return [
            coin for coin in self.coins.values()
            if coin.candidate_since and not coin.alerted_at and not coin.proposal
            and coin.examined_at <= now and coin.next_deep_check <= now < coin.evaluate_until
            and is_candidate(coin, now, self.config.candidate)
        ]

    async def _examine_all(self, coins: Iterable[Coin]) -> None:
        coins = sorted(coins, key=lambda coin: coin.market.volume_h1 or 0, reverse=True)
        coins = coins[:MAX_POOLS]
        started = self.clock.now()
        await self._update_prices(coin.market for coin in coins)
        now, alive = self.clock.now(), []
        for coin in coins:
            if is_candidate(coin, now, self.config.candidate):
                alive.append(coin)
            else:       # already collapsed, DexScreener just does not know it yet
                coin.next_deep_check = now + MINUTE
        if alive:
            accounts = await self._load_batch_facts(alive)
            for coin in alive:
                if coin.examined_at > started:      # it took off, and the other task was faster
                    continue
                coin.examined_at = math.inf
                try:
                    await self._examine(coin, accounts.get(coin.mint))
                finally:
                    coin.examined_at = self.clock.now()

    async def _load_batch_facts(self, coins: list) -> dict:
        """Unique traders go straight into the market data, mint accounts are returned."""
        # Finding a coin early matters more than knowing everything about it
        await self._load_traders(coins, patience=15)
        return await self.chain.mint_accounts([coin.mint for coin in coins])

    async def _load_traders(self, coins: list, patience: float) -> None:
        pools = [coin.pair for coin in coins if coin.pair]
        traders = await self.gecko.unique_traders(pools, patience)
        for coin in coins:
            coin.market.buyers_h1, coin.market.sellers_h1 = traders.get(coin.pair, (None, None))

    async def _examine(self, coin: Coin, account: Optional[dict]) -> None:
        first_time = coin.snapshot_id is None
        age = coin.age(self.clock.now()) or DAY     # the younger, the faster things change
        await self._load_safety(
            coin, account, min(SAFETY_MAX_AGE, max(SAFETY_FRESH, age / 2))
        )
        if first_time and coin.safety.top_wallets:
            coin.proven_wallets = len(self.proven.intersection(coin.safety.top_wallets))
            self.storage.add_early_holders(coin.mint, coin.safety.top_wallets)
        features = self.evaluate(coin)
        now = self.clock.now()
        if first_time:
            coin.snapshot_id = self.storage.add_snapshot(
                coin.mint, now, coin.card.points, coin.blocks, features
            )
            coin.candidate_since = now      # measure closely from here on
            coin.next_check = min(coin.next_check, now + MINUTE)
        if coin.first_mcap is None and not coin.blocks:
            coin.first_mcap = coin.market.mcap
        alive = True
        if self._worth_an_alert(coin, now):
            # Look at the facts once more right before the alert
            await self._load_safety(coin, account, SAFETY_FRESH)
            if coin.market.buyers_h1 is None:       # faked trading could not be seen without them
                await self._load_traders([coin], patience=30)
            await self._update_prices([coin.market])
            self.evaluate(coin)
            now = self.clock.now()
            alive = is_candidate(coin, now, self.config.candidate)
            if alive and self._worth_an_alert(coin, now):
                if self._takes_off(coin) or self._old(coin, now) or not coin.market.on_chain:
                    self._alert(coin)
                else:
                    coin.proposal = (now, coin.market.price)
        if alive and not coin.blocks:
            self.storage.raise_best_score(coin.snapshot_id, coin.card.score)
        # If it slipped back during the check, the next rise is looked at at once again
        coin.took_off = coin.took_off and self._takes_off(coin)
        pause = min(self.config.candidate.recheck_minutes * MINUTE, max(MINUTE / 2, age / 4))
        coin.next_deep_check = self.clock.now() + pause

    async def _load_safety(self, coin: Coin, account: Optional[dict], max_age: float) -> None:
        now = self.clock.now()
        known = coin.safety is not None and coin.safety.rugcheck_ok
        if not known or now - coin.safety_ts > max_age:
            report = await self.safety.report(
                coin.mint, coin.pair, coin.creator, coin.market.on_curve
            )
            if report:
                coin.safety, coin.safety_ts = report, now
        coin.safety = merge_onchain(coin.safety or SafetyData(), account)

    def evaluate(self, coin: Coin) -> dict:
        """Score a coin and run the scam filter. Returns the features used."""
        now = self.clock.now()
        narrative = self.tracker.match(coin.name, coin.symbol)
        topic = self.tracker.match_topic(coin.name, coin.symbol)
        theme, share = narrative or topic, None
        if theme:
            volume = coin.market.volume_h1 or 0
            rivals = sum(
                rival.market.volume_h1 or 0 for rival in self._coins_of(theme) if rival is not coin
            )
            share = volume / max(volume + rivals, 1)
        launches, wins = self.storage.creator_record(coin.creator, coin.first_seen)
        features = build_features(
            coin, now, narrative, topic, share,
            meta_heat=self.tracker.meta_heat(coin.name, coin.symbol),
            copies=self.tracker.copies(coin.mint, coin.name),
            earlier_copies=self.tracker.earlier_copies(coin.mint, coin.name),
            creator_launches=launches, creator_wins=wins,
        )
        coin.card = score_coin(features, narrative, topic)
        if self.model:
            coin.card.win_probability = float(self.model.probabilities([features])[0])
            coin.card.score = float(
                learning.combine(coin.card.points, self.model.ranks([features])[0])
            )
        coin.blocks = knock_outs(coin, self.config.safety)
        return features

    async def check(self, mint: str) -> Optional[Coin]:
        """Examine a single coin on request."""
        coin = self.coins.get(mint) or self.discover(Launch(mint, "", "", "check"))
        market = await self.dex.best_pool(mint)
        if coin is None or market is None:
            return None
        await self._update_prices([market])
        self._update_facts(coin, market, self.clock.now())
        theme = self.tracker.theme(coin.name, coin.symbol)
        if theme:       # is it the leading coin? That needs its rivals.
            await self._search(theme.label, theme.matches)
        accounts = await self._load_batch_facts([coin])
        await self._load_safety(coin, accounts.get(mint), 0)
        self.evaluate(coin)
        return coin

    # -- alerts --------------------------------------------------------------

    def threshold(self, now: float) -> float:
        """
        Report only the best. The points alone are a guess, so what counts is the
        comparison with all other coins of the last 24 hours. Every alert raises
        the bar for an hour, so a wild phase does not flood the phone.
        """
        limits = self.config.alerts
        best, hours = self.storage.best_scores(now - DAY)
        if len(best) < 50:
            bar = limits.min_score_at_start
        else:
            rank = max(1, round(limits.max_per_day * min(hours, 24) / 24))
            bar = max(limits.min_score, best[rank - 1])
        return bar + limits.raise_per_alert * len(self.storage.alerts(now - HOUR))

    def _worth_an_alert(self, coin: Coin, now: float) -> bool:
        limits, alerts = self.config.alerts, self.storage.alerts(now - DAY)
        if coin.blocks or coin.card.data_share < limits.min_data_share:
            return False
        take_offs = [row["ts"] for row in alerts if row["kind"] == TAKE_OFF]
        rises = self._takes_off(coin)
        if rises and not self._old(coin, now):
            if sum(ts > now - HOUR for ts in take_offs) >= limits.max_take_offs_per_hour:
                return False
        elif len(alerts) - len(take_offs) >= 2 * limits.max_per_day:
            return False
        # The points are made for the first minutes. After that the rise says more.
        if coin.card.score < (limits.take_off_min_score if rises else self.threshold(now)):
            return False
        return self._theme_is_free(coin, now)

    def _theme_is_free(self, coin: Coin, now: float) -> bool:
        """A second coin of the same theme must be clearly bigger than the first."""
        theme = self.tracker.theme(coin.name, coin.symbol)
        if theme and now - theme.alerted_at < self.config.alerts.theme_cooldown_hours * HOUR:
            return (coin.market.volume_h1 or 0) >= 2 * theme.alerted_volume
        return True

    def _confirm(self, coin: Coin, now: float) -> None:
        """
        Some coins look perfect and collapse seconds later. In the live test this short
        wait would have stopped four of fifteen early reports, all of them dead at once.
        """
        proposed_at, price = coin.proposal
        if coin.market.price < HOLDS * price:
            coin.proposal = None
        elif now - proposed_at >= CONFIRM:
            coin.proposal = None
            if self._theme_is_free(coin, now):
                self._alert(coin)

    def _takes_off(self, coin: Coin) -> bool:
        """
        Most new coins collapse within minutes. In the live test about half of those that
        multiplied after the first check they passed went on to double again. What happened
        before does not count: a creator who holds almost everything can draw any price.
        """
        value, (enough, too_late) = coin.market.mcap or 0, self.config.alerts.take_off
        return bool(
            coin.first_mcap and enough <= value / coin.first_mcap <= too_late
            and value >= 0.8 * coin.peak_mcap       # not on its way down already
        )

    def _old(self, coin: Coin, now: float) -> bool:
        return (coin.age(now) or 0) > self.config.candidate.awakening_min_age_hours * HOUR

    def _alert(self, coin: Coin) -> None:
        now = self.clock.now()
        kind = "FRÜH"
        if self._takes_off(coin):
            kind = TAKE_OFF
            rise = coin.market.mcap / coin.first_mcap
            coin.card.reasons.insert(0, f"Kurs seit der ersten bestandenen Prüfung: {rise:.1f}x")
        if self._old(coin, now):
            kind = "ERWACHT"
        theme = self.tracker.theme(coin.name, coin.symbol)
        if theme:
            theme.alerted_at, theme.alerted_volume = now, coin.market.volume_h1 or 0
        coin.alerted_at, coin.alert_price = now, coin.market.price
        coin.alert_liquidity = coin.market.liquidity
        self.storage.add_alert(coin, now, kind, theme.label if theme else "")
        self.storage.commit()
        coin.next_check = min(coin.next_check, now + MINUTE)
        base = (self.storage.get_meta("evaluation") or {}).get("base_rate")
        self.notifier.send(alert_message(coin, kind, now, base))

    def _crashed(self, multiple: float, peak: float) -> bool:
        """The same rule that the report calculates with."""
        return multiple <= peak * (1 - self.config.outcome.trailing_stop)

    def _follow_alert(self, coin: Coin) -> None:
        multiple = coin.market.price / coin.alert_price
        if multiple > coin.alert_peak:      # whoever stayed in is warned again after a new high
            coin.alert_peak, coin.crash_warned = multiple, False
        steps = self.config.alerts.milestones
        reached = [step for step in steps if coin.milestone < step <= multiple]
        if reached:
            coin.milestone = float(reached[-1])
            self.notifier.send(milestone_message(coin, multiple))
        if not coin.crash_warned:
            before, liquidity = coin.alert_liquidity, coin.market.liquidity
            reason = ""
            if coin.market.drained:
                reason = "Im Pool ist kaum noch Geld, Verkaufen geht fast nicht mehr"
            elif self._crashed(multiple, coin.alert_peak):
                fall = 1 - multiple / coin.alert_peak
                reason = f"{fall * 100:.0f} % unter dem Höchststand seit der Meldung"
            elif before and liquidity is not None and liquidity < 0.3 * before:
                reason = "Liquidität wurde abgezogen"
            if reason:
                coin.crash_warned = True
                self.notifier.send(crash_message(coin, reason))
        self.storage.follow_alert(coin, multiple)

    # -- measuring and learning ----------------------------------------------

    async def housekeeping(self) -> None:
        now = self.clock.now()
        self._settle("snapshots", now)
        self._settle("alerts", now)
        follow = self.config.outcome.follow_days * DAY
        for mint, coin in list(self.coins.items()):
            followed = coin.alerted_at and now - coin.alerted_at < follow
            finished = coin.candidate_since and coin.snapshot_id is None
            if finished and not followed and now > coin.evaluate_until:
                self.storage.save_coin(coin)
                del self.coins[mint]
        self.ignored = {mint: until for mint, until in self.ignored.items() if until > now}
        self._searched = {
            query: entry for query, entry in self._searched.items() if now - entry[2] < 2 * DAY
        }
        if now - self._trained_at > self.config.learning.retrain_hours * HOUR:
            await self.learn()
        self._refresh_knowledge(now)
        self.storage.prune(now, self.config.outcome.horizon_hours * HOUR)
        self.storage.commit()

    def _settle(self, table: str, now: float) -> None:
        """Measure what became of the coins whose 24 hours are over."""
        outcome_config = self.config.outcome
        horizon = outcome_config.horizon_hours * HOUR
        for row in self.storage.open_rows(table):
            if now < row["ts"] + horizon:
                continue
            path = self.storage.price_path(row["mint"], row["ts"], row["ts"] + horizon)
            outcome = measure(path, row["ts"], outcome_config)
            self.storage.settle(table, row["id"], outcome)
            if table == "snapshots":
                won = outcome and outcome.max_multiple >= outcome_config.winner_multiple
                self.storage.credit_holders(row["mint"], won, now)
                coin = self.coins.get(row["mint"])
                if coin:
                    coin.snapshot_id = None

    async def learn(self) -> dict:
        """Train on the last two months. The model is only used if it proves itself."""
        now = self.clock.now()
        result, model = await asyncio.to_thread(
            learning.train, self.storage.settled_snapshots(now - 60 * DAY), self.config.learning,
            self.config.outcome.winner_multiple, self.config.outcome.horizon_hours * HOUR,
        )
        self.model, self._trained_at = model, now
        self.storage.set_meta("evaluation", result)
        self.storage.set_meta("model", asdict(model) if model else None)
        self.storage.set_meta("trained_at", now)
        return result

    def _refresh_knowledge(self, now: float) -> None:
        """Winning themes and wallets, from the last seven days."""
        rows = self.storage.settled_snapshots(now - 7 * DAY)
        winner = self.config.outcome.winner_multiple
        self.tracker.winner_words = learning.winner_words(rows, winner)
        if rows:
            base = sum(row["max_multiple"] >= winner for row in rows) / len(rows)
            self.proven = learning.proven_wallets(self.storage.wallet_records(5, 2), base)
