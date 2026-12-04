"""CoinGecko REST client (Demo + paid/Analyst plans).

CoinGecko is the core data source for MossScout:
  * onchain token data      GET /onchain/networks/solana/tokens/{address}
  * onchain token info      GET /onchain/networks/solana/tokens/{address}/info
        (GT score, holder distribution, mint/freeze authority where present)
  * onchain pools for token GET /onchain/networks/solana/tokens/{address}/pools
  * pool search by ticker   GET /onchain/search/pools?query=...
  * listed-coin market data GET /coins/solana/contract/{address}
  * category comparables    GET /coins/markets?category=...

The API key is read from the environment only (COINGECKO_API_KEY) and is
never logged, printed, or written to disk by this module.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

DEMO_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"
NETWORK = "solana"  # GeckoTerminal network id for Solana


class CoinGeckoError(RuntimeError):
    """Raised when CoinGecko cannot be reached or returns an error."""


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None, plan: str | None = None,
                 timeout: float = 20.0, opener=None):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.plan = (plan or os.environ.get("COINGECKO_PLAN", "demo")).lower()
        if self.plan not in ("demo", "pro"):
            raise ValueError("COINGECKO_PLAN must be 'demo' or 'pro'")
        self.base = PRO_BASE if self.plan == "pro" else DEMO_BASE
        self.timeout = timeout
        self._opener = opener or urllib.request.urlopen

    # -- transport ---------------------------------------------------------
    def _headers(self) -> dict:
        headers = {"accept": "application/json", "user-agent": "MossScout/0.1"}
        if self.api_key:
            header = "x-cg-pro-api-key" if self.plan == "pro" else "x-cg-demo-api-key"
            headers[header] = self.api_key
        return headers

    def get(self, path: str, params: dict | None = None) -> dict:
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers=self._headers())
        try:
            with self._opener(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:  # key is in a header, never in the URL
            raise CoinGeckoError(f"CoinGecko HTTP {exc.code} for {path}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise CoinGeckoError(f"CoinGecko request failed for {path}: {exc}") from exc

    # -- endpoints ---------------------------------------------------------
    def token_data(self, address: str) -> dict:
        return self.get(f"/onchain/networks/{NETWORK}/tokens/{address}",
                        {"include": "top_pools"})

    def token_info(self, address: str) -> dict:
        return self.get(f"/onchain/networks/{NETWORK}/tokens/{address}/info")

    def token_pools(self, address: str) -> dict:
        return self.get(f"/onchain/networks/{NETWORK}/tokens/{address}/pools",
                        {"include": "dex"})

    def search_pools(self, query: str) -> dict:
        return self.get("/onchain/search/pools", {"query": query})

    def coin_by_contract(self, address: str) -> dict:
        return self.get(f"/coins/{NETWORK}/contract/{address}",
                        {"localization": "false", "tickers": "false",
                         "market_data": "true", "community_data": "false",
                         "developer_data": "false"})

    def category_markets(self, category: str, per_page: int = 10) -> list:
        data = self.get("/coins/markets",
                        {"vs_currency": "usd", "category": category,
                         "order": "market_cap_desc", "per_page": per_page, "page": 1})
        return data if isinstance(data, list) else []


def _f(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def parse_token(payload: dict) -> dict:
    """Normalise an onchain token payload into flat, memo-ready fields."""
    attrs = ((payload or {}).get("data") or {}).get("attributes") or {}
    return {
        "name": attrs.get("name"),
        "symbol": attrs.get("symbol"),
        "address": attrs.get("address"),
        "decimals": attrs.get("decimals"),
        "price_usd": _f(attrs.get("price_usd")),
        "fdv_usd": _f(attrs.get("fdv_usd")),
        "market_cap_usd": _f(attrs.get("market_cap_usd")),
        "total_reserve_usd": _f(attrs.get("total_reserve_in_usd")),
        "volume_24h_usd": _f((attrs.get("volume_usd") or {}).get("h24")),
        "price_change_24h_pct": _f((attrs.get("price_change_percentage") or {}).get("h24")),
    }


def parse_pools(payload: dict, limit: int = 5) -> list[dict]:
    pools = []
    for item in ((payload or {}).get("data") or [])[:limit]:
        a = item.get("attributes") or {}
        rel = item.get("relationships") or {}
        dex = ((rel.get("dex") or {}).get("data") or {}).get("id")
        pools.append({
            "name": a.get("name"),
            "address": a.get("address"),
            "dex": dex,
            "reserve_usd": _f(a.get("reserve_in_usd")),
            "volume_24h_usd": _f((a.get("volume_usd") or {}).get("h24")),
            "price_change_24h_pct": _f((a.get("price_change_percentage") or {}).get("h24")),
            "created_at": a.get("pool_created_at"),
        })
    pools.sort(key=lambda p: p["reserve_usd"] or 0, reverse=True)
    return pools


def parse_token_info(payload: dict) -> dict:
    """Security/holder fields; every field is optional in the real API."""
    a = ((payload or {}).get("data") or {}).get("attributes") or {}
    holders = a.get("holders") or {}
    return {
        "gt_score": _f(a.get("gt_score")),
        "holders_count": holders.get("count"),
        "top10_holder_pct": _f((holders.get("distribution_percentage") or {}).get("top_10")),
        "mint_authority": a.get("mint_authority"),
        "freeze_authority": a.get("freeze_authority"),
        "is_honeypot": a.get("is_honeypot"),
        "categories": a.get("categories") or [],
    }


def resolve_ticker(client: CoinGeckoClient, query: str) -> str | None:
    """Resolve a ticker/name to a Solana token address via pool search."""
    payload = client.search_pools(query)
    for item in (payload.get("data") or []):
        rel = item.get("relationships") or {}
        network = ((rel.get("network") or {}).get("data") or {}).get("id")
        base = ((rel.get("base_token") or {}).get("data") or {}).get("id", "")
        if network == NETWORK and base.startswith(NETWORK + "_"):
            return base.split("_", 1)[1]
    return None
