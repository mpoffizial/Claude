"""Themes, scam filter, score, outcome measurement and learning."""

import random

import numpy as np
import pytest

from memecoin_scout.config import (
    CandidateConfig, LearningConfig, NarrativeConfig, OutcomeConfig, SafetyConfig,
)
from memecoin_scout.data.trends import Topic
from memecoin_scout.models import Coin, Market, SafetyData
from memecoin_scout.names import name_keys, spelling, words
from memecoin_scout.strategy import learning
from memecoin_scout.strategy.narratives import NarrativeTracker
from memecoin_scout.strategy.outcomes import measure, simple_exit
from memecoin_scout.strategy.safety import knock_outs
from memecoin_scout.strategy.scoring import FEATURES, build_features, is_candidate, score_coin

HOUR = 3600


# -- names and themes -------------------------------------------------------------

def test_names_are_recognised_in_any_spelling():
    assert words("The Official MooDeng 🦛 Coin") == ("moo", "deng")
    assert {"moo", "deng", "moodeng"} <= name_keys("MooDeng", "$MOO")
    assert name_keys("Pokémon") == name_keys("POKEMON")
    assert spelling("moodeng", "Baby Moo Deng") == "moo deng"
    assert name_keys("67") and name_keys("牛") == frozenset()


def tracker_after_quiet_hours(hours: float) -> NarrativeTracker:
    """Launches with random names, two per minute."""
    rng, tracker = random.Random(1), NarrativeTracker(NarrativeConfig())
    for i in range(int(hours * 120)):
        name = "".join(rng.choice("abcdefghij") for _ in range(8))
        tracker.add_launch(f"old{i}", name, "", f"c{i}", i * 30.0)
    return tracker


def add_wave(tracker, name, start, count, creator="fan{}"):
    for i in range(count):
        tracker.add_launch(f"{name}{i}", name, "", creator.format(i), start + i * 60)
    return tracker.update(start + count * 60)


def test_wave_by_many_creators_is_found():
    waves = add_wave(tracker_after_quiet_hours(5), "Moo Deng", 5 * HOUR, 8)
    assert [(wave.label, wave.launches) for wave in waves] == [("moo deng", 8)]
    assert waves[0].matches("Baby Moo Deng", "") and waves[0].matches("x", "MOODENG")
    assert not waves[0].matches("Moo Cow", "MOO")


def test_headlines_and_short_names_as_topics():
    headline = Topic("Clint Eastwood dies at 96", "Bluesky", 0.3, 0.0)
    assert headline.matches("Clint Eastwood", "CLINT") and not headline.is_name
    assert not headline.matches("Clint", "CLINT") and not headline.matches("Eastwood Dog", "")


def test_spam_by_one_creator_is_no_wave():
    assert add_wave(tracker_after_quiet_hours(5), "Buy This", 5 * HOUR, 20, creator="me") == []


def test_one_person_with_many_wallets_is_no_wave():
    def launch(tracker, count, link):
        for i in range(count):
            # The stream reports a launch first and does not know its links yet
            for links in ("", link.format(i)):
                tracker.add_launch(f"m{i}", "Sexcoin", "SEX", f"w{i}", 5 * HOUR + i * 60, links)
        return tracker
    fake = launch(tracker_after_quiet_hours(5), 29, "https://x.com/a https://a.example")
    assert fake.update(5.5 * HOUR) == []
    assert [fake.earlier_copies(f"m{i}", "Sexcoin") for i in (0, 1, 28)] == [0, 1, 28]
    real = launch(tracker_after_quiet_hours(5), 29, "https://x.com/{}")
    assert real.update(5.5 * HOUR)[0].launches == 29
    assert real.earlier_copies("m28", "Sexcoin") == 0


def test_normal_topics_are_no_wave():
    tracker = tracker_after_quiet_hours(5)
    for i in range(100):        # 10 per half hour, all day long
        tracker.add_launch(f"pepe{i}", "Pepe", "", f"p{i}", i * 180.0)
    assert add_wave(tracker, "Pepe", 5 * HOUR, 12) == []


def test_nothing_is_claimed_before_the_warm_up():
    tracker = tracker_after_quiet_hours(0.4)
    assert tracker.warm_up_minutes > 0
    assert add_wave(tracker, "Moo Deng", 0.4 * HOUR, 9) == []


