import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
from src.database import init_db, get_watchlist, add_watchlist_item, get_portfolio, add_transaction
from src.market_data import get_crypto_markets, get_stock_quote
from src.news import get_news
from src.metrics import portfolio_summary

st.set_page_config(page_title="Investment Intelligence", page_icon="📈", layout="wide")
init_db()

st.markdown("""
<style>
    .block-container {padding-top: 1.8rem; max-width: 1500px;}
    [data-testid="stMetric"] {background: #151c29; border: 1px solid #263246; padding: 14px; border-radius: 12px;}
    section[data-testid="stSidebar"] {background: #101722;}
</style>
""", unsafe_allow_html=True)

st.title("Investment Intelligence")
st.caption("Personal financial research terminal · V1 · Educational and paper-trading only")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Section", ["Overview", "Markets", "Watchlist", "Portfolio Simulator", "Financial News"])
    st.divider()
    st.caption("Prices may be delayed. Verify data timestamps and sources.")

if page == "Overview":
    st.subheader("Market overview")
    crypto = get_crypto_markets(limit=5)
    portfolio = get_portfolio()
    summary = portfolio_summary(portfolio)

    c1, c2, c3 = st.columns(3)
    c1.metric("Tracked positions", len(portfolio))
    c2.metric("Paper portfolio value", f"€{summary['value']:,.2f}")
    c3.metric("Unrealised P/L", f"€{summary['pnl']:,.2f}")

    st.subheader("Crypto market snapshot")
    if crypto:
        df = pd.DataFrame(crypto)
        st.dataframe(df[["name", "symbol", "current_price", "price_change_percentage_24h", "market_cap"]], use_container_width=True, hide_index=True)
    else:
        st.info("Market data is temporarily unavailable. Check your connection or API settings.")

    st.subheader("Latest financial headlines")
    articles = get_news(limit=6)
    if articles:
        for article in articles:
            st.markdown(f"**[{article['title']}]({article['link']})**")
            st.caption(f"{article['source']} · {article['published']}")
    else:
        st.info("No headlines could be retrieved right now.")

elif page == "Markets":
    st.subheader("Market explorer")
    tab1, tab2 = st.tabs(["Cryptocurrency", "US stocks"])
    with tab1:
        st.caption("Source: CoinGecko public API. Availability and rate limits may vary.")
        data = get_crypto_markets(limit=30)
        if data:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            if "price_change_percentage_24h" in df:
                fig = px.bar(df.head(15), x="symbol", y="price_change_percentage_24h", title="24-hour price change (%)")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Crypto data unavailable. Try again later.")
    with tab2:
        ticker = st.text_input("US stock ticker", value="AAPL").upper().strip()
        if st.button("Fetch quote"):
            quote = get_stock_quote(ticker)
            if quote:
                st.json(quote)
            else:
                st.warning("No quote returned. Add an Alpha Vantage API key in Streamlit secrets or .env.")

elif page == "Watchlist":
    st.subheader("My watchlist")
    with st.form("add_watch"):
        symbol = st.text_input("Ticker or asset ID", placeholder="AAPL or bitcoin").strip()
        asset_type = st.selectbox("Asset type", ["stock", "crypto", "etf", "index", "forex", "commodity", "bond"])
        submitted = st.form_submit_button("Add asset")
        if submitted and symbol:
            add_watchlist_item(symbol, asset_type)
            st.success(f"{symbol} added.")
    items = get_watchlist()
    if items:
        st.dataframe(pd.DataFrame(items), use_container_width=True, hide_index=True)
    else:
        st.info("Your watchlist is empty. Add an asset above.")

elif page == "Portfolio Simulator":
    st.subheader("Paper portfolio")
    st.warning("Simulation only. No real orders are placed and no brokerage account is connected.")
    with st.form("paper_transaction"):
        symbol = st.text_input("Asset symbol", placeholder="AAPL").upper().strip()
        side = st.selectbox("Transaction", ["BUY", "SELL"])
        quantity = st.number_input("Quantity", min_value=0.0, value=1.0, step=0.1)
        price = st.number_input("Execution price (€)", min_value=0.0, value=0.0, step=1.0)
        submitted = st.form_submit_button("Record simulated transaction")
        if submitted and symbol and quantity > 0 and price > 0:
            add_transaction(symbol, side, quantity, price)
            st.success("Simulated transaction recorded.")
    positions = get_portfolio()
    if positions:
        st.dataframe(pd.DataFrame(positions), use_container_width=True, hide_index=True)
        summary = portfolio_summary(positions)
        st.metric("Recorded cost basis (simplified)", f"€{summary['value']:,.2f}")
    else:
        st.info("No simulated positions yet.")

elif page == "Financial News":
    st.subheader("Financial news")
    st.caption("Headlines and links from publicly accessible RSS feeds. Availability depends on each publisher.")
    articles = get_news(limit=30)
    if not articles:
        st.info("No news available at the moment.")
    for article in articles:
        st.markdown(f"### [{article['title']}]({article['link']})")
        st.caption(f"{article['source']} · {article['published']}")
        if article.get("summary"):
            st.write(article["summary"][:500])
        st.divider()

st.caption(f"Last page refresh: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} · Research tool, not investment advice.")
