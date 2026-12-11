"""Build data/board.json from demo, live API, or a saved live snapshot.

Usage:
  python3 src/build_board.py --demo
  python3 src/build_board.py --live-snapshot data/live-snapshot.json
  COINGECKO_API_KEY=... python3 src/build_board.py --live --pages 2

Live modes never fall back to synthetic data, so a submission board can never
silently contain fabricated rows. The snapshot mode preserves the original
CoinGecko fetch timestamp in generated_at.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from score import rank, summarise  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LIVE_SOURCE = (
    "On-chain data powered by CoinGecko API (GeckoTerminal), "
    "Solana trending pools 24h + token info"
)


def build(mode, pages=2, snapshot_path=None):
    if mode == "live":
        from coingecko import fetch_solana_board

        rows = fetch_solana_board(pages=pages)
        if not rows:
            raise SystemExit("CoinGecko returned no Solana pools; board not written.")
        source = LIVE_SOURCE
        generated = datetime.now(timezone.utc).isoformat()
    elif mode == "live-snapshot":
        from coingecko import rows_from_snapshot

        path = Path(snapshot_path or ROOT / "data/live-snapshot.json")
        if not path.is_absolute():
            path = ROOT / path
        snapshot = json.loads(path.read_text())
        rows = rows_from_snapshot(snapshot)
        source = LIVE_SOURCE + f"; saved live snapshot {path.name}"
        generated = snapshot["fetched_at"]
        mode = "live"
    else:
        rows = json.loads((ROOT / "data/sample.json").read_text())
        source = "SYNTHETIC DEMO DATA - replace with CoinGecko API output before submission"
        generated = None

    ranked = rank(rows)
    board = {
        "mode": mode,
        "source": source,
        "generated_at": generated,
        "summary": summarise(ranked),
        "rows": ranked,
    }
    (ROOT / "data/board.json").write_text(json.dumps(board, indent=2) + "\n")
    return board


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true")
    group.add_argument("--live", action="store_true")
    group.add_argument(
        "--live-snapshot",
        nargs="?",
        const="data/live-snapshot.json",
        metavar="PATH",
        help="build from a saved raw CoinGecko live snapshot",
    )
    ap.add_argument("--pages", type=int, default=2)
    args = ap.parse_args()
    try:
        if args.live:
            board = build("live", pages=args.pages)
        elif args.live_snapshot:
            board = build("live-snapshot", snapshot_path=args.live_snapshot)
        else:
            board = build("demo", pages=args.pages)
    except Exception as e:  # sanitised: never includes the API key
        raise SystemExit(f"build failed: {e}") from None
    print(
        f"wrote {board['summary']['count']} {board['mode']} rows; "
        f"median health {board['summary']['median_health']}; "
        f"generated_at {board['generated_at']}"
    )
