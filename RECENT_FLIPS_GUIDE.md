# Recent Signal Flips Scanner - Usage Guide

## 🎯 What is Recent Flips Scanner?

The Recent Flips Scanner finds stocks that have **flipped their Supertrend signals** in recent days. This is extremely useful for:

- 🚀 **Finding fresh trading opportunities** - Stocks that just changed trend
- 📊 **Market momentum analysis** - See which stocks are gaining/losing momentum
- ⚡ **Quick screening** - Identify actionable signals without manual analysis
- 📈 **Sector rotation** - Find which sectors are showing trend changes

## 🚀 Key Features

- ✅ **Customizable time window** - Look back 1-30 days for flips
- ✅ **Adjustable sensitivity** - Fine-tune factor and ATR for different strategies
- ✅ **Batch processing** - Scan hundreds of stocks quickly
- ✅ **CSV export** - Save results for further analysis
- ✅ **Progress tracking** - Real-time progress updates
- ✅ **Error handling** - Gracefully handles delisted/suspended stocks

## 📋 Usage Examples

### 1. Basic Recent Flips Search
```bash
# Find flips in last 2 days (default)
python recent_flips.py

# Find flips in last 7 days
python recent_flips.py --days 7

# Find flips in last 1 day (very recent)
python recent_flips.py --days 1
```

### 2. Custom Sensitivity Settings
```bash
# More sensitive (more signals)
python recent_flips.py --days 7 --factor 2.0 --atr 7

# Less sensitive (fewer, more reliable signals)
python recent_flips.py --days 7 --factor 4.0 --atr 15

# Balanced approach
python recent_flips.py --days 7 --factor 3.0 --atr 10
```

### 3. Export Results
```bash
# Export to CSV for further analysis
python recent_flips.py --days 7 --factor 2.0 --atr 7 --export

# Check more stocks and export
python recent_flips.py --days 7 --max-stocks 200 --export
```

### 4. Interactive Mode
```bash
# Guided setup with prompts
python recent_flips.py --interactive
```

## 📊 Understanding the Output

### Sample Output
```
📅 RECENT FLIPS (Last 7 days):
------------------------------------------------------------------------------------------
Ticker          Date         Signal Price      ATR      Days Ago Change
------------------------------------------------------------------------------------------
ANSALAPI.NS     2025-07-02   🟢 BUY  ₹4.35     0.11     1        DOWN→UP
APOLLOTYRE.NS   2025-07-02   🟢 BUY  ₹466.80   10.51    1        DOWN→UP
AARTIDRUGS.NS   2025-07-01   🟢 BUY  ₹469.65   16.30    2        DOWN→UP
AAKASH.NS       2025-06-30   🔴 SELL ₹10.37    0.93     3        UP→DOWN

📊 FLIP STATISTICS:
   Total flips: 15
   BUY flips: 13
   SELL flips: 2
   Success rate: 17.4% of stocks had flips
```

### Key Information
- **🟢 BUY**: Trend flipped from DOWN→UP (bullish)
- **🔴 SELL**: Trend flipped from UP→DOWN (bearish)
- **Days Ago**: How many days since the flip occurred
- **ATR**: Average True Range (volatility measure)
- **Success Rate**: Percentage of stocks that had flips

## ⚙️ Parameter Guide

### Days Back
- **1-2 days**: Very recent flips, immediate action needed
- **3-7 days**: Recent flips, good for short-term trading
- **8-14 days**: Medium-term flips, position trading
- **15+ days**: Older flips, trend confirmation

### Supertrend Factor
- **1.5-2.0**: Very sensitive, many signals (day trading)
- **2.0-3.0**: Sensitive, frequent signals (swing trading)
- **3.0-4.0**: Balanced, moderate signals (position trading)
- **4.0+**: Conservative, few signals (long-term)

### ATR Period
- **5-7**: More responsive to recent volatility
- **8-12**: Balanced volatility response
- **13-20**: Smoother, less noise

## 🎯 Trading Strategies

### 1. Day Trading (Very Recent Flips)
```bash
python recent_flips.py --days 1 --factor 2.0 --atr 7 --max-stocks 200
```
- Look for flips in last 1-2 days
- Use lower factor (2.0-2.5) for sensitivity
- Focus on high-volume stocks
- Quick entry/exit strategy

