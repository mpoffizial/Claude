"""DexScreener: prices, volume, search, paid profiles and trending metas."""

from typing import Optional

from memecoin_scout.data.http import Api
from memecoin_scout.models import Market
from memecoin_scout.utils import Clock, as_dict, as_list, clean_text, is_mint, num

MAX_ADDRESSES = 30
WRAPPED_SOL = "So11111111111111111111111111111111111111112"


def _liquidity(pool: dict, price: float, price_in_quote: Optional[float]) -> Optional[float]:
    """
    Dollars in the pool. DexScreener adds the coins in there at their current price, and in
    an emptied pool that one is absurd. Seen live: 36,000 dollars, all of them worthless
    coins. What counts is the money on the other side, because sellers are paid from it.
    """
    total, money = num(pool.get("usd")), num(pool.get("quote"))
    if total is None or money is None or not price_in_quote:
        return total
    return min(total, 2 * money * price / price_in_quote)


def parse_pair(row: dict, now: float) -> Optional[Market]:
    base = as_dict(row.get("baseToken"))
    price, price_in_quote = num(row.get("priceUsd")), num(row.get("priceNative"))
    pair = row.get("pairAddress")
    if row.get("chainId") != "solana" or not is_mint(base.get("address")) or not price:
        return None
    txns, volume = as_dict(row.get("txns")), as_dict(row.get("volume"))
    change, info = as_dict(row.get("priceChange")), as_dict(row.get("info"))
    quote = as_dict(row.get("quoteToken"))
    m5, h1 = as_dict(txns.get("m5")), as_dict(txns.get("h1"))
    created_ms = num(row.get("pairCreatedAt"))
    socials = {
        str(as_dict(entry).get("type")): str(as_dict(entry).get("url") or "")
        for entry in as_list(info.get("socials"))
    }
    websites = [str(as_dict(w).get("url") or "") for w in as_list(info.get("websites"))]
    return Market(
        mint=base["address"],
        pair=pair if is_mint(pair) else "",
        dex=str(row.get("dexId") or ""),
        ts=now,
        price=price,
        price_sol=price_in_quote if quote.get("address") == WRAPPED_SOL else None,
        mcap=num(row.get("marketCap"), num(row.get("fdv"))),
        liquidity=_liquidity(as_dict(row.get("liquidity")), price, price_in_quote),
        # A window without trades is left out of the answer, which means zero
        volume_m5=num(volume.get("m5"), 0.0),
        volume_h1=num(volume.get("h1"), 0.0),
        volume_h24=num(volume.get("h24"), 0.0),
        buys_m5=num(m5.get("buys"), 0.0),
        sells_m5=num(m5.get("sells"), 0.0),
        buys_h1=num(h1.get("buys"), 0.0),
        sells_h1=num(h1.get("sells"), 0.0),
        change_m5=num(change.get("m5"), 0.0),
        change_h1=num(change.get("h1"), 0.0),
        pair_created_at=None if created_ms is None else created_ms / 1000,
        name=clean_text(base.get("name")),
        symbol=clean_text(base.get("symbol"), 16),
        twitter=socials.get("twitter", ""),
        telegram=socials.get("telegram", ""),
        website=websites[0] if websites else "",
        boosted=bool(num(as_dict(row.get("boosts")).get("active"))),
    )


def best_pairs(rows: list, now: float) -> dict:
    """
    Pick the pool that counts per coin: the busiest one with money in it. Right
    after a graduation that is the new pool, although the curve had more volume.
    """
    best: dict = {}
    for row in rows:
        market = parse_pair(as_dict(row), now)
        if market is None:
            continue
        current = best.get(market.mint)
        if current is None or _rank(market) > _rank(current):
            best[market.mint] = market
    return best


def _rank(market: Market) -> tuple:
    funded = market.liquidity is not None and not market.drained
    return funded, market.volume_h1, market.volume_h24


class DexScreener:
    def __init__(self, api: Api, lists_api: Api, clock: Clock):
        self._api = api
        self._lists = lists_api
        self._clock = clock

    async def markets(self, mints: list) -> Optional[dict]:
        """Markets for up to 30 coins. None if the request failed."""
        rows = await self._api.get(f"/tokens/v1/solana/{','.join(mints[:MAX_ADDRESSES])}")
        return None if rows is None else best_pairs(as_list(rows), self._clock.now())

    async def best_pool(self, mint: str) -> Optional[Market]:
        """
        The market of one coin, chosen from all its pools. markets() can not do that:
        DexScreener names only one pool per coin there, and sometimes the wrong one.
        """
        rows = as_list(await self._api.get(f"/token-pairs/v1/solana/{mint}"))
        market = best_pairs(rows, self._clock.now()).get(mint)
        if market:      # as old as its first pool, usually the bonding curve
            created = [num(as_dict(row).get("pairCreatedAt")) for row in rows]
            market.coin_created_at = min((ms / 1000 for ms in created if ms), default=None)
        return market

    async def search(self, query: str) -> Optional[dict]:
        """Markets of coins with a matching name. None if the request failed."""
        answer = await self._api.get("/latest/dex/search", {"q": query})
        if answer is None:
            return None
        return best_pairs(as_list(as_dict(answer).get("pairs")), self._clock.now())

    async def promoted_mints(self) -> list:
        """Coins whose team or community just paid for a profile, boost or takeover."""
        mints: list = []
        for path in (
            "/token-profiles/latest/v1",
            "/token-boosts/latest/v1",
            "/community-takeovers/latest/v1",
        ):
            for row in as_list(await self._lists.get(path)):
                entry = as_dict(row)
                if entry.get("chainId") == "solana" and is_mint(entry.get("tokenAddress")):
                    mints.append(entry["tokenAddress"])
        return list(dict.fromkeys(mints))

    async def trending_metas(self) -> list:
        """Themes with their market cap change, for example "Penguins" +40 % in 24 h."""
        metas = []
        for row in as_list(await self._lists.get("/metas/trending/v1")):
            entry = as_dict(row)
            change = as_dict(entry.get("marketCapChange"))
            if entry.get("name"):
                metas.append({
                    "name": clean_text(entry["name"]),
                    "change_h6": num(change.get("h6"), 0.0),
                    "change_h24": num(change.get("h24"), 0.0),
                })
        return metas
