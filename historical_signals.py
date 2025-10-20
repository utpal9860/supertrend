#!/usr/bin/env python3
"""
Enhanced Historical signals analysis for a specific stock with customizable parameters.
"""

from data_fetcher import DataFetcher
from supertrend import calculate_supertrend, get_supertrend_signal
import pandas as pd
from datetime import datetime, timedelta
import argparse
import sys

def analyze_historical_signals(ticker: str, factor: float = 3.0, atr_period: int = 10, 
                             period: str = '365d', days_back: int = 30, export_csv: bool = False):
    """
    Analyze historical Supertrend signals for a specific stock.
    
    Args:
        ticker: Stock ticker symbol
        factor: Supertrend factor
        atr_period: ATR period
        period: Data period (e.g., '30d', '90d', '365d', '2y')
        days_back: Number of days to look back for signals
        export_csv: Whether to export results to CSV
    """
    print(f"HISTORICAL SIGNALS ANALYSIS")
    print(f"Ticker: {ticker}")
    print(f"Parameters: Factor={factor}, ATR Period={atr_period}, Period={period}")
    print("=" * 70)
    
    # Fetch data
    fetcher = DataFetcher()
    data = fetcher.fetch_ohlc(ticker, period=period, force_refresh=True)
    
    if data is None or data.empty:
        print(f"❌ No data available for {ticker}")
        return None
    
    print(f"📊 Data range: {data.index[0].strftime('%Y-%m-%d')} to {data.index[-1].strftime('%Y-%m-%d')}")
    print(f"📈 Total days: {len(data)}")
    
    # Calculate Supertrend
    data_with_supertrend = calculate_supertrend(data, factor, atr_period)
    
    # Find all signal changes
    signals = []
    for i in range(1, len(data_with_supertrend)):
        current_trend = data_with_supertrend['in_uptrend'].iloc[i]
        previous_trend = data_with_supertrend['in_uptrend'].iloc[i-1]
        
        if previous_trend != current_trend:
            date = data_with_supertrend.index[i]
            price = data_with_supertrend['Close'].iloc[i]
            signal = 'BUY' if current_trend else 'SELL'
            atr = data_with_supertrend['ATR'].iloc[i]
            upper_band = data_with_supertrend['upper_band'].iloc[i]
            lower_band = data_with_supertrend['lower_band'].iloc[i]
            
            signals.append({
                'date': date,
                'signal': signal,
                'price': price,
                'atr': atr,
                'upper_band': upper_band,
                'lower_band': lower_band,
                'trend_change': f"{'DOWN→UP' if signal == 'BUY' else 'UP→DOWN'}"
            })
    
    print(f"\n🎯 Total signal changes found: {len(signals)}")
    
    if signals:
        # Show recent signals (last 15)
        print(f"\n📅 RECENT SIGNALS (Last {min(15, len(signals))}):")
        print("-" * 80)
        print(f"{'Date':<12} {'Signal':<6} {'Price':<10} {'ATR':<8} {'Upper':<10} {'Lower':<10} {'Change':<10}")
        print("-" * 80)
        
        for signal in signals[-15:]:
            signal_icon = "🟢" if signal['signal'] == 'BUY' else "🔴"
            print(f"{signal['date'].strftime('%Y-%m-%d'):<12} {signal_icon} {signal['signal']:<4} ₹{signal['price']:<8.2f} {signal['atr']:<8.2f} {signal['upper_band']:<8.2f} {signal['lower_band']:<8.2f} {signal['trend_change']:<10}")
        
        # Show signals in last N days
        recent_cutoff = datetime.now() - timedelta(days=days_back)
        recent_signals = [s for s in signals if s['date'] >= recent_cutoff]
        
        print(f"\n📊 SIGNALS IN LAST {days_back} DAYS: {len(recent_signals)}")
        if recent_signals:
            print("-" * 60)
            for signal in recent_signals:
                signal_icon = "🟢" if signal['signal'] == 'BUY' else "🔴"
                print(f"{signal['date'].strftime('%Y-%m-%d'):<12} {signal_icon} {signal['signal']:<4} ₹{signal['price']:<8.2f}")
        else:
            print("   No signals in this period")
        
        # Statistics
        buy_signals = len([s for s in signals if s['signal'] == 'BUY'])
        sell_signals = len([s for s in signals if s['signal'] == 'SELL'])
        
        print(f"\n📈 SIGNAL STATISTICS:")
        print(f"   Total BUY signals: {buy_signals}")
        print(f"   Total SELL signals: {sell_signals}")
        print(f"   Signal frequency: {len(signals)/len(data)*100:.1f}% of days")
        print(f"   Average days between signals: {len(data)/len(signals):.1f}")
        
        # Current status
        current_trend = data_with_supertrend['in_uptrend'].iloc[-1]
        current_price = data_with_supertrend['Close'].iloc[-1]
        current_atr = data_with_supertrend['ATR'].iloc[-1]
        current_upper = data_with_supertrend['upper_band'].iloc[-1]
        current_lower = data_with_supertrend['lower_band'].iloc[-1]
        
        print(f"\n🎯 CURRENT STATUS:")
        trend_icon = "📈" if current_trend else "📉"
        print(f"   Trend: {trend_icon} {'UPTREND' if current_trend else 'DOWNTREND'}")
        print(f"   Price: ₹{current_price:.2f}")
        print(f"   ATR: {current_atr:.2f}")
        print(f"   Upper Band: ₹{current_upper:.2f}")
        print(f"   Lower Band: ₹{current_lower:.2f}")
        
        # Days since last signal
        if signals:
            last_signal = signals[-1]
            days_since = (datetime.now() - last_signal['date']).days
            print(f"   Days since last signal: {days_since} ({last_signal['signal']} @ ₹{last_signal['price']:.2f})")
        
        # Export to CSV if requested
        if export_csv:
            signals_df = pd.DataFrame(signals)
            filename = f"signals_{ticker.replace('.NS', '')}_{factor}_{atr_period}_{period}.csv"
            signals_df.to_csv(filename, index=False)
            print(f"\n💾 Exported signals to: {filename}")
            
            return signals_df
    
    else:
        print("❌ No signal changes found in the entire period")
    
    # Show last 10 days of data
    print(f"\n📊 LAST 10 DAYS DATA:")
    print("-" * 70)
    print(f"{'Date':<12} {'Close':<10} {'Trend':<8} {'Upper':<10} {'Lower':<10} {'ATR':<8}")
    print("-" * 70)
    
    for i in range(max(0, len(data_with_supertrend)-10), len(data_with_supertrend)):
        row = data_with_supertrend.iloc[i]
        trend_icon = "📈" if row['in_uptrend'] else "📉"
        print(f"{row.name.strftime('%Y-%m-%d'):<12} ₹{row['Close']:<8.2f} {trend_icon} {row['upper_band']:<8.2f} {row['lower_band']:<8.2f} {row['ATR']:<6.2f}")
    
    return None

