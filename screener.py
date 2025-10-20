import pandas as pd
import logging
import os
from datetime import datetime
from typing import List, Dict, Any
from data_fetcher import DataFetcher
from supertrend import calculate_supertrend, get_supertrend_signal, validate_supertrend_parameters


class SupertrendScreener:
    """
    Main screener class that orchestrates the Supertrend analysis for NSE stocks.
    """
    
    def __init__(self, factor: float = 3.0, atr_period: int = 10, 
                 output_dir: str = "output", log_dir: str = "logs"):
        """
        Initialize the Supertrend Screener.
        
        Args:
            factor: Supertrend factor (default: 3.0)
            atr_period: ATR period (default: 10)
            output_dir: Directory for output files
            log_dir: Directory for log files
        """
        # Validate parameters
        is_valid, error_msg = validate_supertrend_parameters(factor, atr_period)
        if not is_valid:
            raise ValueError(f"Invalid parameters: {error_msg}")
        
        self.factor = factor
        self.atr_period = atr_period
        
        # Create directories
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(log_dir, exist_ok=True)
        
        # Setup logging
        self._setup_logging(log_dir)
        self.logger = logging.getLogger(__name__)
        
        # Initialize data fetcher
        self.data_fetcher = DataFetcher()
        
        # Results storage
        self.results = []
        self.failed_tickers = []
        
        self.logger.info(f"Supertrend Screener initialized with factor={factor}, atr_period={atr_period}")
    
    def _setup_logging(self, log_dir: str):
        """Setup logging configuration."""
        log_file = os.path.join(log_dir, "screener.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def run_screener(self, max_tickers: int = None, force_refresh: bool = False) -> pd.DataFrame:
        """
        Run the complete Supertrend screening process.
        
        Args:
            max_tickers: Maximum number of tickers to process (None for all)
            force_refresh: Whether to force refresh cached data
        
        Returns:
            DataFrame with screening results
        """
        self.logger.info("Starting Supertrend screening process")
        
        # Reset results
        self.results = []
        self.failed_tickers = []
        
        # Fetch ticker list
        tickers = self.data_fetcher.fetch_nse_tickers(force_refresh=force_refresh)
        
        if max_tickers:
            tickers = tickers[:max_tickers]
            self.logger.info(f"Processing first {max_tickers} tickers")
        
        self.logger.info(f"Processing {len(tickers)} tickers")
        
        # Process each ticker
        for i, ticker in enumerate(tickers, 1):
            self.logger.info(f"Processing {i}/{len(tickers)}: {ticker}")
            
            try:
                result = self._process_ticker(ticker, force_refresh)
                if result:
                    self.results.append(result)
                else:
                    self.failed_tickers.append(ticker)
                    
            except Exception as e:
                self.logger.error(f"Error processing {ticker}: {e}")
                self.failed_tickers.append(ticker)
        
        # Create results DataFrame
        results_df = self._create_results_dataframe()
        
        # Save results
        self._save_results(results_df)
        
        # Log summary
        self._log_summary(results_df)
        
        return results_df
    
    def _process_ticker(self, ticker: str, force_refresh: bool) -> Dict[str, Any]:
        """
        Process a single ticker and generate Supertrend signal.
        
        Args:
            ticker: Stock ticker symbol
            force_refresh: Whether to force refresh data
        
        Returns:
            Dictionary with ticker information and signal, or None if failed
        """
        # Fetch OHLC data
        data = self.data_fetcher.fetch_ohlc(ticker, force_refresh=force_refresh)
        
        if data is None or data.empty:
            self.logger.warning(f"No data available for {ticker}")
            return None
        
        # Calculate Supertrend
        data_with_supertrend = calculate_supertrend(data, self.factor, self.atr_period)
        
        # Get signal
        signal = get_supertrend_signal(data_with_supertrend)
        
        # Get current price and trend
        current_price = data_with_supertrend['Close'].iloc[-1]
        current_trend = data_with_supertrend['in_uptrend'].iloc[-1]
        
        # Get latest date
        latest_date = data_with_supertrend.index[-1]
        
        result = {
            'ticker': ticker,
            'signal': signal,
            'current_price': current_price,
            'in_uptrend': current_trend,
            'date': latest_date,
            'factor': self.factor,
            'atr_period': self.atr_period
        }
        
        if signal != 'NONE':
            self.logger.info(f"Signal generated for {ticker}: {signal}")
        
        return result
    
    def _create_results_dataframe(self) -> pd.DataFrame:
        """Create DataFrame from results."""
        if not self.results:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.results)
        
        # Convert date to datetime if it's not already
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        # Sort by signal priority (BUY, SELL, NONE) and then by ticker
        signal_order = {'BUY': 0, 'SELL': 1, 'NONE': 2}
        df['signal_order'] = df['signal'].map(signal_order)
        df = df.sort_values(['signal_order', 'ticker']).drop('signal_order', axis=1)
        
        return df
    
    def _save_results(self, results_df: pd.DataFrame):
        """Save results to CSV file."""
        if results_df.empty:
            self.logger.warning("No results to save")
            return
        
        # Create filename with current date
        today = datetime.now().strftime('%Y%m%d')
        filename = f"signals_{today}.csv"
        filepath = os.path.join("output", filename)
        
        try:
            results_df.to_csv(filepath, index=False)
            self.logger.info(f"Results saved to {filepath}")
        except Exception as e:
            self.logger.error(f"Failed to save results: {e}")
    
    def _log_summary(self, results_df: pd.DataFrame):
        """Log summary statistics."""
        if results_df.empty:
            self.logger.info("No results generated")
            return
        
        total_tickers = len(results_df)
        buy_signals = len(results_df[results_df['signal'] == 'BUY'])
        sell_signals = len(results_df[results_df['signal'] == 'SELL'])
        no_signals = len(results_df[results_df['signal'] == 'NONE'])
        
        self.logger.info("=" * 50)
        self.logger.info("SCREENING SUMMARY")
        self.logger.info("=" * 50)
        self.logger.info(f"Total tickers processed: {total_tickers}")
        self.logger.info(f"BUY signals: {buy_signals}")
        self.logger.info(f"SELL signals: {sell_signals}")
        self.logger.info(f"No signals: {no_signals}")
        self.logger.info(f"Failed tickers: {len(self.failed_tickers)}")
        
        if self.failed_tickers:
            self.logger.info(f"Failed tickers: {', '.join(self.failed_tickers[:10])}")
            if len(self.failed_tickers) > 10:
                self.logger.info(f"... and {len(self.failed_tickers) - 10} more")
        
        self.logger.info("=" * 50)
    
    def get_buy_signals(self) -> pd.DataFrame:
        """Get only BUY signals from the latest results."""
        if not hasattr(self, 'results') or not self.results:
            return pd.DataFrame()
        
        results_df = self._create_results_dataframe()
        return results_df[results_df['signal'] == 'BUY']
    
    def get_sell_signals(self) -> pd.DataFrame:
        """Get only SELL signals from the latest results."""
        if not hasattr(self, 'results') or not self.results:
            return pd.DataFrame()
        
        results_df = self._create_results_dataframe()
        return results_df[results_df['signal'] == 'SELL']
    
    def get_signal_summary(self) -> Dict[str, int]:
        """Get summary of signals."""
        if not hasattr(self, 'results') or not self.results:
            return {'BUY': 0, 'SELL': 0, 'NONE': 0}
        
        results_df = self._create_results_dataframe()
        return results_df['signal'].value_counts().to_dict()

    def run_nifty50_screener(self, force_refresh: bool = False) -> pd.DataFrame:
        """
        Run the Supertrend screening process for Nifty 50 stocks.
        
        Args:
            force_refresh: Whether to force refresh cached data
        
        Returns:
            DataFrame with screening results
        """
        self.logger.info("Starting Supertrend screening process for Nifty 50 stocks")
        
        # Reset results
        self.results = []
        self.failed_tickers = []
        
        # Fetch Nifty 50 ticker list
        tickers = self.data_fetcher.fetch_nifty50_tickers()
        
        self.logger.info(f"Processing {len(tickers)} Nifty 50 tickers")
        
        # Process each ticker
        for i, ticker in enumerate(tickers, 1):
            self.logger.info(f"Processing {i}/{len(tickers)}: {ticker}")
            
            try:
                result = self._process_ticker(ticker, force_refresh)
                if result:
                    self.results.append(result)
                else:
                    self.failed_tickers.append(ticker)
                    
            except Exception as e:
                self.logger.error(f"Error processing {ticker}: {e}")
                self.failed_tickers.append(ticker)
        
        # Create results DataFrame
        results_df = self._create_results_dataframe()
        
        # Save results
        self._save_results(results_df)
        
        # Log summary
        self._log_summary(results_df)
        
        return results_df


