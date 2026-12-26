"""Parsers for the external sources and the HTTP layer."""

import asyncio
import base64

import aiohttp
from aiohttp import web

from memecoin_scout.data import (
    chain, dexscreener, geckoterminal, launches, safety_sources, trends,
)
from memecoin_scout.data.http import Api
from memecoin_scout.tests.fake_market import SOL_BYTES
from memecoin_scout.utils import Clock, base58, clean_text

MINT = "7GCihgDB8fe6KNjn2MYtkzZcRjQy3t9GHdC8uHYmW2hr"
POOL = "9wFFyRfZBsuAha4YcuxcXLKwMxJR43S7fPfQLusDBzvT"
WALLET = "4Nd1mBQtrMJVYVfKf2PJy9NZUZdTAsp7D4xWLs4gDB4T"


def test_stream_launch():
    message = {
        "txType": "create", "mint": MINT, "name": "Moo Deng", "symbol": "MOO",
        "traderPublicKey": WALLET, "initialBuy": 50_000_000, "bondingCurveKey": POOL,
    }
    launch = launches.parse_stream_launch(message, 123.0)
    assert (launch.name, launch.dev_pct, launch.pair, launch.created_at) == ("Moo Deng", 5, POOL, 123)
    assert launches.parse_stream_launch({**message, "mint": "<script>"}, 1) is None
    assert launches.parse_stream_launch({"message": "subscribed"}, 1) is None


def test_names_from_strangers_are_cleaned():
    assert clean_text("\x1b[31mred\u202egnp.exe\n\n x") == "[31mred gnp.exe x"
    assert len(clean_text("a" * 500)) == 40


def test_dexscreener_uses_the_pool_that_counts_and_keeps_unknown_apart_from_zero():
    def pair(liquidity, price, **extra):
        return {
            "chainId": "solana", "dexId": "pumpswap", "pairAddress": POOL, "priceUsd": price,
            "baseToken": {"address": MINT, "name": "Moo", "symbol": "MOO"},
            "liquidity": {"usd": liquidity}, **extra,
        }
    busy = {"volume": {"h1": 80_000}}
    rows = [pair(10, "0.5"), pair(5000, "0.7", marketCap=9000), pair(20, "0.6", **busy),
            pair(None, "0.4", dexId="pumpfun", **busy),     # the curve it came from
            {**pair(9e9, "1"), "chainId": "base"}, None, {"chainId": "solana"}]
    market = dexscreener.best_pairs(rows, 1.0)[MINT]
    assert (market.price, market.mcap, market.volume_h1, market.buys_m5) == (0.7, 9000, 0, 0)
    assert market.buyers_h1 is None and not market.on_curve

    curve = pair(0, "0.1", dexId="pumpfun")
    del curve["liquidity"]
    market = dexscreener.parse_pair(curve, 1.0)
    assert market.liquidity is None and market.on_curve and not market.drained


def test_a_coin_is_as_old_as_its_first_pool():
    # Right after the move to the exchange DexScreener does not know the age of the new pool
    base = {"chainId": "solana", "priceUsd": "1", "baseToken": {"address": MINT}}
    rows = [{**base, "dexId": "pumpswap", "pairAddress": POOL, "liquidity": {"usd": 9000}},
            {**base, "dexId": "pumpfun", "pairAddress": WALLET, "pairCreatedAt": 1_700_000_000_000},
            {**base, "dexId": "pumpfun", "priceUsd": None, "pairCreatedAt": 1_700_000_900_000}]

    class Answer:
        async def get(self, path):
            return rows
    market = asyncio.run(dexscreener.DexScreener(Answer(), None, Clock()).best_pool(MINT))
    assert (market.pair, market.pair_created_at) == (POOL, None)
    assert market.coin_created_at == 1_700_000_000
    rows = None
    assert asyncio.run(dexscreener.DexScreener(Answer(), None, Clock()).best_pool(MINT)) is None


def test_the_last_price_of_an_emptied_pool_is_worthless():
    # Seen live: after the rug pull the coin was "worth" 303 million dollars
    row = {
        "chainId": "solana", "dexId": "pumpswap", "pairAddress": POOL, "priceUsd": "0.3031",
        "baseToken": {"address": MINT}, "marketCap": 303_126_576, "liquidity": {"usd": 3.91},
    }
    assert dexscreener.parse_pair(row, 1.0).drained
    assert not dexscreener.parse_pair({**row, "liquidity": {"usd": 8000}}, 1.0).drained
    # And here DexScreener multiplied the last 139 coins by their absurd price
    row |= {"priceUsd": "258.21", "priceNative": "4.2857",
            "liquidity": {"usd": 35_933.66, "base": 139.1621, "quote": 0.00004969}}
    assert dexscreener.parse_pair(row, 1.0).drained
    # An honest pool: a bit less money than coins, because some of it only exists on paper
    row |= {"priceUsd": "0.00002278", "priceNative": "0.0000003795",
            "liquidity": {"usd": 8878, "base": 218_000_000, "quote": 65.2}}
    assert 7_800 < dexscreener.parse_pair(row, 1.0).liquidity < 7_850


