#!/usr/bin/env python3
"""
Recent Signal Flips Scanner - Find stocks that flipped signals in recent days.
"""

from data_fetcher import DataFetcher
from supertrend import calculate_supertrend, get_supertrend_signal
import pandas as pd
from datetime import datetime, timedelta
import argparse
import sys

def find_recent_flips(days_back: int = 2, factor: float = 3.0, atr_period: int = 10, 
                     period: str = '30d', max_stocks: int = 100, export_csv: bool = False):
    """
    Find stocks that flipped signals in recent days.
    
    Args:
        days_back: Number of days to look back for flips
        factor: Supertrend factor
        atr_period: ATR period
        period: Data period to fetch
        max_stocks: Maximum number of stocks to check
        export_csv: Whether to export results to CSV
    """
    print(f"🔍 RECENT SIGNAL FLIPS SCANNER")
    print(f"Looking for flips in last {days_back} days")
    print(f"Parameters: Factor={factor}, ATR={atr_period}, Period={period}")
    print(f"Max stocks to check: {max_stocks}")
    print("=" * 80)
    
    # Get ticker list
    fetcher = DataFetcher()
    all_tickers = fetcher.fetch_nse_tickers(force_refresh=True)
    
    if not all_tickers:
        print("❌ No tickers available")
        return
    
    # Limit to max_stocks for performance
    tickers_to_check = all_tickers[:max_stocks]
    print(f"📊 Checking {len(tickers_to_check)} stocks...")
    
    # Calculate cutoff date
    cutoff_date = datetime.now() - timedelta(days=days_back)
    
    # Results storage
    recent_flips = []
    processed_count = 0
    error_count = 0
    
    for i, ticker in enumerate(tickers_to_check, 1):
        try:
            # Progress indicator
            if i % 10 == 0:
                print(f"   Progress: {i}/{len(tickers_to_check)} ({i/len(tickers_to_check)*100:.1f}%)")
            
            # Fetch data
            data = fetcher.fetch_ohlc(ticker, period=period, force_refresh=False)
            if data is None or data.empty:
                continue
            
            # Calculate Supertrend
            data_with_supertrend = calculate_supertrend(data, factor, atr_period)
            
            # Check for recent flips
            for j in range(1, len(data_with_supertrend)):
                current_trend = data_with_supertrend['in_uptrend'].iloc[j]
                previous_trend = data_with_supertrend['in_uptrend'].iloc[j-1]
                
                if previous_trend != current_trend:
                    flip_date = data_with_supertrend.index[j]
                    
                    # Check if flip is within our time window
                    if flip_date >= cutoff_date:
                        price = data_with_supertrend['Close'].iloc[j]
                        signal = 'BUY' if current_trend else 'SELL'
                        atr = data_with_supertrend['ATR'].iloc[j]
                        upper_band = data_with_supertrend['upper_band'].iloc[j]
                        lower_band = data_with_supertrend['lower_band'].iloc[j]
                        
                        # Calculate days since flip
                        days_since = (datetime.now() - flip_date).days
                        
                        # Get current price to calculate percentage change
                        current_price = data_with_supertrend['Close'].iloc[-1]  # Latest closing price
                        price_change_pct = ((current_price - price) / price) * 100
                        
                        recent_flips.append({
                            'ticker': ticker,
                            'flip_date': flip_date,
                            'signal': signal,
                            'price': price,
                            'current_price': current_price,
                            'price_change_pct': price_change_pct,
                            'atr': atr,
                            'upper_band': upper_band,
                            'lower_band': lower_band,
                            'days_since': days_since,
                            'trend_change': f"{'DOWN→UP' if signal == 'BUY' else 'UP→DOWN'}"
                        })
            
            processed_count += 1
            
        except Exception as e:
            error_count += 1
            continue
    
    print(f"\n✅ Processing complete!")
    print(f"   Processed: {processed_count} stocks")
    print(f"   Errors: {error_count} stocks")
    print(f"   Recent flips found: {len(recent_flips)}")
    
    if recent_flips:
        # Sort by days since flip (most recent first)
        recent_flips.sort(key=lambda x: x['days_since'])
        
        # Display results
        print(f"\n📅 RECENT FLIPS (Last {days_back} days):")
        print("-" * 110)
        print(f"{'Ticker':<15} {'Date':<12} {'Signal':<6} {'Price':<10} {'Current':<10} {'% Move':<8} {'ATR':<8} {'Days Ago':<8} {'Change':<10}")
        print("-" * 110)
        
        for flip in recent_flips:
            signal_icon = "🟢" if flip['signal'] == 'BUY' else "🔴"
            # Color code the percentage change
            pct_change = flip['price_change_pct']
            if pct_change > 0:
                pct_display = f"🟢{pct_change:+6.2f}%"
            elif pct_change < 0:
                pct_display = f"🔴{pct_change:+6.2f}%"
            else:
                pct_display = f"⚪{pct_change:+6.2f}%"
            
            print(f"{flip['ticker']:<15} {flip['flip_date'].strftime('%Y-%m-%d'):<12} {signal_icon} {flip['signal']:<4} ₹{flip['price']:<8.2f} ₹{flip['current_price']:<8.2f} {pct_display:<8} {flip['atr']:<8.2f} {flip['days_since']:<8} {flip['trend_change']:<10}")
        
        # Statistics
        buy_flips = len([f for f in recent_flips if f['signal'] == 'BUY'])
        sell_flips = len([f for f in recent_flips if f['signal'] == 'SELL'])
        
        print(f"\n📊 FLIP STATISTICS:")
        print(f"   Total flips: {len(recent_flips)}")
        print(f"   BUY flips: {buy_flips}")
        print(f"   SELL flips: {sell_flips}")
        print(f"   Success rate: {len(recent_flips)/processed_count*100:.1f}% of stocks had flips")
        
        # Export to CSV if requested
        if export_csv:
            flips_df = pd.DataFrame(recent_flips)
            # Reorder columns for better CSV output
            csv_columns = ['ticker', 'flip_date', 'signal', 'price', 'current_price', 'price_change_pct', 
                          'atr', 'days_since', 'trend_change', 'upper_band', 'lower_band']
            flips_df = flips_df[csv_columns]
            filename = f"recent_flips_{days_back}d_{factor}_{atr_period}_{period}.csv"
            flips_df.to_csv(filename, index=False)
            print(f"\n💾 Exported flips to: {filename}")
            print(f"    Columns: {', '.join(csv_columns)}")
            
            return flips_df
        
        return recent_flips
    
    else:
        print(f"\n❌ No signal flips found in the last {days_back} days")
        return []