def run_screener(factor: float = 3.0, atr_period: int = 10, 
                max_tickers: int = None, force_refresh: bool = False) -> pd.DataFrame:
    """
    Convenience function to run the screener.
    
    Args:
        factor: Supertrend factor
        atr_period: ATR period
        max_tickers: Maximum number of tickers to process
        force_refresh: Whether to force refresh cached data
    
    Returns:
        DataFrame with screening results
    """
    screener = SupertrendScreener(factor=factor, atr_period=atr_period)
    return screener.run_screener(max_tickers=max_tickers, force_refresh=force_refresh)


def run_nifty50_screener(factor: float = 3.0, atr_period: int = 10, 
                        force_refresh: bool = False) -> pd.DataFrame:
    """
    Convenience function to run the screener for Nifty 50 stocks.
    
    Args:
        factor: Supertrend factor
        atr_period: ATR period
        force_refresh: Whether to force refresh cached data
    
    Returns:
        DataFrame with screening results
    """
    screener = SupertrendScreener(factor=factor, atr_period=atr_period)
    return screener.run_nifty50_screener(force_refresh=force_refresh)


if __name__ == "__main__":
    # Example usage
    print("Running Supertrend Screener for Nifty 50 stocks...")
    results = run_nifty50_screener()  # Process all Nifty 50 stocks
    print(f"Generated {len(results)} results") 