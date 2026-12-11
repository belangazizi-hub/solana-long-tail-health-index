"""Render a shareable summary image from the live board.

This is a generated data summary, not a browser screenshot. It uses only
values already present in data/board.json.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "data/board.json"
OUT = ROOT / "assets/live-board-summary.png"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

BG = (7, 17, 31)
CARD = (16, 35, 60)
LINE = (36, 70, 110)
TEXT = (238, 246, 255)
MUTED = (169, 189, 211)
GREEN = (67, 230, 160)
AMBER = (255, 209, 102)
RED = (255, 123, 123)
ACCENT = (124, 196, 255)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def card(draw: ImageDraw.ImageDraw, box, radius=24) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=CARD, outline=LINE, width=2)


def main() -> None:
    board = json.loads(BOARD.read_text())
    if board.get("mode") != "live":
        raise SystemExit("summary image requires a live board")
    rows = board["rows"]
    summary = board["summary"]

    image = Image.new("RGB", (1600, 1000), BG)
    draw = ImageDraw.Draw(image)
    draw.text((70, 55), "SOLANA · COINGECKO DATA STORY", font=font(24, True), fill=ACCENT)
    draw.text((70, 100), "Trending is not the same as durable.", font=font(58, True), fill=TEXT)
    draw.text(
        (70, 180),
        "Solana Long-Tail Health Index · live snapshot " + str(board["generated_at"]),
        font=font(27),
        fill=MUTED,
    )

    kpis = [
        (str(summary["count"]), "pools analysed"),
        (str(summary["median_health"]), "median health"),
        (f"{summary['fragile_share_pct']}%", "fragile"),
        (str(summary["top10_attention_median_health"]), "top-10 trending median"),
    ]
    x = 70
    for value, label in kpis:
        card(draw, (x, 245, x + 335, 395))
        draw.text((x + 28, 272), value, font=font(54, True), fill=TEXT)
        draw.text((x + 28, 342), label, font=font(24), fill=MUTED)
        x += 365

    card(draw, (70, 440, 760, 850))
    draw.text((105, 472), "Most durable", font=font(34, True), fill=GREEN)
    y = 535
    for row in rows[:5]:
        draw.text(
            (105, y),
            f"#{row['health_rank']} {row['symbol']}  {row['health_score']}",
            font=font(30, True),
            fill=TEXT,
        )
        draw.text(
            (105, y + 38),
            f"trending #{row['trending_rank']} · attention gap {row['attention_gap']:+d}",
            font=font(23),
            fill=MUTED,
        )
        y += 62

    card(draw, (840, 440, 1530, 850))
    draw.text((875, 472), "Most fragile", font=font(34, True), fill=RED)
    y = 535
    for row in reversed(rows[-5:]):
        draw.text(
            (875, y),
            f"#{row['health_rank']} {row['symbol']}  {row['health_score']}",
            font=font(30, True),
            fill=TEXT,
        )
        draw.text(
            (875, y + 38),
            f"trending #{row['trending_rank']} · attention gap {row['attention_gap']:+d}",
            font=font(23),
            fill=MUTED,
        )
        y += 62

    flags = " · ".join(f"{name} ({count})" for name, count in summary["common_flags"][:3])
    draw.text((70, 890), "Common flags: " + flags, font=font(24), fill=AMBER)
    draw.text(
        (70, 935),
        "On-chain data powered by CoinGecko API (GeckoTerminal). Research aid only, not investment advice.",
        font=font(23),
        fill=MUTED,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