def interactive_mode():
    """Interactive mode for user input."""
    print("🔍 INTERACTIVE HISTORICAL SIGNAL ANALYSIS")
    print("=" * 60)
    
    # Get ticker
    ticker = input("Enter stock ticker (e.g., RELIANCE.NS): ").strip().upper()
    if not ticker.endswith('.NS'):
        ticker += '.NS'
    
    # Get parameters
    try:
        factor = float(input("Enter Supertrend factor (default 3.0): ") or "3.0")
        atr_period = int(input("Enter ATR period (default 10): ") or "10")
        period = input("Enter data period (30d/90d/365d/2y, default 365d): ") or "365d"
        days_back = int(input("Enter days to look back for recent signals (default 30): ") or "30")
        export_csv = input("Export to CSV? (y/n, default n): ").lower().startswith('y')
    except ValueError:
        print("❌ Invalid input. Using default values.")
        factor, atr_period, period, days_back, export_csv = 3.0, 10, "365d", 30, False
    
    print(f"\nAnalyzing {ticker} with factor={factor}, ATR={atr_period}, period={period}...")
    
    try:
        analyze_historical_signals(ticker, factor, atr_period, period, days_back, export_csv)
    except Exception as e:
        print(f"❌ Error analyzing {ticker}: {e}")

