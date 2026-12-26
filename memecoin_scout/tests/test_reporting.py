"""Storage, report, messages, looking back at winners and the .env file."""

import asyncio
import os

import pytest

from memecoin_scout import main
from memecoin_scout.config import ScoutConfig, load_env_file
from memecoin_scout.models import Coin, Market, ScoreCard
from memecoin_scout.monitoring import alerts
from memecoin_scout.monitoring.report import build_report, describe_range
from memecoin_scout.scout import Scout
from memecoin_scout.storage import DAY, Storage
from memecoin_scout.strategy import winners
from memecoin_scout.strategy.outcomes import Outcome
from memecoin_scout.utils import Clock

MINT = "7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr"


def make_coin(mint=MINT, name="Moo Deng", creator="dev", seen=1000.0) -> Coin:
    coin = Coin(mint, name, "MOO", "test", seen, created_at=seen, creator=creator)
    coin.market = Market(mint, "p", "pumpswap", seen, 0.001, mcap=50_000, liquidity=9000)
    coin.card = ScoreCard(70, 70, {}, ["100 Käufer"], ["Ersteller hält 6 %"], 1.0)
    return coin


# -- storage ----------------------------------------------------------------------

def test_creator_and_wallet_records():
    storage = Storage(":memory:")
    for number, multiple in enumerate((8.0, 1.0)):
        coin = make_coin(f"m{number}", seen=1000.0 + number)
        storage.save_coin(coin)
        storage.add_early_holders(coin.mint, ["w1", "w1", f"w{number + 2}"])
        row = storage.add_snapshot(coin.mint, coin.first_seen, 50, [], {})
        storage.settle("snapshots", row, Outcome(multiple, 1.0, 0.0))
        storage.credit_holders(coin.mint, multiple >= 5, 2000.0)
    assert storage.creator_record("dev", 5000) == (2, 1)
    assert storage.creator_record("", 5000) == (None, None)
    assert {r["wallet"]: (r["buys"], r["wins"]) for r in storage.wallet_records(1, 0)} == {
        "w1": (2, 1), "w2": (1, 1), "w3": (1, 0),
    }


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
    assert scout.threshold(now) == 70.29    # two hours: only the very best
    for hour in range(2, 24):
        examine(hour + 0.5, 5, 45)
    assert scout.threshold(now) == 70.18    # a full day: the best twelve


def test_coin_survives_a_round_trip_and_old_data_is_dropped():
    storage = Storage(":memory:")
    for coin in (make_coin("kept"), make_coin("forgotten")):
        storage.save_coin(coin)
        storage.add_price(coin.mint, 1000.0, 1.0)
    storage.add_snapshot("kept", 1000.0, 50, ["Top 10 halten 80 %"], {"mcap": 1.0})
    assert storage.load_coin("kept").name == "Moo Deng"
    late = make_coin("found a day later")
    late.first_seen += DAY
    storage.save_coin(late)
    assert [row["mint"] for row in storage.launches_since(0)] == ["kept", "forgotten"]
    storage.prune(1000.0 + 5 * DAY, DAY)
    assert storage.load_coin("kept") and storage.load_coin("forgotten") is None
    assert storage.price_path("kept", 0, 1e12) == []


def test_reading_commands_work_on_a_copy(tmp_path):
    path = str(tmp_path / "scout.db")
    original = Storage(path)
    original.save_coin(make_coin())
    original.commit()
    original.save_coin(make_coin("unsaved"))        # a running bot is in the middle of writing
    copy = Storage.copy_of(path, 5.0)
    copy.save_coin(make_coin("x"))
    assert copy.load_coin(MINT) and original.load_coin("x") is None
    assert Storage.copy_of(str(tmp_path / "missing.db"), 5.0).count_coins() == 0


# -- report -----------------------------------------------------------------------

def filled(alert_multiple: float, others: float, count: int = 40) -> str:
    storage = Storage(":memory:")
    for i in range(count):
        for name, multiple in (("good", alert_multiple), ("other", others)):
            coin = make_coin(f"{name}{i}")
            storage.save_coin(coin)
            outcome = Outcome(multiple, 0.1, multiple / 2 - 1)
            row = storage.add_snapshot(coin.mint, i, 50, [], {"telegram": float(name == "good")})
            storage.settle("snapshots", row, outcome)
            if name == "good":
                storage.add_alert(coin, float(i), "FRÜH", "")
        for row in storage.open_rows("alerts"):
            storage.settle("alerts", row["id"], Outcome(alert_multiple, 0.1, 0.0))
    return build_report(storage, ScoutConfig())


def test_report_gives_an_honest_verdict():
    assert "messbar besser" in filled(9.0, 1.0)
    assert "schlechter als der Durchschnitt" in filled(1.0, 9.0)
    assert "nicht nachweisbar" in filled(1.0, 1.0)
    assert "noch nicht möglich" in filled(9.0, 1.0, count=5)
    assert "noch nicht möglich" in build_report(Storage(":memory:"), ScoutConfig())


