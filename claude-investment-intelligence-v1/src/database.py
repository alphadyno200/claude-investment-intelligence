import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "investment.db"

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            asset_type TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, asset_type)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            side TEXT NOT NULL,
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

def add_watchlist_item(symbol, asset_type):
    with _connect() as conn:
        conn.execute("INSERT OR IGNORE INTO watchlist(symbol, asset_type) VALUES (?, ?)",
                     (symbol.upper(), asset_type))

def get_watchlist():
    with _connect() as conn:
        rows = conn.execute("SELECT symbol, asset_type, created_at FROM watchlist ORDER BY symbol").fetchall()
        return [dict(row) for row in rows]

def add_transaction(symbol, side, quantity, price):
    with _connect() as conn:
        conn.execute("""INSERT INTO transactions(symbol, side, quantity, price)
                        VALUES (?, ?, ?, ?)""",
                     (symbol.upper(), side, float(quantity), float(price)))

def get_portfolio():
    with _connect() as conn:
        rows = conn.execute("""
            SELECT symbol,
                   SUM(CASE WHEN side='BUY' THEN quantity ELSE -quantity END) AS quantity,
                   SUM(CASE WHEN side='BUY' THEN quantity*price ELSE -quantity*price END) AS net_cost
            FROM transactions
            GROUP BY symbol
            HAVING ABS(quantity) > 0.0000001
            ORDER BY symbol
        """).fetchall()
        return [dict(row) for row in rows]
