"""
streamlit_app.py — Multi-Agent Stock Market Analyst Dashboard
Run with: streamlit run streamlit_app.py
"""

import sys
import os
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import streamlit as st

sys.path.insert(0, ".")

from agents.data_agent import StockDataAgent
from agents.news_agent import NewsAgent
from agents.cleaning_agent import TextCleaningAgent
from agents.sentiment_agent import SentimentAgent
from agents.technical_agent import TechnicalAnalysisAgent
from agents.decision_agent import DecisionAgent

# ── Page Config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Stock Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
.big-metric { font-size: 2.2rem; font-weight: 700; }
.rec-buy    { color: #00c853; font-size: 2rem; font-weight: 800; }
.rec-sell   { color: #d50000; font-size: 2rem; font-weight: 800; }
.rec-hold   { color: #ffab00; font-size: 2rem; font-weight: 800; }
.agent-card { background: #1e1e2e; border-radius: 10px; padding: 1rem; margin: 0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Configuration")
    ticker = st.text_input(
        "Stock Ticker",
        value="AAPL",
        placeholder="e.g. AAPL, TSLA, RELIANCE.NS",
    ).strip().upper()
    st.markdown("**📅 Historical Period**")
    preset_tab, custom_tab = st.tabs(["Preset", "Custom"])

    with preset_tab:
        period = st.selectbox(
            "Select Period",
            ["5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max"],
            index=3,
            label_visibility="collapsed",
        )

    with custom_tab:
        c1, c2, c3 = st.columns(3)
        custom_days   = c1.number_input("Days",   min_value=0, max_value=365, value=0, step=1)
        custom_months = c2.number_input("Months", min_value=0, max_value=60,  value=6, step=1)
        custom_years  = c3.number_input("Years",  min_value=0, max_value=30,  value=0, step=1)

        # Build yfinance period string from the largest non-zero unit
        if custom_years > 0:
            period = f"{custom_years}y"
        elif custom_months > 0:
            period = f"{custom_months}mo"
        elif custom_days > 0:
            period = f"{custom_days}d"
        else:
            period = "6mo"  # fallback default

        st.caption(f"📌 Period set to: **{period}**")
    analyze_btn = st.button("🔍 Analyze", use_container_width=True, type="primary")

    st.divider()
    st.markdown("**🇺🇸 US Stocks**")
    us_tickers = ["AAPL", "TSLA", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "NFLX"]
    cols = st.columns(2)
    for i, qt in enumerate(us_tickers):
        if cols[i % 2].button(qt, key=f"qt_{qt}", use_container_width=True):
            ticker = qt
            analyze_btn = True

    st.markdown("**🇮🇳 NSE Stocks**")
    nse_tickers = [
        "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS",
        "ICICIBANK.NS", "WIPRO.NS", "NTPC.NS", "ONGC.NS",
        "SBIN.NS", "BAJFINANCE.NS", "ADANIENT.NS", "ITC.NS",
        "HINDUNILVR.NS", "AXISBANK.NS", "KOTAKBANK.NS", "LT.NS",
    ]
    cols = st.columns(2)
    for i, qt in enumerate(nse_tickers):
        if cols[i % 2].button(qt, key=f"qt_{qt}", use_container_width=True):
            ticker = qt
            analyze_btn = True

    st.markdown("**🏦 BSE Stocks**")
    bse_tickers = [
        "RELIANCE.BO", "TCS.BO", "INFY.BO", "HDFCBANK.BO",
        "WIPRO.BO", "NTPC.BO", "SBIN.BO", "ITC.BO",
    ]
    cols = st.columns(2)
    for i, qt in enumerate(bse_tickers):
        if cols[i % 2].button(qt, key=f"qt_{qt}", use_container_width=True):
            ticker = qt
            analyze_btn = True

    st.divider()
    st.caption("⚠️ For educational purposes only. Not financial advice.")

# ── Main Area ──────────────────────────────────────────────────
st.title("📊 Multi-Agent Stock Market Analyst")
st.caption("Powered by AI: 6 specialized agents analyzing sentiment, technicals, and market data")

if not analyze_btn:
    st.info("👈 Enter a ticker symbol and click **Analyze** to start.")
    st.markdown("""
    ### How it works
    | Agent | Role |
    |---|---|
    | 📊 **Data Agent** | Fetches OHLCV data from Yahoo Finance |
    | 📰 **News Agent** | Collects recent news articles & social posts |
    | 🧹 **Cleaning Agent** | Removes noise: URLs, emojis, duplicates |
    | 🧠 **Sentiment Agent** | FinBERT-powered sentiment classification |
    | 📈 **Technical Agent** | RSI, MA, MACD, Volume trend analysis |
    | 🤖 **Decision Agent** | Combines signals → BUY / SELL / HOLD |
    """)
    st.stop()

# ── Run Analysis ───────────────────────────────────────────────
st.divider()
status_placeholder = st.empty()

with st.spinner(f"Analyzing {ticker}..."):

    progress = st.progress(0, text="Starting agents...")

    # Agent 1
    progress.progress(10, text="📊 Fetching stock data...")
    data_agent = StockDataAgent(ticker, period=period)
    stock_data = data_agent.fetch_data()

    if stock_data["status"] == "error":
        st.error(f"❌ Could not fetch data for **{ticker}**: {stock_data['error']}")
        st.stop()

    hist = stock_data["history"]
    stock_info = stock_data["info"]
    price_change = data_agent.get_recent_price_change(hist)

    # Agent 2
    progress.progress(25, text="📰 Fetching news...")
    news_agent = NewsAgent(ticker)
    raw_articles = news_agent.fetch_all()

    # Agent 3
    progress.progress(40, text="🧹 Cleaning text...")
    cleaning_agent = TextCleaningAgent()
    clean_articles = cleaning_agent.clean_articles(raw_articles)

    # Agent 4
    progress.progress(55, text="🧠 Analyzing sentiment...")
    sentiment_agent = SentimentAgent()
    sentiment_result = sentiment_agent.analyze_articles(clean_articles)

    # Agent 5
    progress.progress(75, text="📈 Computing technical indicators...")
    tech_agent = TechnicalAnalysisAgent()
    technical_result = tech_agent.analyze(hist)

    # Agent 6
    progress.progress(90, text="🤖 Generating recommendation...")
    decision_agent = DecisionAgent()
    decision = decision_agent.decide(sentiment_result, technical_result, stock_info, price_change)

    progress.progress(100, text="✅ Analysis complete!")
    progress.empty()

# ── Display Results ────────────────────────────────────────────

# Header: Company Info
st.subheader(f"🏢 {stock_info.get('name', ticker)}  ({ticker})")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Sector", stock_info.get("sector", "N/A"))
col2.metric("Industry", stock_info.get("industry", "N/A"))
col3.metric("P/E Ratio", stock_info.get("pe_ratio", "N/A"))
currency = stock_info.get("currency", "")
col4.metric("Current Price", f"{currency} {stock_info.get('current_price', 'N/A')}")

st.divider()

# ── Recommendation Banner ──────────────────────────────────────
rec = decision["recommendation"]
conf = decision["confidence"]
sentiment_label = decision["sentiment"].upper()
tech_label = decision["technical_signal"].upper()

rec_colors = {"BUY": "#00c853", "SELL": "#d50000", "HOLD": "#ffab00"}
rec_emojis = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}
color = rec_colors.get(rec, "#888")

st.markdown(f"""
<div style="background: linear-gradient(135deg, {color}22, {color}11);
     border-left: 6px solid {color}; border-radius: 12px; padding: 1.5rem 2rem; margin: 1rem 0;">
  <div style="font-size: 1rem; color: #aaa; margin-bottom: 0.3rem;">RECOMMENDATION</div>
  <div style="font-size: 3rem; font-weight: 900; color: {color};">
    {rec_emojis.get(rec, '⬜')} {rec}
  </div>
  <div style="font-size: 1.1rem; color: #ccc; margin-top: 0.5rem;">
    Confidence: <strong>{conf}%</strong> &nbsp;|&nbsp;
    Sentiment: <strong>{sentiment_label}</strong> &nbsp;|&nbsp;
    Technical: <strong>{tech_label}</strong>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Confidence Gauge ───────────────────────────────────────────
fig_gauge = go.Figure(go.Indicator(
    mode="gauge+number",
    value=conf,
    domain={"x": [0, 1], "y": [0, 1]},
    title={"text": "Confidence Score", "font": {"size": 16}},
    gauge={
        "axis": {"range": [0, 100]},
        "bar": {"color": color},
        "steps": [
            {"range": [0, 33], "color": "#3a0000"},
            {"range": [33, 66], "color": "#3a3000"},
            {"range": [66, 100], "color": "#003a00"},
        ],
        "threshold": {"line": {"color": "white", "width": 3}, "thickness": 0.75, "value": conf},
    },
))
fig_gauge.update_layout(height=220, margin=dict(t=40, b=20, l=20, r=20), paper_bgcolor="rgba(0,0,0,0)")

col_g, col_s = st.columns([1, 2])
with col_g:
    st.plotly_chart(fig_gauge, use_container_width=True)
with col_s:
    st.markdown("### 💡 Reasoning")
    for part in decision["reason"].split(". "):
        if part.strip():
            st.markdown(f"• {part.strip()}.")

st.divider()


# ── Price Chart with Moving Averages ───────────────────────────
st.subheader("📈 Price Chart with Moving Averages")

from plotly.subplots import make_subplots

if not hist.empty:
    hist_plot = hist.copy()
    hist_plot["MA20"] = hist_plot["Close"].rolling(20).mean()
    hist_plot["MA50"] = hist_plot["Close"].rolling(50).mean()
    hist_plot["vol_color"] = [
        "#00c853" if c >= o else "#d50000"
        for c, o in zip(hist_plot["Close"], hist_plot["Open"])
    ]

    fig2 = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.75, 0.25],
        subplot_titles=("", "Volume"),
    )

    fig2.add_trace(go.Candlestick(
        x=hist_plot.index,
        open=hist_plot["Open"], high=hist_plot["High"],
        low=hist_plot["Low"],  close=hist_plot["Close"],
        name="OHLC",
        increasing_line_color="#00c853", decreasing_line_color="#d50000",
        increasing_fillcolor="#00c853", decreasing_fillcolor="#d50000",
    ), row=1, col=1)

    fig2.add_trace(go.Scatter(
        x=hist_plot.index, y=hist_plot["MA20"], name="MA 20",
        line=dict(color="#ffab00", width=2),
    ), row=1, col=1)

    fig2.add_trace(go.Scatter(
        x=hist_plot.index, y=hist_plot["MA50"], name="MA 50",
        line=dict(color="#40c4ff", width=2, dash="dash"),
    ), row=1, col=1)

    fig2.add_trace(go.Bar(
        x=hist_plot.index, y=hist_plot["Volume"],
        name="Volume",
        marker_color=hist_plot["vol_color"],
        opacity=0.7,
        showlegend=False,
    ), row=2, col=1)

    fig2.update_layout(
        height=550,
        paper_bgcolor="#0e1117",
        plot_bgcolor="#161b22",
        font=dict(color="#e0e0e0", size=12),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="right", x=1,
            bgcolor="rgba(0,0,0,0.4)", bordercolor="#444", borderwidth=1,
        ),
        margin=dict(t=30, b=10, l=10, r=10),
        hovermode="x unified",
        xaxis=dict(
            rangeslider=dict(
                visible=True,
                bgcolor="#1e1e2e",
                bordercolor="#444",
                borderwidth=1,
                thickness=0.06,
            ),
            rangeselector=dict(
                buttons=[
                    dict(count=7,  label="1W", step="day",   stepmode="backward"),
                    dict(count=1,  label="1M", step="month", stepmode="backward"),
                    dict(count=3,  label="3M", step="month", stepmode="backward"),
                    dict(count=6,  label="6M", step="month", stepmode="backward"),
                    dict(count=1,  label="1Y", step="year",  stepmode="backward"),
                    dict(step="all", label="All"),
                ],
                bgcolor="#1e1e2e", activecolor="#2979ff",
                font=dict(color="white"),
            ),
        ),
    )
    fig2.update_xaxes(showgrid=True, gridcolor="#2a2a3a", gridwidth=0.5)
    fig2.update_yaxes(showgrid=True, gridcolor="#2a2a3a", gridwidth=0.5, tickformat=".2f")

    st.plotly_chart(fig2, use_container_width=True)

st.divider()



# ── Technical Indicators & Sentiment side-by-side ──────────────
col_tech, col_sent = st.columns(2)

with col_tech:
    st.subheader("⚙️ Technical Indicators")
    rsi = technical_result.get("rsi", 50) or 50
    rsi_color = "#00c853" if rsi < 40 else ("#d50000" if rsi > 65 else "#ffab00")

    metrics = {
        "RSI (14)": f"{rsi}",
        "MA20": f"{technical_result.get('ma20', 'N/A')}",
        "MA50": f"{technical_result.get('ma50', 'N/A')}",
        "MACD": f"{technical_result.get('macd', {}).get('macd', 'N/A')}",
        "Volume Trend": technical_result.get("volume_trend", "N/A").capitalize(),
        "Signal": technical_result.get("signal", "neutral").upper(),
    }
    for k, v in metrics.items():
        c1, c2 = st.columns([2, 3])
        c1.caption(k)
        c2.markdown(f"**{v}**")

    # RSI bar
    st.markdown("**RSI Gauge**")
    fig_rsi = go.Figure(go.Bar(
        x=[rsi], orientation="h",
        marker_color=rsi_color,
        text=[f"{rsi}"], textposition="inside",
    ))
    fig_rsi.add_vline(x=30, line_dash="dash", line_color="green", annotation_text="Oversold")
    fig_rsi.add_vline(x=70, line_dash="dash", line_color="red", annotation_text="Overbought")
    fig_rsi.update_layout(
        height=100, xaxis=dict(range=[0, 100]),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0.1)",
        margin=dict(t=10, b=10, l=10, r=10), showlegend=False, yaxis=dict(visible=False),
    )
    st.plotly_chart(fig_rsi, use_container_width=True)

with col_sent:
    st.subheader("🧠 Sentiment Analysis")
    counts = sentiment_result.get("counts", {})
    pos = counts.get("positive", 0)
    neg = counts.get("negative", 0)
    neu = counts.get("neutral", 0)
    total = sentiment_result.get("analyzed_count", 0)

    st.metric("Articles Analyzed", total)
    st.metric("Overall Sentiment", sentiment_result.get("overall", "neutral").upper(),
              delta=f"score: {sentiment_result.get('score', 0.5):.2f}")

    if total > 0:
        fig_pie = go.Figure(go.Pie(
            labels=["Positive", "Negative", "Neutral"],
            values=[pos, neg, neu],
            marker_colors=["#00c853", "#d50000", "#888"],
            hole=0.45,
        ))
        fig_pie.update_layout(
            height=220, paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"), margin=dict(t=10, b=10, l=10, r=10),
            legend=dict(orientation="h"),
        )
        st.plotly_chart(fig_pie, use_container_width=True)

st.divider()

# ── News Feed ──────────────────────────────────────────────────
st.subheader("📰 Analyzed News & Posts")
details = sentiment_result.get("details", [])
if details:
    sent_colors = {"positive": "🟢", "negative": "🔴", "neutral": "⬜"}
    for item in details:
        icon = sent_colors.get(item["sentiment"], "⬜")
        with st.expander(f"{icon} [{item['sentiment'].upper()}] — {item['text'][:80]}..."):
            st.write(item["text"])
            st.caption(f"Source: {item.get('source', 'N/A')} | Score: {item.get('score', 'N/A'):.3f}")
else:
    st.info("No news articles were available for sentiment analysis.")

st.divider()
st.caption("Multi-Agent Stock Market Analyst · Built with Python, yfinance, FinBERT, Streamlit")