def test_a_few_old_coins_do_not_replace_the_warm_up():
    # Lists of active coins contain launches from all day long
    tracker = NarrativeTracker(NarrativeConfig())
    for i in range(20):
        tracker.add_launch(f"old{i}", f"Old {i}", "", f"o{i}", i * HOUR)
    for i in range(500):
        tracker.add_launch(f"new{i}", f"New {i}", "", f"n{i}", 20 * HOUR + i)
    assert tracker.warm_up_minutes > 45


def test_offline_time_does_not_make_normal_topics_look_new():
    tracker = tracker_after_quiet_hours(2)
    for i in range(40):
        tracker.add_launch(f"frog{i}", "Frog", "", f"p{i}", i * 180.0)
    # Ten hours offline, then the same rate as before
    assert add_wave(tracker, "Frog", 12 * HOUR, 11) == []


def test_theme_joins_outside_trend():
    tracker = tracker_after_quiet_hours(5)
    tracker.add_topics([Topic("Moo Deng", "KnowYourMeme", 1.0, 0.0)])
    tracker.add_topics([Topic("moo deng", "Bluesky", 0.3, 9.0)])
    assert tracker.topics()[0].source == "KnowYourMeme" and tracker.topics()[0].seen_at == 9.0
    assert tracker.theme("Moo Deng", "").source == "KnowYourMeme"
    wave = add_wave(tracker, "Moo Deng", 5 * HOUR, 8)[0]
    assert wave.topic.source == "KnowYourMeme"
    assert tracker.theme("Moo Deng", "") is wave


# -- scam filter ------------------------------------------------------------------

def make_coin(age_minutes=40, safety=None, **market) -> Coin:
    values = dict(
        mcap=60_000, liquidity=20_000, volume_m5=1500, volume_h1=12_000, volume_h24=12_000,
        buys_m5=30, sells_m5=15, buys_h1=260, sells_h1=150, change_m5=5, change_h1=80,
        buyers_h1=190, sellers_h1=110,
    )
    coin = Coin("m", "Moo Deng", "MOO", "test", 0.0, created_at=1e9 - age_minutes * 60)
    coin.market = Market("m", "p", market.pop("dex", "pumpswap"), 1e9, 0.0001, **{**values, **market})
    coin.safety = safety or SafetyData(
        rugcheck_ok=True, onchain_ok=True, mint_authority=False, freeze_authority=False,
        top10_pct=18, max_holder_pct=3, dev_pct=1, insider_pct=0, lp_locked_pct=100,
    )
    coin.telegram = coin.twitter = "https://example.org"
    return coin


def test_clean_coin_passes():
    assert knock_outs(make_coin(), SafetyConfig()) == []


@pytest.mark.parametrize("field, value, expected", [
    ("mint_authority", True, "drucken"),
    ("freeze_authority", True, "einfrieren"),
    ("dangerous_extensions", ["Steuer auf jede Überweisung möglich"], "Steuer"),
    ("rugged", True, "Betrug"),
    ("danger_flags", ["RugCheck-Warnung: Copycat token"], "Copycat"),
    ("top10_pct", 60, "Top 10"),
    ("max_holder_pct", 20, "Eine Wallet"),
    ("dev_pct", 20, "Ersteller hält"),
    ("insider_pct", 40, "Insider"),
    ("twin_wallets", 11, "Bot-Farm"),
    ("lp_locked_pct", 0, "abziehbar"),
])
def test_every_scam_sign_blocks_the_coin(field, value, expected):
    coin = make_coin()
    setattr(coin.safety, field, value)
    assert any(expected in reason for reason in knock_outs(coin, SafetyConfig()))


