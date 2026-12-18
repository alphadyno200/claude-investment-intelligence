import os
import requests
import streamlit as st

COINGECKO_URL = "https://api.coingecko.com/api/v3/coins/markets"

def _secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)

def get_crypto_markets(limit=20):
    params = {
        "vs_currency": "eur",
        "order": "market_cap_desc",
        "per_page": min(max(int(limit), 1), 100),
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h"
    }
    api_key = _secret("COINGECKO_API_KEY")
    headers = {"x-cg-demo-api-key": api_key} if api_key else {}
    try:
        response = requests.get(COINGECKO_URL, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return []

def get_stock_quote(symbol):
    api_key = _secret("ALPHA_VANTAGE_API_KEY")
    if not api_key:
        return None
    try:
        response = requests.get(
            "https://www.alphavantage.co/query",
            params={"function": "GLOBAL_QUOTE", "symbol": symbol, "apikey": api_key},
            timeout=15
        )
        response.raise_for_status()
        data = response.json().get("Global Quote", {})
        return data or None
    except requests.RequestException:
        return None
