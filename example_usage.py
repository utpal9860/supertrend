#!/usr/bin/env python3
"""
Example usage script for the Supertrend Screener.

This script demonstrates various ways to use the screener for different scenarios.
"""

import pandas as pd
from datetime import datetime
from screener import SupertrendScreener, run_screener
from data_fetcher import DataFetcher
from supertrend import calculate_supertrend, get_supertrend_signal


def example_1_basic_usage():
    """Example 1: Basic usage with default parameters."""
    print("=" * 60)
    print("EXAMPLE 1: Basic Usage with Default Parameters")
    print("=" * 60)
    
    # Run screener with default settings (factor=3.0, atr_period=10)
    results = run_screener(max_tickers=5)  # Process only 5 tickers for demo
    
    print(f"Processed {len(results)} tickers")
    print("\nResults:")
    print(results[['ticker', 'signal', 'current_price', 'in_uptrend']].head())
    
    return results


def example_2_custom_parameters():
    """Example 2: Using custom Supertrend parameters."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Custom Parameters (More Sensitive)")
    print("=" * 60)
    
    # Create screener with more sensitive parameters
    screener = SupertrendScreener(factor=2.0, atr_period=7)
    
    # Run the screener
    results = screener.run_screener(max_tickers=5)
    
    print(f"Factor: {screener.factor}, ATR Period: {screener.atr_period}")
    print(f"Processed {len(results)} tickers")
    
    # Get signal summary
    summary = screener.get_signal_summary()
    print(f"Signal Summary: {summary}")
    
    return results


def example_3_individual_ticker_analysis():
    """Example 3: Analyzing a specific ticker in detail."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Individual Ticker Analysis")
    print("=" * 60)
    
    # Create data fetcher
    fetcher = DataFetcher()
    
    # Fetch data for a specific ticker
    ticker = "TCS.NS"
    data = fetcher.fetch_ohlc(ticker, period='60d')
    
    if data is not None:
        print(f"Fetched {len(data)} days of data for {ticker}")
        
        # Calculate Supertrend
        data_with_supertrend = calculate_supertrend(data, factor=3.0, atr_period=10)
        
        # Get the signal
        signal = get_supertrend_signal(data_with_supertrend)
        
        # Get latest values
        latest = data_with_supertrend.iloc[-1]
        previous = data_with_supertrend.iloc[-2]
        
        print(f"\nTicker: {ticker}")
        print(f"Current Price: {latest['Close']:.2f}")
        print(f"Current Trend: {'UPTREND' if latest['in_uptrend'] else 'DOWNTREND'}")
        print(f"Previous Trend: {'UPTREND' if previous['in_uptrend'] else 'DOWNTREND'}")
        print(f"Signal: {signal}")
        print(f"ATR: {latest['ATR']:.2f}")
        print(f"Upper Band: {latest['upper_band']:.2f}")
        print(f"Lower Band: {latest['lower_band']:.2f}")
        
        # Show last few days
        print(f"\nLast 5 days:")
        recent_data = data_with_supertrend[['Close', 'in_uptrend', 'upper_band', 'lower_band']].tail()
        print(recent_data)
        
    else:
        print(f"Failed to fetch data for {ticker}")


