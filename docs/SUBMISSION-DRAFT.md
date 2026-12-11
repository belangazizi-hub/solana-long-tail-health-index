# Superteam submission draft — Long Tail: Analytics, Data & Media

Live values below match the checked-in CoinGecko snapshot fetched
2026-12-11T10:10:50.005215+00:00. Fill only the owner-approved links.
Do not submit demo data.

**Title:** Solana Long-Tail Health Index — trending is not the same as durable

**One-liner:** A transparent durability index for trending Solana DEX pools
that exposes the attention gap between hype rank and structural health,
powered by CoinGecko on-chain data.

**Description:**
Every day Solana's trending list rewards attention, not durability. The
Solana Long-Tail Health Index ranks trending pools by structural health —
liquidity, liquidity/market-cap depth, 24h volume, pool age, holder breadth
and concentration, token authority signals, and CoinGecko GT Score — using a fully
transparent, deterministic model. It then contrasts health rank with trending
rank: the attention gap shows which pools are over-attended relative to their
structure and which durable pools are still undiscovered. On [date] we
analysed 40 trending Solana pools: median health 63.3/100, 5.0% fragile,
top-10 trending median health 55.4/100. Risk flags explain every low score in
plain language, missing data lowers a visible confidence score instead of
being invented, and anyone can rebuild the board from the README. Read-only
analytics: no wallet, no trading, no deposits.

**Links (owner-approved only):**
- Live demo: https://belangazizi-hub.github.io/solana-long-tail-health-index/
- Public GitHub repo: https://github.com/belangazizi-hub/solana-long-tail-health-index
- Demo video (≤3 min, public link): [URL]

**How CoinGecko API is used:** trending Solana pools + token info (GT Score,
holders, top-10 distribution, mint/freeze authority, developer holding) drive
every score and risk flag; attributed in the UI.
**How Solana is used:** all rows are Solana DEX pools/tokens (network
`solana`); read-only on-chain analytics.

**Built during hackathon:** model, CoinGecko client, dashboard, tests and
assets built from 1 Dec 2026 for this track.
