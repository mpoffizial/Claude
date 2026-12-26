"""
Facts for the scam check.

RugCheck knows holders, insiders and liquidity locks. The mint account is read
from the chain itself, so the most important switches do not depend on a
third party: can someone print coins, freeze wallets or block selling?
"""

from collections import Counter
from typing import Optional

from memecoin_scout.data.http import Api
from memecoin_scout.models import SafetyData
from memecoin_scout.utils import as_dict, as_list, clean_text, is_mint, num

NOT_A_PERSON = {"AMM", "LOCKER", "BURN", "LAUNCHPAD"}   # RugCheck account types

# RugCheck flags every young coin with these, so they carry no information here
EXPECTED_FOR_NEW_COINS = ("liquidity", "lp providers", "creator history")

# Holds the unsold coins of every Meteora bonding curve. RugCheck does not know it.
METEORA_CURVE = "FhVo3mqL8PW5pH5U2CN4XE33DokiyZnUwuGpH2hmHLuM"

SYSTEM_PROGRAM = "11111111111111111111111111111111"     # owns every normal wallet
EMPTY_WALLET = 0.03                                     # SOL

# Pump.fun's "Mayhem mode": an AI agent gets extra coins and trades with them
MAYHEM_AGENT = "BwWK17cbHxwWBKZkUYvzxLcNQ1YVyaFezduWbtm2de6s"


def parse_report(report: dict, pair: str, creator: str, on_curve: bool = False) -> SafetyData:
    data = SafetyData(rugcheck_ok=True)
    token = as_dict(report.get("token"))
    if token:
        data.mint_authority = bool(token.get("mintAuthority"))
        data.freeze_authority = bool(token.get("freezeAuthority"))
    data.rugged = report.get("rugged") is True
    data.rug_score = num(report.get("score_normalised"))
    data.holders = num(report.get("totalHolders"))
    data.danger_flags = [
        f"RugCheck-Warnung: {clean_text(risk.get('name'), 60)}"
        for risk in map(as_dict, as_list(report.get("risks")))
        if risk.get("level") == "danger"
        and not any(word in str(risk.get("name")).lower() for word in EXPECTED_FOR_NEW_COINS)
    ]

    known = as_dict(report.get("knownAccounts"))
    creator = str(report.get("creator") or creator)
    people = []
    for holder in map(as_dict, as_list(report.get("topHolders"))):
        owner, address = str(holder.get("owner")), str(holder.get("address"))
        kinds = {as_dict(known.get(key)).get("type") for key in (owner, address)}
        share = num(holder.get("pct"))
        # Skip pools and lockers. The bonding curve itself is the pair address.
        if share is None or kinds & NOT_A_PERSON or pair in (owner, address):
            continue
        if owner == METEORA_CURVE and on_curve:
            continue
        if owner == MAYHEM_AGENT:
            if share >= 5:
                data.danger_flags.append(
                    f"KI-Agent von Pump.fun hält {share:.0f} % und kann verkaufen (Mayhem-Modus)"
                )
            continue
        people.append((share, owner, holder.get("insider") is True))
    if people:
        people.sort(reverse=True)
        data.top_wallets = [owner for share, owner, _ in people if share > 0.02]
        data.top10_pct = sum(share for share, _, _ in people[:10])
        data.max_holder_pct = people[0][0]
        flagged = sum(share for share, _, insider in people if insider)
        data.insider_pct = max(flagged, _linked_wallets(report))
        if creator:
            data.dev_pct = sum(share for share, owner, _ in people if owner == creator)

    # Scammers lock a tiny second pool, so look at the one that is really traded
    pools = []
    for market in map(as_dict, as_list(report.get("markets"))):
        lp = as_dict(market.get("lp"))
        locked = num(lp.get("lpLockedPct"))
        if locked is not None:
            pools.append((market.get("pubkey") == pair, num(lp.get("quoteUSD"), 0.0), locked))
    if pools:
        data.lp_locked_pct = max(pools)[2]
    return data


