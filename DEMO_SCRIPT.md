# MossScout demo video script (≤ 3 minutes)

Record the web UI + terminal. Use a real token only with a live API key in
`.env` (key never on screen); otherwise use the labelled SAMPLE memo and say
so. Do not show any API key, wallet, or personal account.

## 0:00–0:20 — Problem
"Indonesian Solana users meet long-tail tokens every day, but due diligence
is in English, scattered, and hard to verify. MossScout writes one grounded
memo — in English and Bahasa Indonesia — where every number shows its source."

Show: web UI home, empty input.

## 0:20–0:50 — One input
Type a ticker (or mint address), pick Bahasa Indonesia, click **Scout**.
"MossScout resolves the ticker through CoinGecko pool search, then pulls
price, FDV, reserve, volume, pools, holders and GT score from CoinGecko
onchain endpoints."

Show: memo appearing; zoom on the verdict line.

## 0:50–1:30 — Traceable facts + Solana cross-check
Scroll the facts list slowly. "Every figure names its source. And we don't
just trust the aggregator — supply, holder concentration, and mint/freeze
authority are read directly from Solana RPC, from the mint account itself."

Show: facts rows, pools section.

## 1:30–2:10 — Risk flags, honestly
"The verdict is rule-based and printed in the memo: thin liquidity, FDV
dwarfing reserve, concentrated holders, active mint authority. No buy or
sell advice, no profit promise — missing data is shown as missing."

Show: flags section; point at one HIGH flag and its source.

## 2:10–2:40 — Bilingual + CLI
Switch language to English, re-run. Then terminal:
`python3 -m mossscout <ticker> --lang both` and
`python3 -m unittest discover -s tests` (19 tests passing).

## 2:40–3:00 — Close
"MossScout: CoinGecko data at the core, Solana state as the cross-check,
grounded memos Indonesian users can actually read. Data provided by
CoinGecko. Diligence only — not financial advice."

Show: README top + attribution line.
