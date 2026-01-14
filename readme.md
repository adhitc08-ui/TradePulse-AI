# 📈 TradePulse AI

**TradePulse AI** is a machine learning–powered stock recommendation web application that provides **Buy / Sell / Hold** signals using live market data and technical indicators.

The project is built as an end-to-end ML application with a clean fintech-style UI using **Streamlit**.

---

## 🚀 Features

- 📊 Live stock data fetched from Yahoo Finance  
- 🤖 Machine Learning–based Buy / Sell / Hold predictions  
- 📉 Interactive stock price charts (last 6 months)  
- 🎯 Technical indicators (MA_5, MA_20, Daily Return)  
- 💻 Clean, responsive fintech-style UI  

---

## 🧠 How It Works

1. User enters a stock ticker (e.g. `AAPL`, `TSLA`, `RELIANCE.NS`)
2. Live market data is fetched using **yfinance**
3. Technical indicators are computed:
   - 5-day Moving Average
   - 20-day Moving Average
   - Daily Returns
4. A trained ML classification model predicts:
   - **BUY**
   - **SELL**
   - **HOLD**
5. Results and price trends are displayed interactively

---

## 🛠 Tech Stack

- **Python**
- **Scikit-learn**
- **Pandas & NumPy**
- **Streamlit**
- **Plotly**
- **Yahoo Finance API**

---

## ▶️ Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/adhitc08-ui/TradePulse-AI.git
cd TradePulse-AI
