"""
Example usage of the stock analysis modules
This demonstrates how to use the components programmatically
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from data_fetcher import StockDataFetcher
from indicators import TechnicalIndicators
from signals import TradingSignals
from backtester import Backtester


def example_stock_analysis(ticker="AAPL", period="6mo"):
    """Example: Analyze a stock and get trading signals"""
    print(f"\n{'='*60}")
    print(f"Stock Analysis Example: {ticker}")
    print(f"{'='*60}\n")

    # 1. Fetch stock data
    print("📊 Fetching stock data...")
    fetcher = StockDataFetcher(ticker)

    # Validate ticker
    is_valid, msg = fetcher.validate_ticker()
    if not is_valid:
        print(f"❌ {msg}")
        return

    # Get data
    df = fetcher.get_historical_data(period=period)
    current_price = fetcher.get_current_price()
    stock_info = fetcher.get_stock_info()

    print(f"✅ Fetched {len(df)} days of data")
    print(f"📈 Current Price: ${current_price:.2f}")
    print(f"🏢 Company: {stock_info.get('name', ticker)}")
    print()

    # 2. Calculate technical indicators
    print("🔢 Calculating technical indicators...")
    df = TechnicalIndicators.calculate_all_indicators(df)
    latest_values = TechnicalIndicators.get_latest_values(df)

    print(f"✅ Indicators calculated")
    print(f"   50-day MA: ${latest_values['ma_50']:.2f}")
    print(f"   200-day MA: ${latest_values['ma_200']:.2f}")
    print(f"   RSI: {latest_values['rsi']:.2f}")
    print(f"   MACD: {latest_values['macd']:.4f}")
    print()

    # 3. Generate trading signals
    print("🎯 Generating trading signals...")
    df = TradingSignals.generate_composite_signal(df)
    signal_type, signal_details = TradingSignals.get_current_signal(df)

    print(f"✅ Signal: {signal_type.value}")
    print(f"   Sentiment: {signal_details['sentiment']}")
    print(f"   Strength: {signal_details['signal_strength']}/3")
    print(f"\n   Reasons:")
    for reason in signal_details['reasons']:
        print(f"   • {reason}")
    print()

    return df


def example_backtest(ticker="AAPL", period="1y", initial_capital=10000):
    """Example: Backtest a trading strategy"""
    print(f"\n{'='*60}")
    print(f"Backtesting Example: {ticker}")
    print(f"{'='*60}\n")

    # Fetch and prepare data
    print("📊 Fetching data and calculating indicators...")
    fetcher = StockDataFetcher(ticker)
    df = fetcher.get_historical_data(period=period)
    df = TechnicalIndicators.calculate_all_indicators(df)
    df = TradingSignals.generate_composite_signal(df)

    print(f"✅ Prepared {len(df)} days of data")
    print()

    # Run backtest
    print(f"🔙 Running backtest with ${initial_capital} initial capital...")
    backtester = Backtester(initial_capital=initial_capital)
    results = backtester.run_backtest(df)

    # Display results
    print(f"\n📊 Backtest Results:")
    print(f"{'='*40}")
    print(f"Initial Capital:    ${results['initial_capital']:,.2f}")
    print(f"Final Value:        ${results['final_value']:,.2f}")
    print(f"Total Return:       ${results['total_return']:,.2f} ({results['total_return_pct']:.2f}%)")
    print(f"\nTrade Statistics:")
    print(f"Total Trades:       {results['num_trades']}")
    print(f"Winning Trades:     {results['num_wins']}")
    print(f"Losing Trades:      {results['num_losses']}")
    print(f"Win Rate:           {results['win_rate']:.1f}%")
    print(f"Average Win:        ${results['avg_win']:.2f}")
    print(f"Average Loss:       ${results['avg_loss']:.2f}")
    print(f"\nRisk Metrics:")
    print(f"Sharpe Ratio:       {results['sharpe_ratio']:.2f}")
    print(f"Max Drawdown:       {results['max_drawdown']:.2f}%")
    print()

    if results['best_trade']:
        print(f"🏆 Best Trade:  ${results['best_trade']['profit_loss']:.2f} ({results['best_trade']['profit_loss_pct']:.2f}%)")
    if results['worst_trade']:
        print(f"📉 Worst Trade: ${results['worst_trade']['profit_loss']:.2f} ({results['worst_trade']['profit_loss_pct']:.2f}%)")
    print()


def main():
    """Run examples"""
    print("\n" + "="*60)
    print("Stock Analysis & Trading Examples")
    print("="*60)
    print("\n⚠️  EDUCATIONAL PURPOSES ONLY - NOT FINANCIAL ADVICE")
    print("="*60)

    # Example 1: Stock Analysis
    try:
        df = example_stock_analysis("AAPL", "3mo")
    except Exception as e:
        print(f"❌ Error in stock analysis: {e}")

    # Example 2: Backtesting
    try:
        example_backtest("AAPL", "1y", 10000)
    except Exception as e:
        print(f"❌ Error in backtesting: {e}")

    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)
    print("\n💡 Tip: Run 'streamlit run app.py' for the full dashboard")
    print()


if __name__ == "__main__":
    main()
