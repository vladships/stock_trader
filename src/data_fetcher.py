"""
Stock data fetching module using yfinance
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Tuple


class StockDataFetcher:
    """Fetches stock data from Yahoo Finance"""

    def __init__(self, ticker: str):
        """
        Initialize the data fetcher

        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
        """
        self.ticker = ticker.upper()
        self.stock = yf.Ticker(self.ticker)

    def get_historical_data(self, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
        """
        Fetch historical stock data

        Args:
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)

        Returns:
            DataFrame with OHLCV data
        """
        try:
            df = self.stock.history(period=period, interval=interval)
            if df.empty:
                raise ValueError(f"No data found for ticker {self.ticker}")
            return df
        except Exception as e:
            raise Exception(f"Error fetching data for {self.ticker}: {str(e)}")

    def get_custom_period_data(self, start_date: str, end_date: str, interval: str = "1d") -> pd.DataFrame:
        """
        Fetch historical data for custom date range

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            interval: Data interval

        Returns:
            DataFrame with OHLCV data
        """
        try:
            df = self.stock.history(start=start_date, end=end_date, interval=interval)
            if df.empty:
                raise ValueError(f"No data found for ticker {self.ticker}")
            return df
        except Exception as e:
            raise Exception(f"Error fetching data for {self.ticker}: {str(e)}")

    def get_current_price(self) -> Optional[float]:
        """
        Get current stock price

        Returns:
            Current price or None if unavailable
        """
        try:
            info = self.stock.info
            return info.get('currentPrice') or info.get('regularMarketPrice')
        except:
            # Fallback to latest close price
            try:
                df = self.get_historical_data(period="1d", interval="1m")
                if not df.empty:
                    return df['Close'].iloc[-1]
            except:
                pass
            return None

    def get_stock_info(self) -> dict:
        """
        Get stock information

        Returns:
            Dictionary with stock metadata
        """
        try:
            info = self.stock.info
            return {
                'name': info.get('longName', self.ticker),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'dividend_yield': info.get('dividendYield', 'N/A'),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 'N/A'),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 'N/A'),
            }
        except Exception as e:
            return {'name': self.ticker, 'error': str(e)}

    def validate_ticker(self) -> Tuple[bool, str]:
        """
        Validate if ticker exists

        Returns:
            Tuple of (is_valid, message)
        """
        try:
            df = self.stock.history(period="5d")
            if df.empty:
                return False, f"No data available for ticker {self.ticker}"
            return True, "Valid ticker"
        except Exception as e:
            return False, f"Invalid ticker {self.ticker}: {str(e)}"
