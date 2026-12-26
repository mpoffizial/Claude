"""
GeckoTerminal: unique buyers, who bought, new pools of all launchpads, history.
Its rate limit is tight, so callers batch where the API allows it.
"""

from datetime import datetime
from typing import Optional

from memecoin_scout.data.http import Api
from memecoin_scout.models import Launch, is_curve
from memecoin_scout.utils import as_dict, as_list, clean_text, is_mint, num

NETWORK = "/networks/solana"
MAX_POOLS = 30


def parse_time(value) -> Optional[float]:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def parse_pools(answer) -> list:
    """Flatten the JSON:API answer into plain dicts, one per pool."""
    answer = as_dict(answer)
    tokens = {
        as_dict(item).get("id"): as_dict(as_dict(item).get("attributes"))
        for item in as_list(answer.get("included"))
    }
    pools = []
    for item in as_list(answer.get("data")):
        item = as_dict(item)
        attributes = as_dict(item.get("attributes"))
        relations = as_dict(item.get("relationships"))
        base_id = as_dict(as_dict(relations.get("base_token")).get("data")).get("id") or ""
        mint = str(base_id).removeprefix("solana_")
        token = tokens.get(base_id, {})
        traders = as_dict(as_dict(attributes.get("transactions")).get("h1"))
        pools.append({
            "pool": attributes.get("address"),
            "mint": mint if is_mint(mint) else None,
            "name": clean_text(token.get("name") or attributes.get("name")),
            "symbol": clean_text(
                token.get("symbol") or str(attributes.get("name") or "").split(" / ")[0], 16
            ),
            "dex": as_dict(as_dict(relations.get("dex")).get("data")).get("id") or "",
            "created_at": parse_time(attributes.get("pool_created_at")),
            "price": num(attributes.get("base_token_price_usd")),
            "fdv": num(attributes.get("fdv_usd")),
            "liquidity": num(attributes.get("reserve_in_usd")),
            "volume_h24": num(as_dict(attributes.get("volume_usd")).get("h24")),
            "buyers_h1": num(traders.get("buyers")),
            "sellers_h1": num(traders.get("sellers")),
        })
    return pools


def pool_to_launch(pool: dict) -> Optional[Launch]:
    if not pool["mint"]:
        return None
    return Launch(
        mint=pool["mint"],
        name=pool["name"],
        symbol=pool["symbol"],
        source="geckoterminal",
        # Any other new pool may belong to a coin that is much older than the pool
        created_at=pool["created_at"] if is_curve(pool["dex"]) else None,
        pair=pool["pool"] if is_mint(pool["pool"]) else "",
    )


class GeckoTerminal:
    def __init__(self, api: Api):
        self._api = api

    async def new_pools(self) -> list:
        answer = await self._api.get(f"{NETWORK}/new_pools", {"include": "base_token", "page": 1})
        return [launch for launch in map(pool_to_launch, parse_pools(answer)) if launch]

    async def trending_pools(self, duration: str = "5m", page: int = 1) -> list:
        return parse_pools(await self._api.get(
            f"{NETWORK}/trending_pools",
            {"include": "base_token", "duration": duration, "page": page},
        ))

    async def top_pools(self, page: int = 1) -> list:
        return parse_pools(await self._api.get(
            f"{NETWORK}/pools",
            {"include": "base_token", "sort": "h24_volume_usd_desc", "page": page},
        ))

    async def unique_traders(self, pools: list) -> dict:
        """pool address -> (unique buyers, unique sellers) of the last hour."""
        if not pools:
            return {}
        answer = await self._api.get(f"{NETWORK}/pools/multi/{','.join(pools[:MAX_POOLS])}")
        return {
            pool["pool"]: (pool["buyers_h1"], pool["sellers_h1"]) for pool in parse_pools(answer)
        }

    async def buyers(self, pool: str) -> Optional[list]:
        """Wallets among the latest 300 trades that bought at least $20 worth."""
        answer = await self._api.get(f"{NETWORK}/pools/{pool}/trades")
        if answer is None:
            return None
        bought: dict = {}
        for item in as_list(as_dict(answer).get("data")):
            trade = as_dict(as_dict(item).get("attributes"))
            wallet = trade.get("tx_from_address")
            if trade.get("kind") == "buy" and is_mint(wallet):
                bought[wallet] = bought.get(wallet, 0.0) + num(trade.get("volume_in_usd"), 0.0)
        return [wallet for wallet, usd in bought.items() if usd >= 20]

    async def candles(self, pool: str, timeframe: str = "hour", limit: int = 1000,
                      before: Optional[float] = None) -> list:
        """Oldest first: (timestamp, open, high, low, close, volume in USD)."""
        params = {"aggregate": 1, "limit": limit, "currency": "usd", "token": "base"}
        if before is not None:
            params["before_timestamp"] = int(before)
        answer = await self._api.get(f"{NETWORK}/pools/{pool}/ohlcv/{timeframe}", params)
        attributes = as_dict(as_dict(as_dict(answer).get("data")).get("attributes"))
        rows = []
        for row in as_list(attributes.get("ohlcv_list")):
            values = [num(value) for value in as_list(row)]
            if len(values) == 6 and None not in values:
                rows.append(tuple(values))
        return sorted(rows)
