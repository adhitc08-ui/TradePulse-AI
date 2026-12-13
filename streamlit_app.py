import base64
from html import escape
from pathlib import Path
import pickle
import re

import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="TradePulse AI", page_icon="📈", layout="wide")


@st.cache_data
def cover():
    return base64.b64encode((ROOT / "market.png").read_bytes()).decode("ascii")


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def add_features(df):
    df = df.copy()
    df["MA_5"] = df["Close"].rolling(5).mean()
    df["MA_20"] = df["Close"].rolling(20).mean()
    df["Daily_Return"] = df["Close"].pct_change()
    return df.dropna()



STOCKS = {
    "India": {
        "RELIANCE.NS": "Reliance Industries", "TCS.NS": "Tata Consultancy Services",
        "HDFCBANK.NS": "HDFC Bank", "INFY.NS": "Infosys", "ICICIBANK.NS": "ICICI Bank",
        "BHARTIARTL.NS": "Bharti Airtel", "SBIN.NS": "State Bank of India",
        "ITC.NS": "ITC", "LT.NS": "Larsen & Toubro", "WIPRO.NS": "Wipro",
        "HINDUNILVR.NS": "Hindustan Unilever", "AXISBANK.NS": "Axis Bank",
        "MARUTI.NS": "Maruti Suzuki", "TATASTEEL.NS": "Tata Steel",
        "SUNPHARMA.NS": "Sun Pharma", "BAJFINANCE.NS": "Bajaj Finance",
        "M&M.NS": "Mahindra & Mahindra", "HCLTECH.NS": "HCL Technologies",
        "ADANIENT.NS": "Adani Enterprises", "ETERNAL.NS": "Eternal",
    },
    "US": {
        "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA", "AMZN": "Amazon",
        "GOOGL": "Alphabet", "META": "Meta", "TSLA": "Tesla", "NFLX": "Netflix",
        "AMD": "AMD", "BRK-B": "Berkshire Hathaway", "JPM": "JPMorgan Chase",
        "AVGO": "Broadcom", "PLTR": "Palantir", "WMT": "Walmart", "DIS": "Disney",
    },
    "Global": {
        "7203.T": "Toyota", "6758.T": "Sony", "005930.KS": "Samsung Electronics",
        "2330.TW": "TSMC", "0700.HK": "Tencent", "9988.HK": "Alibaba",
        "ASML.AS": "ASML", "SAP.DE": "SAP", "MC.PA": "LVMH", "NESN.SW": "Nestlé",
        "HSBA.L": "HSBC", "SHEL.L": "Shell", "SHOP.TO": "Shopify", "BHP.AX": "BHP",
    },
}
RANGES = {"1D": ("1d", "1m"), "5D": ("5d", "5m"), "1M": ("1mo", "1d"),
          "6M": ("6mo", "1d"), "1Y": ("1y", "1d")}


@st.cache_data(ttl=55, max_entries=128, show_spinner=False)
def quotes(symbol, period, interval):
    stock = yf.Ticker(symbol)
    data = stock.history(period=period, interval=interval, timeout=10, auto_adjust=True)
    if data.empty:
        raise ValueError("Missing prices")
    return data.dropna(subset=["Close"]), stock.history_metadata.get("currency", "")


@st.cache_resource
def load_model():
    with (ROOT / "stock_model.pkl").open("rb") as f:
        return pickle.load(f)


def show_signal(daily):
    df = add_features(daily)
    if len(daily) < 25 or df.empty:
        st.info("The model needs at least 25 trading days.")
        return
    features = df[["MA_5", "MA_20", "Daily_Return"]].iloc[-1:]
    prediction = load_model().predict(features)[0]
    signal = {1: "Buy", -1: "Sell"}.get(prediction, "Hold")
    html(f"""<div class="summary">
    <div class="{signal}"><small>Daily signal</small>{signal}</div>
    <div><small>5-day average</small>{df.MA_5.iloc[-1]:,.2f}</div>
    <div><small>20-day average</small>{df.MA_20.iloc[-1]:,.2f}</div>
    </div>""")


