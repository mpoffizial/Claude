"""
Facts for the scam check.

RugCheck knows holders, insiders and liquidity locks. The mint account is read
from the chain itself, so the most important switches do not depend on a
third party: can someone print coins, freeze wallets or block selling?
"""

from typing import Optional

from memecoin_scout.data.http import Api
from memecoin_scout.models import SafetyData
from memecoin_scout.utils import as_dict, as_list, clean_text, is_mint, num

NOT_A_PERSON = {"AMM", "LOCKER", "BURN", "LAUNCHPAD"}   # RugCheck account types

# RugCheck flags every young coin with these, so they carry no information here
EXPECTED_FOR_NEW_COINS = ("liquidity", "lp providers", "creator history")


def parse_report(report: dict, pair: str, creator: str) -> SafetyData:
    data = SafetyData(rugcheck_ok=True)
    token = as_dict(report.get("token"))
    if token:
        data.mint_authority = bool(token.get("mintAuthority"))
        data.freeze_authority = bool(token.get("freezeAuthority"))
    data.rugged = report.get("rugged") is True
    data.rug_score = num(report.get("score_normalised"))
    data.holders = num(report.get("totalHolders"))
    data.danger_flags = [
        clean_text(risk.get("name"), 60)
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
        people.append((share, owner, holder.get("insider") is True))
    if people:
        people.sort(reverse=True)
        data.top10_pct = sum(share for share, _, _ in people[:10])
        data.max_holder_pct = people[0][0]
        data.insider_pct = sum(share for share, _, insider in people if insider)
        if creator:
            data.dev_pct = sum(share for share, owner, _ in people if owner == creator)

    locks = [
        num(as_dict(as_dict(market).get("lp")).get("lpLockedPct"))
        for market in as_list(report.get("markets"))
    ]
    locks = [lock for lock in locks if lock is not None]
    if locks:
        data.lp_locked_pct = max(locks)
    return data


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


class SafetySources:
    def __init__(self, rugcheck: Api, rpc: Api):
        self._rugcheck = rugcheck
        self._rpc = rpc

    async def report(self, mint: str, pair: str, creator: str) -> Optional[SafetyData]:
        answer = await self._rugcheck.get(f"/v1/tokens/{mint}/report")
        return parse_report(answer, pair, creator) if isinstance(answer, dict) else None

    async def mint_accounts(self, mints: list) -> dict:
        """mint -> parsed on-chain mint info, up to 100 coins per call."""
        mints = [mint for mint in mints if is_mint(mint)][:100]
        if not mints:
            return {}
        answer = await self._rpc.post("", {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getMultipleAccounts",
            "params": [mints, {"encoding": "jsonParsed"}],
        })
        accounts = as_list(as_dict(as_dict(answer).get("result")).get("value"))
        result = {}
        for mint, account in zip(mints, accounts):
            data = as_dict(as_dict(account).get("data"))
            parsed = as_dict(data.get("parsed"))
            if parsed.get("type") == "mint":
                result[mint] = as_dict(parsed.get("info"))
        return result


def merge_onchain(data: SafetyData, info: Optional[dict]) -> SafetyData:
    """On-chain facts beat RugCheck, which may answer from its cache."""
    if info is not None:
        data.onchain_ok = True
        data.mint_authority = bool(info.get("mintAuthority"))
        data.freeze_authority = bool(info.get("freezeAuthority"))
        data.dangerous_extensions = dangerous_extensions(info)
    return data
