# Historical Supertrend Signals Analysis - Usage Guide

## 🚀 Enhanced Features

The historical signals analysis tool now supports:

- ✅ **Custom stock selection** - Analyze any NSE stock
- ✅ **Adjustable ATR settings** - Fine-tune sensitivity (factor & ATR period)
- ✅ **Flexible timeframes** - 30d, 90d, 365d, 2y, etc.
- ✅ **CSV export** - Save results for further analysis
- ✅ **Batch analysis** - Analyze multiple stocks at once
- ✅ **Interactive mode** - User-friendly prompts

## 📋 Usage Examples

### 1. Basic Analysis (Single Stock)
```bash
# Analyze RELIANCE with default settings
python historical_signals.py --ticker RELIANCE.NS

# Analyze with custom parameters
python historical_signals.py --ticker TATAMOTORS.NS --factor 2.5 --atr 7 --period 90d
```

### 2. Export Results to CSV
```bash
# Export signals to CSV file
python historical_signals.py --ticker TATAMOTORS.NS --factor 2.5 --atr 7 --period 90d --export
```

### 3. Batch Analysis (Multiple Stocks)
```bash
# Analyze multiple stocks with same parameters
python historical_signals.py --batch RELIANCE.NS TCS.NS HDFCBANK.NS --factor 3.0 --atr 10 --period 90d
```

### 4. Interactive Mode
```bash
# Start interactive mode for guided analysis
python historical_signals.py --interactive
```

### 5. Different Timeframes
```bash
# Short-term analysis (30 days)
python historical_signals.py --ticker RELIANCE.NS --period 30d

# Medium-term analysis (90 days)
python historical_signals.py --ticker RELIANCE.NS --period 90d

# Long-term analysis (2 years)
python historical_signals.py --ticker RELIANCE.NS --period 2y
```
# Show all trades with date ranges
```bash
python backtester.py --ticker RELIANCE.NS --trades
```

# Export results and trade history
```bash
python backtester.py --ticker TCS.NS --trades --export
```
# Multiple stocks with trade details
```bash
python backtester.py --tickers RELIANCE.NS TCS.NS --trades --period 1y
```
## ⚙️ Parameter Guide

### Supertrend Factor
- **Default**: 3.0
- **Range**: 1.0 - 10.0
- **Lower values** (1.5-2.5): More sensitive, more signals
- **Higher values** (3.0-5.0): Less sensitive, fewer signals

### ATR Period
- **Default**: 10
- **Range**: 5 - 20
- **Lower values** (5-7): More responsive to recent volatility
- **Higher values** (10-20): Smoother, less noise

### Data Periods
- **30d**: Last 30 days (short-term)
- **90d**: Last 90 days (medium-term)
- **365d**: Last year (long-term)
- **2y**: Last 2 years (very long-term)

## 📊 Understanding the Output

### Signal Types
- 🟢 **BUY**: Trend flipped from DOWN→UP
- 🔴 **SELL**: Trend flipped from UP→DOWN
- ⚪ **NONE**: No trend change

### Key Metrics
- **Signal Frequency**: Percentage of days with signals
- **Average Days Between Signals**: How often signals occur
- **Current Trend**: UPTREND or DOWNTREND
- **Days Since Last Signal**: How long since last signal

### CSV Export Format
```csv
date,signal,price,atr,upper_band,lower_band,trend_change
2025-06-16,SELL,686.65,20.30,741.97,699.07,UP→DOWN
```

## 🎯 Trading Strategy Examples

### 1. Conservative Strategy (Long-term)
```bash
python historical_signals.py --ticker RELIANCE.NS --factor 4.0 --atr 15 --period 2y
```
- Fewer signals, higher reliability
- Good for swing trading

### 2. Aggressive Strategy (Short-term)
```bash
python historical_signals.py --ticker TATAMOTORS.NS --factor 2.0 --atr 7 --period 30d
```
- More signals, higher frequency
- Good for day trading

### 3. Balanced Strategy (Medium-term)
```bash
python historical_signals.py --ticker TCS.NS --factor 3.0 --atr 10 --period 90d
```
- Balanced signal frequency
- Good for position trading

## 🔍 Advanced Analysis Tips

### 1. Compare Different Settings
```bash
# Test different factors for same stock
python historical_signals.py --ticker RELIANCE.NS --factor 2.0 --atr 10 --period 90d
python historical_signals.py --ticker RELIANCE.NS --factor 3.0 --atr 10 --period 90d
python historical_signals.py --ticker RELIANCE.NS --factor 4.0 --atr 10 --period 90d
```

### 2. Sector Analysis
```bash
# Analyze banking stocks
python historical_signals.py --batch HDFCBANK.NS ICICIBANK.NS AXISBANK.NS --period 90d

# Analyze tech stocks
python historical_signals.py --batch TCS.NS INFY.NS WIPRO.NS --period 90d
```

### 3. Volatility Analysis
```bash
# High volatility stocks (lower factor)
python historical_signals.py --ticker TATAMOTORS.NS --factor 2.0 --atr 7

# Low volatility stocks (higher factor)
python historical_signals.py --ticker TCS.NS --factor 4.0 --atr 15
```

## 📈 Interpretation Guidelines

### Signal Quality Indicators
- **High ATR**: More volatile, signals may be less reliable
- **Low ATR**: Less volatile, signals may be more reliable
- **Recent signals**: More relevant for current trading
- **Signal frequency**: Higher frequency = more trading opportunities

### Risk Management
- **Always use stop-loss**: Based on ATR or support/resistance
- **Position sizing**: Based on volatility (ATR)
- **Multiple timeframes**: Confirm signals across different periods
- **Sector correlation**: Consider market conditions

## 🛠️ Troubleshooting

### Common Issues
1. **No data available**: Check ticker symbol format (add .NS if needed)
2. **No signals found**: Try lower factor or shorter ATR period
3. **Too many signals**: Try higher factor or longer ATR period
4. **Network errors**: Check internet connection, retry later

### Performance Tips
- Use shorter periods for faster analysis
- Batch analysis for multiple stocks
- Export to CSV for offline analysis
- Cache data to avoid repeated downloads

## 📞 Support

For issues or questions:
1. Check the log files in `logs/` directory
2. Verify ticker symbols in `Ticker_List_NSE_India.csv`
3. Test with known working stocks first
4. Use interactive mode for guided analysis 