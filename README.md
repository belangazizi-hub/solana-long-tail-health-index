# Solana Long-Tail Health Index

**Trending is not the same as durable.** A CoinGecko-powered data story for the
Superteam Long Tail **Analytics, Data & Media** track: it ranks trending Solana
DEX pools by structural durability, then contrasts health rank with trending
(attention) rank to expose the **attention gap** — pools getting far more
attention than their structure supports, and quiet durable pools nobody found yet.

> Research aid only. Not investment advice, not a trading signal.

![Live board summary](assets/live-board-summary.svg)

> Generated summary from the checked-in live board (not a browser UI screenshot).

- **Public repository:** https://github.com/belangazizi-hub/solana-long-tail-health-index
- **Live demo (GitHub Pages):** https://belangazizi-hub.github.io/solana-long-tail-health-index/
- **Demo video (YouTube, unlisted):** https://youtu.be/rl6fyRyv74g

## Screenshots

![Live overview](assets/screenshots/01-live-overview.png)

![Attention gap](assets/screenshots/02-attention-gap.png)

![Explore and risk detail](assets/screenshots/03-explore-risk-detail.png)

![Methodology: CoinGecko and Solana](assets/screenshots/04-methodology-coingecko-solana.png)

## Quick start (offline demo, no key needed)

```bash
python3 src/build_board.py --demo
python3 -m http.server 8000
# open http://localhost:8000
python3 -m pytest tests -q
```

Demo rows in `data/sample.json` are **synthetic and labelled as such in the UI**.
They exist so judges can run everything without a key. They must never be
submitted as results — fabricated results are disqualifying.

## Live mode (real CoinGecko data)

The checked-in `data/board.json` is derived from a CoinGecko snapshot fetched at
**2026-12-11T10:10:50.005215+00:00**. The raw API snapshot is not redistributed
in this repo; fetch a fresh board with your own key:

```bash
cp .env.example .env        # then put your key in .env, or export it:
export COINGECKO_API_KEY=your-analyst-key
python3 src/build_board.py --live --pages 2
python3 -m http.server 8000
```

Live mode fails loudly without a key and never falls back to synthetic data.
The key is read only from the environment, sent only as the
`x-cg-pro-api-key` header to CoinGecko, and never written to disk, logs, or
`data/board.json`. `.env` is git-ignored. Never commit a real key.

A GitHub Actions workflow (`.github/workflows/refresh-board.yml`) refreshes
`data/board.json` every 6 hours and can also be run manually from the Actions
tab. It only runs the fetch when the `COINGECKO_API_KEY` repository secret is
set (Settings → Secrets and variables → Actions); without that secret the
workflow skips gracefully and the checked-in snapshot above remains. The key
lives only in the repository secret and is never committed.

## How CoinGecko API is used

CoinGecko on-chain data (GeckoTerminal) is the core of the product:

- `GET /onchain/networks/solana/trending_pools?include=base_token,quote_token,dex&duration=24h`
  — trending Solana pools: `reserve_in_usd` (liquidity), `volume_usd.h24`,
  `market_cap_usd`/`fdv_usd`, `pool_created_at`, and
  `price_change_percentage.h24`.
- `GET /onchain/networks/solana/tokens/{address}/info` — `gt_score`,
  `holders.count`, `holders.distribution_percentage.top_10`, categories,
  mint/freeze authority, honeypot signal, and developer holding percentage.

Those fields feed the transparent model in `src/score.py`. On-chain data
powered by [CoinGecko API](https://www.coingecko.com/en/api), attributed in
the UI footer next to the data.

## How Solana is used

Every row is a Solana DEX pool (network id `solana`): pool reserves, holder
structure and GT Score for Solana tokens. The product is read-only analytics —
it never asks users to connect a wallet, trade, deposit, or sign anything.

## The model

Score 0–100: liquidity 22% · liquidity/market-cap depth 16% · 24h volume 14% ·
pool age 13% · holder breadth 11% · holder concentration 10% · GT Score 8% ·
24h stability 6%. Liquidity/volume/holders are log-scaled. Missing inputs are
excluded, weights renormalised, and each card shows data confidence.
Verdicts: **durable ≥70 · watch 45–69 · fragile <45**. Risk flags explain low
scores in plain language (thin liquidity, holder concentration, volume churn
>3× liquidity, mint/freeze authority still enabled, developer holding >3%,
 extreme 24h move).

**Attention gap = trending rank − health rank.** Negative = over-attended
relative to structure; positive = durable but undiscovered.

Current live snapshot: **40 pools**, median health **63.3/100**, **5.0% fragile**,
and top-10 trending median health **55.4/100**. Limitations: CoinGecko holder
data is beta; market cap is null for some new tokens (FDV fallback); trending
is a 24h snapshot — rebuild for a fresh board.

## What was built during the hackathon

Built from 1 Dec 2026 for this track: the durability model, CoinGecko client,
dashboard, tests, and submission assets. No pre-existing project is reused.

## Submission checklist

See `docs/CHECKLIST-FINAL.md`. Deadline: **15 Dec 2026 23:59 UTC /
16 Dec 2026 08:59 WIT**. Analyst access was claimed and verified before the
12 Dec 2026 23:59 UTC / 13 Dec 2026 08:59 WIT claim deadline.