def test_price_on_the_bonding_curve():
    def account(coins=1_073_000_000, sol=30, sold_out=False, currency=b"", **changes):
        raw = chain.CURVE.pack(
            coins * 10 ** 6, sol * 10 ** 9, 1, 2, 3, sold_out, b"creator", b"", currency
        ) + b"more"
        return {"owner": chain.PUMP_FUN, "data": [base64.b64encode(raw).decode()], **changes}
    assert round(chain.curve_price(account()) * 1e9, 2) == 27.96    # SOL for all at the start
    assert chain.curve_price(account(currency=b"USDC")) is None
    assert chain.curve_price(account(coins=0)) is None
    assert round(chain.curve_price(account(coins=0, sol=9, sold_out=True)) * 1e9) == 410
    for broken in ({"owner": "x"}, {"data": ["AAAA"]}, {"data": ["%"]}, {"data": []}, {"data": 5}):
        assert chain.curve_price(account(**broken)) is None
    assert chain.curve_price(None) is None


def test_price_in_a_pool_of_the_exchange():
    """Real numbers of a coin after its crash: 3 SOL are left, 17.6 more count for the price."""
    def account(raw, owner=chain.PUMP_SWAP):
        return {"owner": owner, "data": [base64.b64encode(raw).decode()]}

    def pool(number, currency=SOL_BYTES, on_paper=17_600_000_000):
        reserves = (bytes([number, kind]) + bytes(30) for kind in (1, 2))
        return account(chain.POOL.pack(
            currency, *reserves, on_paper.to_bytes(16, "little", signed=True)
        ) + b"more")

    known = {"crashed": pool(1), "worthless": pool(2, on_paper=-6_000_000),
             "euro": pool(3, currency=b"E" * 32), "no coins": pool(4),
             "no SOL": pool(5, on_paper=0), "wallet": account(b"", "1" * 32), "gone": None}
    for number, coins, sol in (
        (1, 885_000_000, 3.0), (2, 8e8, 0.03), (3, 5e8, 5), (4, 7, 5), (5, 5e6, 0)
    ):
        for kind, amount in ((1, coins * 10 ** 6), (2, sol * 10 ** 9)):
            address = base58(bytes([number, kind]) + bytes(30))
            known[address] = account(int(amount).to_bytes(8, "little"), "Token")
    asked = []

    async def accounts(addresses, **options):
        asked.append((len(addresses), options["dataSlice"]))
        return [known.get(address) for address in addresses]

    service = chain.Chain(None)
    service.accounts = accounts
    prices = asyncio.run(service.prices({name: name for name in list(known)[:7]}))
    assert {name: round(price * 1e9, 5) for name, price in prices.items()} == {
        "crashed": 23.27684, "worthless": 0.03,
    }
    head, tail = {"offset": 0, "length": 261}, {"offset": 64, "length": 8}
    assert asked == [(7, head), (8, tail)]

    # A real coin and its pool: the address can be calculated as soon as the curve is sold out
    mint = "Gzun37CqXHXUQbUwpYj87wqVEuMCWuNdwab4GLhNpump"
    assert chain.pool_address(mint) == "327hx6mbBHMH3uCP5we8XnFtfd4g6N8nY32CVxDCmrxs"
    known["curve"] = account(
        chain.CURVE.pack(0, 0, 0, 0, 0, True, b"", b"", b""), chain.PUMP_FUN
    )
    assert asyncio.run(service.prices({mint: "curve"})) == {mint: chain.SOLD_OUT}   # not yet there
    known[chain.pool_address(mint)] = known["crashed"]
    asked.clear()
    assert asyncio.run(service.prices({mint: "curve"})) == {mint: prices["crashed"]}
    assert asked == [(1, head), (1, head), (2, tail)]
    known[chain.pool_address(mint)] = known["no coins"]
    assert asyncio.run(service.prices({mint: "curve"})) == {}

    async def half(addresses, **options):       # the second question fails
        return [known[address] for address in addresses] if options["dataSlice"]["offset"] == 0 else []
    service.accounts = half
    assert asyncio.run(service.prices({"a": "crashed", "b": "gone"})) == {}
    assert base58(SOL_BYTES) == chain.SOL and base58(bytes(32)) == "1" * 32


