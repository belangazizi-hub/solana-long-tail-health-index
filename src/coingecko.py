"""CoinGecko onchain (GeckoTerminal) client for Solana pools.

The API key is read only from the COINGECKO_API_KEY environment variable and
sent only as a request header to CoinGecko. It is never written to disk,
printed, or included in generated data.
"""
from __future__ import annotations
import json, os, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

NETWORK = "solana"

class CoinGeckoError(RuntimeError):
    pass

def _config():
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if not key:
        raise CoinGeckoError(
            "COINGECKO_API_KEY is not set. Claim the hackathon Analyst access, "
            "then set it in your shell or a local .env (never commit it).")
    plan = os.environ.get("COINGECKO_API_PLAN", "analyst").strip().lower()
    if plan == "demo":
        return key, "https://api.coingecko.com/api/v3", "x-cg-demo-api-key"
    return key, "https://pro-api.coingecko.com/api/v3", "x-cg-pro-api-key"

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError("redirect refused, verify the endpoint")

def _get(path, params=None, opener=None):
    key, base, header = _config()
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={header: key, "accept": "application/json"})
    open_request = opener or urllib.request.build_opener(_NoRedirect()).open
    try:
        with open_request(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise CoinGeckoError(f"CoinGecko HTTP {e.code} for {path}") from None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        raise CoinGeckoError(f"CoinGecko request failed for {path}: {type(e).__name__}") from None

def _f(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None

def _age_days(created_at, now=None):
    if not created_at:
        return None
    try:
        created = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    except ValueError:
        return None
    now = now or datetime.now(timezone.utc)
    return max(0, (now - created).days)

def normalise_pool(pool, included, trending_rank, now=None):
    attrs = pool.get("attributes", {})
    rel = pool.get("relationships", {})
    def related(name):
        ref = (rel.get(name, {}).get("data") or {})
        return included.get(ref.get("id"), {})
    base = related("base_token").get("attributes", {})
    dex = related("dex").get("attributes", {})
    volume = attrs.get("volume_usd") or {}
    change = attrs.get("price_change_percentage") or {}
    return {
        "pool_address": attrs.get("address"),
        "pool_name": attrs.get("name"),
        "token_address": base.get("address"),
        "symbol": base.get("symbol") or (attrs.get("name") or "?").split(" / ")[0],
        "name": base.get("name") or attrs.get("name"),
        "category": "Uncategorised",
        "dex": dex.get("name"),
        "trending_rank": trending_rank,
        "liquidity_usd": _f(attrs.get("reserve_in_usd")),
        "volume_24h_usd": _f(volume.get("h24")),
        "market_cap_usd": _f(attrs.get("market_cap_usd")),
        "fdv_usd": _f(attrs.get("fdv_usd")),
        "age_days": _age_days(attrs.get("pool_created_at"), now),
        "pool_created_at": attrs.get("pool_created_at"),
        "price_change_24h_pct": _f(change.get("h24")),
        "locked_liquidity_pct": _f(attrs.get("locked_liquidity_percentage")),
        "holders": None, "top10_share_pct": None, "gt_score": None,
    }

def enrich_token_info(row, payload):
    attrs = (payload.get("data") or {}).get("attributes", {})
    holders = attrs.get("holders") or {}
    dist = holders.get("distribution_percentage") or {}
    categories = attrs.get("categories") or []
    row.update({
        "holders": holders.get("count"),
        "top10_share_pct": _f(dist.get("top_10")),
        "gt_score": _f(attrs.get("gt_score")),
        "gt_verified": attrs.get("gt_verified"),
        "mint_authority": attrs.get("mint_authority"),
        "freeze_authority": attrs.get("freeze_authority"),
        "is_honeypot": attrs.get("is_honeypot"),
        "developer_holding_pct": _f(attrs.get("developer_holding_percentage")),
        "category": categories[0] if categories else row.get("category", "Uncategorised"),
    })
    return row

def fetch_solana_board(pages=2, enrich_limit=40, opener=None, now=None):
    """Trending Solana pools (24h) enriched with token holder/GT data."""
    rows, rank_counter = [], 0
    for page in range(1, pages + 1):
        payload = _get(f"/onchain/networks/{NETWORK}/trending_pools",
                       {"include": "base_token,quote_token,dex", "duration": "24h", "page": page},
                       opener=opener)
        included = {item.get("id"): item for item in payload.get("included", [])}
        for pool in payload.get("data", []):
            rank_counter += 1
            rows.append(normalise_pool(pool, included, rank_counter, now=now))
    seen = set()
    for row in rows[:enrich_limit]:
        address = row.get("token_address")
        if not address or address in seen:
            continue
        seen.add(address)
        try:
            info = _get(f"/onchain/networks/{NETWORK}/tokens/{address}/info", opener=opener)
        except CoinGeckoError:
            continue  # pool row stays, with lower data_confidence
        for other in rows:
            if other.get("token_address") == address:
                enrich_token_info(other, info)
    return rows

def rows_from_snapshot(snapshot):
    """Normalise a saved live CoinGecko snapshot without synthetic fallback.

    The snapshot must contain raw trending-pool pages and token-info payloads
    fetched from CoinGecko. Pool age is calculated at the snapshot fetch time,
    so rebuilding the board later does not silently change the observation.
    """
    if not isinstance(snapshot, dict):
        raise CoinGeckoError("live snapshot must be a JSON object")
    if snapshot.get("network") != NETWORK:
        raise CoinGeckoError("live snapshot network must be solana")
    fetched_at = snapshot.get("fetched_at")
    try:
        now = datetime.fromisoformat(str(fetched_at).replace("Z", "+00:00"))
    except ValueError:
        raise CoinGeckoError("live snapshot fetched_at is missing or invalid") from None
    pages = snapshot.get("trending_pages")
    if not isinstance(pages, list) or not pages:
        raise CoinGeckoError("live snapshot has no trending_pages")
    token_info = snapshot.get("token_info") or {}
    if not isinstance(token_info, dict):
        raise CoinGeckoError("live snapshot token_info must be an object")

    rows, rank_counter = [], 0
    for payload in pages:
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise CoinGeckoError("live snapshot trending page is malformed")
        included = {item.get("id"): item for item in payload.get("included", [])}
        for pool in payload["data"]:
            rank_counter += 1
            rows.append(normalise_pool(pool, included, rank_counter, now=now))
    if not rows:
        raise CoinGeckoError("live snapshot contains no Solana pools")
    for row in rows:
        info = token_info.get(row.get("token_address"))
        if isinstance(info, dict):
            enrich_token_info(row, info)
    return rows
