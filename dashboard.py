import streamlit as st
import pandas as pd
from data.dexscreener import search_pairs, pair_to_snapshot
from data.solana_rpc import get_mint_info
from core.risk_engine import analyze_token

st.set_page_config(page_title="Solana Memecoin Risk Intelligence",page_icon="🛰️",layout="wide")
st.title("🛰️ Solana Memecoin Risk Intelligence")
st.caption("Live market snapshots + explainable screening. Research tool only — not financial advice.")
with st.sidebar:
    st.header("Scanner")
    query=st.text_input("Token name, ticker or mint address",placeholder="BONK or mint address")
    max_market=st.number_input("Maximum market cap (USD)",min_value=1000,value=1_000_000,step=10000)
    min_market=st.number_input("Minimum market cap (USD)",min_value=0,value=10_000,step=1000)
    run=st.button("Scan Solana pairs",type="primary",use_container_width=True)

if run:
    try:
        with st.spinner("Fetching public market data..."):
            pairs=search_pairs(query)
            rows=[pair_to_snapshot(p) for p in pairs]
            rows=[r for r in rows if min_market <= float(r["market_cap_usd"] or 0) <= max_market]
            rows.sort(key=lambda x:x["volume_24h_usd"],reverse=True)
            st.session_state["rows"]=rows
    except Exception as e:
        st.error(f"Market-data request failed: {e}")

rows=st.session_state.get("rows",[])
if rows:
    st.success(f"Found {len(rows)} Solana pair(s) in the selected market-cap range.")
    view=[]
    for row in rows:
        report=analyze_token(row)
        view.append({"Token":row["token"],"Market cap":row["market_cap_usd"],"Liquidity":row["liquidity_usd"],"24h volume":row["volume_24h_usd"],"Pair age (h)":round(row["age_hours"],1),"Risk score":report.score,"Risk label":report.label,"DEX":row["dex_id"],"Pair":row["pair_address"]})
    st.dataframe(pd.DataFrame(view),use_container_width=True,hide_index=True)
    selected=st.selectbox("Inspect a token",range(len(rows)),format_func=lambda i:rows[i]["token"])
    item=rows[selected]; report=analyze_token(item)
    c1,c2,c3=st.columns(3)
    c1.metric("Risk score",f"{report.score}/100")
    c2.metric("Liquidity",f"${item['liquidity_usd']:,.0f}")
    c3.metric("24h volume",f"${item['volume_24h_usd']:,.0f}")
    st.subheader("Explainable findings")
    for f in report.findings:
        st.write(f"**{f.severity.upper()} · {f.signal} (+{f.points})** — {f.detail}")
    st.markdown(f"[Open pair on DexScreener]({item['url']})")
    st.subheader("On-chain mint authority check")
    mint=item["address"]
    if st.button("Verify mint authorities using Solana RPC"):
        try:
            info=get_mint_info(mint)
            st.json(info)
            st.info("This checks mint/freeze authority only. It does not establish liquidity locks, holder relationships, or token safety.")
        except Exception as e: st.error(f"RPC check failed: {e}")
    st.download_button("Download scan as JSON",data=pd.Series(rows).to_json(orient="records",indent=2),file_name="solana_scan.json",mime="application/json")
else:
    st.info("Enter a token name, ticker or mint address, then select Scan. DexScreener search returns matching Solana pairs.")
    st.markdown("### What this version checks")
    st.markdown("- Live pair liquidity, 24h volume, pair age, market cap and price changes.\n- Heuristic risk flags with visible point contributions.\n- Optional read-only mint/freeze authority verification through Solana RPC.\n- Exportable scan results and source timestamps.")
st.divider()
st.caption("Limitations: market-cap filters use reported marketCap/FDV; FDV is not circulating market cap. Holder concentration, wallet clustering, LP lock status, wash trading and whale profitability are not verified in this release. Always inspect the underlying transactions and independent sources.")
