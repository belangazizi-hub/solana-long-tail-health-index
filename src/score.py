"""Transparent Solana long-tail durability scoring.

Editorial research aid only: not investment advice, not a trading signal.
Missing inputs are excluded and remaining weights renormalised;
`data_confidence` reports how much of the model was observed.
"""
from __future__ import annotations
import json, math, statistics
from pathlib import Path

WEIGHTS = {"liquidity":0.22,"volume":0.14,"depth":0.16,"age":0.13,
           "holders":0.11,"concentration":0.10,"stability":0.06,"gt_score":0.08}

def clamp(x, lo=0.0, hi=100.0): return max(lo, min(hi, x))

def _num(row, key):
    v = row.get(key)
    if v is None or v == "": return None
    try: v = float(v)
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None

def log_score(value, floor, ceiling):
    if value <= floor: return 0.0
    return clamp(100*(math.log10(value)-math.log10(floor))/(math.log10(ceiling)-math.log10(floor)))

def health_score(row):
    liquidity=_num(row,"liquidity_usd"); volume=_num(row,"volume_24h_usd")
    mcap=_num(row,"market_cap_usd") or _num(row,"fdv_usd")
    age=_num(row,"age_days"); holders=_num(row,"holders"); top10=_num(row,"top10_share_pct")
    change=_num(row,"price_change_24h_pct")
    if change is None: change=_num(row,"price_change_7d_pct")
    gt=_num(row,"gt_score"); locked=_num(row,"locked_liquidity_pct")
    c={}
    if liquidity is not None: c["liquidity"]=log_score(liquidity,1_000,5_000_000)
    if volume is not None: c["volume"]=log_score(volume,500,2_000_000)
    depth=None
    if liquidity is not None and mcap:
        depth=liquidity/mcap; c["depth"]=clamp(depth/0.20*100)
    if age is not None: c["age"]=clamp(age/180*100)
    if holders is not None: c["holders"]=log_score(holders,100,100_000)
    if top10 is not None: c["concentration"]=clamp(100-max(0,top10-20)*1.6)
    if change is not None: c["stability"]=clamp(100-abs(change)*1.2)
    if gt is not None: c["gt_score"]=clamp(gt)
    observed=sum(WEIGHTS[k] for k in c)
    total=sum(c[k]*WEIGHTS[k] for k in c)/observed if observed else 0.0
    flags=[]
    if liquidity is not None and liquidity<10_000: flags.append("thin liquidity")
    if top10 is not None and top10>60: flags.append("holder concentration")
    if age is not None and age<30: flags.append("very young pool")
    if depth is not None and depth<0.02: flags.append("liquidity << market cap")
    if liquidity and volume is not None and volume/liquidity>3: flags.append("volume churn > 3x liquidity")
    if change is not None and abs(change)>50: flags.append("extreme 24h move")
    if locked is not None and locked<50: flags.append("mostly unlocked liquidity")
    if str(row.get("mint_authority")).lower()=="yes": flags.append("mint authority still enabled")
    if str(row.get("freeze_authority")).lower()=="yes": flags.append("freeze authority still enabled")
    if str(row.get("is_honeypot")).lower()=="yes": flags.append("possible honeypot")
    developer_holding=_num(row,"developer_holding_pct")
    if developer_holding is not None and developer_holding>3:
        flags.append("developer holding > 3%")
    if observed<0.75: flags.append("incomplete data")
    verdict="durable" if total>=70 else "watch" if total>=45 else "fragile"
    return {**row,"health_score":round(total,1),"verdict":verdict,"risk_flags":flags,
            "components":{k:round(v,1) for k,v in c.items()},
            "data_confidence":round(observed,2),
            "depth_ratio":round(depth,4) if depth is not None else None,
            "volume_liquidity_ratio":round(volume/liquidity,2) if liquidity and volume is not None else None}

def rank(rows):
    scored=sorted((health_score(r) for r in rows),key=lambda r:r["health_score"],reverse=True)
    for i,row in enumerate(scored,1):
        row["health_rank"]=i
        tr=row.get("trending_rank")
        row["attention_gap"]=tr-i if isinstance(tr,int) else None
    return scored

def summarise(rows):
    if not rows: return {"count":0}
    verdicts={v:sum(r["verdict"]==v for r in rows) for v in ("durable","watch","fragile")}
    top=[r for r in rows if isinstance(r.get("trending_rank"),int) and r["trending_rank"]<=10]
    gaps=[r["attention_gap"] for r in rows if r.get("attention_gap") is not None]
    flags={}
    for r in rows:
        for f in r["risk_flags"]: flags[f]=flags.get(f,0)+1
    return {"count":len(rows),"median_health":round(statistics.median([r["health_score"] for r in rows]),1),
            "verdicts":verdicts,"fragile_share_pct":round(100*verdicts["fragile"]/len(rows),1),
            "top10_attention_median_health":round(statistics.median([r["health_score"] for r in top]),1) if top else None,
            "median_attention_gap":round(statistics.median(gaps),1) if gaps else None,
            "common_flags":sorted(flags.items(),key=lambda kv:-kv[1])[:5]}

if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    ranked=rank(json.loads((root/"data/sample.json").read_text()))
    out={"mode":"demo","source":"SYNTHETIC DEMO DATA - replace with CoinGecko API output before submission",
         "generated_at":None,"summary":summarise(ranked),"rows":ranked}
    (root/"data/board.json").write_text(json.dumps(out,indent=2))
    print(f"wrote {len(ranked)} demo rows")
