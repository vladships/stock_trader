"""
Paper trading simulator for practicing with virtual money
"""
import pandas as pd
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from pathlib import Path


class PaperTrade:
    """Represents a paper trade"""

    def __init__(self, ticker: str, action: str, shares: int, price: float, date: str, trade_id: int):
        """
        Initialize a paper trade

        Args:
            ticker: Stock ticker
            action: 'BUY' or 'SELL'
            shares: Number of shares
            price: Price per share
            date: Trade date/time
            trade_id: Unique trade ID
        """
        self.ticker = ticker
        self.action = action
        self.shares = shares
        self.price = price
        self.date = date
        self.trade_id = trade_id
        self.total = shares * price

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'trade_id': self.trade_id,
            'ticker': self.ticker,
            'action': self.action,
            'shares': self.shares,
            'price': self.price,
            'total': self.total,
            'date': self.date
        }


class Position:
    """Represents a stock position"""

    def __init__(self, ticker: str, shares: int = 0, avg_price: float = 0):
        self.ticker = ticker
        self.shares = shares
        self.avg_price = avg_price

    def add_shares(self, shares: int, price: float):
        """Add shares to position"""
        if self.shares == 0:
            self.avg_price = price
        else:
            total_cost = (self.shares * self.avg_price) + (shares * price)
            self.shares += shares
            self.avg_price = total_cost / self.shares

    def remove_shares(self, shares: int) -> bool:
        """Remove shares from position"""
        if shares > self.shares:
            return False
        self.shares -= shares
        return True

    def get_value(self, current_price: float) -> float:
        """Get current position value"""
        return self.shares * current_price

    def get_profit_loss(self, current_price: float) -> Tuple[float, float]:
        """Get profit/loss for position"""
        current_value = self.get_value(current_price)
        cost_basis = self.shares * self.avg_price
        profit_loss = current_value - cost_basis
        profit_loss_pct = (profit_loss / cost_basis * 100) if cost_basis > 0 else 0
        return profit_loss, profit_loss_pct

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'ticker': self.ticker,
            'shares': self.shares,
            'avg_price': self.avg_price
        }


