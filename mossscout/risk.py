"""Transparent, rule-based risk flags.

Every flag states the rule, the observed value, and the source, so a reader
can disagree with the threshold without distrusting the number. The verdict
is a diligence summary, never a buy/sell recommendation.
"""
from __future__ import annotations

# Thresholds are deliberately conservative for long-tail tokens and are
# printed in the memo so they can be audited.
THRESHOLDS = {
    "min_reserve_usd": 50_000,        # below: thin exit liquidity
    "min_volume_24h_usd": 10_000,     # below: barely traded
    "max_top10_holder_pct": 50.0,     # above: concentrated holders
    "max_fdv_to_reserve_ratio": 20.0, # above: valuation dwarfs liquidity
    "min_gt_score": 50.0,             # below: weak GeckoTerminal score
    "max_abs_change_24h_pct": 50.0,   # beyond: extreme 24h move
}


def evaluate(token: dict, pools: list[dict], info: dict,
             onchain: dict) -> list[dict]:
    """Return flags: {level: high|medium|info, code, value, source}."""
    flags: list[dict] = []

    def add(level, code, value, source):
        flags.append({"level": level, "code": code, "value": value, "source": source})

    reserve = token.get("total_reserve_usd")
    if reserve is None:
        add("medium", "reserve_unknown", None, "CoinGecko onchain token data")
    elif reserve < THRESHOLDS["min_reserve_usd"]:
        add("high", "thin_liquidity", reserve, "CoinGecko onchain token data")

    volume = token.get("volume_24h_usd")
    if volume is not None and volume < THRESHOLDS["min_volume_24h_usd"]:
        add("medium", "low_volume", volume, "CoinGecko onchain token data")

    fdv = token.get("fdv_usd")
    if fdv and reserve:
        ratio = fdv / reserve
        if ratio > THRESHOLDS["max_fdv_to_reserve_ratio"]:
            add("high", "fdv_dwarfs_liquidity", round(ratio, 1),
                "CoinGecko FDV / total reserve")

    change = token.get("price_change_24h_pct")
    if change is not None and abs(change) > THRESHOLDS["max_abs_change_24h_pct"]:
        add("medium", "extreme_move_24h", change, "CoinGecko onchain token data")

    if not pools:
        add("high", "no_pools_found", 0, "CoinGecko onchain pools")

    top10 = info.get("top10_holder_pct")
    if top10 is not None and top10 > THRESHOLDS["max_top10_holder_pct"]:
        add("high", "holder_concentration", top10, "CoinGecko token info")

    gt = info.get("gt_score")
    if gt is not None and gt < THRESHOLDS["min_gt_score"]:
        add("medium", "low_gt_score", gt, "CoinGecko token info (GT score)")

    if info.get("is_honeypot"):
        add("high", "honeypot_flag", True, "CoinGecko token info")

    # Onchain authority checks beat any aggregator's word for it.
    if onchain.get("mint_authority_active"):
        add("high", "mint_authority_active", True, "Solana RPC getAccountInfo (mint)")
    if onchain.get("freeze_authority_active"):
        add("medium", "freeze_authority_active", True, "Solana RPC getAccountInfo (mint)")

    conc_top10 = (onchain.get("concentration") or {}).get("top10_pct")
    if conc_top10 is not None and conc_top10 > 90:
        add("info", "largest_accounts_dominate", round(conc_top10, 1),
            "Solana RPC getTokenLargestAccounts (often pool vaults — verify holders)")

    return flags


def verdict(flags: list[dict]) -> str:
    """high | medium | low — diligence risk, not investment advice."""
    levels = {f["level"] for f in flags}
    if "high" in levels:
        return "high"
    if "medium" in levels:
        return "medium"
    return "low"
