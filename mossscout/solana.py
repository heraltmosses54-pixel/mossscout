"""Solana JSON-RPC reads (public endpoint by default, no key required).

MossScout uses Solana directly to cross-check CoinGecko's onchain view:
  * getTokenSupply          -> total supply + decimals from the mint itself
  * getTokenLargestAccounts -> holder concentration computed onchain
  * getAccountInfo (mint)   -> mint/freeze authority read from raw mint bytes

Set SOLANA_RPC_URL to use a private RPC provider instead of the public one.
"""
from __future__ import annotations

import base64
import json
import os
import struct
import urllib.error
import urllib.request

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"
# SPL mint layout: mint_authority COption<Pubkey> (4 + 32), supply u64,
# decimals u8, is_initialized u8, freeze_authority COption<Pubkey> (4 + 32).
_MINT_LEN = 82


class SolanaError(RuntimeError):
    pass


class SolanaClient:
    def __init__(self, rpc_url: str | None = None, timeout: float = 20.0, opener=None):
        self.rpc_url = rpc_url or os.environ.get("SOLANA_RPC_URL", DEFAULT_RPC)
        self.timeout = timeout
        self._opener = opener or urllib.request.urlopen
        self._id = 0

    def call(self, method: str, params: list) -> dict:
        self._id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._id,
                           "method": method, "params": params}).encode()
        req = urllib.request.Request(
            self.rpc_url, data=body,
            headers={"content-type": "application/json", "user-agent": "MossScout/0.1"})
        try:
            with self._opener(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise SolanaError(f"Solana RPC {method} failed: {exc}") from exc
        if "error" in payload:
            raise SolanaError(f"Solana RPC {method} error: {payload['error']}")
        return payload.get("result") or {}

    def token_supply(self, mint: str) -> dict:
        value = (self.call("getTokenSupply", [mint]).get("value") or {})
        return {"supply_ui": value.get("uiAmount"),
                "supply_raw": value.get("amount"),
                "decimals": value.get("decimals")}

    def largest_accounts(self, mint: str) -> list[dict]:
        value = self.call("getTokenLargestAccounts", [mint]).get("value") or []
        return [{"address": v.get("address"), "ui_amount": v.get("uiAmount")}
                for v in value]

    def mint_authorities(self, mint: str) -> dict:
        result = self.call("getAccountInfo", [mint, {"encoding": "base64"}])
        data = ((result.get("value") or {}).get("data") or [None])[0]
        if not data:
            raise SolanaError(f"mint account not found: {mint}")
        return parse_mint(base64.b64decode(data))


def parse_mint(raw: bytes) -> dict:
    """Parse SPL mint bytes: authorities, supply, decimals."""
    if len(raw) < _MINT_LEN:
        raise SolanaError(f"mint account too short: {len(raw)} bytes")
    mint_auth_present = struct.unpack_from("<I", raw, 0)[0] != 0
    supply_raw = struct.unpack_from("<Q", raw, 36)[0]
    decimals = raw[44]
    freeze_auth_present = struct.unpack_from("<I", raw, 46)[0] != 0
    return {
        "mint_authority_active": mint_auth_present,
        "freeze_authority_active": freeze_auth_present,
        "supply_raw": supply_raw,
        "decimals": decimals,
        "supply_ui": supply_raw / (10 ** decimals) if decimals else float(supply_raw),
    }


def concentration(largest: list[dict], supply_ui: float | None) -> dict:
    """Top-1 / top-10 share of supply from largest token accounts.

    Note: the largest accounts are usually liquidity-pool vaults, so a high
    share is a prompt to check *who* holds it, not proof of a whale.
    """
    if not supply_ui:
        return {"top1_pct": None, "top10_pct": None, "accounts_seen": len(largest)}
    amounts = sorted((a.get("ui_amount") or 0 for a in largest), reverse=True)
    top1 = amounts[0] / supply_ui * 100 if amounts else None
    top10 = sum(amounts[:10]) / supply_ui * 100 if amounts else None
    return {"top1_pct": top1, "top10_pct": top10, "accounts_seen": len(largest)}
