# TradePulse AI

A Streamlit stock explorer with a searchable list of 49 stocks from India, the US and other markets. You can also enter a Yahoo Finance symbol such as INFY.NS, MSFT or 7203.T.

## Run locally

Use Python 3.12 or 3.13 and a virtual environment. From the project directory on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_app.bat
```

On other systems, activate the environment, install requirements.txt and run `python -m streamlit run streamlit_app.py`.

## Market data

The open page polls Yahoo Finance every minute. The 1D chart uses one-minute bars, 5D uses five-minute bars, and longer ranges use daily bars. Times follow the exchange. Quotes may be delayed and the most recent bar may be from a previous session. Percentage change compares the first and last displayed adjusted closes.

The existing logistic regression model uses the latest daily return and 5-day and 20-day moving averages from six months of adjusted prices, independent of the chart range. Outputs are educational, not financial advice. The model has not been validated for every market.

The Folvra-inspired layout uses original generated artwork, CSS scroll transitions and Plotly. No separate frontend build is required.

## Scroll scene and chart assistant

Scroll down from the top to move the bull, bear, coin and skyline independently. Scroll up to reverse. Click the illustration or Explore to skip straight to the ledger. Browsers without CSS scroll timelines and devices with reduced motion enabled show a still illustration.

Open **Ask TradePulse** below the signal. Try "What was the high and low?", "How much did it change?" or "What is the signal?" Answers use local rules and the selected chart data. No API key is needed. The last three exchanges per ticker and range stay in session memory.

Keep scene.py, assistant_panel.py, both PNG files, style.css, stock_model.pkl and .streamlit/config.toml alongside the app in their original locations. To update an existing checkout, extract the archive into the project root and overwrite matching files. Keep your .git directory and local environment.