def _linked_wallets(report: dict) -> float:
    """
    Percent of all coins held by wallets that passed them on to each other. That is
    how insiders hide a big stake behind dozens of small, harmless looking holders.
    """
    supply = num(as_dict(report.get("token")).get("supply"), 0.0)
    held = sum(
        num(as_dict(network).get("currentHolding"), 0.0)
        for network in as_list(report.get("insiderNetworks"))
    )
    return min(100.0, held / supply * 100) if supply else 0.0


def dangerous_extensions(info: dict) -> list:
    """Token-2022 features that let someone take, tax or block coins."""
    found = []
    for item in map(as_dict, as_list(info.get("extensions"))):
        kind, state = item.get("extension"), as_dict(item.get("state"))
        if kind == "permanentDelegate" and state.get("delegate"):
            found.append("Fremde Wallet darf Coins einziehen")
        elif kind == "transferFeeConfig":
            fee = num(as_dict(state.get("newerTransferFee")).get("transferFeeBasisPoints"), 0.0)
            if fee or state.get("transferFeeConfigAuthority"):
                found.append("Steuer auf jede Überweisung möglich")
        elif kind == "transferHook" and state.get("programId"):
            found.append("Fremdes Programm entscheidet über Verkäufe")
        elif kind == "nonTransferable":
            found.append("Coin ist nicht übertragbar")
        elif kind == "defaultAccountState" and state.get("accountState") == "frozen":
            found.append("Neue Wallets sind eingefroren")
        elif kind == "pausableConfig" and state.get("authority"):
            found.append("Handel kann angehalten werden")
    return found


def judge_wallets(data: SafetyData, accounts: list) -> None:
    """
    Are the biggest holders real people? Whoever fakes a crowd fills hundreds of
    wallets with the same amount of SOL. Real people own very different amounts.
    """
    sol = [
        num(as_dict(account).get("lamports"), 0.0) / 1e9 for account in accounts
        if account is None or as_dict(account).get("owner") == SYSTEM_PROGRAM
    ]
    if len(sol) < 5:
        return
    amounts = Counter(round(amount, 3) for amount in sol if amount > 0.002)
    data.twin_wallets = max(amounts.values(), default=1)
    data.empty_wallets_pct = sum(amount < EMPTY_WALLET for amount in sol) / len(sol) * 100


class SafetySources:
    def __init__(self, rugcheck: Api, rpc: Api):
        self._rugcheck = rugcheck
        self._rpc = rpc

    async def report(self, mint: str, pair: str, creator: str,
                     on_curve: bool) -> Optional[SafetyData]:
        answer = await self._rugcheck.get(f"/v1/tokens/{mint}/report")
        if not isinstance(answer, dict):
            return None
        data = parse_report(answer, pair, creator, on_curve)
        judge_wallets(data, await self._accounts(
            data.top_wallets, {"encoding": "base64", "dataSlice": {"offset": 0, "length": 0}}
        ))
        return data

    async def mint_accounts(self, mints: list) -> dict:
        """mint -> parsed on-chain mint info, up to 100 coins per call."""
        mints = [mint for mint in mints if is_mint(mint)][:100]
        result = {}
        for mint, account in zip(mints, await self._accounts(mints, {"encoding": "jsonParsed"})):
            data = as_dict(as_dict(account).get("data"))
            parsed = as_dict(data.get("parsed"))
            if parsed.get("type") == "mint":
                result[mint] = as_dict(parsed.get("info"))
        return result

    async def _accounts(self, addresses: list, options: dict) -> list:
        """Account data in the same order, None for unknown ones. Empty after an error."""
        if not addresses:
            return []
        answer = await self._rpc.post("", {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getMultipleAccounts",
            "params": [addresses, options],
        })
        return as_list(as_dict(as_dict(answer).get("result")).get("value"))


def merge_onchain(data: SafetyData, info: Optional[dict]) -> SafetyData:
    """On-chain facts beat RugCheck, which may answer from its cache."""
    if info is not None:
        data.onchain_ok = True
        data.mint_authority = bool(info.get("mintAuthority"))
        data.freeze_authority = bool(info.get("freezeAuthority"))
        data.dangerous_extensions = dangerous_extensions(info)
    return data
