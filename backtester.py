#!/usr/bin/env python3
"""
Backtesting System for Supertrend Strategies
Supports any strategy with buy/sell signals and calculates profit percentages.
"""

from data_fetcher import DataFetcher
from supertrend import calculate_supertrend, get_supertrend_signal
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import argparse
import sys
from typing import Dict, List, Tuple, Optional, Callable
import matplotlib.pyplot as plt
import seaborn as sns

class Backtester:
    """
    Universal backtesting system for any trading strategy.
    """
    
    def __init__(self, initial_capital: float = 100000, commission: float = 0.001):
        """
        Initialize backtester.
        
        Args:
            initial_capital: Starting capital in rupees
            commission: Commission rate (0.001 = 0.1%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.fetcher = DataFetcher()
        
    def get_signals(self, data: pd.DataFrame, strategy_func: Callable, **strategy_params) -> pd.DataFrame:
        """
        Get trading signals from any strategy function.
        
        Args:
            data: OHLC data
            strategy_func: Function that returns signals
            **strategy_params: Parameters for the strategy
            
        Returns:
            DataFrame with signals
        """
        return strategy_func(data, **strategy_params)
    
    def supertrend_strategy(self, data: pd.DataFrame, factor: float = 3.0, atr_period: int = 10) -> pd.DataFrame:
        """
        Supertrend strategy implementation.
        
        Args:
            data: OHLC data
            factor: Supertrend factor
            atr_period: ATR period
            
        Returns:
            DataFrame with signals
        """
        data_with_supertrend = calculate_supertrend(data, factor, atr_period)
        
        # Get signals
        signals = []
        for i in range(len(data_with_supertrend)):
            if i == 0:
                signals.append('NONE')
            else:
                current_trend = data_with_supertrend['in_uptrend'].iloc[i]
                previous_trend = data_with_supertrend['in_uptrend'].iloc[i-1]
                
                if not previous_trend and current_trend:
                    signals.append('BUY')
                elif previous_trend and not current_trend:
                    signals.append('SELL')
                else:
                    signals.append('NONE')
        
        data_with_supertrend['signal'] = signals
        return data_with_supertrend
    
    def run_backtest(self, ticker: str, strategy_func: Callable, 
                    start_date: Optional[str] = None, end_date: Optional[str] = None,
                    period: str = '2y', **strategy_params) -> Dict:
        """
        Run backtest for a single stock.
        
        Args:
            ticker: Stock ticker
            strategy_func: Strategy function to test
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            period: Data period if dates not specified
            **strategy_params: Strategy parameters
            
        Returns:
            Dictionary with backtest results
        """
        print(f"🔍 Running backtest for {ticker}...")
        
        # Fetch data
        if start_date and end_date:
            data = self.fetcher.fetch_ohlc(ticker, start=start_date, end=end_date, force_refresh=False)
        else:
            data = self.fetcher.fetch_ohlc(ticker, period=period, force_refresh=False)
        
        if data is None or data.empty:
            return {'error': f'No data available for {ticker}'}
        
        # Get signals
        data_with_signals = self.get_signals(data, strategy_func, **strategy_params)
        
        # Run simulation
        results = self._simulate_trading(data_with_signals, ticker)
        
        return results
    
    def _simulate_trading(self, data: pd.DataFrame, ticker: str) -> Dict:
        """
        Simulate trading based on signals.
        
        Args:
            data: DataFrame with OHLC and signals
            ticker: Stock ticker
            
        Returns:
            Dictionary with trading results
        """
        capital = self.initial_capital
        shares = 0
        trades = []
        trade_pairs = []  # Track complete buy-sell pairs
        current_buy_trade = None
        equity_curve = []
        
        for i, row in data.iterrows():
            price = row['Close']
            signal = row['signal']
            
            if signal == 'BUY' and shares == 0:
                # Buy signal - calculate shares to buy
                shares_to_buy = int(capital * 0.95 / price)  # Use 95% of capital
                if shares_to_buy > 0:
                    cost = shares_to_buy * price * (1 + self.commission)
                    if cost <= capital:
                        shares = shares_to_buy
                        capital -= cost
                        buy_trade = {
                            'date': i,
                            'action': 'BUY',
                            'price': price,
                            'shares': shares,
                            'cost': cost,
                            'capital': capital,
                            'total_value': capital + (shares * price)
                        }
                        trades.append(buy_trade)
                        current_buy_trade = buy_trade  # Store for pairing with sell
            
            elif signal == 'SELL' and shares > 0:
                # Sell signal
                proceeds = shares * price * (1 - self.commission)
                capital += proceeds
                sell_trade = {
                    'date': i,
                    'action': 'SELL',
                    'price': price,
                    'shares': shares,
                    'proceeds': proceeds,
                    'capital': capital,
                    'total_value': capital
                }
                trades.append(sell_trade)
                
                # Create trade pair with date range
                if current_buy_trade:
                    profit = proceeds - current_buy_trade['cost']
                    profit_pct = (profit / current_buy_trade['cost']) * 100
                    trade_pairs.append({
                        'entry_date': current_buy_trade['date'],
                        'exit_date': i,
                        'entry_price': current_buy_trade['price'],
                        'exit_price': price,
                        'shares': shares,
                        'entry_cost': current_buy_trade['cost'],
                        'exit_proceeds': proceeds,
                        'profit': profit,
                        'profit_pct': profit_pct,
                        'duration_days': (i - current_buy_trade['date']).days
                    })
                    current_buy_trade = None
                
                shares = 0
            
            # Calculate current portfolio value
            current_value = capital + (shares * price)
            equity_curve.append({
                'date': i,
                'capital': capital,
                'shares': shares,
                'price': price,
                'total_value': current_value,
                'signal': signal
            })
        
        # Calculate final results
        final_value = capital + (shares * data['Close'].iloc[-1])
        total_return = ((final_value - self.initial_capital) / self.initial_capital) * 100
        
        # Calculate buy and hold return
        buy_hold_return = ((data['Close'].iloc[-1] - data['Close'].iloc[0]) / data['Close'].iloc[0]) * 100
        
        # Calculate metrics
        metrics = self._calculate_metrics(equity_curve, trades, total_return, buy_hold_return)
        
        return {
            'ticker': ticker,
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'buy_hold_return': buy_hold_return,
            'trades': trades,
            'trade_pairs': trade_pairs,  # Add trade pairs with date ranges
            'equity_curve': equity_curve,
            'metrics': metrics
        }
    
    def _calculate_metrics(self, equity_curve: List, trades: List, 
                          total_return: float, buy_hold_return: float) -> Dict:
        """
        Calculate performance metrics.
        
        Args:
            equity_curve: List of daily portfolio values
            trades: List of trades
            total_return: Total return percentage
            buy_hold_return: Buy and hold return percentage
            
        Returns:
            Dictionary with metrics
        """
        if not equity_curve:
            return {}
        
        # Convert to DataFrame for easier calculations
        equity_df = pd.DataFrame(equity_curve)
        equity_df['returns'] = equity_df['total_value'].pct_change()
        
        # Basic metrics
        num_trades = len([t for t in trades if t['action'] in ['BUY', 'SELL']])
        winning_trades = 0
        losing_trades = 0
        total_profit = 0
        total_loss = 0
        
        # Calculate trade-by-trade performance
        for i in range(0, len(trades) - 1, 2):
            if i + 1 < len(trades):
                buy_trade = trades[i]
                sell_trade = trades[i + 1]
                
                if buy_trade['action'] == 'BUY' and sell_trade['action'] == 'SELL':
                    profit = sell_trade['proceeds'] - buy_trade['cost']
                    if profit > 0:
                        winning_trades += 1
                        total_profit += profit
                    else:
                        losing_trades += 1
                        total_loss += abs(profit)
        
        # Calculate advanced metrics
        win_rate = (winning_trades / num_trades * 100) if num_trades > 0 else 0
        avg_win = (total_profit / winning_trades) if winning_trades > 0 else 0
        avg_loss = (total_loss / losing_trades) if losing_trades > 0 else 0
        profit_factor = (total_profit / total_loss) if total_loss > 0 else float('inf')
        
        # Volatility and risk metrics
        if len(equity_df) > 1:
            volatility = equity_df['returns'].std() * np.sqrt(252) * 100  # Annualized
            max_drawdown = self._calculate_max_drawdown(equity_df['total_value'])
            sharpe_ratio = (total_return / volatility) if volatility > 0 else 0
        else:
            volatility = 0
            max_drawdown = 0
            sharpe_ratio = 0
        
        return {
            'num_trades': num_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'volatility': volatility,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'vs_buy_hold': total_return - buy_hold_return
        }
    
    def _calculate_max_drawdown(self, equity_curve: pd.Series) -> float:
        """
        Calculate maximum drawdown.
        
        Args:
            equity_curve: Series of portfolio values
            
        Returns:
            Maximum drawdown percentage
        """
        peak = equity_curve.expanding().max()
        drawdown = (equity_curve - peak) / peak * 100
        return abs(drawdown.min())
    
    def run_multiple_backtests(self, tickers: List[str], strategy_func: Callable,
                              **strategy_params) -> Dict:
        """
        Run backtests for multiple stocks.
        
        Args:
            tickers: List of stock tickers
            strategy_func: Strategy function
            **strategy_params: Strategy parameters
            
        Returns:
            Dictionary with combined results
        """
        print(f"🔍 Running backtests for {len(tickers)} stocks...")
        
        results = {}
        successful_tests = 0
        
        for i, ticker in enumerate(tickers, 1):
            print(f"   [{i}/{len(tickers)}] Testing {ticker}...")
            
            try:
                result = self.run_backtest(ticker, strategy_func, **strategy_params)
                if 'error' not in result:
                    results[ticker] = result
                    successful_tests += 1
            except Exception as e:
                print(f"   ❌ Error testing {ticker}: {e}")
        
        # Calculate aggregate metrics
        aggregate_results = self._calculate_aggregate_metrics(results)
        
        return {
            'individual_results': results,
            'aggregate_results': aggregate_results,
            'successful_tests': successful_tests,
            'total_tests': len(tickers)
        }
    
    def _calculate_aggregate_metrics(self, results: Dict) -> Dict:
        """
        Calculate aggregate metrics across all backtests.
        
        Args:
            results: Dictionary of individual backtest results
            
        Returns:
            Dictionary with aggregate metrics
        """
        if not results:
            return {}
        
        returns = [r['total_return'] for r in results.values()]
        buy_hold_returns = [r['buy_hold_return'] for r in results.values()]
        
        return {
            'avg_return': np.mean(returns),
            'median_return': np.median(returns),
            'best_return': max(returns),
            'worst_return': min(returns),
            'std_return': np.std(returns),
            'avg_buy_hold': np.mean(buy_hold_returns),
            'vs_buy_hold_avg': np.mean(returns) - np.mean(buy_hold_returns),
            'positive_returns': len([r for r in returns if r > 0]),
            'negative_returns': len([r for r in returns if r < 0]),
            'success_rate': len([r for r in returns if r > 0]) / len(returns) * 100
        }
    
    def print_results(self, results: Dict, detailed: bool = False, show_trades: bool = False):
        """
        Print backtest results.
        
        Args:
            results: Backtest results
            detailed: Whether to print detailed information
            show_trades: Whether to show all trades with date ranges
        """
        if 'error' in results:
            print(f"❌ {results['error']}")
            return
        
        print(f"\n📊 BACKTEST RESULTS: {results['ticker']}")
        print("=" * 60)
        
        # Basic results
        print(f"💰 Initial Capital: ₹{results['initial_capital']:,.2f}")
        print(f"💰 Final Value: ₹{results['final_value']:,.2f}")
        print(f"📈 Total Return: {results['total_return']:.2f}%")
        print(f"📊 Buy & Hold Return: {results['buy_hold_return']:.2f}%")
        print(f"🎯 vs Buy & Hold: {results['metrics']['vs_buy_hold']:.2f}%")
        
        # Trading date range analysis
        if results['trade_pairs']:
            first_trade_date = min(trade['entry_date'] for trade in results['trade_pairs'])
            last_trade_date = max(trade['exit_date'] for trade in results['trade_pairs'])
            trading_duration = (last_trade_date - first_trade_date).days
            
            print(f"\n📅 TRADING PERIOD ANALYSIS:")
            print(f"   First Trade Date: {first_trade_date.strftime('%Y-%m-%d')}")
            print(f"   Last Trade Date: {last_trade_date.strftime('%Y-%m-%d')}")
            print(f"   Trading Period: {trading_duration} days ({trading_duration/365.25:.1f} years)")
            
            # Calculate buy & hold return from first trade to current
            if len(results['equity_curve']) > 0:
                current_date = results['equity_curve'][-1]['date']
                current_price = results['equity_curve'][-1]['price']
                
                # Find the price on the first trade date
                first_trade_price = None
                for entry in results['equity_curve']:
                    if entry['date'] >= first_trade_date:
                        first_trade_price = entry['price']
                        break
                
                if first_trade_price and first_trade_price > 0:
                    trade_period_buy_hold = ((current_price - first_trade_price) / first_trade_price) * 100
                    print(f"   Buy & Hold (from first trade): {trade_period_buy_hold:.2f}%")
                    print(f"   Strategy vs Buy & Hold (trading period): {results['total_return'] - trade_period_buy_hold:.2f}%")
        
        # Trading metrics
        metrics = results['metrics']
        print(f"\n📈 TRADING METRICS:")
        print(f"   Total Trades: {metrics['num_trades']}")
        print(f"   Winning Trades: {metrics['winning_trades']}")
        print(f"   Losing Trades: {metrics['losing_trades']}")
        print(f"   Win Rate: {metrics['win_rate']:.1f}%")
        print(f"   Profit Factor: {metrics['profit_factor']:.2f}")
        
        # Risk metrics
        print(f"\n⚠️ RISK METRICS:")
        print(f"   Volatility: {metrics['volatility']:.2f}%")
        print(f"   Max Drawdown: {metrics['max_drawdown']:.2f}%")
        print(f"   Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
        
        # Show trade pairs with date ranges if requested
        if show_trades and results['trade_pairs']:
            print(f"\n📅 COMPLETE TRADE HISTORY (with date ranges):")
            print("-" * 120)
            print(f"{'Entry Date':<12} {'Exit Date':<12} {'Entry Price':<12} {'Exit Price':<12} {'Shares':<8} {'Profit/Loss':<12} {'Return %':<10} {'Duration':<10}")
            print("-" * 120)
            
            total_profit = 0
            for trade in results['trade_pairs']:
                entry_date = trade['entry_date'].strftime('%Y-%m-%d')
                exit_date = trade['exit_date'].strftime('%Y-%m-%d')
                entry_price = trade['entry_price']
                exit_price = trade['exit_price']
                shares = trade['shares']
                profit = trade['profit']
                profit_pct = trade['profit_pct']
                duration = trade['duration_days']
                
                total_profit += profit
                
                # Color coding for profit/loss
                profit_str = f"₹{profit:,.2f}"
                return_str = f"{profit_pct:.2f}%"
                
                if profit >= 0:
                    profit_str = f"✅ {profit_str}"
                    return_str = f"✅ {return_str}"
                else:
                    profit_str = f"❌ {profit_str}"
                    return_str = f"❌ {return_str}"
                
                print(f"{entry_date:<12} {exit_date:<12} ₹{entry_price:<10.2f} ₹{exit_price:<10.2f} {shares:<8} {profit_str:<12} {return_str:<10} {duration:<10}d")
            
            print("-" * 120)
            print(f"📊 Total Profit/Loss: ₹{total_profit:,.2f}")
            print(f"📈 Average Return per Trade: {(total_profit / len(results['trade_pairs'])):.2f}%")
        
        elif detailed and results['trades']:
            print(f"\n📅 TRADE HISTORY:")
            print("-" * 80)
            print(f"{'Date':<12} {'Action':<6} {'Price':<10} {'Shares':<8} {'Value':<12} {'Return':<8}")
            print("-" * 80)
            
            for trade in results['trades']:
                action = trade['action']
                price = trade['price']
                shares = trade.get('shares', 0)
                value = trade['total_value']
                
                if action == 'BUY':
                    cost = trade['cost']
                    print(f"{trade['date'].strftime('%Y-%m-%d'):<12} {action:<6} ₹{price:<8.2f} {shares:<8} ₹{value:<10.2f} -")
                else:
                    proceeds = trade['proceeds']
                    print(f"{trade['date'].strftime('%Y-%m-%d'):<12} {action:<6} ₹{price:<8.2f} {shares:<8} ₹{value:<10.2f} -")

def main():
    """Main function with command line arguments."""
    parser = argparse.ArgumentParser(description='Backtesting System for Trading Strategies')
    parser.add_argument('--ticker', '-t', help='Stock ticker to backtest')
    parser.add_argument('--tickers', '-l', nargs='+', help='Multiple tickers to backtest')
    parser.add_argument('--factor', '-f', type=float, default=3.0, help='Supertrend factor')
    parser.add_argument('--atr', '-a', type=int, default=10, help='ATR period')
    parser.add_argument('--period', '-p', default='2y', help='Data period')
    parser.add_argument('--capital', '-c', type=float, default=100000, help='Initial capital')
    parser.add_argument('--commission', '-m', type=float, default=0.001, help='Commission rate')
    parser.add_argument('--detailed', '-d', action='store_true', help='Show detailed results')
    parser.add_argument('--trades', action='store_true', help='Show all trades with date ranges')
    parser.add_argument('--export', '-e', action='store_true', help='Export results to CSV')
    
    args = parser.parse_args()
    
    # Initialize backtester
    backtester = Backtester(initial_capital=args.capital, commission=args.commission)
    
    if args.ticker:
        # Single stock backtest
        results = backtester.run_backtest(
            args.ticker, 
            backtester.supertrend_strategy,
            period=args.period,
            factor=args.factor,
            atr_period=args.atr
        )
        backtester.print_results(results, args.detailed, args.trades)
        
        if args.export:
            # Export results
            df = pd.DataFrame(results['equity_curve'])
            filename = f"backtest_{args.ticker}_{args.factor}_{args.atr}_{args.period}.csv"
            df.to_csv(filename, index=False)
            print(f"\n💾 Exported results to: {filename}")
            
            # Export trade pairs if available
            if 'trade_pairs' in results and results['trade_pairs']:
                trades_df = pd.DataFrame(results['trade_pairs'])
                trades_filename = f"trades_{args.ticker}_{args.factor}_{args.atr}_{args.period}.csv"
                trades_df.to_csv(trades_filename, index=False)
                print(f"💾 Exported trade history to: {trades_filename}")
    
    elif args.tickers:
        # Multiple stocks backtest
        results = backtester.run_multiple_backtests(
            args.tickers,
            backtester.supertrend_strategy,
            period=args.period,
            factor=args.factor,
            atr_period=args.atr
        )
        
        # Print aggregate results
        agg = results['aggregate_results']
        print(f"\n📊 AGGREGATE RESULTS ({results['successful_tests']}/{results['total_tests']} stocks)")
        print("=" * 60)
        print(f"📈 Average Return: {agg['avg_return']:.2f}%")
        print(f"📊 Median Return: {agg['median_return']:.2f}%")
        print(f"🏆 Best Return: {agg['best_return']:.2f}%")
        print(f"📉 Worst Return: {agg['worst_return']:.2f}%")
        print(f"📊 Buy & Hold Average: {agg['avg_buy_hold']:.2f}%")
        print(f"🎯 vs Buy & Hold: {agg['vs_buy_hold_avg']:.2f}%")
        print(f"✅ Success Rate: {agg['success_rate']:.1f}%")
        
        if args.export:
            # Export aggregate results
            summary_data = []
            for ticker, result in results['individual_results'].items():
                summary_data.append({
                    'ticker': ticker,
                    'total_return': result['total_return'],
                    'buy_hold_return': result['buy_hold_return'],
                    'vs_buy_hold': result['metrics']['vs_buy_hold'],
                    'num_trades': result['metrics']['num_trades'],
                    'win_rate': result['metrics']['win_rate'],
                    'max_drawdown': result['metrics']['max_drawdown']
                })
            
            df = pd.DataFrame(summary_data)
            filename = f"backtest_summary_{args.factor}_{args.atr}_{args.period}.csv"
            df.to_csv(filename, index=False)
            print(f"\n💾 Exported summary to: {filename}")
    
    else:
        # Demo mode
        print("🔍 BACKTESTING SYSTEM - DEMO MODE")
        print("=" * 60)
        print("Usage examples:")
        print("  python backtester.py --ticker RELIANCE.NS --factor 3.0 --atr 10")
        print("  python backtester.py --tickers RELIANCE.NS TCS.NS HDFCBANK.NS --period 1y")
        print("  python backtester.py --ticker TATAMOTORS.NS --factor 2.5 --atr 7 --detailed")
        print("  python backtester.py --ticker RELIANCE.NS --trades --export")
        print("\nRunning demo with RELIANCE.NS...\n")
        
        results = backtester.run_backtest(
            "RELIANCE.NS",
            backtester.supertrend_strategy,
            period="1y",
            factor=3.0,
            atr_period=10
        )
        backtester.print_results(results, detailed=True, show_trades=True)

if __name__ == "__main__":
    main() 