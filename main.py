import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.express as px
from stocknews import StockNews
from alpha_vantage.fundamentaldata import FundamentalData

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Stock Dashboard", layout="wide")

# ---------------- STYLE ----------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #112233;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("📈 Stock Market Dashboard")

# ---------------- SIDEBAR ----------------
st.sidebar.header("Stock Input")

ticker = st.sidebar.text_input("Enter Ticker (Example: AAPL, TSLA, RELIANCE.NS)")
start_d = st.sidebar.date_input("Start Date")
end_d = st.sidebar.date_input("End Date")

# ---------------- MAIN ----------------

if ticker:

    with st.spinner("Fetching stock data..."):
        data = yf.download(ticker, start=start_d, end=end_d)

    if not data.empty:

        # -------- FIX MultiIndex Columns --------
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        # -------- Select Price Column Safely --------
        if "Adj Close" in data.columns:
            price_column = "Adj Close"
        elif "Close" in data.columns:
            price_column = "Close"
        else:
            st.error("Price data not available.")
            st.stop()

        # -------- PRICE CHART --------
        fig = px.line(
            data,
            x=data.index,
            y=price_column,
            title=f"{ticker} Price Chart"
        )
        st.plotly_chart(fig, use_container_width=True)

        # -------- TABS --------
        pricing_tab, fundamental_tab, news_tab = st.tabs(
            ["Pricing Data", "Fundamental Data", "Top 10 News"]
        )

        # ================= PRICING TAB =================
        with pricing_tab:
            st.header("Price Analysis")

            data2 = data.copy()
            data2["% Change"] = data2[price_column] / data2[price_column].shift(1)
            data2.dropna(inplace=True)

            annual_return = data2["% Change"].mean() * 365 * 100
            stddev = np.std(data2["% Change"]) * np.sqrt(365)

            st.write(data2)
            st.write(f"📊 Annual Return: {annual_return:.2f}%")
            st.write(f"📉 Risk (Std Dev): {stddev*100:.2f}%")

        # ================= FUNDAMENTAL TAB =================
        with fundamental_tab:
            st.header("Fundamental Data")

            try:
                key = "9LXZNCXJ3QXQAKR1"
                fd = FundamentalData(key, output_format="pandas")

                st.subheader("Balance Sheet")
                balance_sheet = fd.get_balance_sheet_annual(ticker)[0]
                bs = balance_sheet.T[2:]
                bs.columns = list(balance_sheet.T.iloc[0])
                st.write(bs)

                st.subheader("Income Statement")
                income_statement = fd.get_income_statement_annual(ticker)[0]
                is1 = income_statement.T[2:]
                is1.columns = list(income_statement.T.iloc[0])
                st.write(is1)

                st.subheader("Cash Flow Statement")
                cash_f = fd.get_cash_flow_annual(ticker)[0]
                cf = cash_f.T[2:]
                cf.columns = list(cash_f.T.iloc[0])
                st.write(cf)

            except Exception:
                st.warning("Fundamental data unavailable or API limit reached.")

        # ================= NEWS TAB =================
        with news_tab:
            st.header(f"Latest News on {ticker}")

            try:
                sn = StockNews(ticker, save_news=False)
                df_news = sn.read_rss()

                for i in range(min(10, len(df_news))):
                    st.subheader(f"News {i+1}")
                    st.write("🕒 Published:", df_news["published"][i])
                    st.write("📰 Title:", df_news["title"][i])
                    st.write("📄 Summary:", df_news["summary"][i])
                    st.write("🙂 Title Sentiment:", df_news["sentiment_title"][i])
                    st.write("🧠 News Sentiment:", df_news["sentiment_summary"][i])
                    st.markdown("---")

            except Exception:
                st.warning("News data unavailable.")

    else:
        st.error("No data found. Please check ticker symbol or date range.")

else:
    st.info("Please enter a ticker symbol in the sidebar.")