def example_4_batch_processing():
    """Example 4: Batch processing with error handling."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Batch Processing with Error Handling")
    print("=" * 60)
    
    # Create screener
    screener = SupertrendScreener(factor=3.0, atr_period=10)
    
    # Process a larger batch
    results = screener.run_screener(max_tickers=20, force_refresh=False)
    
    print(f"Successfully processed: {len(results)} tickers")
    print(f"Failed tickers: {len(screener.failed_tickers)}")
    
    if screener.failed_tickers:
        print(f"Failed tickers: {screener.failed_tickers[:5]}...")
    
    # Analyze results
    if not results.empty:
        # Get buy and sell signals
        buy_signals = screener.get_buy_signals()
        sell_signals = screener.get_sell_signals()
        
        print(f"\nBuy Signals ({len(buy_signals)}):")
        if not buy_signals.empty:
            print(buy_signals[['ticker', 'current_price']].head())
        
        print(f"\nSell Signals ({len(sell_signals)}):")
        if not sell_signals.empty:
            print(sell_signals[['ticker', 'current_price']].head())
        
        # Price analysis
        print(f"\nPrice Statistics:")
        print(f"Average Price: {results['current_price'].mean():.2f}")
        print(f"Min Price: {results['current_price'].min():.2f}")
        print(f"Max Price: {results['current_price'].max():.2f}")


def example_5_parameter_comparison():
    """Example 5: Comparing different parameter settings."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Parameter Comparison")
    print("=" * 60)
    
    # Test different parameter combinations
    parameter_sets = [
        (2.0, 5, "Sensitive"),
        (3.0, 10, "Standard"),
        (4.0, 15, "Conservative")
    ]
    
    results_comparison = []
    
    for factor, atr_period, label in parameter_sets:
        print(f"\nTesting {label} settings (Factor: {factor}, ATR: {atr_period})")
        
        screener = SupertrendScreener(factor=factor, atr_period=atr_period)
        results = screener.run_screener(max_tickers=10)
        
        summary = screener.get_signal_summary()
        
        results_comparison.append({
            'Label': label,
            'Factor': factor,
            'ATR_Period': atr_period,
            'Total_Signals': summary.get('BUY', 0) + summary.get('SELL', 0),
            'Buy_Signals': summary.get('BUY', 0),
            'Sell_Signals': summary.get('SELL', 0)
        })
        
        print(f"  Buy: {summary.get('BUY', 0)}, Sell: {summary.get('SELL', 0)}")
    
    # Create comparison DataFrame
    comparison_df = pd.DataFrame(results_comparison)
    print(f"\nParameter Comparison Summary:")
    print(comparison_df.to_string(index=False))


def example_6_data_validation():
    """Example 6: Data validation and quality checks."""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Data Validation and Quality Checks")
    print("=" * 60)
    
    # Create data fetcher
    fetcher = DataFetcher()
    
    # Test tickers
    test_tickers = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INVALID.TICKER"]
    
    for ticker in test_tickers:
        print(f"\nValidating {ticker}:")
        
        try:
            data = fetcher.fetch_ohlc(ticker, period='30d')
            
            if data is not None and not data.empty:
                print(f"  ✓ Data fetched successfully")
                print(f"  ✓ Rows: {len(data)}")
                print(f"  ✓ Date range: {data.index[0].date()} to {data.index[-1].date()}")
                print(f"  ✓ Missing values: {data.isnull().sum().sum()}")
                
                # Check for sufficient data
                if len(data) >= 20:
                    print(f"  ✓ Sufficient data for Supertrend calculation")
                else:
                    print(f"  ✗ Insufficient data (need at least 20 rows)")
                    
            else:
                print(f"  ✗ No data received")
                
        except Exception as e:
            print(f"  ✗ Error: {e}")


def example_7_performance_monitoring():
    """Example 7: Performance monitoring and timing."""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Performance Monitoring")
    print("=" * 60)
    
    import time
    
    # Create screener
    screener = SupertrendScreener(factor=3.0, atr_period=10)
    
    # Time the execution
    start_time = time.time()
    
    results = screener.run_screener(max_tickers=15)
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"Execution time: {execution_time:.2f} seconds")
    print(f"Tickers processed: {len(results)}")
    print(f"Average time per ticker: {execution_time/len(results):.2f} seconds")
    
    # Memory usage (approximate)
    import sys
    memory_usage = sys.getsizeof(results) / 1024  # KB
    print(f"Results memory usage: {memory_usage:.2f} KB")


def main():
    """Run all examples."""
    print("SUPERTREND SCREENER - EXAMPLE USAGE")
    print("=" * 60)
    print(f"Started at: {datetime.now()}")
    
    try:
        # Run examples
        example_1_basic_usage()
        example_2_custom_parameters()
        example_3_individual_ticker_analysis()
        example_4_batch_processing()
        example_5_parameter_comparison()
        example_6_data_validation()
        example_7_performance_monitoring()
        
        print("\n" + "=" * 60)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main() 