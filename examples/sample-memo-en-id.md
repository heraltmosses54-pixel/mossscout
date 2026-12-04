# MossScout due-diligence memo: Sample Long-Tail Token (SAMPLE)

> ⚠ SAMPLE DATA — invented numbers for demo only, not live market data.

**Risk verdict: HIGH — serious red flags below**
`Samp1eMintAddressForDemoOnly111111111111111`

## Traceable facts

- Price (USD): **$0.0042** — CoinGecko onchain
- Fully diluted valuation (USD): **$4,200,000** — CoinGecko onchain
- Market cap (USD): **$3,100,000** — CoinGecko onchain
- Total pool reserve (USD): **$86,500** — CoinGecko onchain
- 24h volume (USD): **$41,200** — CoinGecko onchain
- 24h price change (%): **18.4** — CoinGecko onchain
- Holders: **4,812** — CoinGecko token info
- Top-10 holder share (%): **38.5** — CoinGecko token info
- GT score: **62** — CoinGecko token info
- Onchain supply (Solana RPC): **1,000,000,000** — Solana RPC getTokenSupply
- Mint authority active (Solana RPC): **no / tidak** — Solana RPC mint account
- Freeze authority active (Solana RPC): **yes / ya** — Solana RPC mint account

## Top liquidity pools (CoinGecko onchain)

- SAMPLE / SOL (raydium): reserve **$61,000**, 24h volume $33,800 — CoinGecko onchain
- SAMPLE / USDC (orca): reserve **$25,500**, 24h volume $7,400 — CoinGecko onchain

## Category comparables (CoinGecko markets)

- Comparable A (CMPA): mcap $9,400,000 — CoinGecko markets
- Comparable B (CMPB): mcap $2,200,000 — CoinGecko markets

## Risk flags (rule, observed value, source)

- [HIGH] FDV is >20x total pool reserve (exit would move price hard) (value: 48.6; source: CoinGecko FDV / total reserve)
- [MEDIUM] Freeze authority still active — accounts can be frozen (value: yes / ya; source: Solana RPC getAccountInfo (mint))

## Sources

- CoinGecko onchain token data — /onchain/networks/solana/tokens/{address}
- CoinGecko token info — /onchain/networks/solana/tokens/{address}/info
- CoinGecko onchain pools — /onchain/networks/solana/tokens/{address}/pools
- CoinGecko category markets — /coins/markets?category=...
- Solana RPC — getTokenSupply, getTokenLargestAccounts, getAccountInfo

Data provided by CoinGecko (https://www.coingecko.com) and Solana RPC.

_Diligence summary only — not financial advice, not a buy/sell recommendation, and no profit is promised. Verify before acting._

# Memo uji tuntas MossScout: Sample Long-Tail Token (SAMPLE)

> ⚠ DATA CONTOH — angka karangan untuk demo saja, bukan data pasar langsung.

**Putusan risiko: TINGGI — ada tanda bahaya serius di bawah**
`Samp1eMintAddressForDemoOnly111111111111111`

## Fakta yang bisa dilacak

- Harga (USD): **$0.0042** — CoinGecko onchain
- Valuasi terdilusi penuh / FDV (USD): **$4,200,000** — CoinGecko onchain
- Kapitalisasi pasar (USD): **$3,100,000** — CoinGecko onchain
- Total cadangan pool (USD): **$86,500** — CoinGecko onchain
- Volume 24 jam (USD): **$41,200** — CoinGecko onchain
- Perubahan harga 24 jam (%): **18.4** — CoinGecko onchain
- Jumlah holder: **4,812** — CoinGecko token info
- Porsi 10 holder teratas (%): **38.5** — CoinGecko token info
- Skor GT: **62** — CoinGecko token info
- Suplai onchain (Solana RPC): **1,000,000,000** — Solana RPC getTokenSupply
- Mint authority masih aktif (Solana RPC): **no / tidak** — Solana RPC mint account
- Freeze authority masih aktif (Solana RPC): **yes / ya** — Solana RPC mint account

## Pool likuiditas teratas (CoinGecko onchain)

- SAMPLE / SOL (raydium): reserve **$61,000**, 24h volume $33,800 — CoinGecko onchain
- SAMPLE / USDC (orca): reserve **$25,500**, 24h volume $7,400 — CoinGecko onchain

## Pembanding kategori (CoinGecko markets)

- Comparable A (CMPA): mcap $9,400,000 — CoinGecko markets
- Comparable B (CMPB): mcap $2,200,000 — CoinGecko markets

## Tanda risiko (aturan, nilai teramati, sumber)

- [HIGH] FDV >20x total cadangan pool (keluar akan menggerakkan harga keras) (value: 48.6; source: CoinGecko FDV / total reserve)
- [MEDIUM] Freeze authority masih aktif — akun bisa dibekukan (value: yes / ya; source: Solana RPC getAccountInfo (mint))

## Sumber

- CoinGecko onchain token data — /onchain/networks/solana/tokens/{address}
- CoinGecko token info — /onchain/networks/solana/tokens/{address}/info
- CoinGecko onchain pools — /onchain/networks/solana/tokens/{address}/pools
- CoinGecko category markets — /coins/markets?category=...
- Solana RPC — getTokenSupply, getTokenLargestAccounts, getAccountInfo

Data disediakan oleh CoinGecko (https://www.coingecko.com) dan Solana RPC.

_Ringkasan uji tuntas saja — bukan nasihat keuangan, bukan rekomendasi beli/jual, dan tidak ada janji keuntungan. Verifikasi sebelum bertindak._

