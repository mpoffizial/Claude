"""
A small fake memecoin market: every service the scout uses, in its real answer
format, on one local web server. Runs on the same (accelerated) clock.
"""

import asyncio
import base64
import hashlib
import json
import math
import random
from dataclasses import dataclass, field
from xml.sax.saxutils import escape

from aiohttp import web

from memecoin_scout.data.chain import CURVE, POOL, PUMP_FUN, PUMP_SWAP, SOL
from memecoin_scout.utils import Clock, base58

BASE58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
SOL_BYTES = bytes.fromhex("069b8857feab8184fb687f634618c035dac439dc1aeb3b5598a0f00000000001")
SUPPLY = 1_000_000_000
SOL_USD = 60
DEX_DELAY = 40      # seconds by which DexScreener is behind the chain


def address(rng: random.Random, suffix: str = "") -> str:
    return "".join(rng.choice(BASE58) for _ in range(44 - len(suffix))) + suffix


@dataclass
class FakeCoin:
    name: str
    symbol: str
    created: float
    caps: list                  # (minute, market cap): price path, log-linear in between
    trades: list                # (from minute, to minute, buys/min, sells/min, $ per trade)
    mint: str = ""
    pair: str = ""
    creator: str = ""
    dex: str = "pumpfun"
    top10: float = 20.0
    dev: float = 1.0
    freeze: bool = False
    farm: bool = False          # one person with many wallets, all filled with the same amount
    socials: bool = True
    streamed: bool = True       # False: existed long before the bot
    side_pool: str = ""         # a dead pool that DexScreener names instead of the real one
    emptied: float = math.inf   # minute at which someone takes the money out of the pool
    holders: list = field(default_factory=list)

    def cap(self, now: float) -> float:
        minute = (now - self.created) / 60
        if minute <= self.caps[0][0]:
            return self.caps[0][1]
        for (m0, c0), (m1, c1) in zip(self.caps, self.caps[1:]):
            if minute <= m1:
                part = (minute - m0) / (m1 - m0)
                return math.exp(math.log(c0) + part * (math.log(c1) - math.log(c0)))
        return self.caps[-1][1]

    def window(self, now: float, minutes: float) -> tuple:
        """(buys, sells, volume) of the last minutes."""
        end = (now - self.created) / 60
        buys = sells = volume = 0.0
        for start, stop, buy_rate, sell_rate, usd in self.trades:
            overlap = max(0.0, min(end, stop) - max(end - minutes, start, 0))
            buys += overlap * buy_rate
            sells += overlap * sell_rate
            volume += overlap * (buy_rate + sell_rate) * usd
        return int(buys), int(sells), volume


