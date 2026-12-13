"""Short, local answers based only on the selected chart and daily model."""
import re

import streamlit as st


def answer(question, symbol, span, prices, currency, signal, features):
    words = set(re.findall(r"[a-z0-9]+", question.lower()))
    close = prices.Close
    unit = currency or ""
    latest = close.iloc[-1]
    stamp = prices.index[-1].strftime("%d %b %Y, %H:%M %Z" if span in ("1D", "5D") else "%d %b %Y")
    if words & {"signal", "buy", "sell", "hold", "prediction", "predict", "model", "why"}:
        if not signal:
            return "There isn't enough daily history for a signal."
        return (f"The model says {signal} for {symbol}. It uses the 5-day average "
                f"({features.MA_5:,.2f}), 20-day average ({features.MA_20:,.2f}) "
                f"and daily return ({features.Daily_Return:+.2%}). This is a model output, not advice.")
    if words & {"average", "averages", "ma", "sma", "ma5", "ma20"}:
        if features is None:
            return "Daily averages are unavailable."
        return (f"5-day average {features.MA_5:,.2f} {unit} · 20-day average "
                f"{features.MA_20:,.2f} {unit}. The shorter average reacts faster to recent prices.")
    if words & {"high", "low", "range", "highest", "lowest"}:
        return f"Over {span}, {symbol} traded between {prices.Low.min():,.2f} and {prices.High.max():,.2f} {unit}."
    if words & {"change", "changed", "performance", "return", "trend", "up", "down", "gain", "loss"}:
        if len(close) < 2 or not close.iloc[0]:
            return "I need at least two comparable prices to calculate a change."
        return (f"{symbol} moved {latest/close.iloc[0]-1:+.2%} over {span}, from "
                f"{close.iloc[0]:,.2f} to {latest:,.2f} {unit}, using the chart's first and last closes.")
    if words & {"price", "last", "quote", "stock", "close", "current", "now", "today", "latest"}:
        return f"{symbol} closed its latest displayed bar at {latest:,.2f} {unit} on {stamp}. Quotes may be delayed."
    return "I can explain this stock’s latest price, change, high and low, averages or daily signal. Switch stocks in the ledger to ask about another one."


def chat(symbol, span, prices, currency, signal, features):
    with st.popover("Ask TradePulse  ✦"):
        st.markdown(f"**{symbol} · {span}**")
        st.caption("Local chart assistant · Ask about price, change, range, averages or the model signal.")
        history = st.session_state.setdefault("chart_chats", {}).setdefault((symbol, span), [])
        log = st.container()
        with st.form("ask_"+symbol+span, clear_on_submit=True, border=False):
            question = st.text_input("Question", placeholder="How much did it change?", max_chars=200)
            sent = st.form_submit_button("Ask")
        if sent and question.strip():
            history.append((question.strip(), answer(question, symbol, span, prices, currency, signal, features)))
            del history[:-3]
        with log:
            for prompt, reply in history:
                st.text("You · " + prompt)
                st.write(reply)
