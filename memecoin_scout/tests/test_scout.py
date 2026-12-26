"""Decisions of the scout itself, with the sources replaced by fixed answers."""

import asyncio
import io

import pytest

from memecoin_scout.config import ScoutConfig
from memecoin_scout.models import Coin, Market, SafetyData, ScoreCard
from memecoin_scout.scout import Scout
from memecoin_scout.storage import DAY, Storage
from memecoin_scout.strategy.scoring import build_features
from memecoin_scout.utils import Clock


def make_scout(**answers) -> Scout:
    scout = Scout(ScoutConfig(), None, Storage(":memory:"), Clock(), lambda text: None)
    scout.sol_usd = 60.0

    async def markets(mints):
        return {mint: answers["market"] for mint in mints}

    async def prices(places):
        return {mint: answers["chain"][pair] for mint, pair in places.items()}

    async def traders(pools, patience):
        return {pool: answers["traders"] for pool in pools if "traders" in answers}

    scout.dex.markets, scout.chain.prices = markets, prices
    scout.gecko.unique_traders = traders
    return scout


def make_market(price_sol=1e-7) -> Market:
    """At 1e-7 SOL per coin all coins together are worth 6,000 dollars."""
    return Market(
        "m", "p", "pumpfun", 0.0, price_sol * 60, price_sol=price_sol, mcap=price_sol * 60e9,
        volume_m5=9000, volume_h1=9000, volume_h24=9000, buys_m5=90, sells_m5=40,
        buys_h1=90, sells_h1=40, change_m5=100.0, change_h1=100.0,
    )


def test_a_new_coin_is_noticed_on_the_chain_before_dexscreener_shows_the_price():
    scout = make_scout(chain={"p": 4e-7, "q": 1e-7}, market=make_market())
    now = scout.clock.now()
    coins = [Coin(mint, "Moo", "MOO", "x", now, created_at=now - 60, pair=pair, next_check=now + 30)
             for mint, pair in (("m", "p"), ("quiet", "q"))]
    scout.coins = {coin.mint: coin for coin in coins}
    asyncio.run(scout.watch_live())
    assert coins[0].candidate_since and round(coins[0].market.mcap) == 24_000
    assert round(coins[0].market.change_h1) == 700      # 100 % up, and four times that since
    assert coins[1].market is None and coins[1].live_checked
    # The chain has seen the high, DexScreener only what is left of it
    scout.chain.prices = lambda places: asyncio.sleep(0, dict.fromkeys(places, 1e-7))
    asyncio.run(scout._refresh_batch(coins[:1]))
    assert build_features(coins[0], now)["peak_share"] == 0.25


def test_reported_coins_are_followed_on_the_chain():
    """Seen live: with a look every 30 seconds the warning came at -53 % instead of -30 %."""
    scout, messages = make_scout(), []
    scout.notifier.send = messages.append
    now = scout.clock.now()
    coin = Coin("m", "Moo", "MOO", "x", now, pair="p", candidate_since=now)
    coin.market, coin.alerted_at, coin.alert_price = make_market(), now, 1e-7 * 60
    scout.coins = {"m": coin}
    for price, told in ((1.9e-7, 0), (2.1e-7, 1), (1.6e-7, 1), (1.4e-7, 2), (1e-7, 2),
                        (2e-7, 2), (1e-7, 2), (2.2e-7, 2), (1.5e-7, 3), (1e-7, 3)):
        scout.chain.prices = lambda places, p=price: asyncio.sleep(0, {"m": p})
        asyncio.run(scout.watch_live())
        assert len(messages) == told
    assert "2.1x" in messages[0] and "33 % unter dem Höchststand" in messages[1]

    scout.chain.prices = lambda places: asyncio.sleep(0, dict.fromkeys(places, 9e-7))
    for exchange, multiple in (("raydium", 1), ("pumpswap", 9)):    # the chain knows this one
        coin.market.dex = exchange
        asyncio.run(scout.watch_live())
        assert round(coin.market.price / coin.alert_price, 3) == multiple


def test_a_dead_pool_on_the_side_does_not_replace_the_real_one():
    """Seen live: DexScreener answers with 0.00000000015 dollars although the coin is busy."""
    def pool(address, dex, liquidity, price):
        return Market("m", address, dex, 0.0, price, liquidity=liquidity, volume_h1=50_000.0)
    real, asked = pool("real", "pumpswap", 30_000.0, 5e-4), []

    async def best_pool(mint):
        asked.append(mint)
        return real
    for answer, expected in (
        (pool("side", "meteoradbc", None, 1.5e-10), real), (pool("side", "meteora", 0.2, 3e-4), real),
        (new := pool("new", "raydium", 9000.0, 4e-4), new), (same := pool("p", "pumpfun", None, 2e-5), same),
    ):
        scout, asked[:] = make_scout(market=answer), []
        scout.dex.best_pool = best_pool
        coin = Coin("m", "Moo", "MOO", "x", 0.0, pair="p", watched_since=scout.clock.now())
        asyncio.run(scout._refresh_batch([coin]))
        assert coin.market is expected and bool(asked) == (expected is real)
        assert coin.pair == expected.pair


