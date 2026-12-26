"""
The whole bot against a fake market, 600 times faster than real time:
scams, followers, a real winner, a coin that crashes and one that wakes up.
"""

import asyncio
import io
import random
import re

import aiohttp
import pytest
from aiohttp import web

from memecoin_scout.config import OutcomeConfig, ScoutConfig, SourceConfig
from memecoin_scout.models import Coin
from memecoin_scout.monitoring.report import build_report
from memecoin_scout.scout import Scout
from memecoin_scout.storage import Storage
from memecoin_scout.tests.fake_market import FakeCoin, FakeMarket, address
from memecoin_scout.utils import Clock

SPEED = 600
RUNTIME_MINUTES = 215
SYLLABLES = "ba ko mi ra to zu le ni do pa shi wo ga fe lu chi".split()


def random_name(rng: random.Random) -> str:
    return " ".join(
        "".join(rng.choice(SYLLABLES) for _ in range(3)).title() for _ in range(rng.choice((1, 2)))
    )


def build_market(clock: Clock) -> tuple:
    market, rng, start = FakeMarket(clock), random.Random(5), clock.now()
    minute = lambda m: start + m * 60       # noqa: E731

    for _ in range(300):        # what almost all launches look like
        market.add(FakeCoin(
            random_name(rng), "DUD", minute(rng.uniform(0, 150)),
            caps=[(0, 5000), (5, 6500), (15, 4500)], trades=[(0, 10, 3, 2, 40)], socials=False,
        ))
    cast = {
        "rug": market.add(FakeCoin(     # a few wallets hold almost everything
            "Rug Rabbit", "RUG", minute(5), caps=[(0, 5000), (25, 90_000), (40, 95_000), (41, 300)],
            trades=[(0, 41, 20, 4, 150)], top10=82, dev=30,
        )),
        "honeypot": market.add(FakeCoin(    # wallets can be frozen, nobody can sell
            "Honey Pot", "POT", minute(8), caps=[(0, 5000), (30, 80_000), (200, 400_000)],
            trades=[(0, 200, 12, 0, 120)], freeze=True,
        )),
        "farm": market.add(FakeCoin(    # a big crowd, but all of it is the same person
            "New Year Kittens", "NYK", minute(9), caps=[(0, 5000), (30, 80_000), (200, 400_000)],
            trades=[(0, 200, 14, 8, 60)], top10=12, dev=0.5, farm=True,
        )),
        "loser": market.add(FakeCoin(   # some demand, then it fades
            "Sad Potato", "SAD", minute(10), caps=[(0, 5000), (20, 30_000), (60, 45_000), (180, 7000)],
            trades=[(0, 60, 4, 3.6, 90), (60, 180, 1, 2, 60)], top10=33, dev=6, socials=False,
        )),
        "riser": market.add(FakeCoin(   # nothing special at first, but it keeps growing
            "Quiet Otter", "OTTER", minute(11),
            caps=[(0, 5000), (8, 12_000), (30, 15_000), (60, 60_000), (200, 200_000)],
            trades=[(0, 300, 50, 34, 60)], top10=20, dev=1,
        )),
        "crash": market.add(FakeCoin(   # looks great, then collapses
            "Skibidi <b>Owl</b> [red]", "OWL", minute(12),
            caps=[(0, 5000), (20, 35_000), (45, 70_000), (60, 14_000), (300, 9000)],
            trades=[(0, 45, 60, 24, 25), (45, 300, 1, 2, 50)], top10=14, dev=0.5,
        )),
        "winner": market.add(FakeCoin(  # leads its theme and keeps growing
            "Moo Deng", "MOODENG", minute(22),
            caps=[(0, 5000), (15, 20_000), (30, 45_000), (90, 400_000), (150, 700_000)],
            trades=[(0, 400, 40, 24, 25)], top10=17, dev=1,
        )),
        "emptied": market.add(FakeCoin(     # the creator takes the money out of the pool
            "Turbo Toad", "TURBO", minute(60), dex="pumpswap",
            caps=[(0, 20_000), (30, 60_000), (300, 90_000)], trades=[(0, 300, 90, 45, 30)],
            top10=15, emptied=50,
        )),
        "sleeper": market.add(FakeCoin(     # 20 days old, wakes up when the meme goes viral
            "Chill Guy", "CHILLGUY", minute(-20 * 1440), dex="pumpswap", streamed=False,
            side_pool=address(rng),
            caps=[(0, 40_000), (20 * 1440 + 40, 40_000), (20 * 1440 + 160, 400_000)],
            trades=[(0, 20 * 1440 + 40, 0.05, 0.05, 40), (20 * 1440 + 40, 30_000, 25, 14, 90)],
        )),
    }
    followers = [
        market.add(FakeCoin(
            name, "MOODENG", minute(20 + i * 1.5), caps=[(0, 5000), (10, 9000), (30, 12_000), (60, 5000)],
            trades=[(0, 30, 2.5, 2, 60)],
        ))
        for i, name in enumerate(["Moo Deng", "Baby Moo Deng", "MOODENG", "moo deng"] * 3)
    ]
    market.topics = [
        ("chill guy", minute(42)), ("skibidi owl", minute(2)), ("turbo toad", minute(55)),
        ("weather", 0.0),
    ]
    market.outage = (minute(30), minute(33))
    return market, cast, followers


