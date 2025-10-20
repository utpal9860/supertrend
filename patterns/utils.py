"""
Chart Pattern Scanner - Utility Functions

This module provides utility functions for the chart pattern scanner,
including pattern registration, file I/O operations, and helper functions.
"""

import json
import os
from typing import List, Dict, Any
from chart_patterns.double_top import DoubleTopPattern
from chart_patterns.double_bottom import DoubleBottomPattern
from chart_patterns.head_and_shoulders import HeadAndShouldersPattern
from chart_patterns.triangle_patterns import AscendingTrianglePattern, DescendingTrianglePattern
from chart_patterns.cup_and_handle import CupAndHandlePattern
from chart_patterns.descending_triangle_breakout import DescendingTriangleBreakoutPattern


# Pattern Registry - Maps pattern names to pattern instances
PATTERN_MAP = {
    "double_top": DoubleTopPattern(),
    "double_bottom": DoubleBottomPattern(),
    "head_and_shoulders": HeadAndShouldersPattern(),
    "ascending_triangle": AscendingTrianglePattern(),
    "descending_triangle": DescendingTrianglePattern(),
    "cup_and_handle": CupAndHandlePattern(),
    "descending_triangle_breakout": DescendingTriangleBreakoutPattern(),
}


def register_pattern(name: str, pattern_instance):
    """
    Register a new pattern in the pattern map.
    
    Args:
        name: Pattern name (used in CLI)
        pattern_instance: Instance of the pattern class
    """
    PATTERN_MAP[name] = pattern_instance


def get_available_patterns() -> List[str]:
    """Get list of available pattern names."""
    return list(PATTERN_MAP.keys())


def load_stock_list(filename: str) -> List[str]:
    """
    Load stock symbols from a file.
    
    Args:
        filename: Path to file containing stock symbols
        
    Returns:
        List of stock symbols
    """
    symbols = []
    
    try:
        with open(filename, 'r') as f:
            for line in f:
                # Strip whitespace and skip empty lines/comments
                symbol = line.strip()
                if symbol and not symbol.startswith('#'):
                    symbols.append(symbol.upper())
    except FileNotFoundError:
        print(f"❌ File not found: {filename}")
        return []
    except Exception as e:
        print(f"❌ Error reading file {filename}: {e}")
        return []
    
    return symbols


def save_results(results: List[Dict[str, Any]], filename: str):
    """
    Save scan results to a JSON file.
    
    Args:
        results: List of scan results
        filename: Output filename
    """
    try:
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
    except Exception as e:
        print(f"❌ Error saving results to {filename}: {e}")


def load_results(filename: str) -> List[Dict[str, Any]]:
    """
    Load scan results from a JSON file.
    
    Args:
        filename: Input filename
        
    Returns:
        List of scan results
    """
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ File not found: {filename}")
        return []
    except Exception as e:
        print(f"❌ Error loading results from {filename}: {e}")
        return []


def create_sample_stock_list(filename: str = "sample_stocks.txt"):
    """
    Create a sample stock list file with popular stocks.
    
    Args:
        filename: Output filename
    """
    sample_stocks = [
        "AAPL",  # Apple
        "MSFT",  # Microsoft
        "GOOGL", # Google
        "AMZN",  # Amazon
        "TSLA",  # Tesla
        "META",  # Meta
        "NVDA",  # NVIDIA
        "NFLX",  # Netflix
        "JPM",   # JPMorgan Chase
        "JNJ",   # Johnson & Johnson
        "V",     # Visa
        "PG",    # Procter & Gamble
        "UNH",   # UnitedHealth
        "HD",    # Home Depot
        "MA",    # Mastercard
        "DIS",   # Disney
        "PYPL",  # PayPal
        "ADBE",  # Adobe
        "CRM",   # Salesforce
        "NKE",   # Nike
    ]
    
    try:
        with open(filename, 'w') as f:
            for stock in sample_stocks:
                f.write(f"{stock}\n")
        print(f"✅ Sample stock list created: {filename}")
    except Exception as e:
        print(f"❌ Error creating sample stock list: {e}")


