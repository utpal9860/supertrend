"""
Create Sample Stock List

This script creates a clean sample stock list file with proper formatting.
"""

def create_sample_stock_list():
    """Create a clean sample stock list file."""
    
    sample_stocks = [
        "# US Stocks",
        "AAPL",
        "MSFT", 
        "GOOGL",
        "AMZN",
        "TSLA",
        "",
        "# NSE Stocks (Indian Market)",
        "RELIANCE.NS",
        "TCS.NS",
        "HDFCBANK.NS",
        "INFY.NS",
        "ICICIBANK.NS"
    ]
    
    try:
        with open("sample_stocks.txt", "w", encoding="utf-8") as f:
            for stock in sample_stocks:
                f.write(f"{stock}\n")
        print("✅ Sample stock list created successfully!")
        print("📄 File: sample_stocks.txt")
        
        # Show the content
        print("\n📋 File contents:")
        with open("sample_stocks.txt", "r", encoding="utf-8") as f:
            for line in f:
                print(f"  {line.rstrip()}")
                
    except Exception as e:
        print(f"❌ Error creating sample stock list: {e}")


if __name__ == "__main__":
    create_sample_stock_list() 