def test_a_coin_that_has_collapsed_meanwhile_is_not_examined():
    for chain_price, alive in ((5e-8, False), (5e-7, True)):
        scout = make_scout(chain={"p": chain_price})
        coin = Coin("m", "Moo", "MOO", "x", 0.0, created_at=scout.clock.now() - 60)
        coin.market = make_market(2e-7)         # DexScreener says 12,000 dollars
        examined = []

        async def nothing(coins):
            return {}

        async def examine(coin, account):
            examined.append(coin)

        scout._load_batch_facts, scout._examine = nothing, examine
        asyncio.run(scout._examine_all([coin]))
        assert examined == [coin] * alive
        assert round(coin.market.mcap) == (30_000 if alive else 3_000)


def test_only_the_best_coins_of_the_day_are_reported():
    storage, now = Storage(":memory:"), 100 * DAY
    scout = Scout(ScoutConfig(), None, storage, Clock())

    def examine(hours_ago: float, count: int, points: float) -> None:
        for number in range(count):
            row = storage.add_snapshot(f"{points}-{number}", now - hours_ago * 3600, points, [], {})
            storage.raise_best_score(row, points + number / 100)

    examine(0.5, 30, 40)
    assert scout.threshold(now) == 55       # too few coins to compare with
    examine(1.5, 30, 70)
    assert scout.threshold(now) == 70.28    # two hours: only the two best
    for hour in range(2, 24):
        examine(hour + 0.5, 5, 45)
    assert scout.threshold(now) == 70.06    # a full day: the best 24


def test_no_alert_if_the_coin_collapses_during_the_check():
    """Seen live: 64 points at 11,700 dollars, and seconds later it was worth 1,700."""
    scout = make_scout(chain={"p": 4e-8})
    now = scout.clock.now()
    coin = Coin("m", "Moo", "MOO", "x", now, created_at=now - 70, candidate_since=now)
    coin.market, coin.safety, coin.safety_ts = make_market(2e-7), SafetyData(rugcheck_ok=True), now
    scout.config.alerts.min_score_at_start = scout.config.alerts.min_data_share = 0
    asyncio.run(scout._examine(coin, {"mintAuthority": None}))
    assert not coin.blocks and coin.alerted_at is None and round(coin.market.mcap) == 2_400
    assert scout.storage.best_scores(0) == ([], 0)          # nor does it raise the bar for others


def test_an_early_report_waits_a_moment_to_see_whether_the_price_holds():
    """Seen live: 63 points, and 13 seconds after the report it had lost 90 percent."""
    for prices, reported in (
        ([3.1e-7, 2.7e-7, 2.7e-7, 2.8e-7], True), ([3.1e-7, 2.4e-7, 3.5e-7, 3.5e-7], False),
        ([0, 0, 0, 0], True),       # the chain does not answer
    ):
        scout = make_scout(chain={"p": 3e-7})
        start = now = scout.clock.now()
        scout.clock.now = lambda: now       # noqa: B023
        coin = Coin("m", "Moo", "MOO", "x", now, created_at=now - 70, candidate_since=now, pair="p",
                    evaluate_until=now + 999)
        coin.market, coin.safety = make_market(2e-7), SafetyData(rugcheck_ok=True)
        coin.safety_ts, scout.coins = now, {"m": coin}
        scout.config.alerts.min_score_at_start = scout.config.alerts.min_data_share = 0
        asyncio.run(scout._examine(coin, {"mintAuthority": None}))
        for seconds, price in zip((8, 16, 24, 32), prices):
            now, coin.next_deep_check = start + seconds, 0
            assert coin.alerted_at is None
            assert scout._due() == ([] if coin.proposal else [coin])    # else a new chance
            scout.chain.prices = lambda places, p=price: asyncio.sleep(0, {"m": p} if p else {})
            asyncio.run(scout.watch_live())
        assert bool(coin.alerted_at) == reported and coin.proposal is None


def test_every_alert_raises_the_bar_for_the_next_hour():
    scout, now = make_scout(), 100 * DAY
    coin = Coin("m", "Moo", "MOO", "x", now)
    coin.market, coin.card = make_market(), ScoreCard(56.5, 56.5, {}, [], [], 1.0)
    assert scout.threshold(now) == 55 and scout._worth_an_alert(coin, now)
    for minutes in (50, 40):
        scout.storage.add_alert(coin, now - minutes * 60, "FRÜH", "")
    assert scout.threshold(now) == 57 and not scout._worth_an_alert(coin, now)
    assert scout._worth_an_alert(coin, now + 15 * 60)       # the first one is an hour ago


