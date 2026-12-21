# Solana Memecoin Risk Intelligence (V2)

A research-oriented Solana memecoin screening dashboard. V2 adds live DexScreener pair search, market snapshot normalization, explainable risk scoring, optional read-only Solana mint-authority verification, JSON export, tests and CI.

> **Not an audit, scam detector, or investment recommendation.** Scores are heuristic flags, not fraud probabilities. A low score does not mean a token is safe.

## Features
- Search DexScreener for matching Solana pairs (public endpoint; no API key).
- Filter results by reported market cap/FDV range.
- Inspect liquidity, 24h volume, pair age, price change and buy/sell transaction counts.
- Explainable heuristic scoring with severity and point contributions.
- Optional mint/freeze authority check via Solana JSON-RPC.
- Export fetched scan snapshots as JSON.
- Unit tests and GitHub Actions workflow.

## Quick start (Windows PowerShell)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app/dashboard.py
```
Open the local URL printed by Streamlit (normally http://localhost:8501).

## Run tests
```powershell
python -m unittest discover -s tests -v
```

## Data sources and limitations
- **DexScreener:** live pair market snapshots. Search results can include multiple pools and reported FDV where market cap is absent.
- **Solana JSON-RPC:** read-only mint account parsing for mint and freeze authority.
- Holder concentration, wallet clustering, LP lock/burn verification, wash trading, bundled launches, insider wallets, and historical wallet profitability are **not implemented** in this release. Do not infer these from volume or price movement.

## Scoring
The rule-based score is capped at 100 and uses transparent configurable thresholds in `core/risk_engine.py`. It is not a probability of fraud and does not predict price performance.

## Project layout
```text
app/       Streamlit dashboard
core/      Explainable risk engine
data/      DexScreener and Solana RPC adapters
tests/     Unit tests
```

## Safety and privacy
Never paste seed phrases or private keys. This application does not request wallet credentials and does not submit transactions. Public RPC endpoints may be rate-limited; use a reputable dedicated endpoint if needed.
