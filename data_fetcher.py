import pandas as pd
import yfinance as yf
import requests
import logging
import os
import pickle
import io
from datetime import datetime, timedelta
from typing import List, Optional
import time
from nifty50_tickers import NIFTY50_TICKERS


class DataFetcher:
    """
    Handles data acquisition for NSE stocks including ticker list and OHLC data.
    """
    
    def __init__(self, cache_dir: str = "data", cache_duration_hours: int = 24):
        """
        Initialize DataFetcher.
        
        Args:
            cache_dir: Directory to store cached data
            cache_duration_hours: How long to keep cached data (in hours)
        """
        self.cache_dir = cache_dir
        self.cache_duration = timedelta(hours=cache_duration_hours)
        
        # Create cache directory if it doesn't exist
        os.makedirs(cache_dir, exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
    
    def fetch_nifty50_tickers(self) -> List[str]:
        """
        Fetch Nifty 50 ticker symbols.
        
        Returns:
            List of Nifty 50 ticker symbols with .NS suffix
        """
        return NIFTY50_TICKERS.copy()
    
    def fetch_nse_tickers(self, force_refresh: bool = False) -> List[str]:
        """
        Fetch list of NSE ticker symbols from local CSV file.
        
        Args:
            force_refresh: Whether to force refresh the ticker list (ignored for CSV)
        
        Returns:
            List of NSE ticker symbols with .NS suffix
        """
        cache_file = os.path.join(self.cache_dir, "nse_tickers.pkl")
        
        # Check if cached data is still valid
        if not force_refresh and self._is_cache_valid(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    tickers = pickle.load(f)
                self.logger.info(f"Loaded {len(tickers)} tickers from cache")
                return tickers
            except Exception as e:
                self.logger.warning(f"Failed to load cached tickers: {e}")
        
        # Fetch fresh data from CSV
        tickers = self._fetch_tickers_from_nse()
        
        # Cache the data
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(tickers, f)
            self.logger.info(f"Cached {len(tickers)} tickers")
        except Exception as e:
            self.logger.error(f"Failed to cache tickers: {e}")
        
        return tickers
    
    def _fetch_tickers_from_nse(self) -> List[str]:
        """
        Fetch ticker list from local CSV file.
        
        Returns:
            List of NSE ticker symbols with .NS suffix
        """
        try:
            # Read from local CSV file
            csv_file = "Ticker_List_NSE_India.csv"
            if not os.path.exists(csv_file):
                self.logger.error(f"CSV file {csv_file} not found")
                return self._get_fallback_tickers()
            
            df = pd.read_csv(csv_file)
            
            # Check if YahooEquiv column exists (preferred) or Yahoo_Equivalent_Code
            if 'YahooEquiv' in df.columns:
                # Use YahooEquiv column which contains clean ticker symbols
                tickers = []
                for code in df['YahooEquiv']:
                    if pd.notna(code) and isinstance(code, str):
                        clean_code = code.strip()
                        if clean_code.endswith('.NS'):
                            tickers.append(clean_code)
                
                self.logger.info(f"Successfully loaded {len(tickers)} tickers from CSV file (YahooEquiv)")
                return tickers
            elif 'Yahoo_Equivalent_Code' in df.columns:
                # Fallback to Yahoo_Equivalent_Code column
                tickers = []
                for code in df['Yahoo_Equivalent_Code']:
                    if pd.notna(code) and isinstance(code, str):
                        # Remove quotes and commas, extract the ticker
                        clean_code = code.strip().strip("'").strip(",").strip()
                        if clean_code.endswith('.NS'):
                            tickers.append(clean_code)
                
                self.logger.info(f"Successfully loaded {len(tickers)} tickers from CSV file (Yahoo_Equivalent_Code)")
                return tickers
            else:
                self.logger.error("Neither YahooEquiv nor Yahoo_Equivalent_Code column found in CSV")
                return self._get_fallback_tickers()
                
        except Exception as e:
            self.logger.error(f"Failed to read from CSV: {e}")
            return self._get_fallback_tickers()
    
    def _get_fallback_tickers(self) -> List[str]:
        """
        Get fallback list of major NSE stocks.
        
        Returns:
            List of fallback ticker symbols
        """
        fallback_tickers = [
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
            "HINDUNILVR.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
            "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS", "HCLTECH.NS", "SUNPHARMA.NS",
            "TATAMOTORS.NS", "WIPRO.NS", "ULTRACEMCO.NS", "TITAN.NS", "BAJFINANCE.NS",
            "NESTLEIND.NS", "POWERGRID.NS", "NTPC.NS", "TECHM.NS", "BAJAJFINSV.NS",
            "ADANIENT.NS", "JSWSTEEL.NS", "ONGC.NS", "COALINDIA.NS", "DRREDDY.NS"
        ]
        
        self.logger.warning(f"Using fallback list of {len(fallback_tickers)} tickers")
        return fallback_tickers
    
    def fetch_ohlc(self, ticker: str, period: str = '365d', 
                   force_refresh: bool = False) -> Optional[pd.DataFrame]:
        """
        Fetch OHLC data for a given ticker.
        
        Args:
            ticker: Stock ticker symbol (e.g., 'TCS.NS')
            period: Data period (default: '365d')
            force_refresh: Whether to force refresh the data
        
        Returns:
            DataFrame with OHLC data or None if failed
        """
        cache_file = os.path.join(self.cache_dir, f"{ticker.replace('.', '_')}.pkl")
        
        # Check if cached data is still valid
        if not force_refresh and self._is_cache_valid(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    data = pickle.load(f)
                self.logger.debug(f"Loaded cached data for {ticker}")
                return data
            except Exception as e:
                self.logger.warning(f"Failed to load cached data for {ticker}: {e}")
        
        # Fetch fresh data
        data = self._fetch_ohlc_from_yfinance(ticker, period)
        
        if data is not None and not data.empty:
            # Cache the data
            try:
                with open(cache_file, 'wb') as f:
                    pickle.dump(data, f)
                self.logger.debug(f"Cached data for {ticker}")
            except Exception as e:
                self.logger.error(f"Failed to cache data for {ticker}: {e}")
        
        return data
    
    def _fetch_ohlc_from_yfinance(self, ticker: str, period: str) -> Optional[pd.DataFrame]:
        """
        Fetch OHLC data from yfinance.
        
        Args:
            ticker: Stock ticker symbol
            period: Data period
        
        Returns:
            DataFrame with OHLC data or None if failed
        """
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                # Download data
                data = yf.download(ticker, period=period, interval='1d', progress=False)
                
                if data.empty:
                    self.logger.warning(f"No data received for {ticker}")
                    return None
                
                # Flatten multi-index columns if present
                if isinstance(data.columns, pd.MultiIndex):
                    # Extract only the base column names (first level of multi-index)
                    data.columns = [col[0] if isinstance(col, tuple) else col for col in data.columns.values]
                    # Remove ticker suffix if present (e.g., 'High_RELIANCE.NS' -> 'High')
                    data.columns = [col.split('_')[0] for col in data.columns]
                
                # Drop rows with missing data
                data.dropna(inplace=True)
                
                # Ensure we have the required columns
                required_columns = ['Open', 'High', 'Low', 'Close']
                if not all(col in data.columns for col in required_columns):
                    self.logger.warning(f"Missing required columns for {ticker}. Available: {list(data.columns)}")
                    return None
                
                # Ensure we have enough data
                if len(data) < 20:  # Minimum required for Supertrend calculation
                    self.logger.warning(f"Insufficient data for {ticker}: {len(data)} rows")
                    return None
                
                self.logger.debug(f"Successfully fetched {len(data)} rows for {ticker}")
                return data
                
            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed for {ticker}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    self.logger.error(f"Failed to fetch data for {ticker} after {max_retries} attempts")
                    return None
        
        return None
    
    def _is_cache_valid(self, cache_file: str) -> bool:
        """
        Check if cached file is still valid based on age.
        
        Args:
            cache_file: Path to cache file
        
        Returns:
            True if cache is valid, False otherwise
        """
        if not os.path.exists(cache_file):
            return False
        
        file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(cache_file))
        return file_age < self.cache_duration
    
    def clear_cache(self):
        """Clear all cached data."""
        try:
            for file in os.listdir(self.cache_dir):
                file_path = os.path.join(self.cache_dir, file)
                if os.path.isfile(file_path):
                    os.remove(file_path)
            self.logger.info("Cache cleared successfully")
        except Exception as e:
            self.logger.error(f"Failed to clear cache: {e}")


def fetch_ohlc(ticker: str, period: str = '365d') -> Optional[pd.DataFrame]:
    """
    Convenience function to fetch OHLC data for a single ticker.
    
    Args:
        ticker: Stock ticker symbol
        period: Data period
    
    Returns:
        DataFrame with OHLC data or None if failed
    """
    fetcher = DataFetcher()
    return fetcher.fetch_ohlc(ticker, period) 