def test_a_coin_that_slips_back_during_the_check_gets_another_one_at_once():
    """Seen live: 2.6x, then 2.47x during the check, and 3.2x a minute later."""
    scout = make_scout()
    now = scout.clock.now()
    coin = Coin("m", "Moo", "MOO", "x", now, created_at=now - 1800, candidate_since=now, pair="p",
                evaluate_until=now + 999, next_deep_check=now + 999, snapshot_id=1)
    coin.first_mcap, coin.safety, coin.safety_ts = 10_000, SafetyData(rugcheck_ok=True), now
    coin.card, scout.coins = ScoreCard(0, 0, {}, [], [], 1.0), {"m": coin}
    limits = scout.config.alerts
    limits.take_off_min_score = limits.min_data_share = 0

    async def facts(coins):
        return {"m": {"mintAuthority": None}}
    scout._load_batch_facts = facts
    for seen, checked, reported in ((26_000, 24_700, False), (32_000, 31_000, True)):
        scout.apply_market(coin, make_market(seen / 60e9))
        assert scout._due() == [coin] and scout._urgent(coin)
        scout.chain.prices = lambda places, p=checked: asyncio.sleep(0, {"m": p / 60e9})
        asyncio.run(scout.examine_new())
        assert bool(coin.alerted_at) == reported and scout._due() == []


def test_a_coin_that_takes_off_is_reported_without_many_points():
    """Seen live: the two best coins had 46 and 52 points, then they rose 14x and 12x."""
    scout, now = make_scout(), 100 * DAY
    coin = Coin("m", "Moo", "MOO", "x", now, created_at=now - 600)
    coin.first_mcap, coin.card = 10_000, ScoreCard(36, 36, {}, [], [], 1.0)
    coin.candidate_since = coin.snapshot_id = 1
    scout.storage.save_coin(coin)

    def after(mcap, high=0.0):
        coin.market, coin.peak_mcap = make_market(mcap / 60e9), max(mcap, high)
        return scout._worth_an_alert(coin, now)

    assert [after(mcap) for mcap in (10_000, 24_000, 26_000, 79_000, 81_000)] == [
        False, False, True, True, False,        # not enough yet, twice just right, too late
    ]
    assert after(30_000, high=36_000) and not after(30_000, high=40_000)    # already falling
    for change in (dict(blocks=["Betrug"]), dict(card=ScoreCard(12, 12, {}, [], [], 1.0))):
        before = {name: getattr(coin, name) for name in change}
        for values, expected in ((change, False), (before, True)):
            for name, value in values.items():
                setattr(coin, name, value)
            assert after(30_000) is expected

    # The check follows at once, even if the regular checks have ended, but only one time
    scout.clock.now = lambda: now
    coin.next_deep_check = now + 300
    assert scout._due() == [] and not scout._urgent(coin)
    scout.coins = {"m": coin}
    coin.evaluate_until = now - 1
    scout.apply_market(coin, make_market(30_000 / 60e9))
    assert scout._due() == [coin] and scout._urgent(coin)
    coin.next_deep_check = now + 300
    scout.apply_market(coin, make_market(31_000 / 60e9))
    assert scout._due() == []

    for number in range(3):
        assert after(30_000)
        scout._alert(coin)
        assert scout.storage.alerts()[0]["kind"] == "HEBT AB"
    assert coin.card.reasons[0] == "Kurs seit der ersten bestandenen Prüfung: 3.0x" and not after(30_000)
    now += 3601
    assert after(30_000)

    coin.card.score = 90        # each kind can be switched off on its own
    for early, later, expected in ((24, 3, (True, True)), (0, 3, (False, True)),
                                   (24, 0, (True, False))):
        scout.config.alerts.max_per_day = early
        scout.config.alerts.max_take_offs_per_hour = later
        assert (after(10_000), after(30_000)) == expected

    coin.created_at, coin.card.score = now - 20 * DAY, 36     # an old coin that wakes up
    assert after(30_000) and not after(10_000)
    scout._alert(coin)
    assert scout.storage.alerts()[0]["kind"] == "ERWACHT"
    assert coin.card.reasons[0] == "Kurs seit der ersten bestandenen Prüfung: 3.0x"
    scout.config.alerts.max_per_day = 0
    assert not after(30_000)

    scout.storage.add_snapshot("m", now, 36, [], {"mcap": 10_000.0})
    reborn = Scout(ScoutConfig(), None, scout.storage, scout.clock, print)
    assert reborn.coins["m"].first_mcap == 10_000


