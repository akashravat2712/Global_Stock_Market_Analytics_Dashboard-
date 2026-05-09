import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import yfinance as yf
import requests

FINNHUB_API_KEY = "d7jd57hr01qp3g1so0tgd7jd57hr01qp3g1so0u0"

st.set_page_config(page_title="Global Stock Search", page_icon="🌍", layout="wide")
st.title("Global Stock Dashboard")

# search function
def search_stock_by_name(query):
    if not query:
        return []

    try:
        url = f"https://finnhub.io/api/v1/search?q={query}&token={FINNHUB_API_KEY}"
        response = requests.get(url)
        data = response.json()
        return data.get("result", [])
    except Exception as e:
        st.error(f"Search Error : {e}")
        return []

# Sidebar
st.sidebar.header("Search Stock")
search_input = st.sidebar.text_input(
    label="Write Company Name (e.g. Apple)",
    placeholder="Start Typing....."
)

selected_symbol = None
selected_name = None

if search_input:
    with st.sidebar:
        results = search_stock_by_name(search_input)

        if results:
            options = {
                f"{res['description']} ({res['symbol']})": res['symbol']
                for res in results if res['type'] != ''
            }

            if options:
                choice = st.selectbox(
                    "Select The Correct Company",
                    list(options.keys())
                )
                selected_symbol = options[choice]
                selected_name = choice.split(" (")[0]
            else:
                st.warning("No valid data found for this name")
        else:
            st.warning("No result found")

# Main Section
if selected_symbol:
    st.header(f"Analyzing {selected_name}")

    period = st.selectbox(
        "Select Timeframe",
        ["1d", "5d", "1mo", "6mo", "1y", "5y", "max"],
        index=2
    )

    with st.spinner(f"Fetching data for {selected_symbol}"):
        try:
            stock = yf.Ticker(selected_symbol)
            df = stock.history(period=period)

            if not df.empty:
                # Live quote
                quote_url = f"https://finnhub.io/api/v1/quote?symbol={selected_symbol}&token={FINNHUB_API_KEY}"
                quote_data = requests.get(quote_url).json()

                m1, m2, m3 = st.columns(3)

                if 'c' in quote_data and quote_data['c'] != 0:
                    m1.metric("Current Price", f"${quote_data['c']:.2f}")
                    m2.metric("High of Day", f"${quote_data['h']:.2f}")
                    m3.metric("Low of Day", f"${quote_data['l']:.2f}")
                else:
                    m1.metric("Last Close", f"${df['Close'].iloc[-1]:.2f}")

                # Candlestick chart
                fig = go.Figure()

                fig.add_trace(go.Candlestick(
                    x=df.index,
                    open=df["Open"],
                    high=df["High"],
                    low=df["Low"],
                    close=df["Close"],
                    name="Price"
                ))

                fig.update_layout(
                    title=f"{selected_name} ({selected_symbol}) - {period.upper()} Chart",
                    xaxis_title="Date",
                    yaxis_title="Price",
                    template="plotly_dark",
                    height=600
                )

                st.plotly_chart(fig, use_container_width=True)

                # Data table
                with st.expander("View Historical Data"):
                    st.dataframe(
                        df.sort_index(ascending=False),
                        use_container_width=True
                    )

            else:
                st.warning("No historical data found")

        except Exception as e:
            st.error(f"Error fetching stock data: {e}")
else:
    st.info("Use Sidebar to Search Stock")