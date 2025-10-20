#!/usr/bin/env python3
"""
Create NSE stocks file from CSV for pattern scanning
"""

import pandas as pd
import re

def create_nse_stocks_file():
    """Extract NSE stock symbols from CSV and create a clean text file."""
    
    # Read the CSV file
    df = pd.read_csv('Ticker_List_NSE_India.csv')
    
    # Extract symbols from Yahoo_Equivalent_Code column
    symbols = []
    for code in df['Yahoo_Equivalent_Code']:
        # Remove quotes and commas, extract just the symbol
        if isinstance(code, str):
            # Extract the symbol part (remove quotes and commas)
            symbol = re.sub(r"['\",]", "", code).strip()
            if symbol.endswith('.NS'):
                symbols.append(symbol)
    
    # Remove duplicates and sort
    symbols = sorted(list(set(symbols)))
    
    # Write to file
    with open('nse_stocks.txt', 'w') as f:
        for symbol in symbols:
            f.write(f"{symbol}\n")
    
    print(f"Created nse_stocks.txt with {len(symbols)} unique NSE stock symbols")
    print("Sample symbols:")
    for symbol in symbols[:10]:
        print(f"  {symbol}")
    
    return symbols

if __name__ == "__main__":
    create_nse_stocks_file() 