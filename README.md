# 🌿 MossScout — bilingual Solana long-tail due-diligence agent

Input a Solana token ticker or mint address. MossScout gathers CoinGecko
price/liquidity/pool/holder data, cross-checks it against Solana onchain
state, and writes a short due-diligence memo in **English and Bahasa
Indonesia** where **every number carries its source**.

Built for the Superteam Earn **Long Tail — AI Agents with CoinGecko Data**
track. The differentiator: grounded Indonesian-language memos for Indonesian
Solana users, with a transparent rule-based risk verdict — **no buy/sell
advice, no profit promises**. Missing data is printed as missing, never
estimated.

![MossScout web UI with labelled SAMPLE memo](docs/screenshots/01-web-ui-sample.png)

## Quick start (no key needed for the demo)

```bash
python3 -m mossscout --sample --lang both   # labelled SAMPLE memo, EN + ID
python3 -m mossscout --serve 8000           # web UI at http://127.0.0.1:8000
python3 -m unittest discover -s tests       # 19 tests, stdlib only
```

Python 3.10+. Zero runtime dependencies.

## Live mode

```bash
cp .env.example .env        # add your own COINGECKO_API_KEY; never commit .env
python3 -m mossscout BONK --lang id
python3 -m mossscout <mint-address> --lang both --json
```

- `COINGECKO_PLAN=demo` — free Demo key, `api.coingecko.com`, header `x-cg-demo-api-key`
- `COINGECKO_PLAN=pro` — paid/Analyst key, `pro-api.coingecko.com`, header `x-cg-pro-api-key`
- `SOLANA_RPC_URL` — optional private RPC; defaults to the public mainnet endpoint

The key is read from the environment only, sent as a header (never in a URL),
and never logged or written to disk. `.env` is gitignored.

## How CoinGecko API is used

CoinGecko data is the core of the agent:

| Purpose | Endpoint |
|---|---|
| Resolve a ticker to a Solana mint | `GET /onchain/search/pools?query=...` |
| Price, FDV, market cap, total reserve, 24h volume/change | `GET /onchain/networks/solana/tokens/{address}` |
| GT score, holder count/distribution, security flags | `GET /onchain/networks/solana/tokens/{address}/info` |
| Top liquidity pools (DEX, reserve, volume) | `GET /onchain/networks/solana/tokens/{address}/pools` |
| Category comparables | `GET /coins/markets?category=...` |

## How Solana is used

MossScout cross-checks the aggregator against the chain itself via JSON-RPC:

| Check | Method |
|---|---|
| Total supply + decimals from the mint | `getTokenSupply` |
| Holder concentration (top-1 / top-10 share) | `getTokenLargestAccounts` |
| Mint & freeze authority read from raw mint bytes | `getAccountInfo` (base64, SPL mint layout) |

Authority flags therefore come from onchain state, not from any aggregator's
word for it.

## Risk rules (printed in every memo, auditable)

Thin liquidity (< $50k reserve) · low volume (< $10k/24h) · FDV > 20× reserve ·
extreme 24h move (±50%) · no pools · top-10 holders > 50% · GT score < 50 ·
honeypot flag · mint authority active · freeze authority active.
Verdict = HIGH / MEDIUM / LOW diligence risk. It is not investment advice.

## Screenshots

| English memo | Bahasa Indonesia memo |
|---|---|
| ![EN memo](docs/screenshots/02-memo-english.png) | ![ID memo](docs/screenshots/03-memo-bahasa-indonesia.png) |

Screenshots use the clearly labelled SAMPLE report (invented numbers) so the
repo can be evaluated without an API key. Regenerate with
`pip install pillow && python3 tools/make_screenshots.py`.
A ready-made sample output lives in `examples/sample-memo-en-id.md`, and the
≤3-minute demo video script is in `DEMO_SCRIPT.md`.

## Layout

```
mossscout/   agent.py (orchestration) · coingecko.py · solana.py
             risk.py (rules) · memo.py (EN/ID) · cli.py · web.py · sample.py
tests/       19 unit tests (parsing, authorities, risk, memo, web escaping)
docs/        screenshots
examples/    sample EN+ID memo
tools/       screenshot generator (Pillow, dev-only)
```

## Attribution & disclaimer

Data provided by [CoinGecko](https://www.coingecko.com) and Solana RPC.
MossScout produces diligence summaries only — not financial advice, not a
buy/sell recommendation, and no profit is promised. Always verify before
acting. MIT licensed.