def test_missing_buyer_numbers_are_fetched_before_a_report():
    """Seen live: 15 trades per wallet, but the numbers were missing and so nobody noticed."""
    for answer, reported in (
        (dict(traders=(80, 40)), True), (dict(traders=(8, 6)), False), ({}, True),
    ):
        messages, scout = [], make_scout(chain={"p": 5e-7}, **answer)
        scout.notifier.send = messages.append
        now = scout.clock.now()
        coin = Coin("m", "Moo", "MOO", "x", now, created_at=now - 1800, candidate_since=now,
                    pair="p", snapshot_id=1, first_mcap=10_000)
        coin.market, coin.safety, coin.safety_ts = make_market(5e-7), SafetyData(rugcheck_ok=True), now
        scout.config.alerts.take_off_min_score = scout.config.alerts.min_data_share = 0
        asyncio.run(scout._examine(coin, {"mintAuthority": None}))
        assert bool(coin.alerted_at) == bool(messages) == reported
        assert any("16 Trades je Wallet" in reason for reason in coin.blocks) != reported
        if reported:
            assert ("nicht abrufbar" in messages[0]) == (not answer)


def test_a_coin_is_never_examined_twice_at_the_same_time():
    """Seen live: 65 points, but the report said 52, because a second check knew less."""
    scout, examined = make_scout(chain={"p": 2e-7}), []
    now = scout.clock.now()
    coin, other = (
        Coin(mint, "Moo", "MOO", "x", now, created_at=now - 60, candidate_since=now, pair="p",
             evaluate_until=now + 999, market=make_market(2e-7)) for mint in ("m", "other"))
    other.market.volume_h1, scout.coins = 10_000, {"m": coin}       # it is examined first

    async def examine(coin, account):
        examined.append(coin.mint)
        coin.snapshot_id = 1            # from here on it counts as a repeated check
        await asyncio.sleep(0.02)
        coin.next_deep_check = now + 300

    async def nothing(coins):
        return {}

    async def both(first, meanwhile, then):
        first = asyncio.create_task(first())
        await asyncio.sleep(0.01)
        meanwhile()
        await asyncio.gather(first, *(step() for step in then))

    scout._examine, scout._load_batch_facts = examine, nothing
    asyncio.run(both(scout.examine_new, lambda: None, (scout.examine_again, scout.examine_new)))
    assert examined == ["m"]

    # A coin that takes off while it waits for a repeated check does not have to wait
    scout.coins["other"], other.snapshot_id, coin.next_deep_check = other, 1, 1
    asyncio.run(both(scout.examine_again, lambda: vars(coin).update(took_off=True, next_deep_check=0),
                     (scout.examine_new,)))
    assert examined == ["m", "other", "m"] and coin.examined_at < 1e12


def test_the_screen_shows_only_coins_that_are_still_alive():
    """Seen live: the best candidate was a coin whose pool had just been emptied."""
    console = pytest.importorskip("rich.console").Console(width=150, record=True, file=io.StringIO())
    from memecoin_scout.monitoring.dashboard import render
    scout = make_scout()
    now = scout.clock.now()
    for name, price in (("Alive", 3e-7), ("Emptied", 0.0)):
        scout.coins[name] = Coin(
            name, name, name, "x", now, created_at=now - 600, market=make_market(price),
            card=ScoreCard(50, 50, {}, [], [], 1.0),
        )
    console.print(render(scout))
    text = console.export_text()
    assert "Alive" in text and "Emptied" not in text


def test_only_the_rise_after_the_first_passed_check_counts():
    """Seen live: up 5 percent every minute, but at first one wallet held 43 percent of it."""
    scout = make_scout()
    now = scout.clock.now()
    coin = Coin("m", "Moo", "MOO", "x", now, created_at=now - 600, candidate_since=now)
    scout.storage.save_coin(coin)
    scout.config.alerts.min_data_share = 2      # no reports in this test
    for mcap, share, start in ((20_000, 43, None), (80_000, 9, 80_000), (90_000, 43, 80_000),
                               (190_000, 9, 80_000), (210_000, 9, 80_000)):
        coin.market = make_market(mcap / 60e9)
        coin.safety, coin.safety_ts = SafetyData(rugcheck_ok=True, max_holder_pct=share), now
        asyncio.run(scout._examine(coin, {"mintAuthority": None}))
        assert bool(coin.blocks) == (share == 43)
        assert (coin.first_mcap and round(coin.first_mcap)) == start
        assert scout._takes_off(coin) == (mcap == 210_000)
    # The first check is all that is kept, so after a restart the count starts anew
    assert Scout(ScoutConfig(), None, scout.storage, Clock()).coins["m"].first_mcap is None
