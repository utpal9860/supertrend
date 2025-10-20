# Supertrend Screener for NSE Stocks

A Python-based daily screener that fetches all NSE-listed stocks, computes the Supertrend indicator on a daily timeframe, and outputs "buy" or "sell" signals for each instrument each morning.

## Features

- **Automated Data Fetching**: Fetches NSE stock data using yfinance with intelligent caching
- **Supertrend Indicator**: Implements the complete Supertrend algorithm with customizable parameters
- **Daily Screening**: Processes all NSE stocks and generates buy/sell signals
- **Scheduling**: Automated daily execution at specified times (weekdays only)
- **Comprehensive Logging**: Detailed logs for monitoring and debugging
- **CSV Output**: Daily results saved as timestamped CSV files
- **Error Handling**: Robust error handling with retry mechanisms
- **Unit Tests**: Comprehensive test suite for reliability

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd supertrend
   ```
2. **Create and Activate Virtual Environment (Windows):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation**:
   ```bash
   python -c "import pandas, yfinance, schedule; print('Installation successful!')"
   ```

## Project Structure

```
supertrend/
├── data/                    # Cached data directory
├── logs/                    # Log files
├── output/                  # Generated CSV reports
├── supertrend.py            # Supertrend indicator module
├── data_fetcher.py          # Data acquisition module
├── screener.py              # Main screener logic
├── scheduler.py             # Scheduling and automation
├── test_supertrend.py       # Unit tests
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Quick Start

### 1. Run a Single Screening

```python
from screener import run_screener

# Run screener with default parameters (factor=3.0, atr_period=10)
results = run_screener(max_tickers=10)  # Process first 10 tickers for testing
print(f"Generated {len(results)} results")
```

### 2. Run with Custom Parameters

```python
from screener import SupertrendScreener

# Create screener with custom parameters
screener = SupertrendScreener(factor=2.5, atr_period=7)

# Run the screener
results = screener.run_screener(max_tickers=50)

# Get specific signals
buy_signals = screener.get_buy_signals()
sell_signals = screener.get_sell_signals()
summary = screener.get_signal_summary()

print(f"Buy signals: {len(buy_signals)}")
print(f"Sell signals: {len(sell_signals)}")
print(f"Summary: {summary}")
```

### 3. Set Up Automated Daily Execution

```python
from scheduler import ScreenerScheduler

# Create scheduler
scheduler = ScreenerScheduler(factor=3.0, atr_period=10)

# Schedule daily run at 09:15 AM
scheduler.schedule_daily_run("09:15")

# Start the scheduler
scheduler.start_scheduler()
```

### 4. Command Line Usage

```bash
# Run screener immediately
python scheduler.py --run-now

# Schedule daily run at 09:15 AM
python scheduler.py --time 09:15

# Use custom parameters
python scheduler.py --factor 2.5 --atr-period 7 --time 09:30

# Generate cron job entry
python scheduler.py --cron
```

## Configuration

### Supertrend Parameters

- **Factor**: Multiplier for ATR (default: 3.0)
  - Higher values = wider bands, fewer signals
  - Lower values = tighter bands, more signals
- **ATR Period**: Period for Average True Range calculation (default: 10)
  - Higher values = smoother ATR, less responsive
  - Lower values = more responsive ATR

### Data Fetching

- **Cache Duration**: 24 hours by default
- **Retry Mechanism**: 3 attempts with exponential backoff
- **Fallback Tickers**: Predefined list if NSE API fails

## Output Format

### CSV Report Structure

The daily CSV report (`signals_YYYYMMDD.csv`) contains:

| Column | Description |
|--------|-------------|
| ticker | Stock symbol (e.g., "TCS.NS") |
| signal | "BUY", "SELL", or "NONE" |
| current_price | Latest closing price |
| in_uptrend | Boolean indicating current trend |
| date | Date of the signal |
| factor | Supertrend factor used |
| atr_period | ATR period used |

### Log Files

- `logs/screener.log`: Main screener execution logs
- `logs/scheduler.log`: Scheduler and automation logs

## Signal Logic

### Buy Signal
- Generated when trend changes from **downtrend** to **uptrend**
- Previous day: `in_uptrend = False`
- Current day: `in_uptrend = True`

### Sell Signal
- Generated when trend changes from **uptrend** to **downtrend**
- Previous day: `in_uptrend = True`
- Current day: `in_uptrend = False`

### No Signal
- Generated when trend continues in the same direction
- No trend change detected

## Deployment Options

### 1. Local Machine with Scheduler

```bash
# Start the scheduler (runs continuously)
python scheduler.py --time 09:15
```

### 2. Cron Job (Unix/Linux)

```bash
# Generate cron entry
python scheduler.py --cron

# Add to crontab
crontab -e
# Add: 15 9 * * 1-5 cd /path/to/supertrend && python -c "from scheduler import ScreenerScheduler; ScreenerScheduler().run_daily_screener()"
```

### 3. Windows Task Scheduler

1. Create a batch file (`run_screener.bat`):
   ```batch
   cd /d C:\path\to\supertrend
   python -c "from scheduler import ScreenerScheduler; ScreenerScheduler().run_daily_screener()"
   ```

2. Schedule the batch file to run daily at 09:15 AM on weekdays

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest test_supertrend.py -v

# Run specific test class
pytest test_supertrend.py::TestSupertrend -v

# Run with coverage
pytest test_supertrend.py --cov=supertrend --cov-report=html
```

## Error Handling

The screener includes robust error handling:

- **Network Failures**: Retry with exponential backoff
- **Missing Data**: Skip tickers with insufficient data
- **API Limits**: Graceful degradation with fallback data
- **Invalid Parameters**: Validation with clear error messages

## Monitoring

### Log Analysis

```bash
# View recent screener logs
tail -f logs/screener.log

# Search for errors
grep "ERROR" logs/screener.log

# Check signal counts
grep "SCREENING SUMMARY" logs/screener.log
```

### Performance Metrics

- Processing time per ticker
- Success/failure rates
- Signal distribution
- Cache hit rates

## Troubleshooting

### Common Issues

1. **No data received for ticker**
   - Check internet connection
   - Verify ticker symbol format
   - Try force refresh: `force_refresh=True`

2. **Scheduler not running**
   - Check if it's a weekend (scheduler skips weekends)
   - Verify system time
   - Check log files for errors

3. **Memory issues with large datasets**
   - Use `max_tickers` parameter to limit processing
   - Clear cache: `DataFetcher().clear_cache()`

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run screener with debug logging
results = run_screener(max_tickers=5)
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This software is for educational and research purposes only. It is not intended to provide financial advice. Always conduct your own research and consult with financial professionals before making investment decisions.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review log files for error details
3. Open an issue on GitHub with detailed information 