def validate_stock_symbol(symbol: str) -> bool:
    """
    Basic validation for stock symbols.
    
    Args:
        symbol: Stock symbol to validate
        
    Returns:
        bool: True if symbol appears valid
    """
    if not symbol:
        return False
    
    # Basic checks
    if len(symbol) > 10:
        return False
    
    # Check for valid characters (letters, numbers, dots)
    import re
    if not re.match(r'^[A-Z0-9.]+$', symbol.upper()):
        return False
    
    return True


def format_pattern_info(pattern_info: Dict[str, Any]) -> str:
    """
    Format pattern information for display.
    
    Args:
        pattern_info: Pattern information dictionary
        
    Returns:
        str: Formatted pattern information
    """
    if not pattern_info:
        return "No pattern information available"
    
    lines = []
    lines.append(f"Pattern: {pattern_info.get('pattern_type', 'Unknown')}")
    lines.append(f"Confidence: {pattern_info.get('confidence', 0):.2f}")
    lines.append(f"Signal: {pattern_info.get('signal', 'Unknown')}")
    lines.append(f"Description: {pattern_info.get('description', 'No description')}")
    
    return "\n".join(lines)


def get_pattern_statistics(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calculate statistics from scan results.
    
    Args:
        results: List of scan results
        
    Returns:
        Dictionary with statistics
    """
    stats = {
        "total_stocks": len(results),
        "stocks_with_patterns": 0,
        "total_patterns": 0,
        "pattern_counts": {},
        "confidence_distribution": {
            "high": 0,    # > 0.8
            "medium": 0,  # 0.6 - 0.8
            "low": 0      # < 0.6
        }
    }
    
    for result in results:
        patterns_found = result.get("patterns_found", [])
        if patterns_found:
            stats["stocks_with_patterns"] += 1
            stats["total_patterns"] += len(patterns_found)
            
            for pattern_info in patterns_found:
                pattern_name = pattern_info["pattern"]
                confidence = pattern_info["confidence"]
                
                # Count patterns
                stats["pattern_counts"][pattern_name] = stats["pattern_counts"].get(pattern_name, 0) + 1
                
                # Categorize confidence
                if confidence > 0.8:
                    stats["confidence_distribution"]["high"] += 1
                elif confidence > 0.6:
                    stats["confidence_distribution"]["medium"] += 1
                else:
                    stats["confidence_distribution"]["low"] += 1
    
    return stats


def print_statistics(stats: Dict[str, Any]):
    """
    Print formatted statistics.
    
    Args:
        stats: Statistics dictionary
    """
    print("\n" + "="*50)
    print("📊 DETAILED STATISTICS")
    print("="*50)
    
    print(f"Total stocks scanned: {stats['total_stocks']}")
    print(f"Stocks with patterns: {stats['stocks_with_patterns']}")
    print(f"Success rate: {stats['stocks_with_patterns']/stats['total_stocks']*100:.1f}%")
    print(f"Total patterns found: {stats['total_patterns']}")
    
    print("\nPattern Distribution:")
    for pattern, count in sorted(stats["pattern_counts"].items(), key=lambda x: x[1], reverse=True):
        percentage = count / stats["total_patterns"] * 100
        print(f"  {pattern}: {count} ({percentage:.1f}%)")
    
    print("\nConfidence Distribution:")
    total_patterns = stats["total_patterns"]
    if total_patterns > 0:
        print(f"  High (>80%): {stats['confidence_distribution']['high']} ({stats['confidence_distribution']['high']/total_patterns*100:.1f}%)")
        print(f"  Medium (60-80%): {stats['confidence_distribution']['medium']} ({stats['confidence_distribution']['medium']/total_patterns*100:.1f}%)")
        print(f"  Low (<60%): {stats['confidence_distribution']['low']} ({stats['confidence_distribution']['low']/total_patterns*100:.1f}%)") 