def remember_last_day(storage: Storage, now: float) -> None:
    """The bot has run before, so it knows what a normal day looks like."""
    rng = random.Random(9)
    for i in range(1440):
        ts = now - 86400 + i * 60
        storage.save_coin(Coin(
            address(rng), random_name(rng), "X", "pumpportal", ts, created_at=ts,
            creator=address(rng),
        ))
    storage.commit()


async def simulate(path: str) -> dict:
    clock = Clock(speed=SPEED)
    market, cast, followers = build_market(clock)
    runner = web.AppRunner(market.app(), shutdown_timeout=0.1)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    config = ScoutConfig(
        sources=SourceConfig(
            pumpportal_ws=f"ws://127.0.0.1:{port}/ws", pumpfun_url=f"{base}/pumpfun",
            dexscreener_url=f"{base}/dex", geckoterminal_url=f"{base}/gecko",
            rugcheck_url=f"{base}/rugcheck", solana_rpc_url=f"{base}/rpc",
            google_trends_url=f"{base}/google", bluesky_url=f"{base}/bluesky",
            knowyourmeme_url=f"{base}/kym", telegram_url=f"{base}/telegram",
        ),
        outcome=OutcomeConfig(horizon_hours=2),
    )
    config.alerts.telegram_token, config.alerts.telegram_chat_id = "123:abc", "42"
    storage = Storage(path)
    remember_last_day(storage, clock.now())
    console: list = []
    async with aiohttp.ClientSession() as session:
        scout = Scout(config, session, storage, clock, console.append)
        task = asyncio.create_task(scout.run())
        await asyncio.sleep(RUNTIME_MINUTES * 60 / SPEED)
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        await scout.housekeeping()
        reborn = Scout(config, session, storage, clock, console.append)     # restart
        single = Scout(config, session, Storage.copy_of(path, 5.0), clock, console.append)
        await single.poll_trends()
        checked = {name: await single.check(coin.mint) for name, coin in cast.items()}
    await runner.cleanup()
    return {
        "market": market, "cast": cast, "followers": followers, "scout": scout,
        "checked": checked,
        "reborn": reborn, "storage": storage, "console": console, "config": config,
        "alerts": {row["mint"]: row for row in storage.alerts()},
        "snapshots": {row["mint"]: row for row in storage.settled_snapshots()},
    }


@pytest.fixture(scope="module")
def result(tmp_path_factory) -> dict:
    return asyncio.run(simulate(str(tmp_path_factory.mktemp("scout") / "scout.db")))


def test_finds_the_winner_early(result):
    winner = result["cast"]["winner"]
    alert = result["alerts"][winner.mint]
    assert alert["kind"] == "FRÜH"
    assert alert["ts"] - winner.created < 45 * 60
    assert alert["theme"] == "moo deng"
    assert result["snapshots"][winner.mint]["max_multiple"] >= 5


def test_reports_a_coin_that_takes_off_later(result):
    alert = result["alerts"][result["cast"]["riser"].mint]
    assert alert["kind"] == "HEBT AB" and alert["score"] < 50
    assert 19_000 < alert["mcap"] < 40_000 and alert["peak_multiple"] > 4
    text = next(text for text in result["console"] if "HEBT AB: Quiet Otter" in text)
    rise = re.search(r"Kurs seit der ersten bestandenen Prüfung: (\d\.\d)x", text)
    assert rise and 2.5 <= float(rise[1]) < 4      # it was worth 8,000 to 12,000 dollars then


