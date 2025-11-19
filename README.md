# 📈 Stock Analysis Dashboard with Paper Trading Simulator

An educational web application for learning technical analysis and practicing trading strategies without financial risk.

## ⚠️ IMPORTANT DISCLAIMER

**This is an educational tool for learning purposes only - NOT financial advice.**

- 📚 For educational purposes only
- 🚫 Not financial, investment, or trading advice
- 📉 Past performance does NOT predict future results
- 💰 All paper trading uses virtual money - no real trades executed
- ⚖️ Always consult a licensed financial advisor before making investment decisions
- 🎲 Trading stocks involves substantial risk of loss

## ✨ Features

### 📊 Stock Analysis
- **Real-time data** from Yahoo Finance API
- **Technical indicators**: Moving Averages, RSI, MACD, Volume analysis
- **Interactive charts** with candlesticks and overlays
- **Trading signals** based on multiple indicators
- **Sentiment analysis** (Bullish/Bearish/Neutral)

### 🔙 Strategy Backtesting
- Test trading strategies on historical data
- See what would have happened with your strategy
- Performance metrics: Win rate, Sharpe ratio, max drawdown
- Detailed trade history and analysis
- Visual portfolio performance charts

### 💼 Paper Trading Simulator
- Practice with **$10,000 virtual money**
- Execute buy/sell orders at real prices
- Track portfolio performance over time
- Monitor profit/loss for each position
- Export trade history to CSV
- Learn without risking real capital

## 🛠️ Technical Indicators

### Moving Averages (MA)
- **Golden Cross**: 50-day MA crosses above 200-day MA (bullish signal)
- **Death Cross**: 50-day MA crosses below 200-day MA (bearish signal)

### RSI (Relative Strength Index)
- **Below 30**: Oversold condition (potential buy signal)
- **Above 70**: Overbought condition (potential sell signal)
- **40-60**: Neutral zone

### MACD (Moving Average Convergence Divergence)
- **MACD crosses above signal line**: Bullish signal
- **MACD crosses below signal line**: Bearish signal
- **Histogram**: Shows momentum strength

### Volume Analysis
- **High volume**: Confirms the strength of signals
- **Volume > 1.5x average**: Strong signal confirmation

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd stock_trader
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
streamlit run app.py
```

4. **Open your browser**
The app will automatically open at `http://localhost:8501`

## 📖 Usage Guide

### 1. Stock Analysis

1. Navigate to the "📊 Analysis" page
2. Enter a stock ticker symbol (e.g., AAPL, TSLA, MSFT)
3. Select a time period (1 month to 5 years)
4. Click "🔍 Analyze"
5. View:
   - Current trading signal (BUY/SELL/HOLD)
   - Technical indicators and metrics
   - Interactive price charts
   - Sentiment analysis with reasons

### 2. Backtesting

1. Navigate to the "🔙 Backtest" page
2. Enter a stock ticker symbol
3. Select backtest period and initial capital
4. Click "▶️ Run Backtest"
5. View:
   - Final portfolio value and returns
   - Win rate and trade statistics
   - Best and worst trades
   - Portfolio performance chart
   - Complete trade history

### 3. Paper Trading

1. Navigate to the "💼 Paper Trading" page
2. Enter a stock ticker symbol
3. Specify number of shares
4. Click "🟢 BUY" or "🔴 SELL"
5. Monitor:
   - Portfolio value and returns
   - Current positions with P/L
   - Trade history
   - Cash balance

**Features:**
- Export trade history to CSV
- Reset portfolio to start over
- Real-time position tracking

## 📁 Project Structure

```
stock_trader/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── src/
│   ├── __init__.py
│   ├── data_fetcher.py        # Stock data fetching (yfinance)
│   ├── indicators.py          # Technical indicators calculator
│   ├── signals.py             # Trading signal generation
│   ├── backtester.py          # Backtesting engine
│   └── paper_trader.py        # Paper trading simulator
└── portfolio_data.json        # Paper trading portfolio (auto-generated)
```

## 🔧 Technical Stack

- **Python 3.8+**: Core programming language
- **Streamlit**: Web interface framework
- **yfinance**: Yahoo Finance API for stock data
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computations
- **plotly**: Interactive charts and visualizations

## 📊 Example Tickers to Try

- **Tech**: AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA
- **Finance**: JPM, BAC, GS, V, MA
- **Healthcare**: JNJ, UNH, PFE, MRNA
- **Index ETFs**: SPY, QQQ, DIA, IWM
- **Crypto-related**: COIN, MSTR

## 🎓 Learning Resources

### Understanding Technical Analysis
- Moving averages help identify trends
- RSI helps identify overbought/oversold conditions
- MACD helps identify momentum changes
- Volume confirms the strength of price movements

### Strategy Tips
- Never rely on a single indicator
- Use multiple timeframes for confirmation
- Understand the risk/reward ratio
- Practice with paper trading before using real money
- Past performance does not guarantee future results

## ⚠️ Limitations & Considerations

1. **No Guarantee**: Past performance does not predict future results
2. **Simplified Model**: Real trading involves:
   - Transaction costs and commissions
   - Slippage and market impact
   - Taxes on gains
   - Liquidity constraints
3. **Data Delays**: Prices may be delayed (typically 15 minutes)
4. **Market Conditions**: Strategies may work differently in different market environments
5. **Educational Only**: This is a learning tool, not a professional trading platform

## 🤝 Contributing

This is an educational project. Suggestions for improvements:
- Additional technical indicators (Bollinger Bands, Stochastic, etc.)
- More advanced backtesting features
- Portfolio optimization algorithms
- Risk management tools
- Multiple asset support

## 📄 License

This project is for educational purposes only.

## 🙏 Acknowledgments

- **yfinance**: Yahoo Finance API wrapper
- **Streamlit**: For making web apps easy to build
- **Plotly**: For beautiful interactive charts

## ⚠️ Final Warning

**TRADING STOCKS INVOLVES SUBSTANTIAL RISK OF LOSS**

This tool is purely educational. Always:
- Do your own research (DYOR)
- Understand what you're investing in
- Never invest more than you can afford to lose
- Consult with a licensed financial advisor
- Be aware that past performance ≠ future results

---

**Remember**: The best investment is in your financial education. Use this tool to learn, practice, and understand technical analysis before risking real capital.

Happy Learning! 📚📈