def chart(data, symbol, span):
    close = data.Close
    rising = close.iloc[-1] >= close.iloc[0]
    color = "#185f46" if rising else "#a13924"
    fill = "rgba(24,95,70,.10)" if rising else "rgba(161,57,36,.10)"
    change = (close.iloc[-1] / close.iloc[0] - 1) * 100 if close.iloc[0] else None
    movement = f"{change:+.2f}%" if change is not None else "—"
    intraday = span in ("1D", "5D")
    dates = data.index.tz_localize(None)
    fig = px.line(x=dates, y=close.to_numpy())
    fig.update_traces(line_color=color, line_width=2.3, fill="tozeroy",
                      fillcolor=fill,
                      hovertemplate=("%{x|%d %b %H:%M}" if intraday else "%{x|%d %b %Y}") + " · %{y:,.2f}<extra></extra>")
    margin = (close.max() - close.min()) * .12 or 1
    fig.update_layout(
        title=dict(text=f"{span}   {movement}", font_color=color, x=0),
        template="none", height=350, margin=dict(l=64, r=28, t=46, b=44),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Georgia", color="#412e20"), hovermode="x unified",
        xaxis=dict(title=None, showgrid=False, nticks=6, tickformat="%H:%M" if span=="1D" else "%d %b"),
        yaxis=dict(title=None, gridcolor="#39231425", zeroline=False,
                   range=[close.min()-margin, close.max()+margin]),
        uirevision=symbol+span,
    )
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


@st.fragment(run_every="60s")
def market():
    region = st.radio("Exchange group", list(STOCKS), horizontal=True, label_visibility="collapsed")
    names = STOCKS[region]
    labels = {f"{name}  ·  {code}": code for code, name in names.items()}
    selected = st.selectbox("Search for a company or enter a Yahoo ticker", list(labels),
                            accept_new_options=True, key="ticker_"+region)
    symbol = labels.get(selected, selected or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9&.\-^=]{1,25}", symbol):
        st.info("Enter one ticker, such as INFY.NS or AAPL.")
        return
    span = st.radio("Chart range", list(RANGES), horizontal=True, label_visibility="collapsed")
    try:
        prices, currency = quotes(symbol, *RANGES[span])
        if prices.empty:
            raise ValueError
    except Exception:
        st.warning("No prices available. Check the ticker, choose a longer range or retry shortly.")
        return
    stamp = prices.index[-1].strftime("%d %b %Y · %H:%M %Z" if span in ("1D","5D") else "%d %b %Y")
    html(f"""<div class="quote"><div><small>{escape(symbol)}</small>
    <strong>{prices.Close.iloc[-1]:,.2f} <i>{escape(currency or "")}</i></strong></div>
    <small>Last bar<br>{stamp}</small></div>""")
    chart(prices, symbol, span)
    try:
        daily, _ = quotes(symbol, *RANGES["6M"])
    except Exception:
        st.info("Daily prices are unavailable for the signal.")
        return
    show_signal(daily)


html("<style>" + (ROOT / "style.css").read_text(encoding="utf-8") + "</style>")
html(f"""
<div id="top"></div>
<nav class="mast">
  <a class="brand" href="#top" target="_self">tradepulse<span> ai</span></a>
  <a href="#analyze" target="_self">Markets</a>
  <a href="#method" target="_self">Method</a>
  <a class="jump" href="#analyze" target="_self">Explore ↘</a>
</nav>
<div class="cover">
  <div class="title"><em>The</em><h1>TradePulse</h1></div>
  <a href="#analyze" target="_self" class="scene" aria-label="Explore market charts">
    <img alt="An engraved bull and bear facing a gold coin above New York"
         src="data:image/png;base64,{cover()}">
  </a>
</div>
<div class="folio"><small>01 / Market edition</small><a href="#analyze" target="_self">Follow the markets ↓</a></div>
<div id="analyze"><em>Market ledger</em><small>Yahoo Finance · Refreshes every minute<br>Quotes may be delayed</small></div>
""")
market()
html("""
<section id="method">
  <small>02 / How it works</small>
  <p>The daily signal uses five-day and twenty-day moving averages and the latest daily return. Changing the chart range leaves the signal unchanged.</p>
  <div>Prices are adjusted for corporate actions. Percentage change starts at the first displayed bar. For education only. This is not financial advice.</div>
  <a href="#top" target="_self">Back to top ↑</a>
</section>
""")