def interactive_mode():
    """Interactive mode for recent flips search."""
    print("🔍 INTERACTIVE RECENT FLIPS SCANNER")
    print("=" * 60)
    
    try:
        days_back = int(input("Enter days to look back (default 2): ") or "2")
        factor = float(input("Enter Supertrend factor (default 3.0): ") or "3.0")
        atr_period = int(input("Enter ATR period (default 10): ") or "10")
        period = input("Enter data period (30d/90d/365d, default 30d): ") or "30d"
        max_stocks = int(input("Enter max stocks to check (default 100): ") or "100")
        export_csv = input("Export to CSV? (y/n, default n): ").lower().startswith('y')
    except ValueError:
        print("❌ Invalid input. Using default values.")
        days_back, factor, atr_period, period, max_stocks, export_csv = 2, 3.0, 10, "30d", 100, False
    
    print(f"\nSearching for flips in last {days_back} days...")
    
    try:
        find_recent_flips(days_back, factor, atr_period, period, max_stocks, export_csv)
    except Exception as e:
        print(f"❌ Error during search: {e}")

def main():
    """Main function with command line arguments."""
    parser = argparse.ArgumentParser(description='Recent Signal Flips Scanner')
    parser.add_argument('--days', '-d', type=int, default=2, help='Days to look back (default: 2)')
    parser.add_argument('--factor', '-f', type=float, default=3.0, help='Supertrend factor (default: 3.0)')
    parser.add_argument('--atr', '-a', type=int, default=10, help='ATR period (default: 10)')
    parser.add_argument('--period', '-p', default='30d', help='Data period (default: 30d)')
    parser.add_argument('--max-stocks', '-m', type=int, default=100, help='Max stocks to check (default: 100)')
    parser.add_argument('--export', '-e', action='store_true', help='Export results to CSV')
    parser.add_argument('--interactive', '-i', action='store_true', help='Interactive mode')
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    else:
        find_recent_flips(args.days, args.factor, args.atr, args.period, args.max_stocks, args.export)

if __name__ == "__main__":
    main() 