"""Bilingual (EN / Bahasa Indonesia) memo renderer.

Grounding rule: every figure is printed next to its source, and missing
data is printed as missing — never estimated, never filled in.
"""
from __future__ import annotations

STRINGS = {
    "en": {
        "title": "MossScout due-diligence memo",
        "sample": "SAMPLE DATA — invented numbers for demo only, not live market data.",
        "verdict": "Risk verdict",
        "verdicts": {"high": "HIGH — serious red flags below",
                     "medium": "MEDIUM — proceed only with eyes open",
                     "low": "LOW — no rule triggered (not a safety guarantee)"},
        "facts": "Traceable facts",
        "pools": "Top liquidity pools (CoinGecko onchain)",
        "comparables": "Category comparables (CoinGecko markets)",
        "flags": "Risk flags (rule, observed value, source)",
        "no_flags": "No risk rule triggered.",
        "sources": "Sources",
        "disclaimer": ("Diligence summary only — not financial advice, not a buy/sell "
                       "recommendation, and no profit is promised. Verify before acting."),
        "attribution": "Data provided by CoinGecko (https://www.coingecko.com) and Solana RPC.",
        "unknown": "unknown (not returned by source)",
        "labels": {
            "price": "Price (USD)", "fdv": "Fully diluted valuation (USD)",
            "mcap": "Market cap (USD)", "reserve": "Total pool reserve (USD)",
            "volume": "24h volume (USD)", "change": "24h price change (%)",
            "holders": "Holders", "top10": "Top-10 holder share (%)",
            "gt": "GT score", "supply": "Onchain supply (Solana RPC)",
            "mint_auth": "Mint authority active (Solana RPC)",
            "freeze_auth": "Freeze authority active (Solana RPC)",
        },
        "flag_text": {
            "thin_liquidity": "Thin exit liquidity: total reserve below $50,000",
            "reserve_unknown": "Total reserve not returned by source",
            "low_volume": "Barely traded: 24h volume below $10,000",
            "fdv_dwarfs_liquidity": "FDV is >20x total pool reserve (exit would move price hard)",
            "extreme_move_24h": "Extreme 24h move beyond ±50%",
            "no_pools_found": "No liquidity pools found",
            "holder_concentration": "Top-10 holders own >50% of supply",
            "low_gt_score": "GT score below 50",
            "honeypot_flag": "Honeypot flag set by source",
            "mint_authority_active": "Mint authority still active — supply can be inflated",
            "freeze_authority_active": "Freeze authority still active — accounts can be frozen",
            "largest_accounts_dominate": "Largest 10 token accounts hold >90% (often pool vaults — verify who holds them)",
        },
    },
    "id": {
        "title": "Memo uji tuntas MossScout",
        "sample": "DATA CONTOH — angka karangan untuk demo saja, bukan data pasar langsung.",
        "verdict": "Putusan risiko",
        "verdicts": {"high": "TINGGI — ada tanda bahaya serius di bawah",
                     "medium": "SEDANG — lanjut hanya dengan mata terbuka",
                     "low": "RENDAH — tidak ada aturan yang terpicu (bukan jaminan aman)"},
        "facts": "Fakta yang bisa dilacak",
        "pools": "Pool likuiditas teratas (CoinGecko onchain)",
        "comparables": "Pembanding kategori (CoinGecko markets)",
        "flags": "Tanda risiko (aturan, nilai teramati, sumber)",
        "no_flags": "Tidak ada aturan risiko yang terpicu.",
        "sources": "Sumber",
        "disclaimer": ("Ringkasan uji tuntas saja — bukan nasihat keuangan, bukan rekomendasi "
                       "beli/jual, dan tidak ada janji keuntungan. Verifikasi sebelum bertindak."),
        "attribution": "Data disediakan oleh CoinGecko (https://www.coingecko.com) dan Solana RPC.",
        "unknown": "tidak diketahui (tidak dikembalikan sumber)",
        "labels": {
            "price": "Harga (USD)", "fdv": "Valuasi terdilusi penuh / FDV (USD)",
            "mcap": "Kapitalisasi pasar (USD)", "reserve": "Total cadangan pool (USD)",
            "volume": "Volume 24 jam (USD)", "change": "Perubahan harga 24 jam (%)",
            "holders": "Jumlah holder", "top10": "Porsi 10 holder teratas (%)",
            "gt": "Skor GT", "supply": "Suplai onchain (Solana RPC)",
            "mint_auth": "Mint authority masih aktif (Solana RPC)",
            "freeze_auth": "Freeze authority masih aktif (Solana RPC)",
        },
        "flag_text": {
            "thin_liquidity": "Likuiditas keluar tipis: total cadangan di bawah $50.000",
            "reserve_unknown": "Total cadangan tidak dikembalikan sumber",
            "low_volume": "Jarang diperdagangkan: volume 24 jam di bawah $10.000",
            "fdv_dwarfs_liquidity": "FDV >20x total cadangan pool (keluar akan menggerakkan harga keras)",
            "extreme_move_24h": "Pergerakan 24 jam ekstrem melewati ±50%",
            "no_pools_found": "Tidak ditemukan pool likuiditas",
            "holder_concentration": "10 holder teratas memiliki >50% suplai",
            "low_gt_score": "Skor GT di bawah 50",
            "honeypot_flag": "Tanda honeypot dari sumber",
            "mint_authority_active": "Mint authority masih aktif — suplai bisa ditambah",
            "freeze_authority_active": "Freeze authority masih aktif — akun bisa dibekukan",
            "largest_accounts_dominate": "10 akun token terbesar memegang >90% (sering vault pool — verifikasi pemiliknya)",
        },
    },
}


