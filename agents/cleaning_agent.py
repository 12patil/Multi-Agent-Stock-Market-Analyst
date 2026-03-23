"""
Text Cleaning Agent
Cleans raw news/tweet text by removing noise: URLs, hashtags, emojis, duplicates.
"""

import re


class TextCleaningAgent:
    def __init__(self):
        self.emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "\U0001F1E0-\U0001F1FF"
            "\U00002500-\U00002BEF"
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+",
            flags=re.UNICODE,
        )

    def clean_text(self, text: str) -> str:
        if not text:
            return ""
        # Remove URLs
        text = re.sub(r"http\S+|www\.\S+", "", text)
        # Remove hashtags
        text = re.sub(r"#\w+", "", text)
        # Remove @mentions
        text = re.sub(r"@\w+", "", text)
        # Remove emojis
        text = self.emoji_pattern.sub("", text)
        # Remove special characters, keep alphanumeric + basic punctuation
        text = re.sub(r"[^\w\s.,!?\'\"%-]", " ", text)
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def clean_articles(self, articles: list[dict]) -> list[dict]:
        """Clean a list of article dicts and remove near-duplicates."""
        cleaned = []
        seen_keys = set()

        for article in articles:
            raw_text = article.get("text", "")
            cleaned_text = self.clean_text(raw_text)

            if len(cleaned_text) < 15:
                continue

            # Dedup by first 50 chars
            dedup_key = cleaned_text[:50].lower()
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)

            cleaned.append({
                **article,
                "text": cleaned_text,
                "original_text": raw_text,
            })

        return cleaned


if __name__ == "__main__":
    agent = TextCleaningAgent()
    test_news = [
        {"text": "Breaking: $AAPL hits new high! 🚀 Check it out at https://apple.com #Apple #Stocks"},
        {"text": "Latest news on $TSLA... @elonmusk says it's going to be huge!! 🔋📈 #Tesla"},
        {"text": "Breaking: $AAPL hits new high! 🚀 Check it out at https://apple.com #Apple #Stocks"},  # Duplicate
        {"text": "Short msg"},  # Too short
    ]

    print("\n--- Original Articles ---")
    for i, n in enumerate(test_news, 1):
        print(f"{i}. {n['text']}")

    cleaned = agent.clean_articles(test_news)

    print("\n--- Cleaned Articles ---")
    for i, n in enumerate(cleaned, 1):
        print(f"{i}. {n['text']}")