class FakeMarket:
    def __init__(self, clock: Clock, seed: int = 1):
        self.clock = clock
        self.rng = random.Random(seed)
        self.coins: dict = {}
        self.topics: list = []              # (title, visible from)
        self.telegram: list = []            # texts the user received
        self.outage: tuple = (0.0, 0.0)     # DexScreener answers 503 during this time
        self.requests: dict = {}
        self._failed_once: set = set()

    def add(self, coin: FakeCoin) -> FakeCoin:
        coin.mint = address(self.rng, "pump")
        coin.pair = address(self.rng)
        coin.creator = coin.creator or address(self.rng)
        coin.holders = coin.holders or [address(self.rng) for _ in range(15)]
        self.coins[coin.mint] = coin
        return coin

    # -- server --------------------------------------------------------------

    def app(self) -> web.Application:
        app = web.Application(middlewares=[self._count])
        app.router.add_get("/ws", self.stream)
        app.router.add_get("/pumpfun/coins/search-unrestricted", self.pumpfun)
        app.router.add_get("/dex/tokens/v1/solana/{mints}", self.dex_tokens)
        app.router.add_get("/dex/token-pairs/v1/solana/{mint}", self.dex_pools)
        app.router.add_get("/dex/latest/dex/search", self.dex_search)
        app.router.add_get("/dex/metas/trending/v1", self.dex_metas)
        app.router.add_get("/dex/{list}/latest/v1", self.dex_lists)
        app.router.add_get("/gecko/networks/solana/{list}", self.gecko_pools)
        app.router.add_get("/gecko/networks/solana/pools/multi/{pools}", self.gecko_multi)
        app.router.add_get("/rugcheck/v1/tokens/{mint}/report", self.rugcheck)
        app.router.add_post("/rpc", self.rpc)
        app.router.add_get("/google/trending/rss", self.google)
        app.router.add_get("/bluesky/xrpc/app.bsky.unspecced.getTrends", self.bluesky)
        app.router.add_get("/kym/{feed}.rss", self.knowyourmeme)
        app.router.add_post("/telegram/bot{token}/sendMessage", self.telegram_send)
        return app

    @web.middleware
    async def _count(self, request, handler):
        service = request.path.split("/")[1]
        self.requests[service] = self.requests.get(service, 0) + 1
        if service == "gecko" and self.requests[service] % 25 == 0:
            return web.Response(status=429, headers={"Retry-After": "10"})
        return await handler(request)

    def _alive(self) -> list:
        now = self.clock.now()
        return [coin for coin in self.coins.values() if coin.created <= now]

    # -- launches ------------------------------------------------------------

    async def stream(self, request):
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        wanted = {json.loads((await ws.receive()).data)["method"] for _ in range(2)}
        assert wanted == {"subscribeNewToken", "subscribeMigration"}
        await ws.send_json({"message": "Successfully subscribed to token creation events."})
        upcoming = sorted(
            (c for c in self.coins.values() if c.streamed and c.created > self.clock.now()),
            key=lambda coin: coin.created,
        )
        for coin in upcoming:
            await self.clock.sleep(coin.created - self.clock.now())
            await ws.send_json({
                "signature": "x", "mint": coin.mint, "traderPublicKey": coin.creator,
                "txType": "create", "initialBuy": coin.dev / 100 * SUPPLY, "solAmount": 1,
                "bondingCurveKey": coin.pair, "marketCapSol": 30, "name": coin.name,
                "symbol": coin.symbol, "uri": "https://ipfs.io/x", "pool": "pump",
            })
        await asyncio.sleep(3600)
        return ws

    async def pumpfun(self, request):
        newest = sorted(self._alive(), key=lambda coin: coin.created, reverse=True)
        return web.json_response([
            {
                "mint": coin.mint, "name": coin.name, "symbol": coin.symbol,
                "creator": coin.creator, "created_timestamp": int(coin.created * 1000),
                "twitter": f"https://x.com/{coin.mint}" if coin.socials else None,
                "telegram": f"https://t.me/{coin.mint}" if coin.socials else None,
                "website": f"https://{coin.mint}.example" if coin.socials else None,
                "bonding_curve": coin.pair, "complete": False,
            }
            for coin in newest if coin.streamed
        ][:int(request.query["limit"])])

    # -- DexScreener ---------------------------------------------------------

    def _pair(self, coin: FakeCoin) -> dict:
        now = self.clock.now() - DEX_DELAY
        cap = coin.cap(now)
        txns, volume, change = {}, {}, {}
        for label, minutes in (("m5", 5), ("h1", 60), ("h6", 360), ("h24", 1440)):
            buys, sells, usd = coin.window(now, minutes)
            if buys + sells:        # DexScreener leaves out empty windows
                txns[label], volume[label] = {"buys": buys, "sells": sells}, usd
                before = coin.cap(max(coin.created, now - minutes * 60))
                change[label] = round((cap / before - 1) * 100, 2)
        pair = {
            "chainId": "solana", "dexId": coin.dex, "pairAddress": coin.pair,
            "baseToken": {"address": coin.mint, "name": coin.name, "symbol": coin.symbol},
            "quoteToken": {"address": SOL, "symbol": "SOL"},
            "priceUsd": f"{cap / SUPPLY:.12f}", "priceNative": f"{cap / SUPPLY / SOL_USD:.15f}",
            "txns": txns, "volume": volume,
            "priceChange": change, "fdv": round(cap), "marketCap": round(cap),
            "pairCreatedAt": int(coin.created * 1000),
        }
        if coin.dex != "pumpfun":
            money = 5000 * math.sqrt(cap / 25_000)
            pair["liquidity"] = {"usd": 2 * money, "base": 1, "quote": money / SOL_USD}
            if now >= coin.created + coin.emptied * 60:     # leaves an absurd last price
                pair |= {
                    "liquidity": {"usd": 35_933.66, "base": 139.1621, "quote": 0.00004969},
                    "priceUsd": "258.21", "priceNative": "4.2857", "marketCap": 258e9,
                }
        if coin.socials:
            pair["info"] = {
                "websites": [{"label": "Website", "url": f"https://{coin.mint}.example"}],
                "socials": [{"type": "twitter", "url": f"https://x.com/{coin.mint}"},
                            {"type": "telegram", "url": f"https://t.me/{coin.mint}"}],
            }
        return pair

    async def dex_tokens(self, request):
        if self.outage[0] <= self.clock.now() < self.outage[1]:
            return web.Response(status=503)
        now, mints = self.clock.now(), request.match_info["mints"].split(",")
        assert len(mints) <= 30
        # New coins only show up after a short delay
        found = [self.coins[m] for m in mints if m in self.coins]
        return web.json_response([
            self._side_pool(c) if c.side_pool else self._pair(c)
            for c in found if now - c.created > 45
        ])

    def _side_pool(self, coin: FakeCoin) -> dict:
        return self._pair(coin) | {
            "dexId": "meteoradbc", "pairAddress": coin.side_pool, "liquidity": None,
            "priceUsd": "0.0000000001505", "priceNative": "0.0000000000025", "marketCap": 0.15,
            "txns": {}, "volume": {"h24": 0.03}, "priceChange": {},
        }

    async def dex_pools(self, request):
        coin = self.coins[request.match_info["mint"]]
        side = [self._side_pool(coin)] if coin.side_pool else []
        return web.json_response(side + [self._pair(coin)])

    async def dex_search(self, request):
        words = request.query["q"].lower().split()
        found = [c for c in self._alive() if any(word in c.name.lower() for word in words)]
        pairs = [self._pair(coin) for coin in found[:30]]
        pairs.append({"chainId": "ethereum", "baseToken": {"address": "0x1", "name": "x"}})
        return web.json_response({"schemaVersion": "1.0.0", "pairs": pairs})

    async def dex_lists(self, request):
        return web.json_response([{"chainId": "base", "tokenAddress": "0x1"}])

    async def dex_metas(self, request):
        return web.json_response([
            {"name": "Hippos", "slug": "hippos", "marketCapChange": {"h6": 12.5, "h24": 40.0}},
        ])

    # -- GeckoTerminal -------------------------------------------------------

    def _pool(self, coin: FakeCoin) -> dict:
        now = self.clock.now()
        buys, sells, _ = coin.window(now, 60)
        cap = coin.cap(now)
        return {
            "id": f"solana_{coin.pair}", "type": "pool",
            "attributes": {
                "address": coin.pair, "name": f"{coin.symbol} / SOL",
                "pool_created_at": "2026-01-01T00:00:00Z",
                "base_token_price_usd": str(cap / SUPPLY), "fdv_usd": str(cap),
                "reserve_in_usd": "5000", "volume_usd": {"h24": "1000"},
                "transactions": {"h1": {
                    "buys": buys, "sells": sells,
                    "buyers": int(buys * 0.75), "sellers": int(sells * 0.75),
                }},
            },
            "relationships": {
                "base_token": {"data": {"id": f"solana_{coin.mint}", "type": "token"}},
                "dex": {"data": {"id": coin.dex, "type": "dex"}},
            },
        }

    async def gecko_pools(self, request):
        return web.json_response({"data": [], "included": []})

    async def gecko_multi(self, request):
        wanted = request.match_info["pools"].split(",")
        return web.json_response(
            {"data": [self._pool(c) for c in self.coins.values() if c.pair in wanted]}
        )

    # -- safety --------------------------------------------------------------

    async def rugcheck(self, request):
        coin = self.coins[request.match_info["mint"]]
        if coin.mint not in self._failed_once:      # every first request fails
            self._failed_once.add(coin.mint)
            return web.Response(status=500)
        share = (coin.top10 - coin.dev) / 9
        holders = [{"address": address(self.rng), "owner": coin.pair, "pct": 60.0}]
        holders += [{"address": address(self.rng), "owner": coin.creator, "pct": coin.dev}]
        holders += [
            {"address": address(self.rng), "owner": wallet, "pct": share, "insider": False}
            for wallet in coin.holders
        ]
        all_buys = coin.window(self.clock.now(), math.inf)[0]
        return web.json_response({
            "mint": coin.mint, "creator": coin.creator, "rugged": False, "score_normalised": 10,
            "token": {"mintAuthority": None, "freezeAuthority": None},
            "risks": [{"name": "Low Liquidity", "level": "danger"}],
            "topHolders": holders, "totalHolders": 15 + int(all_buys * 0.6),
            "markets": [{"lp": {"lpLockedPct": 100}}],
        })

    def _chain(self) -> dict:
        """address -> (program, raw data) of the curves and of the pools with their reserves"""
        now, accounts = self.clock.now(), {}
        for coin in self._alive():
            sol = int(coin.cap(now) / SOL_USD * 10 ** 9)        # as much as all coins are worth
            if coin.dex == "pumpfun":
                curve = CURVE.pack(SUPPLY * 10 ** 6, sol, 0, 0, 0, False, b"x", b"", b"")
                accounts[coin.pair] = PUMP_FUN, curve
                continue
            # A fifth of all coins is in the pool, and a tenth of its SOL only exists on paper
            coins, sol, on_paper = SUPPLY * 10 ** 6 // 5, sol // 5, sol // 50
            if now >= coin.created + coin.emptied * 60:
                coins, sol, on_paper = 7, 9_000_000, 0
            vaults = [hashlib.sha256(f"{kind} {coin.pair}".encode()).digest() for kind in "ab"]
            accounts[coin.pair] = PUMP_SWAP, POOL.pack(
                SOL_BYTES, *vaults, on_paper.to_bytes(16, "little", signed=True)
            )
            for vault, amount in zip(vaults, (coins, sol - on_paper)):
                accounts[base58(vault)] = "Token", bytes(64) + amount.to_bytes(8, "little")
        return accounts

    async def rpc(self, request):
        body = await request.json()
        assert body["method"] == "getMultipleAccounts" and len(body["params"][0]) <= 100
        accounts, options = [], body["params"][1]
        if options["encoding"] == "base64":
            chain, part = self._chain(), options["dataSlice"]
            farmers = {w for coin in self.coins.values() if coin.farm for w in coin.holders}
            for address in body["params"][0]:
                program, raw = chain.get(address, ("11111111111111111111111111111111", b""))
                raw = raw[part["offset"]:part["offset"] + part["length"]]
                accounts.append({
                    "lamports": 10_000_000 if address in farmers else hash(address) % 10 ** 10,
                    "owner": program, "data": [base64.b64encode(raw).decode(), "base64"],
                })
            return web.json_response({"jsonrpc": "2.0", "id": 1, "result": {"value": accounts}})
        for mint in body["params"][0]:
            coin = self.coins.get(mint)
            accounts.append(coin and {"data": {"parsed": {"type": "mint", "info": {
                "mintAuthority": None, "freezeAuthority": coin.creator if coin.freeze else None,
                "supply": "1000000000000000", "decimals": 6,
            }}}})
        return web.json_response({"jsonrpc": "2.0", "id": 1, "result": {"value": accounts}})

    # -- trends --------------------------------------------------------------

    def _titles(self) -> list:
        return [title for title, start in self.topics if start <= self.clock.now()]

    async def google(self, request):
        items = "".join(
            f"<item><title>{escape(t)}</title><ht:approx_traffic>20000+</ht:approx_traffic></item>"
            for t in self._titles() if request.query["geo"] == "US"
        )
        return web.Response(content_type="application/xml", text=(
            '<rss xmlns:ht="https://trends.google.com/trending/rss" version="2.0">'
            f"<channel>{items}</channel></rss>"
        ))

    async def bluesky(self, request):
        return web.json_response({"trends": [{"displayName": "Football", "postCount": 900}]})

    async def knowyourmeme(self, request):
        return web.Response(status=403)     # this source is broken all the time

    # -- Telegram ------------------------------------------------------------

    async def telegram_send(self, request):
        body = await request.json()
        self.telegram.append(body["text"])
        return web.json_response({"ok": True, "result": {}})
