# Backtesting System - Usage Guide

## 🎯 What is the Backtesting System?

The Backtesting System is a comprehensive tool that simulates trading strategies on historical data to calculate profit percentages and performance metrics. It's designed to work with any strategy we build in the future.

## 🚀 Key Features

- ✅ **Universal Strategy Support** - Works with any strategy function
- ✅ **Profit Calculation** - Calculates total returns, win rates, profit factors
- ✅ **Risk Metrics** - Volatility, max drawdown, Sharpe ratio
- ✅ **Buy & Hold Comparison** - Compare strategy vs buy & hold
- ✅ **Multiple Stocks** - Test strategies across multiple stocks
- ✅ **CSV Export** - Export detailed results for analysis
- ✅ **Commission Handling** - Realistic trading costs
- ✅ **Position Sizing** - Intelligent capital allocation

## 📋 Usage Examples

### 1. Single Stock Backtest
```bash
# Basic backtest with default settings
python backtester.py --ticker RELIANCE.NS

# Custom parameters
python backtester.py --ticker ANGELONE.NS --factor 3 --atr 10 --period 1y

# Detailed results with trade history
python backtester.py --ticker RELIANCE.NS --detailed

# Custom capital and commission
python backtester.py --ticker RELIANCE.NS --capital 50000 --commission 0.002
```

### 2. Multiple Stocks Backtest
```bash
# Test multiple stocks
python backtester.py --tickers RELIANCE.NS TCS.NS HDFCBANK.NS --period 1y

# Export results to CSV
python backtester.py --tickers RELIANCE.NS TCS.NS HDFCBANK.NS --export
```

### 3. Strategy Comparison
```bash
# Compare different Supertrend settings
python backtester.py --ticker RELIANCE.NS --factor 2.0 --atr 7
python backtester.py --ticker RELIANCE.NS --factor 3.0 --atr 10
python backtester.py --ticker RELIANCE.NS --factor 4.0 --atr 15
```

## 📊 Understanding the Results

### Sample Output
```
📊 BACKTEST RESULTS: RELIANCE.NS
============================================================
💰 Initial Capital: ₹100,000.00
💰 Final Value: ₹116,640.43
📈 Total Return: 16.64%
📊 Buy & Hold Return: 23.94%
🎯 vs Buy & Hold: -7.30%

📈 TRADING METRICS:
   Total Trades: 3
   Winning Trades: 0
   Losing Trades: 1
   Win Rate: 0.0%
   Profit Factor: 0.00

⚠️ RISK METRICS:
   Volatility: 18.72%
   Max Drawdown: 7.36%
   Sharpe Ratio: 0.89
```

### Key Metrics Explained

#### **Basic Results:**
- **Initial Capital**: Starting investment amount
- **Final Value**: Portfolio value at end of period
- **Total Return**: Strategy return percentage
- **Buy & Hold Return**: Simple buy and hold return
- **vs Buy & Hold**: Strategy performance vs buy & hold

#### **Trading Metrics:**
- **Total Trades**: Number of buy/sell transactions
- **Winning Trades**: Profitable trades
- **Losing Trades**: Loss-making trades
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Total profit / Total loss

#### **Risk Metrics:**
- **Volatility**: Annualized standard deviation of returns
- **Max Drawdown**: Largest peak-to-trough decline
- **Sharpe Ratio**: Risk-adjusted return measure

## ⚙️ Parameter Guide

### Strategy Parameters
- **factor**: Supertrend factor (1.0-10.0)
  - Lower = more sensitive, more trades
  - Higher = less sensitive, fewer trades
- **atr**: ATR period (5-20)
  - Lower = more responsive to volatility
  - Higher = smoother signals

### Backtest Parameters
- **period**: Data period (30d, 90d, 1y, 2y, 5y)
- **capital**: Initial investment amount
- **commission**: Trading commission rate (0.001 = 0.1%)

## 🎯 Performance Interpretation

### Return Analysis
- **Positive vs Buy & Hold**: Strategy outperforms buy & hold
- **Negative vs Buy & Hold**: Strategy underperforms buy & hold
- **High Total Return**: Good absolute performance
- **Low Volatility**: Stable performance

### Trading Quality
- **High Win Rate (>60%)**: Good trade selection
- **High Profit Factor (>2.0)**: Good risk/reward ratio
- **Low Max Drawdown (<10%)**: Good risk management
- **High Sharpe Ratio (>1.0)**: Good risk-adjusted returns

### Strategy Assessment
- **Conservative (factor 4.0+)**: Fewer trades, higher reliability
- **Balanced (factor 3.0)**: Moderate trades, balanced approach
- **Aggressive (factor 2.0-)**: More trades, higher sensitivity

## 📈 Real Results Analysis

### Sample Results from Testing:

#### **RELIANCE.NS (1 year, factor 3.0, ATR 10):**
- **Total Return**: 16.64%
- **Buy & Hold**: 23.94%
- **vs Buy & Hold**: -7.30%
- **Trades**: 3
- **Win Rate**: 0.0%
- **Max Drawdown**: 7.36%

