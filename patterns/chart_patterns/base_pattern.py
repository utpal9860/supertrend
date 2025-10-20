"""
Base Pattern Class for Chart Pattern Detection

This module provides the BasePattern class that serves as the foundation
for all chart pattern detection algorithms with trading strategies.
"""

import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Any
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, find_peaks_cwt
from dataclasses import dataclass
from enum import Enum
import sys
import os

# Add the parent directory to the path to import confirmations
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from confirmations import ConfirmationEngine, TrendDirection


class SignalType(Enum):
    """Trading signal types."""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


@dataclass
class TradeSignal:
    """Trading signal with entry, targets, and stop loss."""
    signal_type: SignalType
    entry_price: float
    stop_loss: float
    targets: List[float]
    confidence: float
    risk_reward_ratio: float
    pattern_name: str
    entry_reason: str
    stop_loss_reason: str
    target_reasons: List[str]


class BasePattern(ABC):
    """
    Abstract base class for all chart pattern detectors with trading strategies.
    
    This class provides a common interface and utility methods for pattern detection
    and trading signal generation with proper risk management.
    """
    
    def __init__(self, name: str, description: str = ""):
        """
        Initialize the base pattern.
        
        Args:
            name: Name of the pattern
            description: Description of the pattern
        """
        self.name = name
        self.description = description
        self.confidence = 0.0
        self.matched_points = []
        self.pattern_dates = []  # Store dates for matched points
        self.formation_start_date = None
        self.formation_end_date = None
        self.trade_signal = None
        self.confirmations = {}  # Store confirmation results
        self.confirmation_engine = None  # Will be set during match
        
    @abstractmethod
    def match(self, data: pd.DataFrame) -> bool:
        """
        Check if the pattern exists in the given data.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            bool: True if pattern is detected, False otherwise
        """
        raise NotImplementedError("Must override match()")
    
    @abstractmethod
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        """
        Generate trading signal with entry, targets, and stop loss.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            TradeSignal or None if no valid signal
        """
        raise NotImplementedError("Must override generate_trade_signal()")
    
    def get_confidence(self) -> float:
        """Get the confidence level of the pattern match (0.0 to 1.0)."""
        return self.confidence
    
    def get_matched_points(self) -> List[Tuple[int, float]]:
        """Get the key points that were matched in the pattern."""
        return self.matched_points
    
    def get_pattern_dates(self) -> List[str]:
        """Get the dates when the pattern points occurred."""
        return self.pattern_dates
    
    def get_formation_period(self) -> Tuple[str, str]:
        """Get the start and end dates of pattern formation."""
        return self.formation_start_date, self.formation_end_date
    
    def get_trade_signal(self) -> Optional[TradeSignal]:
        """Get the generated trade signal."""
        return self.trade_signal
    
    def get_confirmations(self) -> Dict[str, bool]:
        """Get the confirmation results."""
        return self.confirmations
    
    def describe(self) -> str:
        """Get a description of the pattern."""
        return f"{self.name}: {self.description}"
    
    def _initialize_confirmation_engine(self, data: pd.DataFrame):
        """Initialize the confirmation engine with data."""
        self.confirmation_engine = ConfirmationEngine(data)
    
    def _calculate_confirmation_score(self, confirmations: Dict[str, bool]) -> float:
        """
        Calculate confidence score based on confirmations with improved scoring model.
        
        Args:
            confirmations: Dictionary of confirmation results
            
        Returns:
            float: Confidence score (0.0 to 1.0)
        """
        if not confirmations:
            return 0.3  # Lower base score if no confirmations
        
        # Get pattern-specific weights
        weights = self._get_confirmation_weights()
        critical_confirmations = self._get_critical_confirmations()
        
        # Count passed confirmations
        passed_count = sum(1 for passed in confirmations.values() if passed)
        total_count = len(confirmations)
        
        # Minimum confirmation requirement
        min_confirmations = self._get_min_confirmations()
        if passed_count < min_confirmations:
            return 0.2  # Very low score if minimum not met
        
        # Calculate weighted score
        score = 0.4  # Base score
        total_weight = 0
        
        for confirmation, passed in confirmations.items():
            if confirmation in weights:
                weight = weights[confirmation]
                if passed:
                    score += weight
                total_weight += weight
        
        # Normalize by total weight
        if total_weight > 0:
            score = min(score, 0.9)  # Cap at 0.9 before bonuses
        
        # Bonus for multiple confirmations
        if passed_count >= 4:
            score += 0.1  # Bonus for 4+ confirmations
        elif passed_count >= 3:
            score += 0.05  # Small bonus for 3+ confirmations
        
        # Penalty for missing critical confirmations
        for critical_conf in critical_confirmations:
            if critical_conf in confirmations and not confirmations[critical_conf]:
                score -= 0.2  # Penalty for missing critical confirmation
        
        # Final normalization
        score = max(0.0, min(1.0, score))
        
        return score
    
    def _get_min_confirmations(self) -> int:
        """
        Get minimum number of confirmations required for this pattern.
        Override in subclasses for pattern-specific requirements.
        
        Returns:
            int: Minimum confirmations required
        """
        return 2  # Default minimum
    
    def _get_critical_confirmations(self) -> List[str]:
        """
        Get list of critical confirmations for this pattern.
        Missing these will result in penalties.
        Override in subclasses for pattern-specific critical confirmations.
        
        Returns:
            List[str]: Critical confirmation names
        """
        return ['volume_spike']  # Default critical confirmation
    
    def _get_confirmation_weights(self) -> Dict[str, float]:
        """
        Get confirmation weights for this pattern type.
        Override in subclasses for pattern-specific weights.
        
        Returns:
            Dict[str, float]: Confirmation name to weight mapping
        """
        # Default weights - override in subclasses
        return {
            'volume_spike': 0.15,
            'rsi_divergence': 0.15,
            'dma_break': 0.10,
            'trend_context': 0.10,
            'macd_confirmation': 0.10,
            'volume_decline': 0.05,
            'volatility_squeeze': 0.05,
            'rsi_breakout': 0.05,
            'cup_volume_decline': 0.05
        }
    
    def plot_pattern(self, data: pd.DataFrame, save_path: Optional[str] = None):
        """
        Plot the data with pattern highlights, trendlines, and trading levels.
        
        Args:
            data: DataFrame with OHLCV data
            save_path: Optional path to save the plot
        """
        if not self.matched_points:
            print(f"No pattern points to plot for {self.name}")
            return
            
        plt.figure(figsize=(15, 10))
        
        # Plot price data
        plt.plot(data.index, data['Close'], label='Close Price', color='blue', alpha=0.7, linewidth=1.5)
        
        # Plot pattern points with annotations
        colors = ['red', 'green', 'orange', 'purple', 'brown']
        labels = ['First Point', 'Second Point', 'Third Point', 'Fourth Point', 'Fifth Point']
        
        # Draw trendlines between pattern points
        if len(self.matched_points) >= 2:
            for i in range(len(self.matched_points) - 1):
                idx1, price1 = self.matched_points[i]
                idx2, price2 = self.matched_points[i + 1]
                
                if idx1 < len(data) and idx2 < len(data):
                    # Draw line between points
                    plt.plot([data.index[idx1], data.index[idx2]], [price1, price2], 
                           color='red', linestyle='--', linewidth=2, alpha=0.8,
                           label=f'Trendline {i+1}' if i == 0 else "")
        
        # Plot individual points
        for i, ((idx, price), date) in enumerate(zip(self.matched_points, self.pattern_dates)):
            if idx < len(data):
                color = colors[i % len(colors)]
                label = labels[i] if i < len(labels) else f'Point {i+1}'
                
                plt.scatter(data.index[idx], price, color=color, s=150, zorder=5, label=label)
                
                # Add date annotation with currency symbol (₹ for NSE, $ for others)
                currency_symbol = "₹" if "NSE" in str(data.index[0]) or "INR" in str(data.index[0]) else "$"
                plt.annotate(f'{date}\n{currency_symbol}{price:.2f}', 
                           (data.index[idx], price),
                           xytext=(10, 10), textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                           fontsize=8, ha='left', va='bottom')
        
        # Plot trading levels if signal exists
        if self.trade_signal:
            self._plot_trading_levels(data)
        
        # Add formation period annotation
        if self.formation_start_date and self.formation_end_date:
            plt.axvspan(self.formation_start_date, self.formation_end_date, 
                       alpha=0.2, color='gray', label='Pattern Formation Period')
        
        plt.title(f"{self.name} Pattern Detection - Formation Period: {self.formation_start_date} to {self.formation_end_date}")
        plt.xlabel('Date')
        plt.ylabel('Price (₹/$)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        # Add pattern information text box with confirmations
        info_text = f"Pattern: {self.name}\nConfidence: {self.confidence:.2f}\nFormation: {self.formation_start_date} to {self.formation_end_date}"
        if self.trade_signal:
            info_text += f"\nSignal: {self.trade_signal.signal_type.value}\nEntry: {self.trade_signal.entry_price:.2f}\nR:R Ratio: {self.trade_signal.risk_reward_ratio:.2f}"
        
        # Add confirmation info
        if self.confirmations:
            info_text += "\n\nConfirmations:"
            for conf, passed in self.confirmations.items():
                status = "✓" if passed else "✗"
                info_text += f"\n{conf}: {status}"
        
        plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close()
    
    def _plot_trading_levels(self, data: pd.DataFrame):
        """Plot trading levels (entry, targets, stop loss)."""
        if not self.trade_signal:
            return
            
        # Plot entry level
        plt.axhline(y=self.trade_signal.entry_price, color='green', linestyle='-', 
                   linewidth=2, alpha=0.8, label=f'Entry: {self.trade_signal.entry_price:.2f}')
        
        # Plot stop loss level
        plt.axhline(y=self.trade_signal.stop_loss, color='red', linestyle='-', 
                   linewidth=2, alpha=0.8, label=f'Stop Loss: {self.trade_signal.stop_loss:.2f}')
        
        # Plot target levels
        for i, target in enumerate(self.trade_signal.targets):
            plt.axhline(y=target, color='orange', linestyle='--', 
                       linewidth=1.5, alpha=0.7, label=f'Target {i+1}: {target:.2f}')
    
    def _calculate_risk_reward_ratio(self, entry: float, stop_loss: float, targets: List[float]) -> float:
        """
        Calculate risk-reward ratio.
        
        Args:
            entry: Entry price
            stop_loss: Stop loss price
            targets: List of target prices
            
        Returns:
            float: Risk-reward ratio
        """
        risk = abs(entry - stop_loss)
        if risk == 0:
            return 0.0
            
        # Use the highest target for R:R calculation
        max_reward = max(targets) - entry if entry < max(targets) else entry - max(targets)
        return max_reward / risk
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> float:
        """
        Calculate Average True Range for volatility-based stops.
        
        Args:
            data: DataFrame with OHLCV data
            period: Period for ATR calculation
            
        Returns:
            float: ATR value
        """
        high = data['High']
        low = data['Low']
        close = data['Close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean().iloc[-1]
        
        return atr if not pd.isna(atr) else 0.0
    
    def _find_peaks(self, prices: np.ndarray, distance: int = 10, prominence: float = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Find peaks in price data.
        
        Args:
            prices: Array of price values
            distance: Minimum distance between peaks
            prominence: Minimum prominence of peaks
            
        Returns:
            Tuple of (peak_indices, peak_values)
        """
        peaks, properties = find_peaks(prices, distance=distance, prominence=prominence)
        return peaks, prices[peaks]
    
    def _find_troughs(self, prices: np.ndarray, distance: int = 10, prominence: float = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Find troughs (valleys) in price data.
        
        Args:
            prices: Array of price values
            distance: Minimum distance between troughs
            prominence: Minimum prominence of troughs
            
        Returns:
            Tuple of (trough_indices, trough_values)
        """
        # Invert the data to find peaks, which become troughs in original data
        inverted_prices = -prices
        troughs, properties = find_peaks(inverted_prices, distance=distance, prominence=prominence)
        return troughs, prices[troughs]
    
    def _calculate_support_resistance(self, data: pd.DataFrame, window: int = 20) -> Tuple[float, float]:
        """
        Calculate support and resistance levels.
        
        Args:
            data: DataFrame with OHLCV data
            window: Window size for calculation
            
        Returns:
            Tuple of (support_level, resistance_level)
        """
        high = data['High'].rolling(window=window).max()
        low = data['Low'].rolling(window=window).min()
        
        resistance = high.iloc[-window:].mean()
        support = low.iloc[-window:].mean()
        
        return support, resistance
    
    def _is_similar_price(self, price1: float, price2: float, tolerance: float = 0.03) -> bool:
        """
        Check if two prices are similar within a tolerance.
        
        Args:
            price1: First price
            price2: Second price
            tolerance: Tolerance as a fraction (default 3%)
            
        Returns:
            bool: True if prices are similar
        """
        if price1 == 0 or price2 == 0:
            return False
        return abs(price1 - price2) / max(price1, price2) < tolerance
    
    def _smooth_data(self, data: np.ndarray, window: int = 5) -> np.ndarray:
        """
        Smooth data using a simple moving average.
        
        Args:
            data: Input data array
            window: Window size for smoothing
            
        Returns:
            Smoothed data array
        """
        return np.convolve(data, np.ones(window)/window, mode='valid')
    
    def _get_date_from_index(self, data: pd.DataFrame, index: int) -> str:
        """
        Get date string from data index.
        
        Args:
            data: DataFrame with datetime index
            index: Index position
            
        Returns:
            str: Date string in YYYY-MM-DD format
        """
        if index < len(data):
            return data.index[index].strftime('%Y-%m-%d')
        return "Unknown"
    
    def _set_formation_dates(self, data: pd.DataFrame, start_idx: int, end_idx: int):
        """
        Set the formation period dates.
        
        Args:
            data: DataFrame with datetime index
            start_idx: Start index of pattern formation
            end_idx: End index of pattern formation
        """
        if start_idx < len(data) and end_idx < len(data):
            self.formation_start_date = data.index[start_idx].strftime('%Y-%m-%d')
            self.formation_end_date = data.index[end_idx].strftime('%Y-%m-%d')
    
    def _set_pattern_dates(self, data: pd.DataFrame):
        """Set pattern dates from matched points."""
        self.pattern_dates = []
        for idx, _ in self.matched_points:
            self.pattern_dates.append(self._get_date_from_index(data, idx))
    
    def get_pattern_info(self) -> dict:
        """
        Get detailed information about the detected pattern and trading signal.
        
        Returns:
            dict: Pattern information including trading levels
        """
        info = {
            'pattern_type': self.name,
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'signal': 'No signal generated'
        }
        
        if self.trade_signal:
            info.update({
                'signal': self.trade_signal.signal_type.value,
                'entry_price': self.trade_signal.entry_price,
                'stop_loss': self.trade_signal.stop_loss,
                'targets': self.trade_signal.targets,
                'risk_reward_ratio': self.trade_signal.risk_reward_ratio,
                'entry_reason': self.trade_signal.entry_reason,
                'stop_loss_reason': self.trade_signal.stop_loss_reason,
                'target_reasons': self.trade_signal.target_reasons
            })
        
        return info 

    def _fit_trendline(self, points: List[Tuple[int, float]]) -> Tuple[float, float]:
        """Fit a line to the given points."""
        if len(points) < 2:
            return 0.0, 0.0
        x = np.array([p[0] for p in points])
        y = np.array([p[1] for p in points])
        coeffs = np.polyfit(x, y, 1)
        slope = coeffs[0]
        intercept = coeffs[1]
        return slope, intercept 

    def _count_touches(self, data: pd.DataFrame, resistance_level: float, slope: float, intercept: float) -> int:
        """Count how many times price touches both lines."""
        touches = 0
        prices = data['Close'].values
        tolerance = 0.02
        for i, price in enumerate(prices):
            # Check resistance touch
            if abs(price - resistance_level) / resistance_level < tolerance:
                touches += 1
                continue
            # Check support touch
            support_price = slope * i + intercept
            if abs(price - support_price) / support_price < tolerance:
                touches += 1
        return touches 

    def _find_breakout(self, data: pd.DataFrame, level: float, direction: str) -> Optional[int]:
        """Find breakout point."""
        prices = data['Close'].values
        tolerance = 0.01
        for i in range(len(prices) - 10, len(prices)):  # Check last 10 bars
            if direction == 'above' and prices[i] > level * (1 + tolerance):
                return i
            elif direction == 'below' and prices[i] < level * (1 - tolerance):
                return i
        return None 

    def _calculate_confidence(self, touches: int, slope: float) -> float:
        """Calculate base confidence for triangle pattern."""
        confidence = 0.5
        
        # Bonus for more touches
        if touches >= 6:
            confidence += 0.2
        elif touches >= 4:
            confidence += 0.1
        
        # Bonus for good slope
        if abs(slope) > 0.001:
            confidence += 0.1
        
        return min(confidence, 1.0) 