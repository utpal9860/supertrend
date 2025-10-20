# Chart Pattern Scanner with Trading Signals

A comprehensive Python tool for detecting chart patterns in stock data and generating trading signals with proper risk management. This scanner identifies well-known technical patterns and provides detailed entry/exit strategies for each pattern type.

## Features

### Pattern Detection
- **Double Top/Bottom**: Reversal patterns with two similar peaks/troughs
- **Head and Shoulders**: Complex reversal pattern with three peaks
- **Ascending Triangle**: Bullish continuation pattern
- **Descending Triangle**: Bearish continuation pattern

### Trading Signals
Each detected pattern generates a complete trading signal with:

- **Entry Price**: Optimal entry point based on pattern breakout
- **Stop Loss**: Risk management level with buffer
- **Multiple Targets**: 1:1, 1:2, 1:3 risk-reward ratios plus extended targets
- **Risk-Reward Ratio**: Calculated for each signal
- **Signal Type**: BUY/SELL based on pattern direction
- **Detailed Reasoning**: Explanation for each level

### Risk Management
- **Minimum Risk-Reward**: 1:1 ratio minimum
- **Stop Loss Buffers**: 2% buffer for safety
- **Multiple Targets**: Partial profit-taking opportunities
- **Pattern-Specific Logic**: Each pattern has unique entry/exit rules

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Pattern Detection
```bash
# Scan single stock for specific patterns
python scanner.py --stock AAPL --patterns double_top double_bottom --plot

# Scan multiple stocks from file
python scanner.py --file stocks.txt --patterns all --period 1y

# Scan with custom period
python scanner.py --stock TSLA --patterns head_and_shoulders --period 3mo
```

### Trading Signal Examples

#### Double Bottom (Bullish Reversal)
```
✅ Double Bottom detected (confidence: 0.85)
   📅 Formation Period: 2024-01-15 to 2024-03-20
   💰 TRADING SIGNAL:
      Signal: BUY
      Entry: 150.00
      Stop Loss: 145.50
      Risk-Reward Ratio: 2.5
      Targets: 155.00, 160.00, 165.00, 175.00
      Entry Reason: Break above neckline (peak between troughs)
      Stop Loss Reason: Below second trough with 2% buffer
```

#### Double Top (Bearish Reversal)
```
✅ Double Top detected (confidence: 0.90)
   💰 TRADING SIGNAL:
      Signal: SELL
      Entry: 200.00
      Stop Loss: 205.00
      Risk-Reward Ratio: 3.0
      Targets: 195.00, 190.00, 185.00, 175.00
      Entry Reason: Break below neckline (trough between peaks)
      Stop Loss Reason: Above second peak with 2% buffer
```

#### Ascending Triangle (Bullish Continuation)
```
✅ Ascending Triangle detected (confidence: 0.90)
   💰 TRADING SIGNAL:
      Signal: BUY
      Entry: 1643.95
      Stop Loss: 1589.07
      Risk-Reward Ratio: 6.97
      Targets: 1666.40, 1677.63, 1688.85, 2026.62
      Entry Reason: Break above horizontal resistance line
      Stop Loss Reason: Below ascending support line with 2% buffer
```

## Pattern-Specific Trading Strategies

### Double Bottom Pattern
- **Entry**: Break above the peak between the two troughs (neckline)
- **Stop Loss**: Below the second trough with 2% buffer
- **Targets**: 1:1, 1:2, 1:3 risk-reward ratios + resistance level
- **Signal Type**: BUY (Bullish reversal)

### Double Top Pattern
- **Entry**: Break below the trough between the two peaks (neckline)
- **Stop Loss**: Above the second peak with 2% buffer
- **Targets**: 1:1, 1:2, 1:3 risk-reward ratios + support level
- **Signal Type**: SELL (Bearish reversal)

### Head and Shoulders Pattern
- **Entry**: Break below the neckline (average of troughs)
- **Stop Loss**: Above the right shoulder with 2% buffer
- **Targets**: Based on pattern height (1:1, 1:1.5, 1:2) + support level
- **Signal Type**: SELL (Bearish reversal)

### Ascending Triangle Pattern
- **Entry**: Break above the horizontal resistance line
- **Stop Loss**: Below the ascending support line with 2% buffer
- **Targets**: Based on pattern height + extended resistance
- **Signal Type**: BUY (Bullish continuation)

