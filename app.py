"""
Stock Analysis Dashboard with Paper Trading Simulator
Educational tool for learning technical analysis and trading strategies
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from data_fetcher import StockDataFetcher
from indicators import TechnicalIndicators
from signals import TradingSignals, SignalType
from backtester import Backtester
from paper_trader import PaperTradingPortfolio


# Page configuration
st.set_page_config(
    page_title="Stock Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .big-font {
        font-size: 24px !important;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 15px;
        margin: 20px 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 15px;
        margin: 20px 0;
    }
    .danger-box {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        padding: 15px;
        margin: 20px 0;
    }
</style>
""", unsafe_allow_html=True)


def show_disclaimer():
    """Display important disclaimers"""
    st.markdown("""
    <div class="warning-box">
        <h3>⚠️ IMPORTANT DISCLAIMER</h3>
        <p><strong>This is an educational tool for learning technical analysis - NOT financial advice.</strong></p>
        <ul>
            <li>📚 This dashboard is for educational purposes only</li>
            <li>🚫 Not financial, investment, or trading advice</li>
            <li>📉 Past performance does NOT predict future results</li>
            <li>💰 All paper trading uses virtual money - no real trades are executed</li>
            <li>⚖️ Always consult a licensed financial advisor before making investment decisions</li>
            <li>🎲 Trading stocks involves substantial risk of loss</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


def create_price_chart(df, ticker):
    """Create interactive price chart with indicators"""
    fig = make_subplots(
        rows=4, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=(f'{ticker} Price & Moving Averages', 'MACD', 'RSI', 'Volume'),
        row_heights=[0.4, 0.2, 0.2, 0.2]
    )

    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Price'
        ),
        row=1, col=1
    )

    # Moving averages
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MA_50'], name='MA 50', line=dict(color='orange', width=1)),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MA_200'], name='MA 200', line=dict(color='red', width=1)),
        row=1, col=1
    )

    # MACD
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MACD'], name='MACD', line=dict(color='blue', width=1)),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MACD_Signal'], name='Signal', line=dict(color='red', width=1)),
        row=2, col=1
    )
    fig.add_trace(
        go.Bar(x=df.index, y=df['MACD_Histogram'], name='Histogram', marker_color='gray'),
        row=2, col=1
    )

    # RSI
    fig.add_trace(
        go.Scatter(x=df.index, y=df['RSI'], name='RSI', line=dict(color='purple', width=2)),
        row=3, col=1
    )
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1, annotation_text="Overbought")
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1, annotation_text="Oversold")

    # Volume
    colors = ['red' if df['Close'].iloc[i] < df['Open'].iloc[i] else 'green' for i in range(len(df))]
    fig.add_trace(
        go.Bar(x=df.index, y=df['Volume'], name='Volume', marker_color=colors),
        row=4, col=1
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df['Volume_SMA'], name='Vol MA', line=dict(color='orange', width=1)),
        row=4, col=1
    )

    fig.update_layout(
        height=1000,
        showlegend=True,
        xaxis_rangeslider_visible=False,
        hovermode='x unified'
    )

    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="MACD", row=2, col=1)
    fig.update_yaxes(title_text="RSI", row=3, col=1)
    fig.update_yaxes(title_text="Volume", row=4, col=1)

    return fig


def create_portfolio_chart(portfolio_history):
    """Create portfolio value chart"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=portfolio_history['date'],
        y=portfolio_history['value'],
        mode='lines',
        name='Portfolio Value',
        line=dict(color='blue', width=2),
        fill='tozeroy'
    ))

    fig.update_layout(
        title='Portfolio Value Over Time',
        xaxis_title='Date',
        yaxis_title='Value ($)',
        hovermode='x unified',
        height=400
    )

    return fig


