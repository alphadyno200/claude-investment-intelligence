def portfolio_summary(positions):
    # V1 uses net cash cost as a placeholder, not a live market valuation.
    # A future version will mark positions to current prices.
    value = sum(float(p.get("net_cost") or 0) for p in positions)
    return {"value": value, "pnl": 0.0}