def test_market_signs_block_the_coin():
    config = SafetyConfig()
    assert "Niemand" in knock_outs(make_coin(sells_h1=0), config)[0]
    # Seen live: 6,000 buys and 4,000 sells, but the same 23 wallets did all the selling
    staged = make_coin(buyers_h1=2012, sellers_h1=23, buys_h1=6003, sells_h1=3992)
    assert "Vorgetäuschter Handel: 2012 Käufer" in knock_outs(staged, config)[0]
    washed = make_coin(buyers_h1=130, sellers_h1=110, buys_h1=900, sells_h1=700)
    assert "12 Trades je Wallet" in knock_outs(washed, config)[0]
    # Seen live: the numbers were missing once, the coin was reported and lost 99 percent
    washed.blocks = knock_outs(washed, config) + ["Top 10 halten 60 %"]
    for buyers, still_blocked in ((None, True), (None, True), (900, False), (None, False)):
        washed.market.buyers_h1 = buyers
        washed.blocks = knock_outs(washed, config)
        assert ["12 Trades je Wallet" in reason for reason in washed.blocks] == [True] * still_blocked
    # Seen live: 606 buyers and 48 holders, or 466 holders after 173 buys
    fresh = make_coin(age_minutes=5, dex="pumpfun", buyers_h1=606, sellers_h1=600, buys_h1=610)
    fresh.safety.holders = 48
    assert "aber nur 48 Halter" in knock_outs(fresh, config)[0]
    fresh.safety.holders, fresh.safety.top10_pct = 600, 0.2     # the curve holds the rest
    assert knock_outs(fresh, config) == ["Alles schon verkauft (Top 10 halten 0.2 %)"]
    fresh.safety.top10_pct = 18
    fresh.market.buyers_h1, fresh.market.buys_h1, fresh.safety.holders = 104, 173, 466
    assert "466 Halter bei nur 173 Käufen" in knock_outs(fresh, config)[0]
    # DexScreener lags behind: so soon after the launch it only knows half of the buys
    early = make_coin(age_minutes=1.2, dex="pumpfun", buyers_h1=174, sellers_h1=60, buys_h1=87)
    early.safety.holders = 186
    assert knock_outs(early, config) == []
    early.market.buyers_h1 = None
    assert knock_outs(early, config) == []
    fresh.market.dex = "pumpswap"       # the new pool does not know the earlier buys
    assert knock_outs(fresh, config) == []
    assert "Liquidität" in knock_outs(make_coin(liquidity=500), config)[0]
    assert knock_outs(make_coin(liquidity=None, dex="pumpfun"), config) == []
    fast = make_coin()
    fast.migrated_at = fast.created_at + 15
    assert "Börse gekauft" in knock_outs(fast, config)[0]
    assert knock_outs(make_coin(safety=SafetyData()), config) == ["Sicherheitsprüfung nicht möglich"]


# -- traction and score -----------------------------------------------------------

def test_traction_filter():
    config, now = CandidateConfig(), 1e9
    assert is_candidate(make_coin(), now, config)
    for weak in ({"mcap": 3000}, {"mcap": 9e6}, {"mcap": None}, {"volume_h1": 100},
                 {"buys_h1": 5}, {"buys_m5": 0, "sells_m5": 0}, {"change_h1": -80}):
        assert not is_candidate(make_coin(**weak), now, config), weak
    assert is_candidate(make_coin(age_minutes=1, volume_h1=1100), now, config)
    assert not is_candidate(make_coin(age_minutes=4, volume_h1=1100), now, config)
    # Old coins must trade clearly more than on a normal day
    old = 30 * 24 * 60
    assert not is_candidate(make_coin(old, volume_h24=600_000), now, config)
    assert is_candidate(make_coin(old, volume_h24=60_000), now, config)


def test_score_rewards_broad_demand_and_leadership():
    def score(coin, **extra):
        return score_coin(build_features(coin, 1e9, **extra), topic=extra.get("topic"))
    good = score(make_coin())
    bots = score(make_coin(buyers_h1=20, sellers_h1=18))
    held = score(make_coin(safety=SafetyData(True, True, top10_pct=40, max_holder_pct=12, dev_pct=9)))
    assert good.score > bots.score + 10 and good.score > held.score + 5
    # The same money from fewer people is worth less
    few = score(make_coin(buyers_h1=45, sellers_h1=40))
    assert good.score > few.score + 10 and any("wenige große Käufer" in text for text in few.concerns)
    assert any("kleine Käufer (im Schnitt $63)" in text for text in good.reasons)
    assert any("Bots" in text for text in bots.concerns)
    farm = score(make_coin(volume_h1=4000))
    assert farm.score < good.score - 10 and any("Bot-Farm" in text for text in farm.concerns)
    # In the first minutes a coin costs next to nothing, so small amounts are normal
    fresh = score(make_coin(age_minutes=2, volume_h1=4000))
    assert not any("Bot-Farm" in text for text in fresh.concerns)
    copy = score(make_coin(), earlier_copies=26)
    assert any("Serie: schon 26" in text for text in copy.concerns)

    topic = Topic("moo deng", "KnowYourMeme", 1.0, 0.0)
    leader = score(make_coin(), topic=topic, theme_share=0.7, copies=8)
    follower = score(make_coin(), topic=topic, theme_share=0.02, copies=8)
    assert leader.score > good.score + 10 > follower.score + 10
    assert any("Führender" in text for text in leader.reasons)
    assert any("Mitläufer" in text for text in follower.concerns)


