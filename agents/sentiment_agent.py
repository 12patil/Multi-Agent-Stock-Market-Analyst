"""
Sentiment Analysis Agent
Uses HuggingFace FinBERT for financial sentiment classification.
Falls back to rule-based approach if model unavailable.
"""

from collections import Counter


class SentimentAgent:
    def __init__(self):
        self.pipeline = None
        self._load_model()

    def _load_model(self):
        try:
            from transformers import pipeline
            # Use FinBERT — fine-tuned for financial text
            self.pipeline = pipeline(
                "text-classification",
                model="ProsusAI/finbert",
                truncation=True,
                max_length=512,
            )
            print("  ✓ Loaded FinBERT sentiment model")
        except Exception as e:
            print(f"  ⚠ Could not load transformer model ({e}). Using rule-based fallback.")
            self.pipeline = None

    def _rule_based_sentiment(self, text: str) -> dict:
        """Simple keyword-based sentiment fallback."""
        text_lower = text.lower()
        positive_words = [
            "buy", "bullish", "surge", "gain", "rise", "profit", "growth",
            "beat", "record", "strong", "outperform", "upgrade", "positive",
            "revenue", "exceed", "rally", "soar", "boom", "optimistic",
        ]
        negative_words = [
            "sell", "bearish", "drop", "fall", "loss", "decline", "miss",
            "weak", "underperform", "downgrade", "negative", "crash", "risk",
            "concern", "warning", "disappoint", "slump", "tumble", "layoff",
        ]
        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)

        if pos_count > neg_count:
            score = min(0.5 + pos_count * 0.05, 0.95)
            return {"label": "positive", "score": score}
        elif neg_count > pos_count:
            score = min(0.5 + neg_count * 0.05, 0.95)
            return {"label": "negative", "score": score}
        else:
            return {"label": "neutral", "score": 0.6}

    def analyze_text(self, text: str) -> dict:
        if not text:
            return {"label": "neutral", "score": 0.5}

        if self.pipeline:
            try:
                result = self.pipeline(text[:512])[0]
                label = result["label"].lower()
                # Normalize FinBERT labels
                if label not in ["positive", "negative", "neutral"]:
                    label = "neutral"
                return {"label": label, "score": round(result["score"], 4)}
            except Exception:
                pass

        return self._rule_based_sentiment(text)

    def analyze_articles(self, articles: list[dict]) -> dict:
        """Analyze all articles and return aggregated sentiment."""
        if not articles:
            return {
                "overall": "neutral",
                "score": 0.5,
                "counts": {"positive": 0, "negative": 0, "neutral": 0},
                "analyzed_count": 0,
                "details": [],
            }

        results = []
        for article in articles:
            sentiment = self.analyze_text(article.get("text", ""))
            results.append({
                "text": article["text"][:120],
                "source": article.get("source", ""),
                "sentiment": sentiment["label"],
                "score": sentiment["score"],
            })

        counts = Counter(r["sentiment"] for r in results)
        total = len(results)

        # Weighted score: positive=1, neutral=0.5, negative=0
        weighted_sum = sum(
            r["score"] if r["sentiment"] == "positive"
            else (1 - r["score"] if r["sentiment"] == "negative" else 0.5)
            for r in results
        )
        avg_score = weighted_sum / total if total > 0 else 0.5

        if counts.get("positive", 0) > counts.get("negative", 0):
            overall = "positive"
        elif counts.get("negative", 0) > counts.get("positive", 0):
            overall = "negative"
        else:
            overall = "neutral"

        return {
            "overall": overall,
            "score": round(avg_score, 4),
            "counts": dict(counts),
            "analyzed_count": total,
            "details": results[:10],
        }
