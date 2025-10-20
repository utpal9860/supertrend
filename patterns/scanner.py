"""
Chart Pattern Scanner - Main Scanner Module

This module provides the main CLI interface for scanning stocks and detecting chart patterns.
It uses yfinance to fetch data and applies various pattern detection algorithms.
"""

import argparse
import sys
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from typing import List, Dict, Any
import json
from datetime import datetime, timedelta

from chart_patterns.double_top import DoubleTopPattern
from chart_patterns.double_bottom import DoubleBottomPattern
from chart_patterns.head_and_shoulders import HeadAndShouldersPattern
from chart_patterns.triangle_patterns import AscendingTrianglePattern, DescendingTrianglePattern
import utils


class ChartPatternScanner:
    """
    Main scanner class that orchestrates pattern detection across multiple stocks.
    """
    
    def __init__(self):
        self.patterns = utils.PATTERN_MAP
        self.results = []
        
    def fetch_data(self, symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
        """
        Fetch stock data using yfinance.
        
        Args:
            symbol: Stock symbol
            period: Data period (e.g., "6mo", "1y")
            interval: Data interval (e.g., "1d", "1h")
            
        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                print(f"⚠️  No data found for {symbol}")
                return pd.DataFrame()
            
            return data
        except Exception as e:
            print(f"❌ Error fetching data for {symbol}: {e}")
            return pd.DataFrame()
    
    def scan_single_stock(self, symbol: str, patterns: List[str], 
                         period: str = "6mo", plot: bool = False) -> Dict[str, Any]:
        """
        Scan a single stock for patterns.
        
        Args:
            symbol: Stock symbol
            patterns: List of pattern names to check
            period: Data period
            plot: Whether to generate plots
            
        Returns:
            Dictionary with scan results
        """
        print(f"🔍 Scanning {symbol}...")
        
        data = self.fetch_data(symbol, period)
        if data.empty:
            return {"symbol": symbol, "patterns_found": [], "error": "No data available"}
        
        found_patterns = []
        
        for pattern_name in patterns:
            if pattern_name not in self.patterns:
                print(f"⚠️  Unknown pattern: {pattern_name}")
                continue
                
            pattern = self.patterns[pattern_name]
            if pattern.match(data):
                confidence = pattern.get_confidence()
                pattern_info = pattern.get_pattern_info()
                formation_start, formation_end = pattern.get_formation_period()
                pattern_dates = pattern.get_pattern_dates()
                trade_signal = pattern.get_trade_signal()
                
                found_patterns.append({
                    "pattern": pattern_name,
                    "confidence": confidence,
                    "info": pattern_info,
                    "confirmations": pattern.get_confirmations()
                })
                
                print(f"✅ {pattern_name} detected (confidence: {confidence:.2f})")
                print(f"   📅 Formation Period: {formation_start} to {formation_end}")
                print(f"   📊 Pattern Points: {len(pattern_dates)} key points identified")
                
                if pattern_info.get('formation_period_days'):
                    print(f"   ⏱️  Duration: {pattern_info['formation_period_days']} days")
                
                # Display confirmation information
                confirmations = pattern.get_confirmations()
                if confirmations:
                    print(f"   🔍 CONFIRMATIONS:")
                    for conf_name, passed in confirmations.items():
                        status = "✓" if passed else "✗"
                        print(f"      {conf_name}: {status}")
                
                # Display trading signal information
                if trade_signal:
                    print(f"   💰 TRADING SIGNAL:")
                    print(f"      Signal: {trade_signal.signal_type.value}")
                    print(f"      Entry: {trade_signal.entry_price:.2f}")
                    print(f"      Stop Loss: {trade_signal.stop_loss:.2f}")
                    print(f"      Risk-Reward Ratio: {trade_signal.risk_reward_ratio:.2f}")
                    print(f"      Targets: {', '.join([f'{t:.2f}' for t in trade_signal.targets])}")
                    print(f"      Entry Reason: {trade_signal.entry_reason}")
                    print(f"      Stop Loss Reason: {trade_signal.stop_loss_reason}")
                    for i, reason in enumerate(trade_signal.target_reasons, 1):
                        print(f"      Target {i} Reason: {reason}")
                else:
                    print(f"   ⚠️  No trading signal generated")
                
                if plot:
                    self._plot_pattern(data, symbol, pattern)
            else:
                print(f"❌ No {pattern_name} pattern found")
        
        return {
            "symbol": symbol,
            "patterns_found": found_patterns,
            "data_points": len(data),
            "scan_time": datetime.now().isoformat(),
            "data_period": f"{data.index[0].strftime('%Y-%m-%d')} to {data.index[-1].strftime('%Y-%m-%d')}"
        }
    
    def scan_multiple_stocks(self, symbols: List[str], patterns: List[str],
                           period: str = "6mo", plot: bool = False) -> List[Dict[str, Any]]:
        """
        Scan multiple stocks for patterns.
        
        Args:
            symbols: List of stock symbols
            patterns: List of pattern names to check
            period: Data period
            plot: Whether to generate plots
            
        Returns:
            List of scan results
        """
        results = []
        
        for i, symbol in enumerate(symbols, 1):
            print(f"\n📊 [{i}/{len(symbols)}] Scanning {symbol}")
            result = self.scan_single_stock(symbol, patterns, period, plot)
            results.append(result)
        
        return results
    
    def _plot_pattern(self, data: pd.DataFrame, symbol: str, pattern):
        """Generate and save pattern plot in a date-based subfolder, replacing if already present."""
        try:
            import os
            from datetime import datetime
            # Create date-based subfolder
            today_str = datetime.now().strftime('%Y-%m-%d')
            plots_dir = os.path.join("plots", today_str)
            if not os.path.exists(plots_dir):
                os.makedirs(plots_dir)
            # Use only symbol and pattern name for filename (no timestamp)
            pattern_name = pattern.name.replace(' ', '_').lower()
            filename = f"{symbol}_{pattern_name}.png"
            save_path = os.path.join(plots_dir, filename)
            pattern.plot_pattern(data, save_path)
            print(f"📈 Plot saved as {save_path}")
        except Exception as e:
            print(f"⚠️  Error generating plot: {e}")
    
    def print_summary(self, results: List[Dict[str, Any]]):
        """Print comprehensive scan summary with detailed table."""
        print("\n" + "="*60)
        print("📊 SCAN SUMMARY")
        print("="*60)
        
        total_stocks = len(results)
        stocks_with_patterns = sum(1 for r in results if r.get("patterns_found"))
        
        print(f"Total stocks scanned: {total_stocks}")
        print(f"Stocks with patterns: {stocks_with_patterns}")
        print(f"Success rate: {stocks_with_patterns/total_stocks*100:.1f}%")
        
        # Pattern statistics
        pattern_counts = {}
        formation_periods = []
        
        for result in results:
            for pattern_info in result.get("patterns_found", []):
                pattern_name = pattern_info["pattern"]
                pattern_counts[pattern_name] = pattern_counts.get(pattern_name, 0) + 1
                
                # Collect formation period information
                info = pattern_info.get("info", {})
                if info.get("formation_start") and info.get("formation_end"):
                    formation_periods.append({
                        "symbol": result["symbol"],
                        "pattern": pattern_name,
                        "start": info["formation_start"],
                        "end": info["formation_end"],
                        "duration": info.get("formation_period_days", "Unknown")
                    })
        
        if pattern_counts:
            print("\nPattern Distribution:")
            for pattern, count in sorted(pattern_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  {pattern}: {count} occurrences")
        
        # High confidence patterns
        high_confidence = []
        for result in results:
            for pattern_info in result.get("patterns_found", []):
                if pattern_info["confidence"] > 0.8:
                    high_confidence.append({
                        "symbol": result["symbol"],
                        "pattern": pattern_info["pattern"],
                        "confidence": pattern_info["confidence"]
                    })
        
        if high_confidence:
            print(f"\nHigh Confidence Patterns (>80%):")
            for item in high_confidence:
                print(f"  {item['symbol']}: {item['pattern']} ({item['confidence']:.2f})")
        
        # Trading signal analysis
        trading_signals = []
        high_rr_signals = []
        
        for result in results:
            for pattern_info in result.get("patterns_found", []):
                info = pattern_info.get("info", {})
                if info.get("trading_signal"):
                    trading_signals.append({
                        "symbol": result["symbol"],
                        "pattern": pattern_info["pattern"],
                        "signal": info["trading_signal"],
                        "entry": info.get("entry_price"),
                        "stop_loss": info.get("stop_loss"),
                        "rr_ratio": info.get("risk_reward_ratio", 0),
                        "targets": info.get("targets", [])
                    })
                    
                    # High risk-reward ratio signals
                    if info.get("risk_reward_ratio", 0) > 2.0:
                        high_rr_signals.append({
                            "symbol": result["symbol"],
                            "pattern": pattern_info["pattern"],
                            "rr_ratio": info["risk_reward_ratio"],
                            "signal": info["trading_signal"]
                        })
        
        if trading_signals:
            print(f"\n💰 Trading Signals Generated: {len(trading_signals)}")
            
            # Signal type distribution
            signal_types = {}
            for signal in trading_signals:
                signal_type = signal["signal"]
                signal_types[signal_type] = signal_types.get(signal_type, 0) + 1
            
            print(f"Signal Distribution:")
            for signal_type, count in signal_types.items():
                print(f"  {signal_type}: {count}")
            
            # High R:R ratio signals
            if high_rr_signals:
                print(f"\n🎯 High Risk-Reward Opportunities (>2:1):")
                for signal in sorted(high_rr_signals, key=lambda x: x["rr_ratio"], reverse=True):
                    print(f"  {signal['symbol']} - {signal['pattern']}: {signal['signal']} (R:R {signal['rr_ratio']:.2f})")
        
        # Formation period analysis
        if formation_periods:
            print(f"\n📅 Pattern Formation Analysis:")
            print(f"  Total patterns with date info: {len(formation_periods)}")
            
            # Show recent patterns
            recent_patterns = sorted(formation_periods, key=lambda x: x["end"], reverse=True)[:5]
            print(f"  Recent patterns:")
            for pattern in recent_patterns:
                print(f"    {pattern['symbol']} - {pattern['pattern']}: {pattern['start']} to {pattern['end']} ({pattern['duration']} days)")
        
        # Print detailed table
        self._print_detailed_table(results)
    
    def _print_detailed_table(self, results: List[Dict[str, Any]]):
        """Print detailed table with all pattern information."""
        print("\n" + "="*140)
        print("📋 DETAILED PATTERN ANALYSIS TABLE")
        print("="*140)
        
        # Collect all pattern data for table
        table_data = []
        
        def is_confirmed(conf):
            if isinstance(conf, dict):
                return conf.get("confirmed", False)
            return bool(conf)
        
        for result in results:
            symbol = result["symbol"]
            for pattern_info in result.get("patterns_found", []):
                pattern_name = pattern_info["pattern"]
                confidence = pattern_info["confidence"]
                info = pattern_info.get("info", {})
                
                # Trading signal details
                signal = info.get("trading_signal", "N/A")
                entry = info.get("entry_price", "N/A")
                stop_loss = info.get("stop_loss", "N/A")
                targets = info.get("targets", [])
                rr_ratio = info.get("risk_reward_ratio", "N/A")
                
                # Pattern formation details
                formation_start = info.get("formation_start", "N/A")
                formation_end = info.get("formation_end", "N/A")
                formation_days = info.get("formation_period_days", "N/A")
                
                # Pattern description and signal type
                description = info.get("description", "N/A")
                pattern_signal = info.get("signal", "N/A")  # Bullish/Bearish
                
                # Breakout confirmation
                confirmations = pattern_info.get("confirmations", {})
                confirmed_count = sum(1 for conf in confirmations.values() if is_confirmed(conf))
                total_confirmations = len(confirmations) if confirmations else 0
                breakout_confirmed = f"{confirmed_count}/{total_confirmations}" if total_confirmations > 0 else "N/A"
                
                # Format targets
                if targets and isinstance(targets, list):
                    target_str = ", ".join([f"{t:.2f}" for t in targets[:3]])  # Show first 3 targets
                    if len(targets) > 3:
                        target_str += f" (+{len(targets)-3} more)"
                else:
                    target_str = "N/A"
                
                # Format entry and stop loss
                entry_str = f"{entry:.2f}" if isinstance(entry, (int, float)) else str(entry)
                stop_loss_str = f"{stop_loss:.2f}" if isinstance(stop_loss, (int, float)) else str(stop_loss)
                rr_str = f"{rr_ratio:.2f}" if isinstance(rr_ratio, (int, float)) else str(rr_ratio)
                
                # Format formation period
                if formation_start != "N/A" and formation_end != "N/A":
                    formation_str = f"{formation_start[:10]} to {formation_end[:10]}"
                else:
                    formation_str = "N/A"
                
                # Format formation days
                days_str = f"{formation_days} days" if isinstance(formation_days, (int, float)) else str(formation_days)
                
                table_data.append({
                    "Symbol": symbol,
                    "Pattern": pattern_name,
                    "Confidence": f"{confidence:.2f}",
                    "Type": pattern_signal,
                    "Signal": signal,
                    "Entry": entry_str,
                    "Stop Loss": stop_loss_str,
                    "R:R Ratio": rr_str,
                    "Formation": formation_str,
                    "Duration": days_str,
                    "Confirmed": breakout_confirmed,
                    "Targets": target_str
                })
        
        if not table_data:
            print("No patterns found to display in table.")
            return
        
        # Sort by confidence (highest first)
        table_data.sort(key=lambda x: float(x["Confidence"]), reverse=True)
        
        # Print table header
        headers = ["Symbol", "Pattern", "Confidence", "Type", "Signal", "Entry", "Stop Loss", "R:R Ratio", "Formation", "Duration", "Confirmed", "Targets"]
        col_widths = [12, 18, 10, 8, 8, 10, 10, 8, 20, 10, 10, 20]
        
        # Print header
        header_line = "│"
        separator_line = "├"
        for i, header in enumerate(headers):
            header_line += f" {header:<{col_widths[i]}} │"
            separator_line += "─" * (col_widths[i] + 2) + "┼"
        separator_line = separator_line[:-1] + "┤"
        
        print(header_line)
        print(separator_line)
        
        # Print data rows
        for row in table_data:
            row_line = "│"
            for i, header in enumerate(headers):
                value = row[header]
                # Truncate long values to fit column width
                if len(str(value)) > col_widths[i]:
                    value = str(value)[:col_widths[i]-3] + "..."
                row_line += f" {value:<{col_widths[i]}} │"
            print(row_line)
        
        # Print footer
        footer_line = "└"
        for i in range(len(headers)):
            footer_line += "─" * (col_widths[i] + 2) + "┴"
        footer_line = footer_line[:-1] + "┘"
        print(footer_line)
        
        # Print summary statistics
        print(f"\n📊 Table Summary:")
        print(f"  Total patterns in table: {len(table_data)}")
        
        # Count by pattern type
        pattern_counts = {}
        for row in table_data:
            pattern = row["Pattern"]
            pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
        
        if pattern_counts:
            print(f"  Pattern distribution: {pattern_counts}")
        
        # Count by signal type
        signal_counts = {}
        for row in table_data:
            signal = row["Signal"]
            if signal != "N/A":
                signal_counts[signal] = signal_counts.get(signal, 0) + 1
        
        if signal_counts:
            print(f"  Trading signals: {signal_counts}")
        
        # High confidence patterns
        high_conf = [row for row in table_data if float(row["Confidence"]) > 0.8]
        if high_conf:
            print(f"  High confidence patterns (>80%): {len(high_conf)}")
        
        # High R:R ratio patterns
        high_rr = [row for row in table_data if row["R:R Ratio"] != "N/A" and float(row["R:R Ratio"]) > 2.0]
        if high_rr:
            print(f"  High R:R ratio patterns (>2:1): {len(high_rr)}")
        
        # Recent patterns (formed in last 30 days)
        recent_patterns = []
        for row in table_data:
            if row["Formation"] != "N/A" and "2025" in row["Formation"]:
                recent_patterns.append(row)
        
        if recent_patterns:
            print(f"  Recent patterns (2025): {len(recent_patterns)}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Chart Pattern Scanner - Detect technical patterns in stock data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scanner.py --stock AAPL --patterns double_top double_bottom --plot
  python scanner.py --file stocks.txt --patterns all --period 1y
  python scanner.py --stock TSLA --patterns head_and_shoulders --period 3mo
        """
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--stock", help="Single stock symbol to scan")
    input_group.add_argument("--file", help="File containing list of stock symbols")
    
    # Pattern options
    parser.add_argument("--patterns", nargs="+", required=True,
                       help="Patterns to detect (or 'all' for all patterns)")
    
    # Data options
    parser.add_argument("--period", default="6mo",
                       help="Data period (1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)")
    parser.add_argument("--interval", default="1d",
                       help="Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)")
    
    # Output options
    parser.add_argument("--plot", action="store_true",
                       help="Generate plots for detected patterns")
    parser.add_argument("--output", help="Output file for results (JSON)")
    parser.add_argument("--quiet", action="store_true",
                       help="Suppress detailed output")
    
    args = parser.parse_args()
    
    # Initialize scanner
    scanner = ChartPatternScanner()
    
    # Determine patterns to scan
    if "all" in args.patterns:
        patterns_to_scan = list(utils.PATTERN_MAP.keys())
    else:
        patterns_to_scan = args.patterns
    
    # Validate patterns
    invalid_patterns = [p for p in patterns_to_scan if p not in utils.PATTERN_MAP]
    if invalid_patterns:
        print(f"❌ Invalid patterns: {invalid_patterns}")
        print(f"Available patterns: {list(utils.PATTERN_MAP.keys())}")
        sys.exit(1)
    
    # Get stock symbols
    if args.stock:
        symbols = [args.stock.upper()]
    else:
        symbols = utils.load_stock_list(args.file)
        if not symbols:
            print(f"❌ No valid symbols found in {args.file}")
            sys.exit(1)
    
    # Perform scan
    print(f"🚀 Starting scan of {len(symbols)} stock(s) for {len(patterns_to_scan)} pattern(s)")
    print(f"Patterns: {', '.join(patterns_to_scan)}")
    print(f"Period: {args.period}")
    
    results = scanner.scan_multiple_stocks(symbols, patterns_to_scan, args.period, args.plot)
    
    # Print summary
    if not args.quiet:
        scanner.print_summary(results)
    
    # Save results
    if args.output:
        utils.save_results(results, args.output)
        print(f"\n💾 Results saved to {args.output}")
    
    # Exit with appropriate code
    stocks_with_patterns = sum(1 for r in results if r.get("patterns_found"))
    if stocks_with_patterns > 0:
        print(f"\n✅ Scan complete! Found patterns in {stocks_with_patterns} stock(s)")
        sys.exit(0)
    else:
        print(f"\n⚠️  Scan complete! No patterns found in any stocks")
        sys.exit(1)


if __name__ == "__main__":
    main() 