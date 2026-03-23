"""
Technical Analysis Agent
Computes RSI, MA20, MA50, MACD, Volume Trend and derives a signal.
"""

import pandas as pd
import numpy as np


class TechnicalAnalysisAgent:
    def __init__(self):
        pass

    def compute_rsi(self, series: pd.Series, period: int = 14) -> float:
        delta = series.diff()
        gain = delta.clip(lower=0).rolling(period).mean()
        loss = (-delta.clip(upper=0)).rolling(period).mean()
        rs = gain / (loss + 1e-10)
        rsi = 100 - (100 / (1 + rs))
        return round(rsi.iloc[-1], 2)

    def compute_macd(self, series: pd.Series) -> dict:
        ema12 = series.ewm(span=12, adjust=False).mean()
        ema26 = series.ewm(span=26, adjust=False).mean()
        macd_line = ema12 - ema26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        histogram = macd_line - signal_line
        return {
            "macd": round(macd_line.iloc[-1], 4),
            "signal": round(signal_line.iloc[-1], 4),
            "histogram": round(histogram.iloc[-1], 4),
        }

    def compute_moving_averages(self, series: pd.Series) -> dict:
        ma20 = series.rolling(20).mean().iloc[-1] if len(series) >= 20 else series.mean()
        ma50 = series.rolling(50).mean().iloc[-1] if len(series) >= 50 else series.mean()
        return {
            "ma20": round(ma20, 4),
            "ma50": round(ma50, 4),
        }

    def compute_volume_trend(self, volume: pd.Series) -> str:
        if len(volume) < 10:
            return "neutral"
        recent_avg = volume.iloc[-5:].mean()
        prior_avg = volume.iloc[-20:-5].mean() if len(volume) >= 20 else volume.mean()
        ratio = recent_avg / (prior_avg + 1e-10)
        if ratio > 1.2:
            return "increasing"
        elif ratio < 0.8:
            return "decreasing"
        return "stable"

    def analyze(self, hist: pd.DataFrame) -> dict:
        if hist.empty or len(hist) < 20:
            return {
                "signal": "neutral",
                "rsi": None,
                "ma20": None,
                "ma50": None,
                "macd": None,
                "volume_trend": "unknown",
                "indicators": {},
                "reasoning": "Insufficient data for technical analysis.",
            }

        close = hist["Close"]
        volume = hist["Volume"]

        rsi = self.compute_rsi(close)
        mas = self.compute_moving_averages(close)
        macd_data = self.compute_macd(close)
        vol_trend = self.compute_volume_trend(volume)
        current_price = close.iloc[-1]

        # Score-based signal
        bull_signals = 0
        bear_signals = 0
        reasons = []

        # RSI
        if rsi < 35:
            bull_signals += 1
            reasons.append(f"RSI={rsi} (oversold → bullish)")
        elif rsi > 65:
            bear_signals += 1
            reasons.append(f"RSI={rsi} (overbought → bearish)")
        else:
            reasons.append(f"RSI={rsi} (neutral zone)")

        # MA crossover
        if current_price > mas["ma20"] > mas["ma50"]:
            bull_signals += 2
            reasons.append("Price above MA20 & MA50 (bullish alignment)")
        elif current_price < mas["ma20"] < mas["ma50"]:
            bear_signals += 2
            reasons.append("Price below MA20 & MA50 (bearish alignment)")
        elif current_price > mas["ma20"]:
            bull_signals += 1
            reasons.append("Price above MA20 (mildly bullish)")
        else:
            bear_signals += 1
            reasons.append("Price below MA20 (mildly bearish)")

        # MACD
        if macd_data["macd"] > macd_data["signal"] and macd_data["histogram"] > 0:
            bull_signals += 1
            reasons.append("MACD above signal line (bullish momentum)")
        elif macd_data["macd"] < macd_data["signal"] and macd_data["histogram"] < 0:
            bear_signals += 1
            reasons.append("MACD below signal line (bearish momentum)")

        # Volume
        if vol_trend == "increasing":
            reasons.append("Volume increasing (confirms trend)")
        elif vol_trend == "decreasing":
            reasons.append("Volume decreasing (trend may weaken)")

        # Determine signal
        if bull_signals > bear_signals + 1:
            signal = "bullish"
        elif bear_signals > bull_signals + 1:
            signal = "bearish"
        else:
            signal = "neutral"

        return {
            "signal": signal,
            "rsi": rsi,
            "ma20": round(mas["ma20"], 2),
            "ma50": round(mas["ma50"], 2),
            "current_price": round(current_price, 2),
            "macd": macd_data,
            "volume_trend": vol_trend,
            "bull_signals": bull_signals,
            "bear_signals": bear_signals,
            "reasoning": " | ".join(reasons),
        }
