import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from score import health_score, rank, summarise
import coingecko

DURABLE = {"symbol": "A", "liquidity_usd": 2000000, "volume_24h_usd": 800000,
           "market_cap_usd": 10000000, "age_days": 200, "holders": 30000,
           "top10_share_pct": 25, "price_change_24h_pct": 5, "gt_score": 80}
FRAGILE = {"symbol": "B", "liquidity_usd": 5000, "volume_24h_usd": 60000,
           "market_cap_usd": 5000000, "age_days": 3, "holders": 200,
           "top10_share_pct": 85, "price_change_24h_pct": 70, "gt_score": 25}

def test_durable_beats_fragile():
    ranked = rank([dict(FRAGILE, trending_rank=1), dict(DURABLE, trending_rank=2)])
    assert ranked[0]["symbol"] == "A" and ranked[1]["verdict"] == "fragile"
    assert "thin liquidity" in ranked[1]["risk_flags"]
    assert "volume churn > 3x liquidity" in ranked[1]["risk_flags"]
    assert ranked[1]["attention_gap"] == -1  # trending #1, health #2

def test_missing_fields_renormalise_not_crash():
    result = health_score({"symbol": "EMPTY", "liquidity_usd": 100000})
    assert 0 <= result["health_score"] <= 100
    assert result["data_confidence"] < 0.75
    assert "incomplete data" in result["risk_flags"]

def test_summary_insight():
    ranked = rank([dict(FRAGILE, trending_rank=1), dict(DURABLE, trending_rank=2)])
    s = summarise(ranked)
    assert s["count"] == 2 and s["fragile_share_pct"] == 50.0
    assert s["top10_attention_median_health"] is not None

def test_normalise_pool_and_token_info():
    pool = {"attributes": {"address": "POOL1", "name": "ABC / SOL",
            "reserve_in_usd": "123456.7", "volume_usd": {"h24": "5000"},
            "market_cap_usd": None, "fdv_usd": "900000",
            "pool_created_at": "2026-12-01T00:00:00Z",
            "price_change_percentage": {"h24": "12.5"},
            "locked_liquidity_percentage": "80"},
            "relationships": {"base_token": {"data": {"id": "solana_TOK1"}},
                              "dex": {"data": {"id": "solana_dex1"}}}}
    included = {"solana_TOK1": {"attributes": {"address": "TOK1", "symbol": "ABC", "name": "Abc"}},
                "solana_dex1": {"attributes": {"name": "Raydium"}}}
    from datetime import datetime, timezone
    row = coingecko.normalise_pool(pool, included, 3,
                                   now=datetime(2026, 12, 11, tzinfo=timezone.utc))
    assert row["symbol"] == "ABC" and row["age_days"] == 10 and row["dex"] == "Raydium"
    coingecko.enrich_token_info(row, {"data": {"attributes": {
        "gt_score": 66.6, "categories": ["AI"],
        "holders": {"count": 4321, "distribution_percentage": {"top_10": "44.4"}}}}})
    assert row["holders"] == 4321 and row["top10_share_pct"] == 44.4
    assert row["category"] == "AI"

def test_live_requires_key_and_never_leaks_it(monkeypatch):
    monkeypatch.delenv("COINGECKO_API_KEY", raising=False)
    try:
        coingecko.fetch_solana_board()
        assert False, "must fail without key"
    except coingecko.CoinGeckoError as e:
        assert "COINGECKO_API_KEY" in str(e)
    monkeypatch.setenv("COINGECKO_API_KEY", "test-key-not-real")
    seen = {}
    class Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps({"data": [], "included": []}).encode()
    def opener(req, timeout=0):
        seen["headers"] = dict(req.headers); seen["url"] = req.full_url
        return Resp()
    assert coingecko.fetch_solana_board(pages=1, opener=opener) == []
    assert "test-key-not-real" not in seen["url"]  # header only, never URL
    assert any("test-key-not-real" in v for v in seen["headers"].values())

def test_rows_from_live_snapshot_preserves_fetch_time_and_enrichment():
    snapshot = {
        "network": "solana",
        "fetched_at": "2026-12-11T10:10:50+00:00",
        "trending_pages": [{
            "data": [{
                "attributes": {
                    "address": "POOL1", "name": "ABC / SOL",
                    "reserve_in_usd": "123456.7",
                    "volume_usd": {"h24": "5000"},
                    "market_cap_usd": None, "fdv_usd": "900000",
                    "pool_created_at": "2026-12-01T00:00:00Z",
                    "price_change_percentage": {"h24": "12.5"},
                    "locked_liquidity_percentage": "80",
                },
                "relationships": {
                    "base_token": {"data": {"id": "solana_TOK1"}},
                    "dex": {"data": {"id": "solana_dex1"}},
                },
            }],
            "included": [
                {"id": "solana_TOK1", "attributes": {
                    "address": "TOK1", "symbol": "ABC", "name": "Abc"}},
                {"id": "solana_dex1", "attributes": {"name": "Raydium"}},
            ],
        }],
        "token_info": {"TOK1": {"data": {"attributes": {
            "gt_score": 66.6, "categories": ["AI"],
            "holders": {"count": 4321,
                        "distribution_percentage": {"top_10": "44.4"}}}}}},
    }
    rows = coingecko.rows_from_snapshot(snapshot)
    assert len(rows) == 1
    assert rows[0]["trending_rank"] == 1
    assert rows[0]["age_days"] == 10
    assert rows[0]["holders"] == 4321
    assert rows[0]["category"] == "AI"