def gecko_answer(dex: str) -> dict:
    return {
        "data": [{
            "attributes": {
                "address": POOL, "name": "MOO / SOL", "pool_created_at": "2026-12-01T10:00:00Z",
                "base_token_price_usd": "0.001", "fdv_usd": "1000000",
                "transactions": {"h1": {"buys": 90, "buyers": 60, "sellers": 40}},
            },
            "relationships": {
                "base_token": {"data": {"id": f"solana_{MINT}"}}, "dex": {"data": {"id": dex}},
            },
        }],
        "included": [{"id": f"solana_{MINT}", "attributes": {"name": "Moo Deng", "symbol": "MOO"}}],
    }


def test_geckoterminal_pools():
    pool = geckoterminal.parse_pools(gecko_answer("pump-fun"))[0]
    assert (pool["name"], pool["buyers_h1"], pool["fdv"]) == ("Moo Deng", 60, 1_000_000)
    assert geckoterminal.pool_to_launch(pool).created_at == 1796119200
    # A new exchange pool says nothing about the age of the coin
    pool = geckoterminal.parse_pools(gecko_answer("pumpswap"))[0]
    assert geckoterminal.pool_to_launch(pool).created_at is None
    assert geckoterminal.parse_pools(None) == geckoterminal.parse_pools({"data": [None]})[1:] == []


def test_rugcheck_ignores_pools_and_finds_the_creator():
    report = {
        "creator": WALLET, "rugged": False, "score_normalised": 33, "totalHolders": 812,
        "token": {"mintAuthority": None, "freezeAuthority": WALLET},
        "knownAccounts": {"amm-owner": {"name": "Raydium", "type": "AMM"}},
        "topHolders": [
            {"address": "x1", "owner": "amm-owner", "pct": 30},
            {"address": "x2", "owner": POOL, "pct": 25},
            {"address": "x3", "owner": WALLET, "pct": 6, "insider": True},
            {"address": "x4", "owner": "somebody", "pct": 4},
        ],
        "markets": [{"pubkey": "small", "lp": {"lpLockedPct": 100, "quoteUSD": 3}},
                    {"pubkey": "big", "lp": {"lpLockedPct": 0, "quoteUSD": 13_000}}, {"lp": None}],
        "risks": [{"name": "Low Liquidity", "level": "danger"},
                  {"name": "Copycat token", "level": "danger"}, {"name": "x", "level": "warn"}],
    }
    data = safety_sources.parse_report(report, POOL, "")
    assert (data.top10_pct, data.max_holder_pct, data.dev_pct, data.insider_pct) == (10, 6, 6, 6)
    assert data.top_wallets == [WALLET, "somebody"]
    assert data.freeze_authority and data.mint_authority is False
    assert data.danger_flags == ["RugCheck-Warnung: Copycat token"]
    # Locking a tiny second pool is an old trick; the pool that is traded counts
    assert data.lp_locked_pct == 0
    report["markets"][0]["pubkey"] = POOL
    assert safety_sources.parse_report(report, POOL, "").lp_locked_pct == 100
    # Many small holders, but they got their coins from each other
    report["token"]["supply"] = 1000
    report["insiderNetworks"] = [{"size": 8, "currentHolding": 300}, {"currentHolding": 100}]
    assert safety_sources.parse_report(report, POOL, "").insider_pct == 40
    # Eleven big holders with exactly 0.010 SOL each are one person
    wallet = lambda sol: {"lamports": sol * 1e9, "owner": safety_sources.SYSTEM_PROGRAM}   # noqa
    safety_sources.judge_wallets(data, [wallet(0.0101)] * 11 + [wallet(5), None, {"owner": "x"}])
    assert data.twin_wallets == 11 and round(data.empty_wallets_pct) == 92
    safety_sources.judge_wallets(data, [wallet(x) for x in (0, 0, 0, 0, 0, 0.4, 7, 12)])
    assert data.twin_wallets == 1
    # The chain is right, even if RugCheck answers from an old cache
    merged = safety_sources.merge_onchain(data, {"mintAuthority": WALLET, "freezeAuthority": None})
    assert merged.mint_authority and not merged.freeze_authority