def main():
    """Main application"""

    # Sidebar
    st.sidebar.title("📈 Stock Analysis Dashboard")
    st.sidebar.markdown("---")

    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        ["🏠 Home", "📊 Analysis", "🔙 Backtest", "💼 Paper Trading"]
    )

    st.sidebar.markdown("---")

    # Display disclaimer in sidebar
    with st.sidebar.expander("⚠️ Disclaimer", expanded=False):
        st.warning("""
        **Educational Tool Only**

        This is NOT financial advice.
        Past performance ≠ future results.
        Consult a financial advisor before investing.
        """)

    # HOME PAGE
    if page == "🏠 Home":
        st.title("📈 Stock Analysis Dashboard")
        st.subheader("Learn Technical Analysis & Practice Trading Risk-Free")

        show_disclaimer()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
            ### 🎯 Features

            **Analysis Tools:**
            - Real-time & historical stock data
            - Technical indicators (MA, RSI, MACD)
            - Buy/Sell signal generation
            - Visual charts and analysis

            **Learning Tools:**
            - Backtest strategies on historical data
            - Paper trading with $10,000 virtual money
            - Track hypothetical performance
            - Learn without financial risk
            """)

        with col2:
            st.markdown("""
            ### 📚 Technical Indicators Explained

            **Moving Averages (MA):**
            - Golden Cross: 50-day MA crosses above 200-day MA (bullish)
            - Death Cross: 50-day MA crosses below 200-day MA (bearish)

            **RSI (Relative Strength Index):**
            - Below 30: Oversold (potential buy)
            - Above 70: Overbought (potential sell)

            **MACD:**
            - MACD crosses above signal: Bullish
            - MACD crosses below signal: Bearish

            **Volume:**
            - High volume confirms signals
            """)

        st.markdown("""
        ### 🚀 Getting Started

        1. **Analysis**: Enter a stock ticker to view technical analysis
        2. **Backtest**: Test the strategy on historical data
        3. **Paper Trading**: Practice trading with virtual money

        ---

        ### ⚠️ Risk Warning

        **Trading stocks involves substantial risk of loss.** This tool is purely educational.
        Always do your own research and consult with a qualified financial advisor.
        """)

    # ANALYSIS PAGE
    elif page == "📊 Analysis":
        st.title("📊 Stock Analysis")

        ticker = st.text_input("Enter Stock Ticker Symbol", value="AAPL", max_chars=10).upper()

        col1, col2 = st.columns([3, 1])
        with col1:
            period = st.selectbox(
                "Time Period",
                ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
                index=3
            )
        with col2:
            if st.button("🔍 Analyze", type="primary"):
                st.session_state['analyze'] = True

        if st.session_state.get('analyze') or ticker:
            try:
                with st.spinner(f"Fetching data for {ticker}..."):
                    # Fetch data
                    fetcher = StockDataFetcher(ticker)
                    is_valid, msg = fetcher.validate_ticker()

                    if not is_valid:
                        st.error(f"❌ {msg}")
                        return

                    df = fetcher.get_historical_data(period=period)
                    stock_info = fetcher.get_stock_info()
                    current_price = fetcher.get_current_price()

                    # Calculate indicators
                    df = TechnicalIndicators.calculate_all_indicators(df)

                    # Generate signals
                    df = TradingSignals.generate_composite_signal(df)
                    signal_type, signal_details = TradingSignals.get_current_signal(df)
                    latest_values = TechnicalIndicators.get_latest_values(df)

                # Display stock info
                st.subheader(f"{stock_info.get('name', ticker)} ({ticker})")

                cols = st.columns(4)
                with cols[0]:
                    st.metric("Current Price", f"${current_price:.2f}" if current_price else "N/A")
                with cols[1]:
                    st.metric("Sector", stock_info.get('sector', 'N/A'))
                with cols[2]:
                    st.metric("P/E Ratio", f"{stock_info.get('pe_ratio', 'N/A'):.2f}" if isinstance(stock_info.get('pe_ratio'), (int, float)) else 'N/A')
                with cols[3]:
                    market_cap = stock_info.get('market_cap', 'N/A')
                    if isinstance(market_cap, (int, float)):
                        market_cap_str = f"${market_cap/1e9:.2f}B"
                    else:
                        market_cap_str = 'N/A'
                    st.metric("Market Cap", market_cap_str)

                # Trading Signal
                st.markdown("---")
                st.subheader("🎯 Trading Signal")

                signal_color = {
                    SignalType.BUY: "success",
                    SignalType.SELL: "danger",
                    SignalType.HOLD: "warning"
                }

                col1, col2 = st.columns([1, 2])

                with col1:
                    if signal_type == SignalType.BUY:
                        st.success(f"### 🟢 {signal_type.value}")
                    elif signal_type == SignalType.SELL:
                        st.error(f"### 🔴 {signal_type.value}")
                    else:
                        st.warning(f"### 🟡 {signal_type.value}")

                    st.metric("Sentiment", signal_details['sentiment'])
                    st.metric("Signal Strength", f"{signal_details['signal_strength']}/3")

                with col2:
                    st.markdown("**Analysis:**")
                    for reason in signal_details['reasons']:
                        st.write(f"• {reason}")

                # Key Metrics
                st.markdown("---")
                st.subheader("📊 Key Metrics")

                cols = st.columns(4)
                with cols[0]:
                    st.metric("50-Day MA", f"${latest_values['ma_50']:.2f}")
                with cols[1]:
                    st.metric("200-Day MA", f"${latest_values['ma_200']:.2f}")
                with cols[2]:
                    st.metric("RSI", f"{latest_values['rsi']:.2f}")
                with cols[3]:
                    st.metric("MACD", f"{latest_values['macd']:.4f}")

                # Chart
                st.markdown("---")
                st.subheader("📈 Technical Charts")
                fig = create_price_chart(df, ticker)
                st.plotly_chart(fig, use_container_width=True)

                # Recent data
                with st.expander("📋 View Recent Data"):
                    display_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 'MA_50', 'MA_200', 'RSI', 'MACD']
                    st.dataframe(df[display_cols].tail(20).round(2))

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    # BACKTEST PAGE
    elif page == "🔙 Backtest":
        st.title("🔙 Strategy Backtesting")
        st.markdown("Test the trading strategy on historical data to see what would have happened.")

        show_disclaimer()

        ticker = st.text_input("Enter Stock Ticker Symbol", value="AAPL", max_chars=10, key="backtest_ticker").upper()

        col1, col2, col3 = st.columns(3)
        with col1:
            period = st.selectbox(
                "Backtest Period",
                ["6mo", "1y", "2y", "5y"],
                index=1,
                key="backtest_period"
            )
        with col2:
            initial_capital = st.number_input(
                "Initial Capital ($)",
                min_value=1000,
                max_value=1000000,
                value=10000,
                step=1000
            )
        with col3:
            st.write("")
            st.write("")
            run_backtest = st.button("▶️ Run Backtest", type="primary")

        if run_backtest:
            try:
                with st.spinner(f"Running backtest for {ticker}..."):
                    # Fetch data
                    fetcher = StockDataFetcher(ticker)
                    is_valid, msg = fetcher.validate_ticker()

                    if not is_valid:
                        st.error(f"❌ {msg}")
                        return

                    df = fetcher.get_historical_data(period=period)

                    # Calculate indicators and signals
                    df = TechnicalIndicators.calculate_all_indicators(df)
                    df = TradingSignals.generate_composite_signal(df)

                    # Run backtest
                    backtester = Backtester(initial_capital=initial_capital)
                    results = backtester.run_backtest(df)

                # Display results
                st.success("✅ Backtest Complete!")

                # Performance metrics
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric(
                        "Final Value",
                        f"${results['final_value']:.2f}",
                        f"${results['total_return']:.2f}"
                    )
                with col2:
                    return_color = "normal" if results['total_return_pct'] >= 0 else "inverse"
                    st.metric(
                        "Total Return",
                        f"{results['total_return_pct']:.2f}%",
                        delta_color=return_color
                    )
                with col3:
                    st.metric("Win Rate", f"{results['win_rate']:.1f}%")
                with col4:
                    st.metric("Total Trades", results['num_trades'])

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Winning Trades", results['num_wins'])
                with col2:
                    st.metric("Losing Trades", results['num_losses'])
                with col3:
                    st.metric("Avg Win", f"${results['avg_win']:.2f}")
                with col4:
                    st.metric("Avg Loss", f"${results['avg_loss']:.2f}")

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Sharpe Ratio", f"{results['sharpe_ratio']:.2f}")
                with col2:
                    st.metric("Max Drawdown", f"{results['max_drawdown']:.2f}%")

                # Portfolio chart
                if not results['portfolio_history'].empty:
                    st.markdown("---")
                    st.subheader("📈 Portfolio Performance")
                    fig = create_portfolio_chart(results['portfolio_history'])
                    st.plotly_chart(fig, use_container_width=True)

                # Trade history
                if results['trades']:
                    st.markdown("---")
                    st.subheader("📝 Trade History")

                    # Best and worst trades
                    if results['best_trade'] and results['worst_trade']:
                        col1, col2 = st.columns(2)

                        with col1:
                            st.success("**🏆 Best Trade**")
                            best = results['best_trade']
                            st.write(f"Entry: {best['entry_date']}")
                            st.write(f"Exit: {best['exit_date']}")
                            st.write(f"Profit: ${best['profit_loss']:.2f} ({best['profit_loss_pct']:.2f}%)")

                        with col2:
                            st.error("**📉 Worst Trade**")
                            worst = results['worst_trade']
                            st.write(f"Entry: {worst['entry_date']}")
                            st.write(f"Exit: {worst['exit_date']}")
                            st.write(f"Loss: ${worst['profit_loss']:.2f} ({worst['profit_loss_pct']:.2f}%)")

                    # All trades
                    with st.expander("View All Trades"):
                        trades_df = pd.DataFrame(results['trades'])
                        st.dataframe(trades_df)

                st.markdown("""
                ---
                ⚠️ **Remember:** Past performance does not guarantee future results.
                This backtest assumes perfect execution with no slippage or transaction costs.
                """)

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    # PAPER TRADING PAGE
    elif page == "💼 Paper Trading":
        st.title("💼 Paper Trading Simulator")
        st.markdown("Practice trading with **$10,000 virtual money**. Learn without risk!")

        show_disclaimer()

        # Initialize portfolio
        if 'portfolio' not in st.session_state:
            st.session_state.portfolio = PaperTradingPortfolio(initial_capital=10000)

        portfolio = st.session_state.portfolio

        # Ticker input
        ticker = st.text_input("Stock Ticker", value="AAPL", max_chars=10, key="paper_ticker").upper()

        # Get current data
        try:
            fetcher = StockDataFetcher(ticker)
            current_price = fetcher.get_current_price()

            if current_price:
                st.metric(f"{ticker} Current Price", f"${current_price:.2f}")

                # Trading interface
                st.markdown("---")
                st.subheader("🔄 Execute Trade")

                col1, col2, col3 = st.columns(3)

                with col1:
                    shares = st.number_input("Number of Shares", min_value=1, value=10, step=1)

                with col2:
                    st.write("")
                    st.write("")
                    if st.button("🟢 BUY", type="primary", use_container_width=True):
                        success, message = portfolio.buy(ticker, shares, current_price)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)
                        st.rerun()

                with col3:
                    st.write("")
                    st.write("")
                    if st.button("🔴 SELL", type="secondary", use_container_width=True):
                        success, message = portfolio.sell(ticker, shares, current_price)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)
                        st.rerun()

        except Exception as e:
            st.warning(f"Could not fetch price for {ticker}: {str(e)}")
            current_price = None

        # Portfolio summary
        st.markdown("---")
        st.subheader("💰 Portfolio Summary")

        # Get current prices for all positions
        current_prices = {}
        for pos_ticker in portfolio.positions.keys():
            try:
                pos_fetcher = StockDataFetcher(pos_ticker)
                pos_price = pos_fetcher.get_current_price()
                if pos_price:
                    current_prices[pos_ticker] = pos_price
            except:
                pass

        summary = portfolio.get_portfolio_summary(current_prices)

        # Display summary
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Value", f"${summary['total_value']:.2f}")
        with col2:
            st.metric("Cash", f"${summary['cash']:.2f}")
        with col3:
            st.metric("Positions Value", f"${summary['positions_value']:.2f}")
        with col4:
            return_color = "normal" if summary['total_return'] >= 0 else "inverse"
            st.metric(
                "Total Return",
                f"${summary['total_return']:.2f}",
                f"{summary['total_return_pct']:.2f}%",
                delta_color=return_color
            )

        # Current positions
        if summary['positions']:
            st.markdown("---")
            st.subheader("📊 Current Positions")

            positions_df = pd.DataFrame(summary['positions'])
            positions_df = positions_df.round(2)

            # Format the dataframe
            st.dataframe(
                positions_df,
                column_config={
                    "ticker": "Ticker",
                    "shares": st.column_config.NumberColumn("Shares", format="%d"),
                    "avg_price": st.column_config.NumberColumn("Avg Price", format="$%.2f"),
                    "current_price": st.column_config.NumberColumn("Current Price", format="$%.2f"),
                    "value": st.column_config.NumberColumn("Value", format="$%.2f"),
                    "profit_loss": st.column_config.NumberColumn("P/L", format="$%.2f"),
                    "profit_loss_pct": st.column_config.NumberColumn("P/L %", format="%.2f%%"),
                },
                hide_index=True,
                use_container_width=True
            )

        # Trade history
        trade_history = portfolio.get_trade_history_df()
        if not trade_history.empty:
            st.markdown("---")
            st.subheader("📝 Trade History")

            st.dataframe(
                trade_history.sort_values('trade_id', ascending=False).head(20),
                hide_index=True,
                use_container_width=True
            )

            # Export button
            col1, col2, col3 = st.columns([1, 1, 2])
            with col1:
                if st.button("📥 Export CSV"):
                    success, message = portfolio.export_trades_csv()
                    if success:
                        st.success(message)
                    else:
                        st.warning(message)

            with col2:
                if st.button("🔄 Reset Portfolio", type="secondary"):
                    if st.session_state.get('confirm_reset'):
                        portfolio.reset_portfolio()
                        st.success("Portfolio reset!")
                        st.session_state['confirm_reset'] = False
                        st.rerun()
                    else:
                        st.session_state['confirm_reset'] = True
                        st.warning("Click again to confirm reset")

        else:
            st.info("No trades yet. Start trading to build your history!")


if __name__ == "__main__":
    main()