def batch_analysis(tickers, factor=3.0, atr_period=10, period='365d', days_back=30):
    """Analyze multiple tickers in batch."""
    print(f"🔍 BATCH ANALYSIS - {len(tickers)} Tickers")
    print(f"Parameters: Factor={factor}, ATR={atr_period}, Period={period}")
    print("=" * 70)
    
    results = []
    
    for i, ticker in enumerate(tickers, 1):
        print(f"\n[{i}/{len(tickers)}] Analyzing {ticker}...")
        try:
            signals_df = analyze_historical_signals(ticker, factor, atr_period, period, days_back, False)
            if signals_df is not None:
                results.append({
                    'ticker': ticker,
                    'total_signals': len(signals_df),
                    'buy_signals': len(signals_df[signals_df['signal'] == 'BUY']),
                    'sell_signals': len(signals_df[signals_df['signal'] == 'SELL']),
                    'last_signal': signals_df['date'].iloc[-1] if not signals_df.empty else None,
                    'last_signal_type': signals_df['signal'].iloc[-1] if not signals_df.empty else None
                })
        except Exception as e:
            print(f"❌ Error analyzing {ticker}: {e}")
    
    # Summary
    if results:
        print(f"\n📊 BATCH ANALYSIS SUMMARY:")
        print("-" * 70)
        print(f"{'Ticker':<15} {'Total':<6} {'BUY':<4} {'SELL':<5} {'Last Signal':<12} {'Type':<4}")
        print("-" * 70)
        
        for result in results:
            last_date = result['last_signal'].strftime('%Y-%m-%d') if result['last_signal'] else 'None'
            print(f"{result['ticker']:<15} {result['total_signals']:<6} {result['buy_signals']:<4} {result['sell_signals']:<5} {last_date:<12} {result['last_signal_type']:<4}")

def main():
    """Main function with command line arguments."""
    parser = argparse.ArgumentParser(description='Historical Supertrend Signal Analysis')
    parser.add_argument('--ticker', '-t', help='Stock ticker symbol (e.g., RELIANCE.NS)')
    parser.add_argument('--factor', '-f', type=float, default=3.0, help='Supertrend factor (default: 3.0)')
    parser.add_argument('--atr', '-a', type=int, default=10, help='ATR period (default: 10)')
    parser.add_argument('--period', '-p', default='365d', help='Data period (default: 365d)')
    parser.add_argument('--days', '-d', type=int, default=30, help='Days to look back (default: 30)')
    parser.add_argument('--export', '-e', action='store_true', help='Export results to CSV')
    parser.add_argument('--interactive', '-i', action='store_true', help='Interactive mode')
    parser.add_argument('--batch', '-b', nargs='+', help='Batch analysis for multiple tickers')
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    elif args.batch:
        batch_analysis(args.batch, args.factor, args.atr, args.period, args.days)
    elif args.ticker:
        analyze_historical_signals(args.ticker, args.factor, args.atr, args.period, args.days, args.export)
    else:
        # Default demo with popular stocks
        print("🔍 HISTORICAL SIGNAL ANALYSIS - DEMO MODE")
        print("=" * 60)
        print("Usage examples:")
        print("  python historical_signals.py --ticker RELIANCE.NS")
        print("  python historical_signals.py --interactive")
        print("  python historical_signals.py --batch RELIANCE.NS TCS.NS HDFCBANK.NS")
        print("  python historical_signals.py --ticker TATAMOTORS.NS --factor 2.5 --atr 7 --period 90d")
        print("\nRunning demo with default stocks...\n")
        
        test_stocks = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "TATAMOTORS.NS"]
        
        for ticker in test_stocks:
            try:
                analyze_historical_signals(ticker, factor=3.0, atr_period=10, period='365d', days_back=30)
                print("\n" + "="*70 + "\n")
            except Exception as e:
                print(f"❌ Error analyzing {ticker}: {e}")
                print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main() 