def test_report_names_the_common_ground_of_winners():
    text = filled(9.0, 1.0)
    line = next(line for line in text.splitlines() if "Telegram verlinkt" in line)
    assert "ja" in line and "2.0x" in line
    assert describe_range("telegram", None, 0.0) == "nein"
    assert describe_range("mcap", 12_000.0, 50_000.0) == "12000 bis 50000"


# -- messages ---------------------------------------------------------------------

def test_alert_text_is_safe_for_telegram():
    text = alerts.alert_message(make_coin(name="<a href='evil'>x</a> & co"), "FRÜH", 4600.0, None)
    assert "<a href='evil'>" not in text and "&amp; co" in text
    assert f'<a href="https://dexscreener.com/solana/{MINT}">' in text
    plain = alerts.to_plain(text)
    assert "<a href='evil'>x</a> & co ($MOO)" in plain and "Alter 60 min" in plain
    assert f"DexScreener: https://dexscreener.com/solana/{MINT}" in plain


def test_telegram_is_retried_and_console_works_without_it():
    class FlakyTelegram:
        def __init__(self):
            self.answers = [None, {"ok": False}, {"ok": True}]
            self.sent = []

        async def post(self, path, body):
            self.sent.append((path, body["text"]))
            return self.answers.pop(0)

    async def scenario():
        printed, api = [], FlakyTelegram()
        silent = alerts.Notifier(api, "", "", Clock(), printed.append)
        silent.send("<b>Hallo</b>")
        assert printed == ["Hallo"] and not silent.telegram_active
        notifier = alerts.Notifier(api, "1:a", "7", Clock(speed=10_000), printed.append)
        notifier.send("Test")
        task = asyncio.create_task(notifier.run())
        await asyncio.sleep(0.05)
        task.cancel()
        assert api.sent == [("/bot1:a/sendMessage", "Test")] * 3
    asyncio.run(scenario())


# -- winners ----------------------------------------------------------------------

def test_replay_of_a_winner():
    def candle(hour, mcap):
        price = mcap / 1e9
        return (hour * 3600.0, price, price, price, price, 1.0)
    # No trades between hour 7 and 23
    hourly = [candle(h, 50_000) for h in range(0, 7)] + [candle(h, 200_000) for h in range(23, 80)]
    daily = [candle(0, 60_000), candle(24 * 10, 3_000_000), candle(24 * 12, 900_000)]
    winner = winners.replay("Moo", 0.0, hourly, daily)
    assert winner.mcap_at == {1: 50_000, 6: 50_000, 24: 200_000, 72: 200_000}
    assert (winner.hours_to_big, winner.peak, winner.hours_to_peak) == (264, 3_000_000, 264)
    assert winners.replay("Small", 0.0, hourly, []) is None
    assert winners.replay("Empty", 0.0, [], []) is None
    text = winners.describe([winner] * 6)
    assert "100 % brauchten länger als einen Tag" in text and "15.0x" in text
    assert "Zu wenige" in winners.describe([winner])


def test_the_look_back_loses_no_coin_when_the_limit_is_reached():
    clock = Clock(speed=100_000)
    start = clock.now() - 20 * DAY

    class Gecko:
        healthy, calls = True, 0

        async def answer(self, rows):
            self.calls += 1
            self.healthy = self.calls % 3 > 0       # every third request is refused
            return rows if self.healthy else []

        async def top_pools(self, page):
            return await self.answer([
                dict(pool=f"p{i}", mint=f"m{i}", name=f"Coin {i}", created_at=start,
                     price=0.002, fdv=2_000_000) for i in range(5)
            ])

        async def trending_pools(self, duration, page):
            return await self.answer([])

        async def candles(self, pool, timeframe, limit, before=None):
            return await self.answer([
                (start + hour * 3600, 0, 0, 0, 1e-5 * (hour + 1), 1) for hour in range(300)
            ])

    found = asyncio.run(winners.study(Gecko(), clock, 1, lambda text: None))
    assert len(found) == 5 and found[0].hours_to_big == 100
    assert found[0].mcap_at[1] == 10_000


# -- settings ---------------------------------------------------------------------

def test_options_work_before_and_after_the_command():
    for line in ("--data x report", "report --data x"):
        arguments = main.parse_arguments(line.split())
        assert (arguments.command, arguments.data, arguments.no_dashboard) == ("report", "x", False)
    assert main.parse_arguments([]).command == "run"
    assert main.parse_arguments(["check", MINT]).address == MINT
    with pytest.raises(SystemExit):
        main.parse_arguments(["check"])


def test_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    monkeypatch.setenv("SOLANA_RPC_URL", "keep")
    path = tmp_path / ".env"
    path.write_text("# mine\nOTHER='1'\nTELEGRAM_CHAT_ID=old\nSOLANA_RPC_URL=ignored\n")
    main.save_env(path, {"TELEGRAM_CHAT_ID": 42})
    assert path.read_text() == "# mine\nOTHER='1'\nSOLANA_RPC_URL=ignored\nTELEGRAM_CHAT_ID=42\n"
    load_env_file(str(path))
    assert os.environ.pop("OTHER") == "1" and os.environ["SOLANA_RPC_URL"] == "keep"
    assert ScoutConfig().alerts.telegram_chat_id == "42"
    os.environ.pop("TELEGRAM_CHAT_ID")
