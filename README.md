# 📊 Multi-Agent Stock Market Analyst

An AI-powered stock analysis system using a **multi-agent architecture** to analyze any stock ticker and generate BUY / SELL / HOLD recommendations with confidence scores.

---

## 🏗️ Architecture — 6 Specialized Agents

```
User Input (ticker)
      │
      ▼
┌─────────────────┐
│  Data Agent     │ ← yfinance: OHLCV + company info
└────────┬────────┘
         │
┌────────▼────────┐
│  News Agent     │ ← Yahoo Finance News + X API (optional)
└────────┬────────┘
         │
┌────────▼────────┐
│ Cleaning Agent  │ ← Remove URLs, hashtags, emojis, duplicates
└────────┬────────┘
         │
┌────────▼────────┐
│ Sentiment Agent │ ← FinBERT (HuggingFace) → Positive/Negative/Neutral
└────────┬────────┘
         │
┌────────▼────────┐
│ Technical Agent │ ← RSI, MA20/50, MACD, Volume Trend → Bullish/Bearish/Neutral
└────────┬────────┘
         │
┌────────▼────────┐
│ Decision Agent  │ ← Combines signals → BUY/SELL/HOLD + Confidence %
└────────┬────────┘
         │
    Final Report
```

---

## 📁 Folder Structure

```
multi_agent_stock_analyst/
├── agents/
│   ├── __init__.py
│   ├── data_agent.py          # Stock data fetching (yfinance)
│   ├── news_agent.py          # News + Twitter/X scraping
│   ├── cleaning_agent.py      # Text cleaning & deduplication
│   ├── sentiment_agent.py     # FinBERT sentiment analysis
│   ├── technical_agent.py     # RSI, MACD, MA, Volume
│   └── decision_agent.py      # Final recommendation logic
├── utils/
│   ├── __init__.py
│   └── report_generator.py    # Structured report formatter
├── data/                      # Saved analysis reports
├── main.py                    # CLI entry point
├── streamlit_app.py           # Interactive dashboard
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run CLI

```bash
# Interactive (prompts for ticker)
python main.py

# With arguments
python main.py --ticker AAPL
python main.py --ticker RELIANCE.NS --period 3mo
python main.py --ticker TSLA --period 1y
```

### 3. Run Streamlit Dashboard

```bash
streamlit run streamlit_app.py
```

Open `http://localhost:8501` in your browser.

---

## 🔧 Configuration

### Twitter/X API (Optional)

To enable real-time tweet fetching, set your bearer token:

```bash
export TWITTER_BEARER_TOKEN="your_token_here"
```

Without this, the system gracefully falls back to Yahoo Finance news only.

---

## 📊 Example Output

```
============================================================
   MULTI-AGENT STOCK ANALYST — 2025-06-15 14:32
============================================================

  Stock        : AAPL
  Company      : Apple Inc.
  Sector       : Technology
  Industry     : Consumer Electronics
  Market Cap   : $3.12T
  Current Price: USD 213.45
  52W High     : 237.23
  52W Low      : 164.08
  P/E Ratio    : 34.2

────────────────────────────────────────────────────────────
  PRICE PERFORMANCE
────────────────────────────────────────────────────────────
  Today        : +1.23%
  This Week    : +3.45%
  This Month   : -2.10%

────────────────────────────────────────────────────────────
  TECHNICAL INDICATORS
────────────────────────────────────────────────────────────
  RSI (14)     : 58.3
  MA20         : 210.45
  MA50         : 205.12
  MACD         : 1.234
  MACD Signal  : 0.987
  Volume Trend : Increasing

────────────────────────────────────────────────────────────
  SENTIMENT ANALYSIS
────────────────────────────────────────────────────────────
  Articles/Posts Analyzed : 12
  Sentiment Breakdown     : ✅ 8 positive  ❌ 2 negative  ⬜ 2 neutral
  Sentiment Score         : 0.71 / 1.00

────────────────────────────────────────────────────────────
  ★  INVESTMENT RECOMMENDATION
────────────────────────────────────────────────────────────

  Sentiment        : 📈  POSITIVE
  Technical Signal : 🐂  BULLISH
  Recommendation   : 🟢  BUY
  Confidence       : 87%

  Reason:
    • News sentiment is positive (analyzed 12 articles, score: 0.71).
    • Technical signal is bullish (3 bullish vs 1 bearish signals).
    • Indicators: Price above MA20 & MA50 | MACD bullish | RSI=58.3 (neutral zone).
    • Price context: +1.23% today, -2.10% this month.

────────────────────────────────────────────────────────────
  ⚠️  DISCLAIMER: AI-generated analysis for educational
     purposes only. NOT financial advice.
============================================================
```

---

## 🧠 Decision Logic

| Sentiment | Technical Signal | Recommendation | Base Confidence |
|-----------|-----------------|----------------|-----------------|
| Positive  | Bullish         | **BUY**        | 85%             |
| Positive  | Neutral         | **BUY**        | 60%             |
| Positive  | Bearish         | **HOLD**       | 45%             |
| Neutral   | Bullish         | **BUY**        | 55%             |
| Neutral   | Neutral         | **HOLD**       | 50%             |
| Neutral   | Bearish         | **SELL**       | 55%             |
| Negative  | Bullish         | **HOLD**       | 45%             |
| Negative  | Neutral         | **SELL**       | 60%             |
| Negative  | Bearish         | **SELL**       | 85%             |

Confidence is further adjusted by:
- Sentiment signal strength
- Number of aligned vs opposing technical signals
- News data richness (article count)

---

## 📦 Tech Stack

| Component | Library |
|-----------|---------|
| Stock Data | `yfinance` |
| Data Manipulation | `pandas`, `numpy` |
| Sentiment Model | `transformers` (FinBERT) |
| HTTP Requests | `requests` |
| Dashboard | `streamlit`, `plotly` |

---

## ⚠️ Disclaimer

This tool is for **educational purposes only**. It does not constitute financial advice. Always conduct your own research and consult a financial professional before making investment decisions.
