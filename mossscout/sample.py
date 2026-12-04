"""Clearly-labelled SAMPLE report for demos and tests.

These numbers are invented for illustration. A sample memo always carries a
SAMPLE banner in both languages so it can never be mistaken for live data.
Use it to try the UI/CLI without an API key:  python -m mossscout --sample
"""

SAMPLE_REPORT = {
    "sample": True,
    "query": "SAMPLE",
    "address": "Samp1eMintAddressForDemoOnly111111111111111",
    "token": {
        "name": "Sample Long-Tail Token", "symbol": "SAMPLE",
        "address": "Samp1eMintAddressForDemoOnly111111111111111",
        "decimals": 6, "price_usd": 0.0042, "fdv_usd": 4_200_000,
        "market_cap_usd": 3_100_000, "total_reserve_usd": 86_500,
        "volume_24h_usd": 41_200, "price_change_24h_pct": 18.4,
    },
    "pools": [
        {"name": "SAMPLE / SOL", "address": "Samp1ePool1111111111111111111111111111111",
         "dex": "raydium", "reserve_usd": 61_000, "volume_24h_usd": 33_800,
         "price_change_24h_pct": 17.9, "created_at": "2026-11-20T00:00:00Z"},
        {"name": "SAMPLE / USDC", "address": "Samp1ePool2222222222222222222222222222222",
         "dex": "orca", "reserve_usd": 25_500, "volume_24h_usd": 7_400,
         "price_change_24h_pct": 19.1, "created_at": "2026-11-25T00:00:00Z"},
    ],
    "info": {
        "gt_score": 62.0, "holders_count": 4_812, "top10_holder_pct": 38.5,
        "mint_authority": None, "freeze_authority": None,
        "is_honeypot": False, "categories": ["solana-meme-coins"],
    },
    "onchain": {
        "mint_authority_active": False, "freeze_authority_active": True,
        "supply_ui": 1_000_000_000.0, "decimals": 6,
        "concentration": {"top1_pct": 22.0, "top10_pct": 57.0, "accounts_seen": 20},
    },
    "comparables": [
        {"name": "Comparable A", "symbol": "CMPA", "current_price": 0.11,
         "market_cap": 9_400_000, "price_change_percentage_24h": 4.2},
        {"name": "Comparable B", "symbol": "CMPB", "current_price": 0.0009,
         "market_cap": 2_200_000, "price_change_percentage_24h": -6.8},
    ],
    "sources": [
        "CoinGecko onchain token data — /onchain/networks/solana/tokens/{address}",
        "CoinGecko token info — /onchain/networks/solana/tokens/{address}/info",
        "CoinGecko onchain pools — /onchain/networks/solana/tokens/{address}/pools",
        "CoinGecko category markets — /coins/markets?category=...",
        "Solana RPC — getTokenSupply, getTokenLargestAccounts, getAccountInfo",
    ],
}
