"""
Pattern Details Viewer

This utility script displays detailed information about detected patterns
including formation dates, prices, and chart representations.
"""

import json
import sys
from datetime import datetime
import scanner
import utils


def display_pattern_details(result_file: str = None, symbol: str = None, pattern_name: str = None):
    """
    Display detailed information about detected patterns.
    
    Args:
        result_file: JSON file with scan results
        symbol: Specific stock symbol to analyze
        pattern_name: Specific pattern to analyze
    """
    if result_file:
        results = utils.load_results(result_file)
    else:
        print("❌ Please provide a result file or run a scan first")
        return
    
    if not results:
        print("❌ No results found")
        return
    
    print("="*80)
    print("📊 DETAILED PATTERN ANALYSIS")
    print("="*80)
    
    for result in results:
        if symbol and result["symbol"] != symbol:
            continue
            
        print(f"\n🎯 Stock: {result['symbol']}")
        print(f"📅 Data Period: {result.get('data_period', 'Unknown')}")
        print(f"📊 Data Points: {result.get('data_points', 0)}")
        
        patterns_found = result.get("patterns_found", [])
        if not patterns_found:
            print("   ❌ No patterns detected")
            continue
        
        for pattern_info in patterns_found:
            if pattern_name and pattern_info["pattern"] != pattern_name:
                continue
                
            pattern_name = pattern_info["pattern"]
            confidence = pattern_info["confidence"]
            info = pattern_info.get("info", {})
            
            print(f"\n   🔍 Pattern: {pattern_name}")
            print(f"   📈 Confidence: {confidence:.2f}")
            print(f"   📅 Formation Period: {info.get('formation_start', 'Unknown')} to {info.get('formation_end', 'Unknown')}")
            
            if info.get('formation_period_days'):
                print(f"   ⏱️  Duration: {info['formation_period_days']} days")
            
            print(f"   📊 Signal: {info.get('signal', 'Unknown')}")
            print(f"   💡 Description: {info.get('description', 'No description')}")
            
            # Display pattern-specific details
            if pattern_name == "double_bottom":
                display_double_bottom_details(info)
            elif pattern_name == "double_top":
                display_double_top_details(info)
            elif pattern_name == "head_and_shoulders":
                display_head_shoulders_details(info)
            
            print("   " + "-"*60)


def display_double_bottom_details(info: dict):
    """Display detailed information for double bottom pattern."""
    print(f"\n   📊 Double Bottom Details:")
    
    first_trough = info.get("first_trough", {})
    peak = info.get("peak", {})
    second_trough = info.get("second_trough", {})
    
    print(f"      First Trough: ${first_trough.get('price', 0):.2f} on {first_trough.get('date', 'Unknown')}")
    print(f"      Peak: ${peak.get('price', 0):.2f} on {peak.get('date', 'Unknown')}")
    print(f"      Second Trough: ${second_trough.get('price', 0):.2f} on {second_trough.get('date', 'Unknown')}")
    
    # Calculate price differences
    if first_trough.get('price') and second_trough.get('price'):
        price_diff = abs(first_trough['price'] - second_trough['price'])
        price_diff_pct = (price_diff / max(first_trough['price'], second_trough['price'])) * 100
        print(f"      Trough Similarity: {price_diff_pct:.2f}% difference")


def display_double_top_details(info: dict):
    """Display detailed information for double top pattern."""
    print(f"\n   �� Double Top Details:")
    
    first_peak = info.get("first_peak", {})
    trough = info.get("trough", {})
    second_peak = info.get("second_peak", {})
    
    print(f"      First Peak: ${first_peak.get('price', 0):.2f} on {first_peak.get('date', 'Unknown')}")
    print(f"      Trough: ${trough.get('price', 0):.2f} on {trough.get('date', 'Unknown')}")
    print(f"      Second Peak: ${second_peak.get('price', 0):.2f} on {second_peak.get('date', 'Unknown')}")
    
    # Calculate price differences
    if first_peak.get('price') and second_peak.get('price'):
        price_diff = abs(first_peak['price'] - second_peak['price'])
        price_diff_pct = (price_diff / max(first_peak['price'], second_peak['price'])) * 100
        print(f"      Peak Similarity: {price_diff_pct:.2f}% difference")


def display_head_shoulders_details(info: dict):
    """Display detailed information for head and shoulders pattern."""
    print(f"\n   📊 Head and Shoulders Details:")
    
    left_shoulder = info.get("left_shoulder", {})
    head = info.get("head", {})
    right_shoulder = info.get("right_shoulder", {})
    
    print(f"      Left Shoulder: ${left_shoulder.get('price', 0):.2f} on {left_shoulder.get('date', 'Unknown')}")
    print(f"      Head: ${head.get('price', 0):.2f} on {head.get('date', 'Unknown')}")
    print(f"      Right Shoulder: ${right_shoulder.get('price', 0):.2f} on {right_shoulder.get('date', 'Unknown')}")


def main():
    """Main entry point for pattern details viewer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Display detailed pattern information")
    parser.add_argument("--file", help="JSON result file to analyze")
    parser.add_argument("--symbol", help="Specific stock symbol to analyze")
    parser.add_argument("--pattern", help="Specific pattern to analyze")
    
    args = parser.parse_args()
    
    if not args.file:
        print("❌ Please provide a result file with --file")
        print("Example: python pattern_details.py --file results.json")
        sys.exit(1)
    
    display_pattern_details(args.file, args.symbol, args.pattern)


if __name__ == "__main__":
    main() 