#### **TATAMOTORS.NS (1 year, factor 2.5, ATR 7):**
- **Total Return**: 4.31%
- **Buy & Hold**: 1.77%
- **vs Buy & Hold**: +2.55%
- **Trades**: 4
- **Win Rate**: 25.0%
- **Max Drawdown**: 8.27%

### Key Insights:
1. **Supertrend underperformed buy & hold** on RELIANCE in this period
2. **More sensitive settings** (factor 2.5) performed better on TATAMOTORS
3. **Volatile stocks** may benefit from more sensitive settings
4. **Low trade frequency** suggests stable market conditions

## 🔍 Advanced Analysis

### 1. Parameter Optimization
```bash
# Test different factor values
for factor in 2.0 2.5 3.0 3.5 4.0; do
    python backtester.py --ticker RELIANCE.NS --factor $factor --atr 10
done

# Test different ATR periods
for atr in 7 10 14 20; do
    python backtester.py --ticker RELIANCE.NS --factor 3.0 --atr $atr
done
```

### 2. Market Condition Analysis
```bash
# Test different time periods
python backtester.py --ticker RELIANCE.NS --period 30d
python backtester.py --ticker RELIANCE.NS --period 90d
python backtester.py --ticker RELIANCE.NS --period 1y
python backtester.py --ticker RELIANCE.NS --period 2y
```

### 3. Sector Analysis
```bash
# Test banking stocks
python backtester.py --tickers HDFCBANK.NS ICICIBANK.NS AXISBANK.NS --export

# Test tech stocks
python backtester.py --tickers TCS.NS INFY.NS WIPRO.NS --export
```

## 📊 CSV Export Analysis

### Individual Stock Export
```csv
date,capital,shares,price,total_value,signal
2025-01-01,100000,0,1200.00,100000,NONE
2025-01-02,100000,0,1210.00,100000,BUY
```

### Summary Export
```csv
ticker,total_return,buy_hold_return,vs_buy_hold,num_trades,win_rate,max_drawdown
RELIANCE.NS,16.64,23.94,-7.30,3,0.0,7.36
TCS.NS,-0.60,-10.83,10.23,1,0.0,5.65
```

### Post-Processing Ideas:
- **Sort by total return** to find best performers
- **Filter by win rate** to find consistent strategies
- **Group by sector** for sector analysis
- **Calculate correlation** between returns

## 🎯 Strategy Development

### Adding New Strategies
The backtesting system is designed to work with any strategy function:

```python
def my_strategy(data: pd.DataFrame, param1: float, param2: int) -> pd.DataFrame:
    """Custom strategy implementation."""
    # Your strategy logic here
    # Must return DataFrame with 'signal' column (BUY/SELL/NONE)
    return data_with_signals

# Use in backtester
results = backtester.run_backtest(
    ticker="RELIANCE.NS",
    strategy_func=my_strategy,
    param1=1.5,
    param2=20
)
```

### Strategy Requirements:
- **Input**: OHLC DataFrame
- **Output**: DataFrame with 'signal' column
- **Signals**: 'BUY', 'SELL', 'NONE'
- **Parameters**: Any number of strategy parameters

## 🚨 Important Notes

### Limitations
- **Historical data only**: Past performance doesn't guarantee future results
- **No slippage**: Assumes perfect execution at closing prices
- **No market impact**: Assumes trades don't affect prices
- **Fixed position size**: Uses 95% of capital for each trade

### Best Practices
- **Test multiple time periods**: Avoid overfitting to specific periods
- **Use realistic commissions**: Include trading costs
- **Compare vs buy & hold**: Always benchmark performance
- **Consider market conditions**: Different strategies work in different markets

### Risk Management
- **Max drawdown**: Monitor maximum losses
- **Volatility**: Consider risk-adjusted returns
- **Win rate**: Focus on consistent performance
- **Profit factor**: Ensure good risk/reward ratio

## 📞 Troubleshooting

### Common Issues
1. **No trades generated**: Try more sensitive parameters
2. **Poor performance**: Test different time periods or parameters
3. **High volatility**: Consider more conservative settings
4. **Low win rate**: Strategy may need refinement

### Performance Tips
- Use shorter periods for faster testing
- Export results for detailed analysis
- Test multiple stocks for robustness
- Compare different parameter combinations

## 🎯 Quick Start Checklist

1. **Choose stock**: Start with a well-known stock
2. **Set parameters**: Use default factor=3.0, atr=10
3. **Run backtest**: `python backtester.py --ticker RELIANCE.NS`
4. **Review results**: Check total return vs buy & hold
5. **Test variations**: Try different parameters
6. **Export results**: Use `--export` for detailed analysis
7. **Compare strategies**: Test multiple stocks and settings

The Backtesting System is your powerful tool for validating trading strategies and optimizing parameters for maximum profitability! 