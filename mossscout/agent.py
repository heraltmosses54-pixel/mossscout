"""Agent orchestration: resolve -> gather (CoinGecko + Solana) -> judge.

Partial failure is reported, not hidden: if one source fails, the memo says
which facts are unknown instead of inventing them.
"""
from __future__ import annotations

import re

from . import coingecko, risk, solana
from .sample import SAMPLE_REPORT

_BASE58 = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")


def looks_like_address(text: str) -> bool:
    return bool(_BASE58.match((text or "").strip()))


def sample_report() -> dict:
    report = {**SAMPLE_REPORT}
    report["flags"] = risk.evaluate(report["token"], report["pools"],
                                    report["info"], report["onchain"])
    report["verdict"] = risk.verdict(report["flags"])
    return report


def scout(query: str, cg: coingecko.CoinGeckoClient | None = None,
          sol: solana.SolanaClient | None = None) -> dict:
    cg = cg or coingecko.CoinGeckoClient()
    sol = sol or solana.SolanaClient()
    query = query.strip()
    address = query if looks_like_address(query) else coingecko.resolve_ticker(cg, query)
    if not address:
        raise LookupError(f"no Solana token found for {query!r} via CoinGecko pool search")

    sources, errors = [], []
    token = coingecko.parse_token(cg.token_data(address))
    sources.append("CoinGecko onchain token data — /onchain/networks/solana/tokens/{address}")

    try:
        pools = coingecko.parse_pools(cg.token_pools(address))
        sources.append("CoinGecko onchain pools — /onchain/networks/solana/tokens/{address}/pools")
    except coingecko.CoinGeckoError as exc:
        pools, errors = [], errors + [str(exc)]

    try:
        info = coingecko.parse_token_info(cg.token_info(address))
        sources.append("CoinGecko token info — /onchain/networks/solana/tokens/{address}/info")
    except coingecko.CoinGeckoError as exc:
        info, errors = {}, errors + [str(exc)]

    comparables = []
    for category in info.get("categories") or []:
        try:
            comparables = cg.category_markets(category, per_page=5)
            if comparables:
                sources.append(f"CoinGecko category markets — /coins/markets?category={category}")
                break
        except coingecko.CoinGeckoError as exc:
            errors.append(str(exc))

    onchain: dict = {}
    supply_ui = None
    for step in ("supply", "authorities", "largest"):
        try:
            if step == "supply":
                supply_ui = sol.token_supply(address).get("supply_ui")
                onchain["supply_ui"] = supply_ui
            elif step == "authorities":
                onchain.update(sol.mint_authorities(address))
                onchain["supply_ui"] = supply_ui if supply_ui is not None \
                    else onchain.get("supply_ui")
            else:
                largest = sol.largest_accounts(address)
                onchain["concentration"] = solana.concentration(largest, supply_ui)
        except solana.SolanaError as exc:  # keep partial onchain facts, report the gap
            errors.append(str(exc))
    if onchain:
        sources.append("Solana RPC — getTokenSupply, getTokenLargestAccounts, getAccountInfo")

    flags = risk.evaluate(token, pools, info, onchain)
    return {
        "sample": False, "query": query, "address": address, "token": token,
        "pools": pools, "info": info, "onchain": onchain,
        "comparables": comparables, "flags": flags,
        "verdict": risk.verdict(flags), "sources": sources, "errors": errors,
    }
