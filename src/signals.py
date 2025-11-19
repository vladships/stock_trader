"""
Trading signal generation based on technical indicators
"""
import pandas as pd
import numpy as np
from typing import Tuple, List
from enum import Enum


class SignalType(Enum):
    """Trading signal types"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class TradingSignals:
    """Generate trading signals based on technical indicators"""

    @staticmethod
    def moving_average_crossover(df: pd.DataFrame) -> pd.Series:
        """
        Detect Golden Cross (bullish) and Death Cross (bearish)

        Golden Cross: MA_50 crosses above MA_200
        Death Cross: MA_50 crosses below MA_200

        Args:
            df: DataFrame with MA_50 and MA_200 columns

        Returns:
            Series with signal values (1: BUY, -1: SELL, 0: HOLD)
        """
        signals = pd.Series(0, index=df.index)

        # Calculate crossovers
        ma_50_above = df['MA_50'] > df['MA_200']
        ma_50_above_prev = ma_50_above.shift(1)

        # Golden Cross (bullish): MA_50 crosses above MA_200
        golden_cross = (~ma_50_above_prev) & ma_50_above
        signals[golden_cross] = 1

        # Death Cross (bearish): MA_50 crosses below MA_200
        death_cross = ma_50_above_prev & (~ma_50_above)
        signals[death_cross] = -1

        return signals

    @staticmethod
    def rsi_signal(df: pd.DataFrame, oversold: int = 30, overbought: int = 70) -> pd.Series:
        """
        Generate signals based on RSI levels

        Args:
            df: DataFrame with RSI column
            oversold: RSI oversold threshold (default: 30)
            overbought: RSI overbought threshold (default: 70)

        Returns:
            Series with signal values (1: BUY, -1: SELL, 0: HOLD)
        """
        signals = pd.Series(0, index=df.index)

        # Buy when RSI crosses above oversold level
        rsi_oversold = df['RSI'] < oversold
        rsi_oversold_prev = rsi_oversold.shift(1)
        buy_signal = rsi_oversold_prev & (~rsi_oversold)
        signals[buy_signal] = 1

        # Sell when RSI crosses below overbought level
        rsi_overbought = df['RSI'] > overbought
        rsi_overbought_prev = rsi_overbought.shift(1)
        sell_signal = rsi_overbought_prev & (~rsi_overbought)
        signals[sell_signal] = -1

        return signals

    @staticmethod
    def macd_signal(df: pd.DataFrame) -> pd.Series:
        """
        Generate signals based on MACD crossover

        Buy: MACD crosses above signal line
        Sell: MACD crosses below signal line

        Args:
            df: DataFrame with MACD and MACD_Signal columns

        Returns:
            Series with signal values (1: BUY, -1: SELL, 0: HOLD)
        """
        signals = pd.Series(0, index=df.index)

        # Calculate crossovers
        macd_above = df['MACD'] > df['MACD_Signal']
        macd_above_prev = macd_above.shift(1)

        # Buy: MACD crosses above signal line
        buy_signal = (~macd_above_prev) & macd_above
        signals[buy_signal] = 1

        # Sell: MACD crosses below signal line
        sell_signal = macd_above_prev & (~macd_above)
        signals[sell_signal] = -1

        return signals

    @staticmethod
    def volume_confirmation(df: pd.DataFrame, threshold: float = 1.5) -> pd.Series:
        """
        Check if volume confirms the signal

        Args:
            df: DataFrame with Volume and Volume_SMA columns
            threshold: Volume threshold multiplier (default: 1.5x average)

        Returns:
            Series with boolean values indicating volume confirmation
        """
        return df['Volume'] > (df['Volume_SMA'] * threshold)

    @staticmethod
    def generate_composite_signal(df: pd.DataFrame, use_volume: bool = True) -> pd.DataFrame:
        """
        Generate composite trading signals combining multiple indicators

        Args:
            df: DataFrame with all technical indicators
            use_volume: Whether to use volume confirmation (default: True)

        Returns:
            DataFrame with signal columns added
        """
        df = df.copy()

        # Generate individual signals
        df['MA_Signal'] = TradingSignals.moving_average_crossover(df)
        df['RSI_Signal'] = TradingSignals.rsi_signal(df)
        df['MACD_Signal'] = TradingSignals.macd_signal(df)

        if use_volume:
            df['Volume_Confirmation'] = TradingSignals.volume_confirmation(df)
        else:
            df['Volume_Confirmation'] = True

        # Composite signal (majority voting)
        signal_sum = df['MA_Signal'] + df['RSI_Signal'] + df['MACD_Signal']

        # Strong signals: at least 2 indicators agree
        df['Composite_Signal'] = 0
        df.loc[(signal_sum >= 2) & df['Volume_Confirmation'], 'Composite_Signal'] = 1  # BUY
        df.loc[(signal_sum <= -2) & df['Volume_Confirmation'], 'Composite_Signal'] = -1  # SELL

        # Signal strength (0-3)
        df['Signal_Strength'] = signal_sum.abs()

        return df

    @staticmethod
    def get_current_signal(df: pd.DataFrame) -> Tuple[SignalType, dict]:
        """
        Get the current trading signal and details

        Args:
            df: DataFrame with signals generated

        Returns:
            Tuple of (signal_type, details_dict)
        """
        if df.empty:
            return SignalType.HOLD, {}

        latest = df.iloc[-1]
        composite_signal = latest.get('Composite_Signal', 0)

        if composite_signal == 1:
            signal_type = SignalType.BUY
        elif composite_signal == -1:
            signal_type = SignalType.SELL
        else:
            signal_type = SignalType.HOLD

        # Determine overall sentiment based on current indicator values
        sentiment_score = 0
        reasons = []

        # MA sentiment
        if latest.get('MA_50', 0) > latest.get('MA_200', 0):
            sentiment_score += 1
            reasons.append("50-day MA above 200-day MA (bullish)")
        elif latest.get('MA_50', 0) < latest.get('MA_200', 0):
            sentiment_score -= 1
            reasons.append("50-day MA below 200-day MA (bearish)")

        # RSI sentiment
        rsi = latest.get('RSI', 50)
        if rsi < 30:
            sentiment_score += 1
            reasons.append(f"RSI at {rsi:.1f} (oversold)")
        elif rsi > 70:
            sentiment_score -= 1
            reasons.append(f"RSI at {rsi:.1f} (overbought)")
        elif 40 <= rsi <= 60:
            reasons.append(f"RSI at {rsi:.1f} (neutral)")

        # MACD sentiment
        if latest.get('MACD', 0) > latest.get('MACD_Signal', 0):
            sentiment_score += 1
            reasons.append("MACD above signal line (bullish)")
        elif latest.get('MACD', 0) < latest.get('MACD_Signal', 0):
            sentiment_score -= 1
            reasons.append("MACD below signal line (bearish)")

        # Volume sentiment
        if latest.get('Volume', 0) > latest.get('Volume_SMA', 0) * 1.5:
            reasons.append("High volume (strong signal)")

        # Overall sentiment
        if sentiment_score >= 2:
            sentiment = "BULLISH"
        elif sentiment_score <= -2:
            sentiment = "BEARISH"
        else:
            sentiment = "NEUTRAL"

        details = {
            'signal': signal_type.value,
            'sentiment': sentiment,
            'sentiment_score': sentiment_score,
            'reasons': reasons,
            'ma_signal': latest.get('MA_Signal', 0),
            'rsi_signal': latest.get('RSI_Signal', 0),
            'macd_signal': latest.get('MACD_Signal', 0),
            'signal_strength': latest.get('Signal_Strength', 0),
            'volume_confirmed': latest.get('Volume_Confirmation', False)
        }

        return signal_type, details
