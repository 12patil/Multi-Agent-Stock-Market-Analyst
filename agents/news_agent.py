"""
News Agent
Fetches recent news for a stock ticker using Yahoo Finance news and optional X/Twitter API.
Falls back gracefully if X API credentials are not configured.
"""

import yfinance as yf
import os
import time
import random
from datetime import datetime


class NewsAgent:
    def __init__(self, ticker: str):
        self.ticker = ticker.upper()
        self.bearer_token = os.environ.get("TWITTER_BEARER_TOKEN", "")

    def fetch_yahoo_news(self) -> list[dict]:
        """Fetch news articles from Yahoo Finance."""
        try:
            stock = yf.Ticker(self.ticker)
            news_items = stock.news or []
            articles = []
            for item in news_items[:15]:
                content = item.get("content", {})
                title = content.get("title", item.get("title", ""))
                summary = content.get("summary", item.get("summary", ""))
                if not title:
                    continue
                articles.append({
                    "source": "Yahoo Finance",
                    "text": f"{title}. {summary}".strip(". "),
                    "title": title,
                    "timestamp": datetime.now().isoformat(),
                })
            return articles
        except Exception as e:
            return []

    def fetch_twitter_posts(self) -> list[dict]:
        """Fetch tweets from X API v2 if bearer token is available."""
        if not self.bearer_token:
            return []

        try:
            import requests
            queries = [
                f"{self.ticker} stock",
                f"{self.ticker} earnings",
            ]
            tweets = []
            headers = {"Authorization": f"Bearer {self.bearer_token}"}

            for query in queries:
                url = "https://api.twitter.com/2/tweets/search/recent"
                params = {
                    "query": f"{query} -is:retweet lang:en",
                    "max_results": 10,
                    "tweet.fields": "created_at,text",
                }
                try:
                    resp = requests.get(url, headers=headers, params=params, timeout=10)
                    if resp.status_code == 200:
                        data = resp.json()
                        for tweet in data.get("data", []):
                            tweets.append({
                                "source": "X (Twitter)",
                                "text": tweet.get("text", ""),
                                "title": tweet.get("text", "")[:80],
                                "timestamp": tweet.get("created_at", datetime.now().isoformat()),
                            })
                    time.sleep(1)
                except Exception:
                    continue

            return tweets
        except Exception:
            return []

    def fetch_all(self) -> list[dict]:
        """Aggregate news from all sources."""
        articles = []
        articles.extend(self.fetch_yahoo_news())
        articles.extend(self.fetch_twitter_posts())

        # Deduplicate by text prefix
        seen = set()
        unique = []
        for item in articles:
            key = item["text"][:60].lower()
            if key not in seen:
                seen.add(key)
                unique.append(item)

        return unique