def _fmt(value, unknown: str, money: bool = False) -> str:
    if value is None:
        return unknown
    if isinstance(value, bool):
        return "yes / ya" if value else "no / tidak"
    if money:
        if abs(value) < 0.01:
            return f"${value:,.6g}"
        return f"${value:,.2f}" if abs(value) < 1 else f"${value:,.0f}"
    if isinstance(value, float):
        return f"{value:,.0f}" if abs(value) >= 1000 else f"{value:,.4g}"
    return f"{value:,}" if isinstance(value, int) else str(value)


def render(report: dict, lang: str = "en") -> str:
    if lang not in STRINGS:
        raise ValueError("lang must be 'en' or 'id'")
    s = STRINGS[lang]
    token, info, onchain = report["token"], report.get("info") or {}, report.get("onchain") or {}
    flags, verdict = report.get("flags") or [], report.get("verdict", "low")
    cg = "CoinGecko onchain"
    lines = [f"# {s['title']}: {token.get('name') or '?'} ({token.get('symbol') or '?'})", ""]
    if report.get("sample"):
        lines += [f"> ⚠ {s['sample']}", ""]
    lines += [f"**{s['verdict']}: {s['verdicts'][verdict]}**",
              f"`{report.get('address')}`", "", f"## {s['facts']}", ""]
    rows = [
        ("price", token.get("price_usd"), True, cg),
        ("fdv", token.get("fdv_usd"), True, cg),
        ("mcap", token.get("market_cap_usd"), True, cg),
        ("reserve", token.get("total_reserve_usd"), True, cg),
        ("volume", token.get("volume_24h_usd"), True, cg),
        ("change", token.get("price_change_24h_pct"), False, cg),
        ("holders", info.get("holders_count"), False, "CoinGecko token info"),
        ("top10", info.get("top10_holder_pct"), False, "CoinGecko token info"),
        ("gt", info.get("gt_score"), False, "CoinGecko token info"),
        ("supply", onchain.get("supply_ui"), False, "Solana RPC getTokenSupply"),
        ("mint_auth", onchain.get("mint_authority_active"), False, "Solana RPC mint account"),
        ("freeze_auth", onchain.get("freeze_authority_active"), False, "Solana RPC mint account"),
    ]
    for key, value, money, source in rows:
        lines.append(f"- {s['labels'][key]}: **{_fmt(value, s['unknown'], money)}** — {source}")
    lines += ["", f"## {s['pools']}", ""]
    if report.get("pools"):
        for p in report["pools"]:
            lines.append(
                f"- {p.get('name')} ({p.get('dex') or '?'}): reserve "
                f"**{_fmt(p.get('reserve_usd'), s['unknown'], True)}**, 24h volume "
                f"{_fmt(p.get('volume_24h_usd'), s['unknown'], True)} — {cg}")
    else:
        lines.append(f"- {s['unknown']}")
    if report.get("comparables"):
        lines += ["", f"## {s['comparables']}", ""]
        for c in report["comparables"]:
            lines.append(f"- {c.get('name')} ({str(c.get('symbol') or '').upper()}): "
                         f"mcap {_fmt(c.get('market_cap'), s['unknown'], True)} — CoinGecko markets")
    lines += ["", f"## {s['flags']}", ""]
    if flags:
        for f in flags:
            text = s["flag_text"].get(f["code"], f["code"])
            lines.append(f"- [{f['level'].upper()}] {text} "
                         f"(value: {_fmt(f.get('value'), s['unknown'])}; source: {f['source']})")
    else:
        lines.append(f"- {s['no_flags']}")
    lines += ["", f"## {s['sources']}", ""]
    lines += [f"- {src}" for src in report.get("sources") or []]
    lines += ["", s["attribution"], "", f"_{s['disclaimer']}_", ""]
    return "\n".join(lines)
