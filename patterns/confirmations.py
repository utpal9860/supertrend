"""
Chart Pattern Confirmation Engine

This module provides confirmation checks for chart patterns using relevant technical indicators.
Each pattern type uses specific indicators that are most relevant for its confirmation.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional
from enum import Enum

class TrendDirection(Enum):
    UPTREND = "uptrend"
    DOWNTREND = "downtrend"
    SIDEWAYS = "sideways"

class ConfirmationEngine:
    """
    Engine for confirming chart patterns using technical indicators.
    Provides pattern-specific confirmation checks.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize with price data.
        
        Args:
            data: DataFrame with OHLCV data
        """
        self.data = data
        self._compute_indicators()
    
    def _compute_indicators(self):
        """Pre-compute all technical indicators."""
        # RSI
        self.rsi = self._compute_rsi(14)
        
        # MACD
        self.macd, self.macd_signal = self._compute_macd()
        
        # Moving Averages
        self.sma_20 = self.data['Close'].rolling(20).mean()
        self.sma_50 = self.data['Close'].rolling(50).mean()
        self.sma_200 = self.data['Close'].rolling(200).mean()
        
        # Bollinger Bands
        self.bb_upper, self.bb_middle, self.bb_lower = self._compute_bollinger_bands()
        
        # Volume indicators
        self.volume_sma = self.data['Volume'].rolling(20).mean()
    
    def _compute_rsi(self, window: int = 14) -> pd.Series:
        """Compute RSI indicator."""
        delta = self.data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _compute_macd(self) -> Tuple[pd.Series, pd.Series]:
        """Compute MACD indicator."""
        ema12 = self.data['Close'].ewm(span=12, adjust=False).mean()
        ema26 = self.data['Close'].ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        signal = macd.ewm(span=9, adjust=False).mean()
        return macd, signal
    
    def _compute_bollinger_bands(self, window: int = 20, std_dev: int = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Compute Bollinger Bands."""
        middle = self.data['Close'].rolling(window).mean()
        std = self.data['Close'].rolling(window).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        return upper, middle, lower
    
    # ===== VOLUME CONFIRMATIONS =====
    
    def volume_spike(self, idx: int, window: int = 20, threshold: float = 1.5) -> bool:
        """
        Check if volume at idx is a spike compared to rolling mean.
        
        Args:
            idx: Index to check
            window: Rolling window for comparison
            threshold: Multiplier for spike detection
            
        Returns:
            bool: True if volume spike detected
        """
        if idx < window or idx >= len(self.data):
            return False
        
        current_volume = self.data['Volume'].iloc[idx]
        avg_volume = self.volume_sma.iloc[idx]
        
        return current_volume > avg_volume * threshold
    
    def volume_decline(self, start_idx: int, end_idx: int, threshold: float = 0.7) -> bool:
        """
        Check if volume declines during pattern formation.
        
        Args:
            start_idx: Start of pattern
            end_idx: End of pattern
            threshold: Volume should be below this fraction of average
            
        Returns:
            bool: True if volume declined
        """
        if start_idx >= end_idx or end_idx >= len(self.data):
            return False
        
        pattern_volume = self.data['Volume'].iloc[start_idx:end_idx+1].mean()
        pre_volume = self.data['Volume'].iloc[max(0, start_idx-20):start_idx].mean()
        
        return pattern_volume < pre_volume * threshold
    
    # ===== RSI CONFIRMATIONS =====
    
    def rsi_divergence(self, idx1: int, idx2: int, direction: str = 'bearish') -> bool:
        """
        Check for RSI divergence between two points.
        
        Args:
            idx1: First index
            idx2: Second index
            direction: 'bearish' or 'bullish'
            
        Returns:
            bool: True if divergence detected
        """
        if idx1 >= len(self.data) or idx2 >= len(self.data):
            return False
        
        price1, price2 = self.data['Close'].iloc[idx1], self.data['Close'].iloc[idx2]
        rsi1, rsi2 = self.rsi.iloc[idx1], self.rsi.iloc[idx2]
        
        if direction == 'bearish':
            # Price makes higher high, RSI makes lower high
            return price2 >= price1 and rsi2 < rsi1 - 5
        else:
            # Price makes lower low, RSI makes higher low
            return price2 <= price1 and rsi2 > rsi1 + 5
    
    def rsi_breakout(self, idx: int, level: int = 50, direction: str = 'above') -> bool:
        """
        Check if RSI breaks above/below a level.
        
        Args:
            idx: Index to check
            level: RSI level (default 50)
            direction: 'above' or 'below'
            
        Returns:
            bool: True if breakout detected
        """
        if idx >= len(self.data):
            return False
        
        current_rsi = self.rsi.iloc[idx]
        prev_rsi = self.rsi.iloc[idx-1] if idx > 0 else current_rsi
        
        if direction == 'above':
            return current_rsi > level and prev_rsi <= level
        else:
            return current_rsi < level and prev_rsi >= level
    
    # ===== MOVING AVERAGE CONFIRMATIONS =====
    
    def dma_break(self, idx: int, dma_period: int = 50, direction: str = 'below') -> bool:
        """
        Check if price breaks below/above DMA.
        
        Args:
            idx: Index to check
            dma_period: DMA period (20, 50, 200)
            direction: 'below' or 'above'
            
        Returns:
            bool: True if DMA break detected
        """
        if idx >= len(self.data):
            return False
        
        if dma_period == 20:
            dma = self.sma_20
        elif dma_period == 50:
            dma = self.sma_50
        elif dma_period == 200:
            dma = self.sma_200
        else:
            return False
        
        if pd.isna(dma.iloc[idx]):
            return False
        
        price = self.data['Close'].iloc[idx]
        dma_value = dma.iloc[idx]
        
        if direction == 'below':
            return price < dma_value
        else:
            return price > dma_value
    
    # ===== MACD CONFIRMATIONS =====
    
    def macd_crossover(self, idx: int, direction: str = 'bullish') -> bool:
        """
        Check for MACD crossover.
        
        Args:
            idx: Index to check
            direction: 'bullish' or 'bearish'
            
        Returns:
            bool: True if crossover detected
        """
        if idx < 1 or idx >= len(self.data):
            return False
        
        current_macd = self.macd.iloc[idx]
        current_signal = self.macd_signal.iloc[idx]
        prev_macd = self.macd.iloc[idx-1]
        prev_signal = self.macd_signal.iloc[idx-1]
        
        if direction == 'bullish':
            # MACD crosses above signal line
            return current_macd > current_signal and prev_macd <= prev_signal
        else:
            # MACD crosses below signal line
            return current_macd < current_signal and prev_macd >= prev_signal
    
    def macd_histogram_strength(self, idx: int, direction: str = 'positive') -> bool:
        """
        Check MACD histogram strength.
        
        Args:
            idx: Index to check
            direction: 'positive' or 'negative'
            
        Returns:
            bool: True if histogram is strong in specified direction
        """
        if idx >= len(self.data):
            return False
        
        histogram = self.macd.iloc[idx] - self.macd_signal.iloc[idx]
        
        if direction == 'positive':
            return histogram > 0
        else:
            return histogram < 0
    
    # ===== TREND CONTEXT =====
    
    def trend_context(self, start_idx: int, end_idx: int, min_trend: float = 0.05) -> TrendDirection:
        """
        Determine trend context before pattern formation.
        
        Args:
            start_idx: Pattern start
            end_idx: Pattern end
            min_trend: Minimum trend percentage
            
        Returns:
            TrendDirection: Uptrend, downtrend, or sideways
        """
        if start_idx < 20:
            return TrendDirection.SIDEWAYS
        
        # Look at 20 bars before pattern
        pre_start = max(0, start_idx - 20)
        start_price = self.data['Close'].iloc[pre_start]
        end_price = self.data['Close'].iloc[start_idx]
        
        trend_pct = (end_price - start_price) / start_price
        
        if trend_pct > min_trend:
            return TrendDirection.UPTREND
        elif trend_pct < -min_trend:
            return TrendDirection.DOWNTREND
        else:
            return TrendDirection.SIDEWAYS
    
    # ===== VOLATILITY CONFIRMATIONS =====
    
    def bollinger_squeeze(self, idx: int, threshold: float = 0.1) -> bool:
        """
        Check for Bollinger Band squeeze (low volatility).
        
        Args:
            idx: Index to check
            threshold: Maximum bandwidth ratio
            
        Returns:
            bool: True if squeeze detected
        """
        if idx >= len(self.data):
            return False
        
        bb_upper = self.bb_upper.iloc[idx]
        bb_lower = self.bb_lower.iloc[idx]
        bb_middle = self.bb_middle.iloc[idx]
        
        if pd.isna(bb_upper) or pd.isna(bb_lower) or pd.isna(bb_middle):
            return False
        
        bandwidth = (bb_upper - bb_lower) / bb_middle
        return bandwidth < threshold
    
    def price_near_bb(self, idx: int, band: str = 'upper', tolerance: float = 0.02) -> bool:
        """
        Check if price is near Bollinger Band.
        
        Args:
            idx: Index to check
            band: 'upper' or 'lower'
            tolerance: Distance tolerance
            
        Returns:
            bool: True if price near band
        """
        if idx >= len(self.data):
            return False
        
        price = self.data['Close'].iloc[idx]
        
        if band == 'upper':
            bb_value = self.bb_upper.iloc[idx]
        else:
            bb_value = self.bb_lower.iloc[idx]
        
        if pd.isna(bb_value):
            return False
        
        distance = abs(price - bb_value) / bb_value
        return distance < tolerance
    
    # ===== PATTERN-SPECIFIC CONFIRMATIONS =====
    
    def double_top_confirmations(self, top1_idx: int, top2_idx: int, breakout_idx: int) -> Dict[str, bool]:
        """
        Confirmations specific to Double Top pattern.
        
        Args:
            top1_idx: First top index
            top2_idx: Second top index
            breakout_idx: Breakout index
            
        Returns:
            Dict with confirmation results
        """
        confirmations = {}
        
        # Volume spike on breakout
        confirmations['volume_spike'] = self.volume_spike(breakout_idx, threshold=1.3)
        
        # RSI bearish divergence
        confirmations['rsi_divergence'] = self.rsi_divergence(top1_idx, top2_idx, direction='bearish')
        
        # DMA break
        confirmations['dma_break'] = self.dma_break(breakout_idx, dma_period=50, direction='below')
        
        # Trend context (should be uptrend before)
        trend = self.trend_context(top1_idx, top2_idx)
        confirmations['trend_context'] = trend == TrendDirection.UPTREND
        
        return confirmations
    
    def double_bottom_confirmations(self, bottom1_idx: int, bottom2_idx: int, breakout_idx: int) -> Dict[str, bool]:
        """
        Confirmations specific to Double Bottom pattern.
        
        Args:
            bottom1_idx: First bottom index
            bottom2_idx: Second bottom index
            breakout_idx: Breakout index
            
        Returns:
            Dict with confirmation results
        """
        confirmations = {}
        
        # Volume spike on breakout
        confirmations['volume_spike'] = self.volume_spike(breakout_idx, threshold=1.3)
        
        # RSI bullish divergence
        confirmations['rsi_divergence'] = self.rsi_divergence(bottom1_idx, bottom2_idx, direction='bullish')
        
        # DMA break
        confirmations['dma_break'] = self.dma_break(breakout_idx, dma_period=50, direction='above')
        
        # Trend context (should be downtrend before)
        trend = self.trend_context(bottom1_idx, bottom2_idx)
        confirmations['trend_context'] = trend == TrendDirection.DOWNTREND
        
        return confirmations
    
    def head_shoulders_confirmations(self, left_shoulder_idx: int, head_idx: int, right_shoulder_idx: int, breakout_idx: int) -> Dict[str, bool]:
        """
        Confirmations specific to Head and Shoulders pattern.
        
        Args:
            left_shoulder_idx: Left shoulder index
            head_idx: Head index
            right_shoulder_idx: Right shoulder index
            breakout_idx: Breakout index
            
        Returns:
            Dict with confirmation results
        """
        confirmations = {}
        
        # Volume decline during pattern
        confirmations['volume_decline'] = self.volume_decline(left_shoulder_idx, right_shoulder_idx)
        
        # Volume spike on breakout
        confirmations['volume_spike'] = self.volume_spike(breakout_idx, threshold=1.5)
        
        # RSI divergence (head vs shoulders)
        confirmations['rsi_divergence'] = (
            self.rsi_divergence(left_shoulder_idx, head_idx, direction='bearish') or
            self.rsi_divergence(head_idx, right_shoulder_idx, direction='bearish')
        )
        
        # DMA break
        confirmations['dma_break'] = self.dma_break(breakout_idx, dma_period=200, direction='below')
        
        # Trend context (should be uptrend before)
        trend = self.trend_context(left_shoulder_idx, head_idx)
        confirmations['trend_context'] = trend == TrendDirection.UPTREND
        
        return confirmations
    
    def triangle_confirmations(self, start_idx: int, end_idx: int, breakout_idx: int, pattern_type: str) -> Dict[str, bool]:
        """
        Confirmations specific to Triangle patterns.
        
        Args:
            start_idx: Pattern start
            end_idx: Pattern end
            breakout_idx: Breakout index
            pattern_type: 'ascending', 'descending', or 'symmetrical'
            
        Returns:
            Dict with confirmation results
        """
        confirmations = {}
        
        # Volume decline during pattern
        confirmations['volume_decline'] = self.volume_decline(start_idx, end_idx)
        
        # Volume spike on breakout
        confirmations['volume_spike'] = self.volume_spike(breakout_idx, threshold=1.4)
        
        # MACD confirmation
        confirmations['macd_confirmation'] = self.macd_crossover(breakout_idx, direction='bullish' if pattern_type == 'ascending' else 'bearish')
        
        # Bollinger squeeze before breakout
        confirmations['volatility_squeeze'] = self.bollinger_squeeze(end_idx)
        
        # Trend context (should match pattern direction)
        trend = self.trend_context(start_idx, end_idx)
        if pattern_type == 'ascending':
            confirmations['trend_context'] = trend == TrendDirection.UPTREND
        elif pattern_type == 'descending':
            confirmations['trend_context'] = trend == TrendDirection.DOWNTREND
        else:
            confirmations['trend_context'] = trend != TrendDirection.SIDEWAYS
        
        return confirmations
    
    def cup_handle_confirmations(self, cup_start_idx: int, cup_end_idx: int, handle_end_idx: int, breakout_idx: int) -> Dict[str, bool]:
        """
        Confirmations specific to Cup and Handle pattern.
        
        Args:
            cup_start_idx: Cup start index
            cup_end_idx: Cup end index
            handle_end_idx: Handle end index
            breakout_idx: Breakout index
            
        Returns:
            Dict with confirmation results
        """
        confirmations = {}
        
        # Volume decline during cup
        confirmations['cup_volume_decline'] = self.volume_decline(cup_start_idx, cup_end_idx)
        
        # Volume spike on breakout
        confirmations['volume_spike'] = self.volume_spike(breakout_idx, threshold=1.6)
        
        # MACD bullish crossover during handle
        confirmations['macd_confirmation'] = self.macd_crossover(breakout_idx, direction='bullish')
        
        # RSI breakout from downtrend
        confirmations['rsi_breakout'] = self.rsi_breakout(breakout_idx, level=50, direction='above')
        
        # Strong prior uptrend
        trend = self.trend_context(cup_start_idx, cup_end_idx)
        confirmations['trend_context'] = trend == TrendDirection.UPTREND
        
        return confirmations 