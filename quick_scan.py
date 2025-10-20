#!/usr/bin/env python3
"""
Quick scan script to test the first 10 symbols from the CSV.
"""

from screener import SupertrendScreener
import pandas as pd

def quick_scan():
    """Run a quick scan of the first 10 symbols."""
    print("QUICK SCAN - First 10 Symbols from CSV")
    print("=" * 50)
    
    # Create screener with default parameters
    screener = SupertrendScreener(factor=3.0, atr_period=10)
    
    # Run screener for first 50 tickers
    results = screener.run_screener(max_tickers=50, force_refresh=True)
    
    print(f"\nProcessed {len(results)} tickers")
    print("\nResults:")
    print("-" * 50)
    
    if not results.empty:
        # Display results in a nice format
        for _, row in results.iterrows():
            signal_icon = "🟢" if row['signal'] == 'BUY' else "🔴" if row['signal'] == 'SELL' else "⚪"
            trend_icon = "📈" if row['in_uptrend'] else "📉"
            print(f"{signal_icon} {row['ticker']:<15} | Signal: {row['signal']:<4} | Price: ₹{row['current_price']:>8.2f} | Trend: {trend_icon}")
        
        # Summary
        buy_signals = len(results[results['signal'] == 'BUY'])
        sell_signals = len(results[results['signal'] == 'SELL'])
        no_signals = len(results[results['signal'] == 'NONE'])
        
        print("\n" + "=" * 50)
        print(f"SUMMARY: BUY: {buy_signals} | SELL: {sell_signals} | NONE: {no_signals}")
        
        if buy_signals > 0:
            print("\n🟢 BUY Signals:")
            buy_df = results[results['signal'] == 'BUY']
            for _, row in buy_df.iterrows():
                print(f"  • {row['ticker']} @ ₹{row['current_price']:.2f}")
        
        if sell_signals > 0:
            print("\n🔴 SELL Signals:")
            sell_df = results[results['signal'] == 'SELL']
            for _, row in sell_df.iterrows():
                print(f"  • {row['ticker']} @ ₹{row['current_price']:.2f}")
    
    else:
        print("No results generated.")
    
    print("\n✅ Quick scan completed!")

if __name__ == "__main__":
    quick_scan() 