def test_special_holders():
    curve, agent = safety_sources.METEORA_CURVE, safety_sources.MAYHEM_AGENT
    report = {"topHolders": [{"owner": curve, "address": "a", "pct": 80},
                             {"owner": agent, "address": "b", "pct": 12},
                             {"owner": WALLET, "address": "c", "pct": 3}]}
    data = safety_sources.parse_report(report, POOL, "", on_curve=True)
    assert data.top10_pct == 3 and "KI-Agent von Pump.fun hält 12 %" in data.danger_flags[0]
    # Traded elsewhere while 80 % are still for sale on the curve: that is a trap
    assert safety_sources.parse_report(report, POOL, "").max_holder_pct == 80


def test_dangerous_token_extensions():
    info = {"extensions": [
        {"extension": "metadataPointer", "state": {"authority": WALLET}},
        {"extension": "permanentDelegate", "state": {"delegate": WALLET}},
        {"extension": "transferFeeConfig", "state": {
            "transferFeeConfigAuthority": None,
            "newerTransferFee": {"transferFeeBasisPoints": 500},
        }},
        {"extension": "transferHook", "state": {"programId": None}},
    ]}
    assert len(safety_sources.dangerous_extensions(info)) == 2
    assert safety_sources.dangerous_extensions({}) == []


def test_trend_feeds():
    google = """<rss xmlns:ht="https://trends.google.com/trending/rss"><channel><item>
        <title>chill guy</title><ht:approx_traffic>200,000+</ht:approx_traffic></item>
        <item><title>everton vs sunderland</title><ht:approx_traffic>1M+</ht:approx_traffic></item>
        <item><title>bc ferries</title><ht:approx_traffic>500+</ht:approx_traffic></item>
        </channel></rss>"""
    (topic,) = trends.parse_google_trends(google, 5.0)
    assert (topic.label, topic.weight) == ("chill guy", 0.7)
    assert topic.matches("Just A Chill Guy", "CHILL") and topic.matches("x", "CHILLGUY")
    assert not topic.matches("Chill Dog", "CHILL")

    def memes(*titles, now=5.0, date="", **options):
        items = "".join(f"<item><title>{t}</title><pubDate>{date}</pubDate></item>" for t in titles)
        xml = f"<rss><channel>{items}</channel></rss>"
        return {t.label: t.weight for t in trends.parse_knowyourmeme(xml, now, **options)}
    assert list(memes(
        "What Is ‘Moo Deng’ And Why?", "It's Time To Put 'Ding Fries Are Done' On Repeat",
        "It's The Time Of Year For 'Season's Greetings'", "It's Here And It's Big",
        titles_are_memes=False,
    )) == ["Moo Deng", "Ding Fries Are Done", "Season's Greetings"]
    entries = memes("Gnome Floyd / Gnoyd", "Lion (Slang)", titles_are_memes=True)
    assert list(entries) == ["Gnome Floyd", "Gnoyd", "Lion"]
    assert entries["Gnome Floyd"] == 1.0 and entries["Lion"] < 0.5      # fits too many coins
    old = "Wed, 16 Dec 2026 15:54:40 -0500"
    assert memes("Doomcat", date=old, now=1798000000, titles_are_memes=True)
    assert not memes("Doomcat", date=old, now=1800000000, titles_are_memes=True)
    assert trends.parse_google_trends("<html>Access denied", 5.0) == []
    assert trends.parse_bluesky({"trends": [{"displayName": "Penguins"}]}, 5.0)[0].weight == 0.3
    assert trends.parse_bluesky({"error": "x"}, 5.0) == []


def test_http_backs_off_and_recovers():
    async def scenario():
        answers = iter([429, 200] + [500] * 6 + [200])
        calls = []

        async def handler(request):
            calls.append(request.path)
            return web.json_response({"fine": True}, status=next(answers))

        app = web.Application()
        app.router.add_get("/{path}", handler)
        runner = web.AppRunner(app, shutdown_timeout=0.1)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        clock = Clock(speed=1000)
        async with aiohttp.ClientSession() as session:
            port = site._server.sockets[0].getsockname()[1]
            api = Api("Test", f"http://127.0.0.1:{port}", 600, session, clock)
            assert api.status == "wartet"
            assert await api.get("/a") == {"fine": True}        # waited, then tried again
            assert api.limiter.interval > api.limiter.base_interval
            for _ in range(3):
                assert await api.get("/b") is None
            assert api.status.startswith("gestört")
            before = len(calls)
            assert await api.get("/c") is None                  # paused: no request is sent
            assert len(calls) == before
            await clock.sleep(20)
            assert await api.get("/d") == {"fine": True}
            assert api.status == "ok"
            api.limiter.too_fast(500.0)         # nobody waits for this answer
            assert api.limiter.delay > 400 and await api.get("/e", patience=15) is None
            assert len(calls) == before + 1
        await runner.cleanup()
    asyncio.run(scenario())
