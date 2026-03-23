"""
Stock Data Agent
Fetches historical stock data using yfinance.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


class StockDataAgent:
    def __init__(self, ticker: str, period: str = "6mo"):
        self.ticker = ticker.upper()
        self.period = period
        self.stock = yf.Ticker(self.ticker)

    def fetch_data(self) -> dict:
        """Fetch OHLCV data and company info."""
        try:
            hist = self.stock.history(period=self.period)
            if hist.empty:
                raise ValueError(f"No data found for ticker: {self.ticker}")

            info = {}
            try:
                raw_info = self.stock.info
                info = {
                    "name": raw_info.get("longName", self.ticker),
                    "sector": raw_info.get("sector", "N/A"),
                    "industry": raw_info.get("industry", "N/A"),
                    "market_cap": raw_info.get("marketCap", "N/A"),
                    "currency": raw_info.get("currency", "USD"),
                    "current_price": raw_info.get("currentPrice") or raw_info.get("regularMarketPrice", hist["Close"].iloc[-1]),
                    "52w_high": raw_info.get("fiftyTwoWeekHigh", "N/A"),
                    "52w_low": raw_info.get("fiftyTwoWeekLow", "N/A"),
                    "pe_ratio": raw_info.get("trailingPE", "N/A"),
                    "dividend_yield": raw_info.get("dividendYield", "N/A"),
                }
            except Exception:
                info = {
                    "name": self.ticker,
                    "sector": "N/A",
                    "industry": "N/A",
                    "market_cap": "N/A",
                    "currency": "USD",
                    "current_price": hist["Close"].iloc[-1],
                    "52w_high": "N/A",
                    "52w_low": "N/A",
                    "pe_ratio": "N/A",
                    "dividend_yield": "N/A",
                }

            return {
                "ticker": self.ticker,
                "history": hist,
                "info": info,
                "status": "success",
            }

        except Exception as e:
            return {
                "ticker": self.ticker,
                "history": pd.DataFrame(),
                "info": {},
                "status": "error",
                "error": str(e),
            }

    def get_recent_price_change(self, hist: pd.DataFrame) -> dict:
        """Compute recent price change stats."""
        if hist.empty or len(hist) < 2:
            return {}
        latest = hist["Close"].iloc[-1]
        prev = hist["Close"].iloc[-2]
        week_ago = hist["Close"].iloc[-5] if len(hist) >= 5 else hist["Close"].iloc[0]
        month_ago = hist["Close"].iloc[-21] if len(hist) >= 21 else hist["Close"].iloc[0]

        return {
            "latest_close": round(latest, 2),
            "day_change_pct": round(((latest - prev) / prev) * 100, 2),
            "week_change_pct": round(((latest - week_ago) / week_ago) * 100, 2),
            "month_change_pct": round(((latest - month_ago) / month_ago) * 100, 2),
        }
