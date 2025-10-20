#!/usr/bin/env python3
"""
Test script to verify CSV loading functionality.
"""

from data_fetcher import DataFetcher

def test_csv_loading():
    """Test loading tickers from CSV file."""
    print("Testing CSV loading...")
    
    # Create DataFetcher instance
    df = DataFetcher()
    
    # Force refresh to read from CSV
    tickers = df.fetch_nse_tickers(force_refresh=True)
    
    print(f"Loaded {len(tickers)} tickers from CSV")
    print("First 10 tickers:")
    for i, ticker in enumerate(tickers[:10], 1):
        print(f"  {i}. {ticker}")
    
    print(f"\nLast 10 tickers:")
    for i, ticker in enumerate(tickers[-10:], len(tickers)-9):
        print(f"  {i}. {ticker}")
    
    # Check for common tickers
    common_tickers = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS"]
    found_tickers = [ticker for ticker in common_tickers if ticker in tickers]
    
    print(f"\nFound {len(found_tickers)} common tickers: {found_tickers}")
    
    return len(tickers) > 0

if __name__ == "__main__":
    success = test_csv_loading()
    if success:
        print("\n✅ CSV loading test PASSED")
    else:
        print("\n❌ CSV loading test FAILED") 