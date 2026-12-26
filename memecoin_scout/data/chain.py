"""
Facts straight from the Solana blockchain, through any public RPC server.

This is the only source without delay. Measured: DexScreener lists a new coin
about 50 seconds after its launch, and its prices are 30 seconds old on average.
"""

import base64
import struct
from typing import Any, Optional

from memecoin_scout.data.http import Api
from memecoin_scout.utils import as_dict, as_list, base58, is_mint

MAX_ACCOUNTS = 100      # per request

# Accounts of this program are Pump.fun's bonding curves. After 8 bytes for the type:
# virtual coins, virtual SOL, real coins, real SOL, supply, sold out, creator,
# two switches, currency (empty for SOL)
PUMP_FUN = "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P"
CURVE = struct.Struct("<8x5Q?32s2s32s")
SOLD_OUT = 4.1e-7       # SOL per coin when the last one is sold; then it moves to the exchange

# Accounts of this program are the pools of PumpSwap, that exchange. After the coin:
# currency, account with the coins, account with the SOL, and lamports that only
# exist on paper but count for the price
PUMP_SWAP = "pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA"
POOL = struct.Struct("<75x32s32x32s32s42x16s")
SOL = "So11111111111111111111111111111111111111112"
BALANCE = (64, 8)       # where the account of a coin or of wrapped SOL has its balance

# With less of either someone has emptied the pool, and what is left has no real price.
# So few coins would only be left in an honest pool at a value of a billion dollars.
MIN_COINS, MIN_SOL = 10 ** 12, 10 ** 9      # a million coins, one SOL


def _content(account: Any, program: str, layout: struct.Struct) -> Optional[tuple]:
    account = as_dict(account)
    if account.get("owner") != program:
        return None
    try:
        return layout.unpack_from(base64.b64decode(as_list(account.get("data"))[0]))
    except (IndexError, TypeError, ValueError, struct.error):
        return None


def curve_price(account: Any) -> Optional[float]:
    """Price in SOL on a Pump.fun bonding curve. None for any other account."""
    content = _content(account, PUMP_FUN, CURVE)
    if content is None:
        return None
    coins, sol, _, _, _, sold_out, _, _, currency = content
    if any(currency) or not (coins or sold_out):
        return None
    return SOLD_OUT if sold_out else (sol / 1e9) / (coins / 1e6)


def pool_reserves(account: Any) -> Optional[tuple]:
    """Accounts with the coins and with the SOL of a PumpSwap pool, and the paper lamports."""
    content = _content(account, PUMP_SWAP, POOL)
    if content is None or base58(content[0]) != SOL:
        return None
    _, coins, sol, on_paper = content
    return base58(coins), base58(sol), int.from_bytes(on_paper, "little", signed=True)


def balance(account: Any) -> int:
    try:
        return int.from_bytes(base64.b64decode(as_list(as_dict(account).get("data"))[0]), "little")
    except (IndexError, TypeError, ValueError):
        return 0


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

    async def _read(self, addresses: list, offset: int, length: int) -> list:
        """Raw part of any number of accounts in the same order, None after an error."""
        result = []
        for start in range(0, len(addresses), MAX_ACCOUNTS):
            batch = addresses[start:start + MAX_ACCOUNTS]
            accounts = await self.accounts(
                batch, encoding="base64", commitment="processed",
                dataSlice={"offset": offset, "length": length},
            )
            result += accounts if len(accounts) == len(batch) else [None] * len(batch)
        return result

    async def prices(self, addresses: list) -> dict:
        """address -> current price in SOL, for Pump.fun's curves and pools among them."""
        prices, pools = {}, {}
        for address, account in zip(addresses, await self._read(addresses, 0, POOL.size)):
            price, pool = curve_price(account), pool_reserves(account)
            if price:
                prices[address] = price
            elif pool:
                pools[address] = pool
        accounts = [account for coins, sol, _ in pools.values() for account in (coins, sol)]
        balances = [balance(account) for account in await self._read(accounts, *BALANCE)]
        for (address, pool), coins, sol in zip(pools.items(), balances[::2], balances[1::2]):
            sol += pool[2]
            if coins >= MIN_COINS and sol >= MIN_SOL:
                prices[address] = (sol / 1e9) / (coins / 1e6)
        return prices
