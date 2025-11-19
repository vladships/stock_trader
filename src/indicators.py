"""
Technical indicators calculator
"""
import pandas as pd
import numpy as np
from typing import Tuple


class TechnicalIndicators:
    """Calculate various technical indicators"""

    @staticmethod
    def calculate_moving_averages(df: pd.DataFrame, short_window: int = 50, long_window: int = 200) -> pd.DataFrame:
        """
        Calculate moving averages

        Args:
            df: DataFrame with OHLCV data
            short_window: Short MA period (default: 50)
            long_window: Long MA period (default: 200)

        Returns:
            DataFrame with MA columns added
        """
        df = df.copy()
        df['MA_50'] = df['Close'].rolling(window=short_window, min_periods=1).mean()
        df['MA_200'] = df['Close'].rolling(window=long_window, min_periods=1).mean()
        return df

    @staticmethod
    def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        Calculate Relative Strength Index (RSI)

        Args:
            df: DataFrame with OHLCV data
            period: RSI period (default: 14)

        Returns:
            DataFrame with RSI column added
        """
        df = df.copy()
        delta = df['Close'].diff()

        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        return df

    @staticmethod
    def calculate_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """
        Calculate MACD (Moving Average Convergence Divergence)

        Args:
            df: DataFrame with OHLCV data
            fast: Fast EMA period (default: 12)
            slow: Slow EMA period (default: 26)
            signal: Signal line period (default: 9)

        Returns:
            DataFrame with MACD columns added
        """
        df = df.copy()
        exp1 = df['Close'].ewm(span=fast, adjust=False).mean()
        exp2 = df['Close'].ewm(span=slow, adjust=False).mean()

        df['MACD'] = exp1 - exp2
        df['MACD_Signal'] = df['MACD'].ewm(span=signal, adjust=False).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']

        return df

    @staticmethod
    def calculate_volume_sma(df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
        """
        Calculate volume moving average

        Args:
            df: DataFrame with OHLCV data
            period: Volume SMA period (default: 20)

        Returns:
            DataFrame with volume SMA column added
        """
        df = df.copy()
        df['Volume_SMA'] = df['Volume'].rolling(window=period, min_periods=1).mean()
        return df

    @staticmethod
    def calculate_bollinger_bands(df: pd.DataFrame, period: int = 20, std_dev: int = 2) -> pd.DataFrame:
        """
        Calculate Bollinger Bands

        Args:
            df: DataFrame with OHLCV data
            period: Period for moving average (default: 20)
            std_dev: Number of standard deviations (default: 2)

        Returns:
            DataFrame with Bollinger Bands columns added
        """
        df = df.copy()
        df['BB_Middle'] = df['Close'].rolling(window=period).mean()
        rolling_std = df['Close'].rolling(window=period).std()
        df['BB_Upper'] = df['BB_Middle'] + (rolling_std * std_dev)
        df['BB_Lower'] = df['BB_Middle'] - (rolling_std * std_dev)

        return df

    @staticmethod
    def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all technical indicators at once

        Args:
            df: DataFrame with OHLCV data

        Returns:
            DataFrame with all indicator columns added
        """
        df = df.copy()
        df = TechnicalIndicators.calculate_moving_averages(df)
        df = TechnicalIndicators.calculate_rsi(df)
        df = TechnicalIndicators.calculate_macd(df)
        df = TechnicalIndicators.calculate_volume_sma(df)
        df = TechnicalIndicators.calculate_bollinger_bands(df)

        return df

    @staticmethod
    def get_latest_values(df: pd.DataFrame) -> dict:
        """
        Get the latest values of all indicators

        Args:
            df: DataFrame with calculated indicators

        Returns:
            Dictionary with latest indicator values
        """
        if df.empty:
            return {}

        latest = df.iloc[-1]
        return {
            'price': latest['Close'],
            'ma_50': latest.get('MA_50', np.nan),
            'ma_200': latest.get('MA_200', np.nan),
            'rsi': latest.get('RSI', np.nan),
            'macd': latest.get('MACD', np.nan),
            'macd_signal': latest.get('MACD_Signal', np.nan),
            'macd_histogram': latest.get('MACD_Histogram', np.nan),
            'volume': latest['Volume'],
            'volume_sma': latest.get('Volume_SMA', np.nan),
            'bb_upper': latest.get('BB_Upper', np.nan),
            'bb_middle': latest.get('BB_Middle', np.nan),
            'bb_lower': latest.get('BB_Lower', np.nan),
        }