class PaperTradingPortfolio:
    """Paper trading portfolio manager"""

    def __init__(self, initial_capital: float = 10000, data_file: str = "portfolio_data.json"):
        """
        Initialize paper trading portfolio

        Args:
            initial_capital: Starting cash balance
            data_file: File to persist portfolio data
        """
        self.initial_capital = initial_capital
        self.data_file = Path(data_file)
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[PaperTrade] = []
        self.next_trade_id = 1

        # Load existing data if available
        self._load_data()

    def _load_data(self):
        """Load portfolio data from file"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.cash = data.get('cash', self.initial_capital)
                    self.initial_capital = data.get('initial_capital', self.initial_capital)
                    self.next_trade_id = data.get('next_trade_id', 1)

                    # Load positions
                    for ticker, pos_data in data.get('positions', {}).items():
                        self.positions[ticker] = Position(
                            ticker=pos_data['ticker'],
                            shares=pos_data['shares'],
                            avg_price=pos_data['avg_price']
                        )

                    # Load trade history
                    for trade_data in data.get('trade_history', []):
                        trade = PaperTrade(
                            ticker=trade_data['ticker'],
                            action=trade_data['action'],
                            shares=trade_data['shares'],
                            price=trade_data['price'],
                            date=trade_data['date'],
                            trade_id=trade_data['trade_id']
                        )
                        self.trade_history.append(trade)
            except Exception as e:
                print(f"Error loading portfolio data: {e}")

    def _save_data(self):
        """Save portfolio data to file"""
        data = {
            'initial_capital': self.initial_capital,
            'cash': self.cash,
            'next_trade_id': self.next_trade_id,
            'positions': {ticker: pos.to_dict() for ticker, pos in self.positions.items()},
            'trade_history': [trade.to_dict() for trade in self.trade_history]
        }

        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving portfolio data: {e}")

    def buy(self, ticker: str, shares: int, price: float) -> Tuple[bool, str]:
        """
        Execute a buy order

        Args:
            ticker: Stock ticker
            shares: Number of shares to buy
            price: Price per share

        Returns:
            Tuple of (success, message)
        """
        total_cost = shares * price

        if total_cost > self.cash:
            return False, f"Insufficient funds. Need ${total_cost:.2f}, have ${self.cash:.2f}"

        # Execute trade
        self.cash -= total_cost

        # Update position
        if ticker not in self.positions:
            self.positions[ticker] = Position(ticker, 0, 0)

        self.positions[ticker].add_shares(shares, price)

        # Record trade
        trade = PaperTrade(
            ticker=ticker,
            action='BUY',
            shares=shares,
            price=price,
            date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            trade_id=self.next_trade_id
        )
        self.trade_history.append(trade)
        self.next_trade_id += 1

        self._save_data()

        return True, f"Bought {shares} shares of {ticker} at ${price:.2f} (Total: ${total_cost:.2f})"

    def sell(self, ticker: str, shares: int, price: float) -> Tuple[bool, str]:
        """
        Execute a sell order

        Args:
            ticker: Stock ticker
            shares: Number of shares to sell
            price: Price per share

        Returns:
            Tuple of (success, message)
        """
        if ticker not in self.positions:
            return False, f"No position in {ticker}"

        position = self.positions[ticker]

        if shares > position.shares:
            return False, f"Insufficient shares. Have {position.shares}, trying to sell {shares}"

        # Execute trade
        total_proceeds = shares * price
        self.cash += total_proceeds

        # Update position
        position.remove_shares(shares)

        # Remove position if empty
        if position.shares == 0:
            del self.positions[ticker]

        # Record trade
        trade = PaperTrade(
            ticker=ticker,
            action='SELL',
            shares=shares,
            price=price,
            date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            trade_id=self.next_trade_id
        )
        self.trade_history.append(trade)
        self.next_trade_id += 1

        self._save_data()

        return True, f"Sold {shares} shares of {ticker} at ${price:.2f} (Total: ${total_proceeds:.2f})"

    def get_portfolio_value(self, current_prices: Dict[str, float]) -> float:
        """
        Calculate total portfolio value

        Args:
            current_prices: Dictionary mapping tickers to current prices

        Returns:
            Total portfolio value
        """
        positions_value = sum(
            pos.get_value(current_prices.get(ticker, pos.avg_price))
            for ticker, pos in self.positions.items()
        )
        return self.cash + positions_value

    def get_portfolio_summary(self, current_prices: Dict[str, float]) -> Dict:
        """
        Get portfolio summary

        Args:
            current_prices: Dictionary mapping tickers to current prices

        Returns:
            Portfolio summary dictionary
        """
        positions_value = 0
        positions_list = []

        for ticker, pos in self.positions.items():
            current_price = current_prices.get(ticker, pos.avg_price)
            position_value = pos.get_value(current_price)
            profit_loss, profit_loss_pct = pos.get_profit_loss(current_price)

            positions_value += position_value
            positions_list.append({
                'ticker': ticker,
                'shares': pos.shares,
                'avg_price': pos.avg_price,
                'current_price': current_price,
                'value': position_value,
                'profit_loss': profit_loss,
                'profit_loss_pct': profit_loss_pct
            })

        total_value = self.cash + positions_value
        total_return = total_value - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100 if self.initial_capital > 0 else 0

        return {
            'cash': self.cash,
            'positions_value': positions_value,
            'total_value': total_value,
            'initial_capital': self.initial_capital,
            'total_return': total_return,
            'total_return_pct': total_return_pct,
            'positions': positions_list,
            'num_trades': len(self.trade_history)
        }

    def get_trade_history_df(self) -> pd.DataFrame:
        """Get trade history as DataFrame"""
        if not self.trade_history:
            return pd.DataFrame()

        return pd.DataFrame([trade.to_dict() for trade in self.trade_history])

    def reset_portfolio(self):
        """Reset portfolio to initial state"""
        self.cash = self.initial_capital
        self.positions = {}
        self.trade_history = []
        self.next_trade_id = 1
        self._save_data()

    def export_trades_csv(self, filename: str = "trade_history.csv"):
        """Export trade history to CSV"""
        df = self.get_trade_history_df()
        if not df.empty:
            df.to_csv(filename, index=False)
            return True, f"Exported {len(df)} trades to {filename}"
        return False, "No trades to export"