def test_finds_the_old_coin_that_wakes_up(result):
    alert = result["alerts"][result["cast"]["sleeper"].mint]
    assert alert["kind"] == "ERWACHT"
    assert alert["peak_multiple"] > 2


def test_never_alerts_scams_duds_or_followers(result):
    allowed = ("winner", "riser", "sleeper", "crash", "emptied")
    assert set(result["alerts"]) <= {result["cast"][name].mint for name in allowed}
    snapshots, cast = result["snapshots"], result["cast"]
    assert any("Top 10" in reason for reason in snapshots[cast["rug"].mint]["blocks"])
    assert any("einfrieren" in reason for reason in snapshots[cast["honeypot"].mint]["blocks"])
    assert any("Bot-Farm" in reason for reason in snapshots[cast["farm"].mint]["blocks"])


def test_warns_when_an_alerted_coin_crashes(result):
    messages = result["market"].telegram
    assert any("Skibidi" in text and "unter dem Höchststand" in text for text in messages)


def test_the_absurd_price_of_an_emptied_pool_is_no_profit(result):
    coin = result["cast"]["emptied"]
    alert = result["alerts"][coin.mint]
    assert alert["last_multiple"] == 0 and alert["peak_multiple"] < 5
    assert result["snapshots"][coin.mint]["end_multiple"] == 0
    messages = [text for text in result["market"].telegram if "Turbo Toad" in text]
    assert any("Im Pool ist kaum noch Geld" in text for text in messages)


def test_messages_reach_the_phone_and_are_escaped(result):
    messages = result["market"].telegram
    assert any("Neue Themenwelle: moo deng" in text for text in messages)
    assert any("seit der Meldung" in text for text in messages)
    assert all("<b>Owl</b>" not in text for text in messages)
    assert any("Skibidi &lt;b&gt;Owl&lt;/b&gt; [red]" in text for text in messages)
    assert len(messages) == len(result["console"])


def test_measures_what_became_of_the_coins(result):
    rug = result["snapshots"][result["cast"]["rug"].mint]
    assert rug["end_multiple"] < 0.05
    records = result["storage"].wallet_records(1, 1)
    assert {row["wallet"] for row in records} >= set(result["cast"]["winner"].holders)


def test_survives_broken_sources(result):
    status = dict(result["scout"].source_status())
    assert status["DexScreener"] == "ok"            # was down for three minutes
    assert status["KnowYourMeme"].startswith("gestört")
    assert result["market"].requests["gecko"] > 25  # some of them were answered with 429


def test_continues_after_a_restart(result):
    reborn, winner = result["reborn"], result["cast"]["winner"]
    coin = reborn.coins[winner.mint]
    assert coin.alerted_at == result["alerts"][winner.mint]["ts"]
    assert coin.milestone >= 5
    assert reborn.coins[result["cast"]["crash"].mint].crash_warned
    assert any(wave.core == "moodeng" and wave.announced for wave in reborn.tracker.narratives)


def test_single_coins_can_be_checked(result):
    checked = result["checked"]
    assert checked["sleeper"].blocks == [] and checked["sleeper"].card.score > 50
    assert any("Trend „chill guy“" in text for text in checked["sleeper"].card.reasons)
    assert any("Top 10" in text for text in checked["rug"].blocks)


def test_dashboard_shows_names_as_they_are(result):
    console = pytest.importorskip("rich.console").Console(width=150, record=True, file=io.StringIO())
    from memecoin_scout.monitoring.dashboard import render
    console.print(render(result["reborn"]))
    console.print(render(result["scout"]))
    text = console.export_text()
    assert "Skibidi <b>Owl</b> [red]" in text
    assert "KnowYourMeme gestört" in text and "moo deng" in text


def test_report_is_complete(result):
    text = build_report(result["storage"], result["config"])
    assert f"Meldungen: {len(result['alerts'])}" in text
    assert "Vom Betrugsfilter gestoppt" in text
    assert "Moo Deng" in text
