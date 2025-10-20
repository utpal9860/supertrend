import pandas as pd
import numpy as np
from typing import Tuple


def calculate_true_range(data: pd.DataFrame) -> pd.Series:
    """
    Calculate True Range (TR) for the given OHLC data.
    
    Args:
        data: DataFrame with columns ['Open', 'High', 'Low', 'Close']
    
    Returns:
        Series containing True Range values
    """
    tr1 = data['High'] - data['Low']
    tr2 = (data['High'] - data['Close'].shift()).abs()
    tr3 = (data['Low'] - data['Close'].shift()).abs()
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.squeeze()


def calculate_atr(data: pd.DataFrame, period: int = 10) -> pd.Series:
    """
    Calculate Average True Range (ATR) using Wilder's smoothing.
    
    Args:
        data: DataFrame with columns ['Open', 'High', 'Low', 'Close']
        period: ATR period (default: 10)
    
    Returns:
        Series containing ATR values
    """
    tr = calculate_true_range(data)
    atr = tr.ewm(alpha=1/period, adjust=False).mean()
    return atr.squeeze()


def calculate_supertrend(data: pd.DataFrame, factor: float = 3.0, atr_period: int = 10) -> pd.DataFrame:
    """
    Calculate Supertrend indicator for the given OHLC data.
    
    Args:
        data: DataFrame with columns ['Open', 'High', 'Low', 'Close']
        factor: Supertrend factor (default: 3.0)
        atr_period: ATR period (default: 10)
    
    Returns:
        DataFrame with additional columns: ['TR', 'ATR', 'upper_basic', 'lower_basic', 
                                         'upper_band', 'lower_band', 'in_uptrend']
    """
    # Create a copy to avoid modifying original data
    df = data.copy()

    # Flatten columns if multi-index (from yfinance)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in df.columns.values]

    # Robustly ensure all OHLC columns are 1D Series
    for col in ['Open', 'High', 'Low', 'Close']:
        if col in df:
            # If it's a DataFrame, take the first column
            if isinstance(df[col], pd.DataFrame):
                df[col] = df[col].iloc[:, 0]
            # If it's a numpy array with shape (N, 1), flatten it
            if hasattr(df[col], 'values') and len(df[col].values.shape) == 2 and df[col].values.shape[1] == 1:
                df[col] = pd.Series(df[col].values.flatten(), index=df.index)
            # If it's a numpy ndarray directly
            if isinstance(df[col], np.ndarray) and len(df[col].shape) == 2 and df[col].shape[1] == 1:
                df[col] = pd.Series(df[col].flatten(), index=df.index)

    # Calculate ATR
    df['TR'] = calculate_true_range(df)
    df['ATR'] = calculate_atr(df, atr_period)
    
    # Calculate basic bands
    hl2 = (df['High'] + df['Low']) / 2
    df['upper_basic'] = hl2 + factor * df['ATR']
    df['lower_basic'] = hl2 - factor * df['ATR']
    
    # Initialize final bands
    df['upper_band'] = df['upper_basic']
    df['lower_band'] = df['lower_basic']
    
    # Calculate final bands (iterative process)
    for i in range(1, len(df)):
        # Upper band logic
        if (df['upper_basic'].iat[i] < df['upper_band'].iat[i-1] or 
            df['Close'].iat[i-1] > df['upper_band'].iat[i-1]):
            df['upper_band'].iat[i] = df['upper_basic'].iat[i]
        else:
            df['upper_band'].iat[i] = df['upper_band'].iat[i-1]
        
        # Lower band logic
        if (df['lower_basic'].iat[i] > df['lower_band'].iat[i-1] or 
            df['Close'].iat[i-1] < df['lower_band'].iat[i-1]):
            df['lower_band'].iat[i] = df['lower_basic'].iat[i]
        else:
            df['lower_band'].iat[i] = df['lower_band'].iat[i-1]
    
    # Calculate trend direction
    df['in_uptrend'] = True  # Initial assumption
    
    for i in range(1, len(df)):
        if df['Close'].iat[i] > df['upper_band'].iat[i-1]:
            df['in_uptrend'].iat[i] = True
        elif df['Close'].iat[i] < df['lower_band'].iat[i-1]:
            df['in_uptrend'].iat[i] = False
        else:
            df['in_uptrend'].iat[i] = df['in_uptrend'].iat[i-1]
    
    return df


def get_supertrend_signal(data: pd.DataFrame) -> str:
    """
    Get Supertrend signal based on the last two data points.
    
    Args:
        data: DataFrame with Supertrend calculations including 'in_uptrend' column
    
    Returns:
        Signal string: 'BUY', 'SELL', or 'NONE'
    """
    if len(data) < 2:
        return 'NONE'
    
    # Get the last two trend values
    current_trend = data['in_uptrend'].iloc[-1]
    previous_trend = data['in_uptrend'].iloc[-2]
    
    # Determine signal based on trend change
    if not previous_trend and current_trend:
        return 'BUY'
    elif previous_trend and not current_trend:
        return 'SELL'
    else:
        return 'NONE'


def validate_supertrend_parameters(factor: float, atr_period: int) -> Tuple[bool, str]:
    """
    Validate Supertrend parameters.
    
    Args:
        factor: Supertrend factor
        atr_period: ATR period
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if factor <= 0:
        return False, "Factor must be positive"
    
    if atr_period <= 0:
        return False, "ATR period must be positive"
    
    if atr_period > 100:
        return False, "ATR period should not exceed 100"
    
    return True, "" 