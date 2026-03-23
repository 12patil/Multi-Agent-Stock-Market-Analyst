"""
main.py — Multi-Agent Stock Market Analyst (CLI)
Orchestrates all agents and prints the final analysis report.

Usage:
    python main.py
    python main.py --ticker AAPL
    python main.py --ticker RELIANCE.NS --period 3mo
"""

import sys
import time
import argparse

# Add project root to path
sys.path.insert(0, ".")

from agents.data_agent import StockDataAgent
from agents.news_agent import NewsAgent
from agents.cleaning_agent import TextCleaningAgent
from agents.sentiment_agent import SentimentAgent
from agents.technical_agent import TechnicalAnalysisAgent
from agents.decision_agent import DecisionAgent
from utils.report_generator import generate_report


def run_analysis(ticker: str, period: str = "6mo") -> str:
    """Run the full multi-agent analysis pipeline."""
    print(f"\n{'='*55}")
    print(f"  Multi-Agent Stock Market Analyst")
    print(f"{'='*55}")
    print(f"\n  Analyzing: {ticker.upper()}")
    print(f"  Period   : {period}")
    print()

    # ── Agent 1: Stock Data ────────────────────────────────────
    print("  [1/6] 📊 Fetching stock data...")
    data_agent = StockDataAgent(ticker, period=period)
    stock_data = data_agent.fetch_data()

    if stock_data["status"] == "error":
        print(f"\n  ❌ Error fetching data: {stock_data['error']}")
        print("  Please check the ticker symbol and try again.")
        return ""

    hist = stock_data["history"]
    stock_info = stock_data["info"]
    price_change = data_agent.get_recent_price_change(hist)
    print(f"     ✓ Retrieved {len(hist)} trading days for {stock_info.get('name', ticker)}")

    # ── Agent 2: News ──────────────────────────────────────────
    print("  [2/6] 📰 Fetching news & social posts...")
    news_agent = NewsAgent(ticker)
    raw_articles = news_agent.fetch_all()
    print(f"     ✓ Found {len(raw_articles)} raw articles/posts")

    # ── Agent 3: Text Cleaning ─────────────────────────────────
    print("  [3/6] 🧹 Cleaning text...")
    cleaning_agent = TextCleaningAgent()
    clean_articles = cleaning_agent.clean_articles(raw_articles)
    print(f"     ✓ {len(clean_articles)} articles after cleaning & deduplication")

    # ── Agent 4: Sentiment Analysis ────────────────────────────
    print("  [4/6] 🧠 Running sentiment analysis...")
    sentiment_agent = SentimentAgent()
    sentiment_result = sentiment_agent.analyze_articles(clean_articles)
    print(
        f"     ✓ Overall sentiment: {sentiment_result['overall'].upper()} "
        f"(score: {sentiment_result['score']:.2f})"
    )

    # ── Agent 5: Technical Analysis ────────────────────────────
    print("  [5/6] 📈 Computing technical indicators...")
    tech_agent = TechnicalAnalysisAgent()
    technical_result = tech_agent.analyze(hist)
    print(
        f"     ✓ Technical signal: {technical_result['signal'].upper()} "
        f"| RSI: {technical_result.get('rsi', 'N/A')}"
    )

    # ── Agent 6: Decision ──────────────────────────────────────
    print("  [6/6] 🤖 Generating recommendation...")
    decision_agent = DecisionAgent()
    decision = decision_agent.decide(sentiment_result, technical_result, stock_info, price_change)
    print(
        f"     ✓ Recommendation: {decision['recommendation']} "
        f"(Confidence: {decision['confidence']}%)"
    )

    # ── Final Report ───────────────────────────────────────────
    report = generate_report(
        ticker=ticker.upper(),
        stock_info=stock_info,
        price_change=price_change,
        sentiment_result=sentiment_result,
        technical_result=technical_result,
        decision=decision,
    )

    return report


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Stock Market Analyst",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --ticker AAPL
  python main.py --ticker TSLA --period 3mo
  python main.py --ticker RELIANCE.NS
  python main.py --ticker TCS.NS --period 1y
        """,
    )
    parser.add_argument(
        "--ticker",
        type=str,
        default=None,
        help="Stock ticker symbol (e.g. AAPL, TSLA, RELIANCE.NS)",
    )
    parser.add_argument(
        "--period",
        type=str,
        default="6mo",
        choices=["1mo", "3mo", "6mo", "1y", "2y"],
        help="Historical data period (default: 6mo)",
    )
    args = parser.parse_args()

    if args.ticker:
        ticker = args.ticker.strip().upper()
    else:
        print("\n  Multi-Agent Stock Market Analyst")
        print("  ─────────────────────────────────")
        ticker = input("  Enter stock ticker symbol (e.g. AAPL, TSLA, RELIANCE.NS): ").strip().upper()
        if not ticker:
            print("  No ticker entered. Exiting.")
            sys.exit(1)

    report = run_analysis(ticker, period=args.period)

    if report:
        print()
        print(report)

        # Save report
        filename = f"data/{ticker.replace('.', '_')}_report.txt"
        import os
        os.makedirs("data", exist_ok=True)
        with open(filename, "w") as f:
            f.write(report)
        print(f"\n  Report saved to: {filename}")


if __name__ == "__main__":
    main()
