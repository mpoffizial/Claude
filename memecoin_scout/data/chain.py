"""
Facts straight from the Solana blockchain, through any public RPC server.

This is the only source without delay. Measured: DexScreener lists a new coin
about 50 seconds after its launch, and its prices are 30 seconds old on average.
"""

import base64
import hashlib
import struct
from typing import Any, Optional

from memecoin_scout.data.http import Api
from memecoin_scout.utils import as_dict, as_list, base58, base58_bytes, is_mint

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

# With fewer coins someone has emptied the pool, and what is left has no real price.
# In an honest pool so few would only be left at a value of a billion dollars.
MIN_COINS = 10 ** 12    # a million, each has six decimals

# The curve Ed25519, on which all keys of Solana wallets lie
PRIME = 2 ** 255 - 19
CURVE_D = -121665 * pow(121666, -1, PRIME)


def _derived(program: str, *seeds: bytes) -> bytes:
    """
    Address of an account that belongs to a program: the first hash that is not
    the key of a possible wallet.
    """
    seed = b"".join(seeds)
    for number in range(255, -1, -1):
        raw = hashlib.sha256(
            seed + bytes([number]) + base58_bytes(program) + b"ProgramDerivedAddress"
        ).digest()
        y2 = pow(int.from_bytes(raw, "little") % 2 ** 255, 2, PRIME)
        if pow((y2 - 1) * (CURVE_D * y2 + 1), (PRIME - 1) // 2, PRIME) == PRIME - 1:
            return raw
    raise ValueError("no address")


def pool_address(mint: str) -> str:
    """
    Where a coin from Pump.fun is traded once its curve is sold out. DexScreener
    only names the pool about a minute later.
    """
    coin = base58_bytes(mint)
    creator = _derived(PUMP_FUN, b"pool-authority", coin)
    return base58(_derived(PUMP_SWAP, b"pool", bytes(2), creator, coin, base58_bytes(SOL)))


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

    async def prices(self, places: dict) -> dict:
        """
        mint -> current price in SOL. places: mint -> address of its curve or pool.
        From a sold-out curve the way leads on to the pool the coin has moved to.
        """
        found = list(zip(places, await self._read(list(places.values()), 0, POOL.size)))
        moved = [mint for mint, account in found if curve_price(account) == SOLD_OUT]
        found += zip(moved, await self._read([pool_address(m) for m in moved], 0, POOL.size))
        prices, pools = {}, {}
        for mint, account in found:
            price, pool = curve_price(account), pool_reserves(account)
            if price:
                prices[mint] = price
            elif pool:
                prices.pop(mint, None)      # the last one of its curve is history
                pools[mint] = pool
        accounts = [account for coins, sol, _ in pools.values() for account in (coins, sol)]
        balances = [balance(account) for account in await self._read(accounts, *BALANCE)]
        for (mint, pool), coins, sol in zip(pools.items(), balances[::2], balances[1::2]):
            sol += pool[2]
            if coins >= MIN_COINS and sol > 0:
                prices[mint] = (sol / 1e9) / (coins / 1e6)
        return prices
