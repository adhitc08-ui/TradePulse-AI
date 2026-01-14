import streamlit as st
import pickle
import yfinance as yf
import pandas as pd
import plotly.express as px

# ================== PAGE CONFIG (ONLY ONCE) ==================
st.set_page_config(
    page_title="TradePulse AI",
    page_icon="📈",
    layout="centered"
)

# ================== CUSTOM CSS (FORCED) ==================
st.markdown("""
<style>

/* App background */
.stApp {
    background: linear-gradient(180deg, #0B1220 0%, #020617 100%);
    color: #E5E7EB;
}

/* Main container */
.block-container {
    max-width: 900px;
    padding-top: 3rem;
}

/* Headings */
h1 {
    font-size: 3rem;
    font-weight: 700;
    letter-spacing: -1px;
    text-align: center;
}

h2, h3 {
    color: #CBD5E1;
}

/* Input */
input {
    background-color: #020617 !important;
    border: 1px solid #1E293B !important;
    border-radius: 12px !important;
    color: white !important;
}

/* Button */
div.stButton > button {
    background: linear-gradient(90deg, #22C55E, #16A34A);
    color: black;
    border-radius: 14px;
    font-size: 16px;
    padding: 10px 24px;
    font-weight: 600;
    border: none;
}

/* Metric cards */
[data-testid="metric-container"] {
    background-color: #0F172A;
    border-radius: 14px;
    padding: 15px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.35);
}

/* Success / Error boxes */
.stAlert-success {
    background: #052E16;
    border-radius: 14px;
}
.stAlert-error {
    background: #3F1D1D;
    border-radius: 14px;
}

/* Plotly */
.js-plotly-plot {
    border-radius: 16px;
    background-color: #020617;
    padding: 10px;
}

/* Hide footer */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)

# ================== HEADER ==================
st.markdown("""
<h1>📈 TradePulse AI</h1>
<p style="text-align:center; color:#94A3B8; font-size:18px;">
Smart Buy • Sell • Hold signals powered by Machine Learning
</p>
""", unsafe_allow_html=True)

st.markdown("---")

# ================== LOAD MODEL ==================
with open("stock_model.pkl", "rb") as f:
    model = pickle.load(f)

# ================== FUNCTIONS ==================
def add_features(df):
    df = df.copy()
    df["MA_5"] = df["Close"].rolling(5).mean()
    df["MA_20"] = df["Close"].rolling(20).mean()
    df["Daily_Return"] = df["Close"].pct_change()
    return df.dropna()

def decode_prediction(pred):
    if pred == 1:
        return "BUY 📈"
    elif pred == -1:
        return "SELL 📉"
    else:
        return "HOLD ⏸️"

# ================== INPUT ==================
st.markdown("### 🔍 Analyze a Stock")

ticker = st.text_input(
    "Stock Ticker",
    placeholder="AAPL, TSLA, RELIANCE.NS"
).upper().strip()

# ================== ACTION ==================
if st.button("Get Recommendation"):
    if ticker == "":
        st.warning("Please enter a stock ticker.")
    else:
        with st.spinner("Fetching live data..."):
            df = yf.download(ticker, period="6mo", interval="1d")

            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            if df.empty or len(df) < 25:
                st.error("Invalid ticker or insufficient data.")
            else:
                df = add_features(df)
                X = df[["MA_5", "MA_20", "Daily_Return"]].iloc[-1:]
                pred = model.predict(X)[0]

                action = decode_prediction(pred)
                price = float(df["Close"].iloc[-1])

                col1, col2, col3 = st.columns(3)
                col1.metric("Ticker", ticker)
                col2.metric("Price", f"{price:.2f}")
                col3.metric("Signal", action)

                st.subheader("📉 Price Trend (Last 6 Months)")
                fig = px.line(
                    df,
                    x=df.index,
                    y="Close",
                    title=f"{ticker} Stock Price"
                )
                st.plotly_chart(fig, use_container_width=True)

                st.markdown("""
                <hr style="border:1px solid #1E293B">
                <p style="text-align:center; color:#64748B; font-size:13px;">
                ⚠️ This app is for educational purposes only. Not financial advice.
                </p>
                """, unsafe_allow_html=True)
