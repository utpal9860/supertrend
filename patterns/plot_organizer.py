"""
Plot Organizer

This utility script helps organize and manage generated pattern plots.
It can list plots, organize them by date/symbol, and provide statistics.
"""

import os
import glob
from datetime import datetime
from collections import defaultdict


def list_plots(plots_dir: str = "plots"):
    """
    List all generated plots with details.
    
    Args:
        plots_dir: Directory containing plots
    """
    if not os.path.exists(plots_dir):
        print(f"❌ Plots directory '{plots_dir}' not found")
        return
    
    plot_files = glob.glob(os.path.join(plots_dir, "*.png"))
    
    if not plot_files:
        print(f"📁 No plots found in '{plots_dir}'")
        return
    
    print(f"📊 Found {len(plot_files)} plots in '{plots_dir}':")
    print("="*80)
    
    # Group by symbol
    symbol_groups = defaultdict(list)
    pattern_groups = defaultdict(list)
    
    for plot_file in sorted(plot_files):
        filename = os.path.basename(plot_file)
        file_size = os.path.getsize(plot_file) / 1024  # KB
        
        # Parse filename: SYMBOL_PATTERN_TIMESTAMP.png
        parts = filename.replace('.png', '').split('_')
        if len(parts) >= 3:
            symbol = parts[0]
            pattern = '_'.join(parts[1:-1])  # Handle patterns with underscores
            timestamp = parts[-1]
            
            symbol_groups[symbol].append((filename, file_size, pattern, timestamp))
            pattern_groups[pattern].append((filename, file_size, symbol, timestamp))
    
    # Display by symbol
    print("📈 Plots by Symbol:")
    for symbol, plots in sorted(symbol_groups.items()):
        print(f"\n  🎯 {symbol} ({len(plots)} plots):")
        for filename, size, pattern, timestamp in plots:
            print(f"    📄 {filename} ({size:.1f} KB) - {pattern}")
    
    # Display by pattern
    print(f"\n📊 Plots by Pattern:")
    for pattern, plots in sorted(pattern_groups.items()):
        print(f"\n  🔍 {pattern} ({len(plots)} plots):")
        for filename, size, symbol, timestamp in plots:
            print(f"    📄 {filename} ({size:.1f} KB) - {symbol}")


def get_plot_statistics(plots_dir: str = "plots"):
    """
    Get statistics about generated plots.
    
    Args:
        plots_dir: Directory containing plots
    """
    if not os.path.exists(plots_dir):
        print(f"❌ Plots directory '{plots_dir}' not found")
        return
    
    plot_files = glob.glob(os.path.join(plots_dir, "*.png"))
    
    if not plot_files:
        print(f"📁 No plots found in '{plots_dir}'")
        return
    
    # Calculate statistics
    total_size = sum(os.path.getsize(f) for f in plot_files)
    total_size_mb = total_size / (1024 * 1024)
    
    # Parse filenames for statistics
    symbols = set()
    patterns = set()
    dates = set()
    
    for plot_file in plot_files:
        filename = os.path.basename(plot_file)
        parts = filename.replace('.png', '').split('_')
        
        if len(parts) >= 3:
            symbols.add(parts[0])
            patterns.add('_'.join(parts[1:-1]))
            dates.add(parts[-1][:8])  # YYYYMMDD part
    
    print("📊 Plot Statistics:")
    print("="*50)
    print(f"Total plots: {len(plot_files)}")
    print(f"Total size: {total_size_mb:.2f} MB")
    print(f"Unique symbols: {len(symbols)}")
    print(f"Unique patterns: {len(patterns)}")
    print(f"Date range: {len(dates)} days")
    
    if symbols:
        print(f"\nSymbols: {', '.join(sorted(symbols))}")
    
    if patterns:
        print(f"Patterns: {', '.join(sorted(patterns))}")


def clean_old_plots(plots_dir: str = "plots", days_old: int = 30):
    """
    Clean old plots (older than specified days).
    
    Args:
        plots_dir: Directory containing plots
        days_old: Remove plots older than this many days
    """
    if not os.path.exists(plots_dir):
        print(f"❌ Plots directory '{plots_dir}' not found")
        return
    
    plot_files = glob.glob(os.path.join(plots_dir, "*.png"))
    
    if not plot_files:
        print(f"📁 No plots found in '{plots_dir}'")
        return
    
    cutoff_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff_date = cutoff_date.replace(day=cutoff_date.day - days_old)
    
    removed_count = 0
    removed_size = 0
    
    for plot_file in plot_files:
        file_time = datetime.fromtimestamp(os.path.getctime(plot_file))
        
        if file_time < cutoff_date:
            file_size = os.path.getsize(plot_file)
            os.remove(plot_file)
            removed_count += 1
            removed_size += file_size
            print(f"🗑️  Removed: {os.path.basename(plot_file)}")
    
    if removed_count > 0:
        print(f"\n✅ Cleaned {removed_count} old plots ({removed_size/1024:.1f} KB)")
    else:
        print(f"✅ No plots older than {days_old} days found")


def main():
    """Main entry point for plot organizer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Organize and manage pattern plots")
    parser.add_argument("--list", action="store_true", help="List all plots with details")
    parser.add_argument("--stats", action="store_true", help="Show plot statistics")
    parser.add_argument("--clean", type=int, metavar="DAYS", help="Remove plots older than DAYS")
    parser.add_argument("--dir", default="plots", help="Plots directory (default: plots)")
    
    args = parser.parse_args()
    
    if args.list:
        list_plots(args.dir)
    elif args.stats:
        get_plot_statistics(args.dir)
    elif args.clean:
        clean_old_plots(args.dir, args.clean)
    else:
        # Default: show statistics
        get_plot_statistics(args.dir)
        print("\n" + "="*50)
        list_plots(args.dir)


if __name__ == "__main__":
    main() 