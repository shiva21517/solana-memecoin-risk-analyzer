"""Public DexScreener market-data adapter. No API key required."""
from datetime import datetime, timezone
import requests

BASE="https://api.dexscreener.com"

def search_pairs(query: str):
    if not query or not query.strip(): return []
    response=requests.get(f"{BASE}/latest/dex/search",params={"q":query.strip()},timeout=15)
    response.raise_for_status()
    payload=response.json()
    pairs=payload.get("pairs") or []
    return [p for p in pairs if (p.get("chainId")=="solana")]

def pair_to_snapshot(pair: dict):
    liquidity=(pair.get("liquidity") or {}).get("usd") or 0
    volume=(pair.get("volume") or {}).get("h24") or 0
    created=pair.get("pairCreatedAt")
    age=0
    if created:
        age=max(0,(datetime.now(timezone.utc).timestamp()-created/1000)/3600)
    base=pair.get("baseToken") or {}
    quote=pair.get("quoteToken") or {}
    return {
        "token": f"{base.get('name','Unknown')} ({base.get('symbol','?')})",
        "symbol": base.get("symbol","?"),
        "address": base.get("address",""),
        "pair_address":pair.get("pairAddress",""),
        "dex_id":pair.get("dexId","unknown"),
        "url":pair.get("url",""),
        "price_usd":pair.get("priceUsd"),
        "market_cap_usd":pair.get("marketCap") or pair.get("fdv") or 0,
        "liquidity_usd":float(liquidity),
        "volume_24h_usd":float(volume),
        "age_hours":age,
        "price_change_24h_pct":(pair.get("priceChange") or {}).get("h24"),
        "buys_24h":(pair.get("txns") or {}).get("h24",{}).get("buys",0),
        "sells_24h":(pair.get("txns") or {}).get("h24",{}).get("sells",0),
        "data_source":"DexScreener",
        "fetched_at":datetime.now(timezone.utc).isoformat()
    }
