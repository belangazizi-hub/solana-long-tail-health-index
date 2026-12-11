# Demo video script (max 3 minutes, target 2:40)

Record at 1080p, dashboard in live mode. Do not show any API key, terminal
with a key, or personal data. Numbers below match the checked-in live snapshot fetched
2026-12-11T10:10:50.005215+00:00. If the board is refreshed before recording,
update every number — never read demo numbers as results.

**0:00–0:20 Hook.** "Trending is not the same as durable. Every day, Solana's
trending list pushes pools that look hot — but how many are structurally built
to last? This is the Solana Long-Tail Health Index."
[Screen: hero + KPI row.]

**0:20–0:50 The insight.** "We analysed 40 trending Solana pools with
CoinGecko on-chain data. median health was 63.3 out of 100,
and 5.0% of trending pools were fragile. Even the top-10 trending pools had a median
health of only 55.4. Attention is not buying durability."
[Screen: KPI cards, then sort by attention gap.]

**0:50–1:30 The model.** "Each pool gets a transparent score: liquidity and
liquidity depth, real volume, pool age, holder breadth and concentration,
token authority signals, and CoinGecko's GT Score. Missing data lowers confidence
instead of being invented. Risk flags explain every low score — thin
liquidity, holder concentration, volume churn over three times liquidity."
[Screen: one fragile card, component bars, flags.]

**1:30–2:10 Attention gap.** "The key number is the attention gap: trending
rank minus health rank. BITPE is trending #6 but only #36 on health —
over-attended. TROLL is trending #34 but #4 on health: durable, yet still
undiscovered."
[Screen: filter fragile, then durable; search a symbol.]

**2:10–2:40 How it works + close.** "Under the hood: CoinGecko trending pools
and token info for Solana, a deterministic Python model, and a static
dashboard anyone can run from the README. No wallet, no trading — just a
clearer way to read the long tail. Trending is not the same as durable."
[Screen: methodology section, attribution footer, repo README.]
