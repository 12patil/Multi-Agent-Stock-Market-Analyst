"""
Decision Agent
Combines sentiment and technical analysis to generate a recommendation with confidence score.
"""


class DecisionAgent:
    def __init__(self):
        self.recommendation_matrix = {
            ("positive", "bullish"): ("BUY", 85),
            ("positive", "neutral"): ("BUY", 60),
            ("positive", "bearish"): ("HOLD", 45),
            ("neutral", "bullish"): ("BUY", 55),
            ("neutral", "neutral"): ("HOLD", 50),
            ("neutral", "bearish"): ("SELL", 55),
            ("negative", "bullish"): ("HOLD", 45),
            ("negative", "neutral"): ("SELL", 60),
            ("negative", "bearish"): ("SELL", 85),
        }

    def compute_confidence(
        self,
        base_confidence: int,
        sentiment_score: float,
        bull_signals: int,
        bear_signals: int,
        news_count: int,
    ) -> int:
        """Adjust base confidence with signal strength and data richness."""
        confidence = base_confidence

        # Sentiment strength adjustment (0.5 = neutral, 1.0 = very confident)
        sentiment_strength = abs(sentiment_score - 0.5) * 2  # 0 to 1
        confidence += int(sentiment_strength * 10)

        # Technical signal strength
        signal_diff = abs(bull_signals - bear_signals)
        confidence += min(signal_diff * 3, 10)

        # Data richness
        if news_count >= 10:
            confidence += 5
        elif news_count == 0:
            confidence -= 10

        return max(20, min(95, confidence))

    def decide(
        self,
        sentiment_result: dict,
        technical_result: dict,
        stock_info: dict,
        price_change: dict,
    ) -> dict:
        sentiment = sentiment_result.get("overall", "neutral")
        technical_signal = technical_result.get("signal", "neutral")
        sentiment_score = sentiment_result.get("score", 0.5)
        news_count = sentiment_result.get("analyzed_count", 0)
        bull_signals = technical_result.get("bull_signals", 0)
        bear_signals = technical_result.get("bear_signals", 0)

        recommendation, base_conf = self.recommendation_matrix.get(
            (sentiment, technical_signal), ("HOLD", 50)
        )

        confidence = self.compute_confidence(
            base_conf, sentiment_score, bull_signals, bear_signals, news_count
        )

        # Build reasoning
        reason_parts = []
        reason_parts.append(
            f"News sentiment is {sentiment} (analyzed {news_count} articles/posts, "
            f"score: {sentiment_score:.2f})"
        )
        reason_parts.append(
            f"Technical signal is {technical_signal} "
            f"({bull_signals} bullish vs {bear_signals} bearish signals)"
        )
        if technical_result.get("reasoning"):
            reason_parts.append(f"Indicators: {technical_result['reasoning']}")

        # Price context
        if price_change:
            day_chg = price_change.get("day_change_pct", 0)
            month_chg = price_change.get("month_change_pct", 0)
            reason_parts.append(
                f"Price context: {day_chg:+.2f}% today, {month_chg:+.2f}% this month"
            )

        return {
            "recommendation": recommendation,
            "confidence": confidence,
            "sentiment": sentiment,
            "technical_signal": technical_signal,
            "reason": ". ".join(reason_parts),
        }
