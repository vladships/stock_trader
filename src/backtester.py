"""
Backtesting engine to test trading strategies on historical data
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime


class Trade:
    """Represents a single trade"""

    def __init__(self, entry_date, entry_price, shares, trade_type='BUY'):
        self.entry_date = entry_date
        self.entry_price = entry_price
        self.shares = shares
        self.trade_type = trade_type
        self.exit_date = None
        self.exit_price = None
        self.profit_loss = 0
        self.profit_loss_pct = 0
        self.is_closed = False

    def close_trade(self, exit_date, exit_price):
        """Close the trade"""
        self.exit_date = exit_date
        self.exit_price = exit_price
        self.is_closed = True

        if self.trade_type == 'BUY':
            self.profit_loss = (exit_price - self.entry_price) * self.shares
            self.profit_loss_pct = ((exit_price - self.entry_price) / self.entry_price) * 100
        else:  # SHORT
            self.profit_loss = (self.entry_price - exit_price) * self.shares
            self.profit_loss_pct = ((self.entry_price - exit_price) / self.entry_price) * 100

    def to_dict(self):
        """Convert trade to dictionary"""
        return {
            'entry_date': self.entry_date,
            'entry_price': self.entry_price,
            'exit_date': self.exit_date,
            'exit_price': self.exit_price,
            'shares': self.shares,
            'type': self.trade_type,
            'profit_loss': self.profit_loss,
            'profit_loss_pct': self.profit_loss_pct,
            'is_closed': self.is_closed
        }


class Backtester:
    """Backtest trading strategies on historical data"""

    def __init__(self, initial_capital: float = 10000, commission: float = 0):
        """
        Initialize backtester

        Args:
            initial_capital: Starting capital (default: $10,000)
            commission: Commission per trade (default: $0)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.reset()

    def reset(self):
        """Reset the backtester state"""
        self.cash = self.initial_capital
        self.shares = 0
        self.trades: List[Trade] = []
        self.current_trade: Trade = None
        self.portfolio_values = []

    def run_backtest(self, df: pd.DataFrame) -> Dict:
        """
        Run backtest on historical data with signals

        Args:
            df: DataFrame with price data and Composite_Signal column

        Returns:
            Dictionary with backtest results
        """
        self.reset()

        for idx, row in df.iterrows():
            date = idx
            price = row['Close']
            signal = row.get('Composite_Signal', 0)

            # Execute trades based on signals
            if signal == 1 and self.current_trade is None:  # BUY signal
                self._execute_buy(date, price)
            elif signal == -1 and self.current_trade is not None:  # SELL signal
                self._execute_sell(date, price)

            # Calculate portfolio value
            portfolio_value = self.cash + (self.shares * price)
            self.portfolio_values.append({
                'date': date,
                'value': portfolio_value,
                'cash': self.cash,
                'shares': self.shares,
                'price': price
            })

        # Close any open position at the end
        if self.current_trade is not None:
            last_date = df.index[-1]
            last_price = df['Close'].iloc[-1]
            self._execute_sell(last_date, last_price)

        return self._calculate_metrics()

    def _execute_buy(self, date, price):
        """Execute a buy order"""
        available_cash = self.cash - self.commission
        shares_to_buy = int(available_cash / price)

        if shares_to_buy > 0:
            cost = shares_to_buy * price + self.commission
            self.cash -= cost
            self.shares += shares_to_buy

            self.current_trade = Trade(date, price, shares_to_buy, 'BUY')

    def _execute_sell(self, date, price):
        """Execute a sell order"""
        if self.shares > 0 and self.current_trade is not None:
            proceeds = self.shares * price - self.commission
            self.cash += proceeds

            self.current_trade.close_trade(date, price)
            self.trades.append(self.current_trade)

            self.shares = 0
            self.current_trade = None

    def _calculate_metrics(self) -> Dict:
        """Calculate performance metrics"""
        if not self.portfolio_values:
            return self._empty_metrics()

        portfolio_df = pd.DataFrame(self.portfolio_values)
        final_value = portfolio_df['value'].iloc[-1]
        total_return = final_value - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100

        # Trade statistics
        closed_trades = [t for t in self.trades if t.is_closed]
        num_trades = len(closed_trades)

        if num_trades > 0:
            winning_trades = [t for t in closed_trades if t.profit_loss > 0]
            losing_trades = [t for t in closed_trades if t.profit_loss <= 0]

            num_wins = len(winning_trades)
            num_losses = len(losing_trades)
            win_rate = (num_wins / num_trades) * 100 if num_trades > 0 else 0

            avg_win = np.mean([t.profit_loss for t in winning_trades]) if winning_trades else 0
            avg_loss = np.mean([t.profit_loss for t in losing_trades]) if losing_trades else 0

            best_trade = max(closed_trades, key=lambda t: t.profit_loss)
            worst_trade = min(closed_trades, key=lambda t: t.profit_loss)

            # Calculate Sharpe Ratio (simplified)
            portfolio_df['returns'] = portfolio_df['value'].pct_change()
            avg_return = portfolio_df['returns'].mean()
            std_return = portfolio_df['returns'].std()
            sharpe_ratio = (avg_return / std_return) * np.sqrt(252) if std_return > 0 else 0

            # Calculate max drawdown
            portfolio_df['cummax'] = portfolio_df['value'].cummax()
            portfolio_df['drawdown'] = (portfolio_df['value'] - portfolio_df['cummax']) / portfolio_df['cummax']
            max_drawdown = portfolio_df['drawdown'].min() * 100

        else:
            num_wins = num_losses = 0
            win_rate = avg_win = avg_loss = 0
            best_trade = worst_trade = None
            sharpe_ratio = 0
            max_drawdown = 0

        return {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'total_return_pct': total_return_pct,
            'num_trades': num_trades,
            'num_wins': num_wins,
            'num_losses': num_losses,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'best_trade': best_trade.to_dict() if best_trade else None,
            'worst_trade': worst_trade.to_dict() if worst_trade else None,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'portfolio_history': portfolio_df,
            'trades': [t.to_dict() for t in closed_trades]
        }

    def _empty_metrics(self) -> Dict:
        """Return empty metrics when no data"""
        return {
            'initial_capital': self.initial_capital,
            'final_value': self.initial_capital,
            'total_return': 0,
            'total_return_pct': 0,
            'num_trades': 0,
            'num_wins': 0,
            'num_losses': 0,
            'win_rate': 0,
            'avg_win': 0,
            'avg_loss': 0,
            'best_trade': None,
            'worst_trade': None,
            'sharpe_ratio': 0,
            'max_drawdown': 0,
            'portfolio_history': pd.DataFrame(),
            'trades': []
        }
