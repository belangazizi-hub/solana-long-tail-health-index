# Screenshot/GIF + repo/live demo plan

## Screenshots (take from LIVE board only, 1600px wide, no key/personal data)
1. `assets/screenshot-1-overview.png` — hero, LIVE banner, KPI insight row.
2. `assets/screenshot-2-board.png` — sorted by attention gap; one fragile and
   one durable card visible with flags + component bars.
3. `assets/screenshot-3-methodology.png` — methodology + CoinGecko attribution.
Optional GIF: filter verdict fragile → durable → search (≤8s, ≤5MB).

A generated live-board summary already exists at
`assets/live-board-summary.png`. It is not a browser UI screenshot. Add the
three real UI screenshots above before final submission.

## Public repo plan (needs explicit owner approval before creation)
- Name: `solana-long-tail-health-index`, public, MIT license (already included).
- Contents: this folder as-is; `.env` git-ignored; verify no key via
  `git grep -i "CG-"` and a manual diff review before first push.
- README already contains setup, CoinGecko/Solana sections, methodology.

## Live demo plan (needs explicit owner approval before deploy)
- Static site: `index.html` + `data/board.json` (live snapshot). Any free
  static host works (GitHub Pages from the public repo is simplest).
- Refresh cadence: rebuild `--live` locally and commit the new board.json;
  the page shows `generated_at` so judges see data freshness.
- Never put the API key in the browser; the key stays in the local build step.
