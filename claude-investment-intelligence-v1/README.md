# Claude Investment Intelligence — V1

A beginner-friendly financial research dashboard with market snapshots, RSS headlines, a watchlist and a paper-portfolio ledger.

## Features
- Crypto market snapshot in EUR using CoinGecko's public API
- Optional US stock quote using Alpha Vantage
- Public RSS headlines from CNBC and Investing.com
- SQLite watchlist and paper transaction ledger
- Streamlit dark dashboard

## Important limitations
- This is a research and educational tool, not financial advice.
- No real brokerage connection or transactions.
- Portfolio value is currently a simplified net cash cost, not live market value.
- Bloomberg is not included as a feed because access and feed availability can be restricted.
- RSS availability and API limits can change.
- Prices may be delayed or unavailable.

## Run locally
```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Optional secrets
Create `.streamlit/secrets.toml`:
```toml
ALPHA_VANTAGE_API_KEY = "your_key"
COINGECKO_API_KEY = "your_demo_key"
```
Never commit `secrets.toml`.
