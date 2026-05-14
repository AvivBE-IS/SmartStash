"""Custom financial tools for the SmartStash assistant."""

from __future__ import annotations

import sqlite3
from typing import Any


_DB_CONNECTION: sqlite3.Connection | None = None
MOCK_PRICE_SNAPSHOT_DATE = "2026-05-14"
MOCK_STOCK_PRICES = {"AAPL": 189.22, "MSFT": 421.16, "NVDA": 950.13, "TSLA": 177.84}
MOCK_MACRO_EVENTS = [
    "US CPI release due next week.",
    "Federal Reserve speakers scheduled this afternoon.",
    "Eurozone PMI came in slightly above expectations.",
]


def _get_connection() -> sqlite3.Connection:
    global _DB_CONNECTION
    if _DB_CONNECTION is None:
        _DB_CONNECTION = sqlite3.connect(":memory:")
        _DB_CONNECTION.row_factory = sqlite3.Row
        _DB_CONNECTION.execute(
            """
            CREATE TABLE IF NOT EXISTS watchlist (
                symbol TEXT PRIMARY KEY,
                notes TEXT DEFAULT ''
            )
            """
        )
        _DB_CONNECTION.execute(
            """
            CREATE TABLE IF NOT EXISTS portfolio (
                symbol TEXT PRIMARY KEY,
                quantity REAL NOT NULL,
                average_cost REAL NOT NULL
            )
            """
        )
        _DB_CONNECTION.commit()
    return _DB_CONNECTION


def add_to_watchlist(symbol: str, notes: str = "") -> str:
    conn = _get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO watchlist(symbol, notes) VALUES (?, ?)",
        (symbol.upper(), notes),
    )
    conn.commit()
    return f"{symbol.upper()} saved to watchlist."


def remove_from_watchlist(symbol: str) -> str:
    conn = _get_connection()
    conn.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol.upper(),))
    conn.commit()
    return f"{symbol.upper()} removed from watchlist."


def get_watchlist() -> list[dict[str, Any]]:
    conn = _get_connection()
    rows = conn.execute("SELECT symbol, notes FROM watchlist ORDER BY symbol ASC").fetchall()
    return [dict(row) for row in rows]


def upsert_portfolio_position(symbol: str, quantity: float, average_cost: float) -> str:
    conn = _get_connection()
    conn.execute(
        "INSERT OR REPLACE INTO portfolio(symbol, quantity, average_cost) VALUES (?, ?, ?)",
        (symbol.upper(), quantity, average_cost),
    )
    conn.commit()
    return f"Portfolio position for {symbol.upper()} stored."


def get_portfolio_positions() -> list[dict[str, Any]]:
    conn = _get_connection()
    rows = conn.execute(
        "SELECT symbol, quantity, average_cost FROM portfolio ORDER BY symbol ASC"
    ).fetchall()
    return [dict(row) for row in rows]


def mock_live_market_search(query: str) -> dict[str, Any]:
    normalized_query = query.lower()

    matching_prices = {
        symbol: price for symbol, price in MOCK_STOCK_PRICES.items() if symbol.lower() in normalized_query
    }
    if not matching_prices and "price" in normalized_query:
        matching_prices = MOCK_STOCK_PRICES

    include_events = any(
        keyword in normalized_query for keyword in ("macro", "event", "fed", "inflation", "cpi")
    )

    return {
        "query": query,
        "snapshot_date": MOCK_PRICE_SNAPSHOT_DATE,
        "stock_prices": matching_prices,
        "macro_events": MOCK_MACRO_EVENTS if include_events else [],
    }