def test_the_pace_of_buyers_counts_from_the_moment_a_coin_wakes_up():
    pace = lambda coin: build_features(coin, 1e9)["buyers_per_min"]     # noqa: E731
    young = make_coin(age_minutes=4, buyers_h1=400, buys_m5=500, buys_h1=500)
    assert pace(young) == 100
    young.market.pair_created_at = 1e9 - 120        # moved to the exchange two minutes ago
    assert pace(young) == 200
    unknown = make_coin(age_minutes=4, buyers_h1=None, buys_m5=500, buys_h1=500, dex="pumpfun")
    assert pace(unknown) is None
    unknown.safety.holders = 380        # GeckoTerminal does not answer, RugCheck does
    assert pace(unknown) == 95
    old = 30 * 24 * 60
    assert pace(make_coin(old, buyers_h1=600, buys_m5=50, buys_h1=900)) == 10
    assert pace(make_coin(old, buyers_h1=600, buys_m5=450, buys_h1=900)) == 60
    ageless = make_coin(buyers_h1=1200, buys_m5=50, buys_h1=2000)
    ageless.created_at = None
    assert pace(ageless) == 20


def test_missing_data_is_neither_good_nor_bad():
    full = score_coin(build_features(make_coin(), 1e9))
    blind = make_coin(buyers_h1=None, sellers_h1=None)
    blind.safety = SafetyData(onchain_ok=True)
    card = score_coin(build_features(blind, 1e9))
    assert card.data_share < 0.8 < full.data_share
    assert 0 < card.score < full.score
    assert ["nicht abrufbar" in " ".join(c.concerns) for c in (full, card)] == [False, True]


# -- outcomes ---------------------------------------------------------------------

def path(*multiples, step=600, start=60):
    return [(start + i * step, multiple) for i, multiple in enumerate(multiples)]


def test_only_lasting_peaks_count():
    config = OutcomeConfig(horizon_hours=1)
    outcome = measure(path(2, 4, 40, 6, 5, 1), 0, config)
    assert (outcome.max_multiple, outcome.end_multiple) == (3, 0.5)
    assert measure(path(2, 1, 0.5, 0.1, 0.1, 0.1), 0, config).max_multiple == 1
    # Nor can anyone sell at a price that was gone a minute later
    assert measure(path(2, 2, 900, 2, 2, 2), 0, config).exit_return < 0


def test_reported_coins_gain_nothing_from_being_checked_more_often():
    config = OutcomeConfig(horizon_hours=0.1)
    often = [(60.0 + i * 5, 1 + 4 * (24 <= i < 30)) for i in range(60)]     # high for 30 seconds
    assert measure(often, 0, config).max_multiple == measure(often[::12], 0, config).max_multiple == 1


def test_an_emptied_pool_is_a_total_loss():
    config = OutcomeConfig(horizon_hours=1)
    outcome = measure(path(1, 3, 3, 0, 0, 0), 0, config)
    assert (outcome.max_multiple, outcome.end_multiple) == (3, 0)
    assert outcome.exit_return < 0.5
    assert measure(path(0, 0, 0, 0, 0, 0), 0, config).exit_return == -1


def test_offline_times_are_not_counted_as_results():
    config = OutcomeConfig(horizon_hours=4)
    assert measure([], 0, config) is None
    assert measure(path(1, 2, 3), 0, config) is None                       # stopped early
    assert measure(path(*[1] * 30, start=3000), 0, config) is None         # entry missed
    assert measure(path(*[1] * 24), 0, config) is not None