### Descending Triangle Pattern
- **Entry**: Break below the horizontal support line
- **Stop Loss**: Above the descending resistance line with 2% buffer
- **Targets**: Based on pattern height + extended support
- **Signal Type**: SELL (Bearish continuation)

## Output Analysis

The scanner provides comprehensive analysis including:

### Pattern Statistics
- Pattern distribution across stocks
- Confidence levels for each detection
- Formation period analysis

### Trading Signal Analysis
- Total signals generated
- Signal type distribution (BUY/SELL)
- High risk-reward opportunities (>2:1 ratio)
- Detailed entry/exit reasoning

### Example Output
```
============================================================
📊 SCAN SUMMARY
============================================================
Total stocks scanned: 5
Stocks with patterns: 3
Success rate: 60.0%

Pattern Distribution:
  double_top: 2 occurrences
  ascending_triangle: 1 occurrences

💰 Trading Signals Generated: 2
Signal Distribution:
  SELL: 1
  BUY: 1

🎯 High Risk-Reward Opportunities (>2:1):
  INFY.NS - ascending_triangle: BUY (R:R 6.97)
```

## File Organization

```
patterns/
├── scanner.py              # Main scanner with trading signals
├── utils.py                # Utility functions
├── chart_patterns/         # Pattern detection modules
│   ├── base_pattern.py     # Base class with trading logic
│   ├── double_top.py       # Double top pattern
│   ├── double_bottom.py    # Double bottom pattern
│   ├── head_and_shoulders.py # Head and shoulders pattern
│   └── triangle_patterns.py # Triangle patterns
├── plots/                  # Generated pattern plots
│   └── YYYY-MM-DD/        # Date-organized plots
├── sample_stocks.txt       # Sample stock list
└── requirements.txt        # Dependencies
```

## Command Line Options

```bash
python scanner.py [OPTIONS]

Input Options:
  --stock STOCK           Single stock symbol to scan
  --file FILE             File containing list of stock symbols

Pattern Options:
  --patterns PATTERNS     Patterns to detect (or 'all' for all patterns)
                          Available: double_top, double_bottom, head_and_shoulders, 
                          ascending_triangle, descending_triangle

Data Options:
  --period PERIOD         Data period (1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
  --interval INTERVAL     Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)

Output Options:
  --plot                  Generate plots for detected patterns
  --output OUTPUT         Output file for results (JSON)
  --quiet                 Suppress detailed output
```

## Risk Management Features

### Automatic Risk Calculation
- **Risk-Reward Ratio**: Automatically calculated for each signal
- **Minimum Ratios**: 1:1 minimum for all signals
- **Stop Loss Buffers**: 2% safety buffer on all stops
- **Multiple Targets**: Partial profit-taking opportunities

### Pattern-Specific Logic
- **Entry Validation**: Only generates signals when price is near entry
- **Support/Resistance**: Uses historical levels for extended targets
- **Volatility Consideration**: ATR-based calculations for some patterns
- **Trend Confirmation**: Pattern-specific breakout validation

### Quality Filters
- **Confidence Threshold**: Minimum 60% confidence for signals
- **Pattern Quality**: Multiple touch points and convergence checks
- **Volume Consideration**: Pattern formation period analysis
- **Market Context**: Support/resistance level integration

## Advanced Features

### Plot Organization
- **Date-based Folders**: Plots organized by scan date
- **Trading Levels**: Entry, stop loss, and targets plotted
- **Pattern Annotations**: Detailed pattern point labeling
- **Risk-Reward Display**: Visual representation of trade setup

### Signal Quality Metrics
- **Confidence Scoring**: Pattern quality assessment
- **Risk-Reward Analysis**: Automatic ratio calculation
- **Target Validation**: Support/resistance level integration
- **Entry Timing**: Breakout confirmation logic

## Dependencies

- `yfinance`: Stock data fetching
- `pandas`: Data manipulation
- `numpy`: Numerical computations
- `matplotlib`: Plot generation
- `scipy`: Signal processing for pattern detection

## Contributing

To add new patterns:
1. Create a new pattern class inheriting from `BasePattern`
2. Implement `match()` and `generate_trade_signal()` methods
3. Add pattern to `PATTERN_MAP` in `utils.py`
4. Include proper risk management logic

## Disclaimer

This tool is for educational and research purposes. Always conduct your own analysis and consider market conditions before making trading decisions. Past performance does not guarantee future results. 