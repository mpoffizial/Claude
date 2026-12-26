"""
Facts straight from the Solana blockchain, through any public RPC server.

This is the only source without delay. Measured: DexScreener lists a new coin
about 50 seconds after its launch, and its prices are 30 seconds old on average.
"""

import base64
import struct
from typing import Any, Optional

from memecoin_scout.data.http import Api
from memecoin_scout.utils import as_dict, as_list, is_mint

MAX_ACCOUNTS = 100      # per request

# Accounts of this program are Pump.fun's bonding curves. After 8 bytes for the type:
# virtual coins, virtual SOL, real coins, real SOL, supply, sold out, creator,
# two switches, currency (empty for SOL)
PUMP_FUN = "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P"
CURVE = struct.Struct("<8x5Q?32s2s32s")
SOLD_OUT = 4.1e-7       # SOL per coin when the last one is sold; then it moves to the exchange


def curve_price(account: Any) -> Optional[float]:
    """Price in SOL on a Pump.fun bonding curve. None for any other account."""
    account = as_dict(account)
    if account.get("owner") != PUMP_FUN:
        return None
    try:
        raw = base64.b64decode(as_list(account.get("data"))[0])
        coins, sol, _, _, _, sold_out, _, _, currency = CURVE.unpack_from(raw)
    except (IndexError, TypeError, ValueError, struct.error):
        return None
    if any(currency) or not (coins or sold_out):
        return None
    return SOLD_OUT if sold_out else (sol / 1e9) / (coins / 1e6)


class Chain:
    def __init__(self, rpc: Api):
        self._rpc = rpc

    async def accounts(self, addresses: list, **options) -> list:
        """Up to 100 accounts in the same order, None for unknown ones. Empty after an error."""
        if not addresses:
            return []
        answer = await self._rpc.post("", {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getMultipleAccounts",
            "params": [addresses, options],
        })
        return as_list(as_dict(as_dict(answer).get("result")).get("value"))

    async def mint_accounts(self, mints: list) -> dict:
        """mint -> parsed on-chain mint info, up to 100 coins."""
        mints = [mint for mint in mints if is_mint(mint)][:MAX_ACCOUNTS]
        result = {}
        for mint, account in zip(mints, await self.accounts(mints, encoding="jsonParsed")):
            data = as_dict(as_dict(account).get("data"))
            parsed = as_dict(data.get("parsed"))
            if parsed.get("type") == "mint":
                result[mint] = as_dict(parsed.get("info"))
        return result

    async def curve_prices(self, addresses: list) -> dict:
        """address -> current price in SOL, for every Pump.fun curve among them."""
        prices = {}
        for start in range(0, len(addresses), MAX_ACCOUNTS):
            batch = addresses[start:start + MAX_ACCOUNTS]
            accounts = await self.accounts(
                batch, encoding="base64", commitment="processed",
                dataSlice={"offset": 0, "length": CURVE.size},
            )
            for address, account in zip(batch, accounts):
                price = curve_price(account)
                if price:
                    prices[address] = price
        return prices