def test_selling_rule():
    assert simple_exit([1, 1.5, 3, 4, 2.9, 2.7, 9], 0.3, 0) == pytest.approx(3 / 2 + 2.7 / 2 - 1)
    assert simple_exit([1, 0.8, 0.4, 9], 0.3, 0) == pytest.approx(-0.6)
    assert simple_exit([1, 1.0], 0.3, 0.03) == pytest.approx(0.97 / 1.03 - 1)


# -- learning ---------------------------------------------------------------------

def finished_coins(count: int, signal: float, seed: int = 0) -> list:
    """Coins whose chance to win depends on the number of buyers (or not)."""
    rng, rows = np.random.default_rng(seed), []
    for i in range(count):
        features = dict.fromkeys(FEATURES)
        strength = rng.normal()
        features |= {
            "buyers_h1": float(np.exp(4 + 0.8 * strength)), "top10_pct": float(rng.uniform(5, 45)),
            "telegram": float(rng.random() < 0.3), "mcap": float(rng.uniform(1e4, 1e6)),
        }
        won = rng.random() < 1 / (1 + np.exp(2.6 - signal * strength))
        rows.append({
            "ts": i * 300.0, "points": float(rng.uniform(20, 80)), "blocks": [],
            "features": features, "max_multiple": 7.0 if won else 1.2,
            "name": "Moo Deng" if won and i % 2 else f"Coin{i % 7}", "symbol": "",
        })
    return rows


def test_model_activates_only_with_a_real_signal():
    config = LearningConfig()
    result, model = learning.train(finished_coins(2000, 1.5), config, 5.0, 24 * HOUR)
    assert result["active"] and result["auc_model"] > 0.7 and result["lift_model"] > 2
    high, low = dict.fromkeys(FEATURES), dict.fromkeys(FEATURES)
    high["buyers_h1"], low["buyers_h1"] = 400.0, 10.0
    good, bad = model.probabilities([high, low])
    assert good > 3 * bad
    assert model.ranks([high])[0] > 80 > 20 > model.ranks([low])[0]

    for seed in range(5):
        assert learning.train(finished_coins(2000, 0, seed), config, 5.0, 24 * HOUR)[1] is None


def test_model_needs_enough_clean_data():
    config = LearningConfig()
    result, model = learning.train(finished_coins(200, 2), config, 5.0, 24 * HOUR)
    assert model is None and result["samples"] == 200
    scams = [{**row, "blocks": ["x"]} for row in finished_coins(2000, 2)]
    assert learning.train(scams, config, 5.0, 24 * HOUR)[0]["samples"] == 0
    losers = [{**row, "max_multiple": 1.0} for row in finished_coins(2000, 2)]
    assert learning.train(losers, config, 5.0, 24 * HOUR)[1] is None


def test_lift_table_shows_what_winners_have_in_common():
    rows = finished_coins(3000, 1.5)
    won = np.array([row["max_multiple"] >= 5 for row in rows], dtype=float)
    table = learning.lift_table([row["features"] for row in rows], won)
    assert table[0].feature == "buyers_h1" and table[0].high is None and table[0].reliable
    assert not any(row.reliable for row in table if row.feature == "top10_pct")
    assert learning.lift_table([], np.array([])) == []


def test_quality_measures():
    won = np.array([1, 0, 1, 0, 0], dtype=float)
    assert learning.auc(np.array([9, 1, 8, 2, 3.0]), won) == 1.0
    assert learning.auc(np.ones(5), won) == 0.5
    low, high = learning.wilson(5, 10)
    assert low == pytest.approx(0.237, abs=0.001) and high == pytest.approx(0.763, abs=0.001)


def test_winning_themes_and_wallets():
    themes = learning.winner_words(finished_coins(1500, 0), 5.0)
    assert themes["moodeng"] > 3 and "coin3" not in themes
    records = [
        {"wallet": "good", "buys": 10, "wins": 5}, {"wallet": "average", "buys": 100, "wins": 5},
        {"wallet": "lucky", "buys": 5, "wins": 1},
    ]
    assert learning.proven_wallets(records, 0.05) == {"good"}
    assert learning.proven_wallets(records, 0) == set()