### 2. Swing Trading (Recent Flips)
```bash
python recent_flips.py --days 3 --factor 3.0 --atr 10 --max-stocks 100
```
- Look for flips in last 3-7 days
- Use balanced factor (3.0-3.5)
- Hold positions for days to weeks
- Good for momentum trading

### 3. Position Trading (Medium-term Flips)
```bash
python recent_flips.py --days 7 --factor 4.0 --atr 15 --max-stocks 50
```
- Look for flips in last 7-14 days
- Use higher factor (4.0+) for reliability
- Hold positions for weeks to months
- Focus on quality signals

## 🔍 Advanced Analysis Tips

### 1. Compare Different Settings
```bash
# Test sensitivity levels
python recent_flips.py --days 7 --factor 2.0 --atr 7
python recent_flips.py --days 7 --factor 3.0 --atr 10
python recent_flips.py --days 7 --factor 4.0 --atr 15
```

### 2. Market Timing
```bash
# Morning scan (check yesterday's flips)
python recent_flips.py --days 1 --factor 3.0 --atr 10

# Weekly review (check week's flips)
python recent_flips.py --days 7 --factor 3.0 --atr 10 --export
```

### 3. Sector Analysis
```bash
# Focus on specific sectors by filtering CSV results
python recent_flips.py --days 7 --export
# Then filter CSV by sector/company names
```

## 📈 Interpretation Guidelines

### Signal Quality Indicators
- **Recent flips (1-2 days)**: Most actionable, immediate attention needed
- **Medium flips (3-7 days)**: Still relevant, good for swing trading
- **Older flips (8+ days)**: May have already moved, confirm with other indicators

### Risk Management
- **Always use stop-loss**: Based on ATR or support/resistance
- **Position sizing**: Smaller positions for more sensitive settings
- **Confirmation**: Use multiple timeframes or indicators
- **Volume**: Prefer high-volume stocks for better liquidity

### Market Conditions
- **High flip rate (>15%)**: Volatile market, more opportunities
- **Low flip rate (<5%)**: Stable market, fewer opportunities
- **BUY vs SELL ratio**: Market sentiment indicator

## 🛠️ Performance Optimization

### Speed Tips
- Use shorter periods (30d vs 90d) for faster scanning
- Limit max_stocks for quick results
- Use cached data (don't force refresh unless needed)

### Accuracy Tips
- Use longer periods for more data points
- Higher factor for more reliable signals
- Check multiple timeframes for confirmation

## 📊 CSV Export Analysis

The exported CSV contains:
```csv
ticker,flip_date,signal,price,atr,upper_band,lower_band,days_since,trend_change
ANSALAPI.NS,2025-07-02,BUY,4.35,0.11,4.32,4.10,1,DOWN→UP
```

### Post-Processing Ideas
- Filter by price range (penny stocks vs large caps)
- Sort by ATR (volatility analysis)
- Group by sector (sector rotation analysis)
- Calculate price change since flip

## 🚨 Important Notes

### Limitations
- **Historical data only**: Doesn't predict future flips
- **No fundamental analysis**: Pure technical indicator
- **Market dependent**: Works best in trending markets
- **False signals**: Can occur in sideways markets

### Best Practices
- **Combine with other indicators**: RSI, MACD, volume
- **Check market conditions**: Overall trend and volatility
- **Risk management**: Always use stop-loss
- **Regular monitoring**: Run scans daily/weekly

## 📞 Troubleshooting

### Common Issues
1. **No flips found**: Try longer time period or more sensitive settings
2. **Too many flips**: Use higher factor or shorter time period
3. **Network errors**: Check internet connection, retry later
4. **Slow performance**: Reduce max_stocks or use shorter period

### Error Handling
- Delisted stocks are automatically skipped
- Network timeouts are handled gracefully
- Progress tracking shows completion status
- Error count is reported in summary

## 🎯 Quick Start Checklist

1. **Choose time window**: Start with 7 days
2. **Set sensitivity**: Start with factor 3.0, ATR 10
3. **Run scan**: `python recent_flips.py --days 7`
4. **Review results**: Check flip statistics and recent flips
5. **Export if needed**: Add `--export` flag
6. **Analyze further**: Use CSV for detailed analysis
7. **Adjust settings**: Fine-tune based on results

The Recent Flips Scanner is your go-to tool for finding fresh trading opportunities and market momentum shifts! 