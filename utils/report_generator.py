"""
Report Generator
Formats the final structured investment analysis report.
"""

from datetime import datetime


RECOMMENDATION_COLORS = {
    "BUY": "🟢",
    "SELL": "🔴",
    "HOLD": "🟡",
}

SENTIMENT_ICONS = {
    "positive": "📈",
    "negative": "📉",
    "neutral": "➡️",
}

SIGNAL_ICONS = {
    "bullish": "🐂",
    "bearish": "🐻",
    "neutral": "⚖️",
}


def format_market_cap(value) -> str:
    if not value or value == "N/A":
        return "N/A"
    try:
        v = float(value)
        if v >= 1e12:
            return f"${v/1e12:.2f}T"
        elif v >= 1e9:
            return f"${v/1e9:.2f}B"
        elif v >= 1e6:
            return f"${v/1e6:.2f}M"
        return f"${v:,.0f}"
    except Exception:
        return str(value)


def generate_report(
    ticker: str,
    stock_info: dict,
    price_change: dict,
    sentiment_result: dict,
    technical_result: dict,
    decision: dict,
) -> str:
    rec = decision["recommendation"]
    rec_icon = RECOMMENDATION_COLORS.get(rec, "⬜")
    sent_icon = SENTIMENT_ICONS.get(decision["sentiment"], "➡️")
    sig_icon = SIGNAL_ICONS.get(decision["technical_signal"], "⚖️")

    currency = stock_info.get("currency", "")
    current_price = stock_info.get("current_price", "N/A")
    if isinstance(current_price, (int, float)):
        current_price = f"{currency} {current_price:,.2f}"

    lines = [
        "=" * 60,
        f"   MULTI-AGENT STOCK ANALYST — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "=" * 60,
        "",
        f"  Stock        : {ticker}",
        f"  Company      : {stock_info.get('name', ticker)}",
        f"  Sector       : {stock_info.get('sector', 'N/A')}",
        f"  Industry     : {stock_info.get('industry', 'N/A')}",
        f"  Market Cap   : {format_market_cap(stock_info.get('market_cap'))}",
        f"  Current Price: {current_price}",
        f"  52W High     : {stock_info.get('52w_high', 'N/A')}",
        f"  52W Low      : {stock_info.get('52w_low', 'N/A')}",
        f"  P/E Ratio    : {stock_info.get('pe_ratio', 'N/A')}",
        "",
        "─" * 60,
        "  PRICE PERFORMANCE",
        "─" * 60,
    ]

    if price_change:
        lines += [
            f"  Today        : {price_change.get('day_change_pct', 'N/A'):+.2f}%",
            f"  This Week    : {price_change.get('week_change_pct', 'N/A'):+.2f}%",
            f"  This Month   : {price_change.get('month_change_pct', 'N/A'):+.2f}%",
        ]

    lines += [
        "",
        "─" * 60,
        "  TECHNICAL INDICATORS",
        "─" * 60,
        f"  RSI (14)     : {technical_result.get('rsi', 'N/A')}",
        f"  MA20         : {technical_result.get('ma20', 'N/A')}",
        f"  MA50         : {technical_result.get('ma50', 'N/A')}",
    ]

    macd = technical_result.get("macd")
    if macd:
        lines += [
            f"  MACD         : {macd.get('macd', 'N/A')}",
            f"  MACD Signal  : {macd.get('signal', 'N/A')}",
        ]
    lines.append(f"  Volume Trend : {technical_result.get('volume_trend', 'N/A').capitalize()}")

    lines += [
        "",
        "─" * 60,
        "  SENTIMENT ANALYSIS",
        "─" * 60,
        f"  Articles/Posts Analyzed : {sentiment_result.get('analyzed_count', 0)}",
        f"  Sentiment Breakdown     : "
        f"✅ {sentiment_result.get('counts', {}).get('positive', 0)} positive  "
        f"❌ {sentiment_result.get('counts', {}).get('negative', 0)} negative  "
        f"⬜ {sentiment_result.get('counts', {}).get('neutral', 0)} neutral",
        f"  Sentiment Score         : {sentiment_result.get('score', 0):.2f} / 1.00",
        "",
        "─" * 60,
        "  ★  INVESTMENT RECOMMENDATION",
        "─" * 60,
        "",
        f"  Sentiment        : {sent_icon}  {decision['sentiment'].upper()}",
        f"  Technical Signal : {sig_icon}  {decision['technical_signal'].upper()}",
        f"  Recommendation   : {rec_icon}  {rec}",
        f"  Confidence       : {decision['confidence']}%",
        "",
        "  Reason:",
    ]

    # Wrap reason text
    reason = decision.get("reason", "")
    for segment in reason.split(". "):
        if segment.strip():
            lines.append(f"    • {segment.strip()}.")

    lines += [
        "",
        "─" * 60,
        "  ⚠️  DISCLAIMER: This is AI-generated analysis for",
        "     educational purposes only. NOT financial advice.",
        "     Always do your own research before investing.",
        "=" * 60,
    ]

    return "\n".join(lines)
