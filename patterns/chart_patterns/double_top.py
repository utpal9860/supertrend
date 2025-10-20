"""
Double Top Pattern Detection

This module implements the Double Top pattern detection algorithm.
A double top is a bearish reversal pattern that forms when the price reaches
two similar highs with a moderate trough in between.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List, Optional, Dict
from .base_pattern import BasePattern, TradeSignal, SignalType


class DoubleTopPattern(BasePattern):
    """
    Detects Double Top patterns in price data with trading strategies.
    
    A double top pattern consists of:
    1. Two peaks at similar price levels
    2. A trough between the peaks
    3. The second peak should be slightly lower than the first (bearish)
    
    Trading Strategy:
    - Entry: Break below the trough between the two peaks
    - Stop Loss: Above the second peak
    - Targets: 1:1, 1:2, and 1:3 risk-reward ratios
    """
    
    def __init__(self):
        super().__init__(
            name="Double Top",
            description="Bearish reversal pattern with two similar highs separated by a moderate decline"
        )
        self.min_peak_distance = 10
        self.price_tolerance = 0.03  # 3% tolerance for similar prices
        self.min_trough_depth = 0.05  # 5% minimum depth for the trough
        
    def match(self, data: pd.DataFrame) -> bool:
        """
        Check if a double top pattern exists in the data.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            bool: True if double top pattern is detected
        """
        if len(data) < 30:
            return False
        
        # Initialize confirmation engine
        self._initialize_confirmation_engine(data)
            
        prices = data['Close'].values
        highs = data['High'].values
        
        # Find peaks in the high prices
        peaks, peak_values = self._find_peaks(
            highs, 
            distance=self.min_peak_distance,
            prominence=np.std(prices) * 0.5
        )
        
        if len(peaks) < 2:
            return False
        
        # Look for the most recent two peaks
        recent_peaks = peaks[-2:]
        recent_peak_values = peak_values[-2:]
        
        # Check if the two peaks are at similar price levels
        if not self._is_similar_price(recent_peak_values[0], recent_peak_values[1], self.price_tolerance):
            return False
        
        # Check if there's a trough between the peaks
        trough_start = recent_peaks[0]
        trough_end = recent_peaks[1]
        
        if trough_end - trough_start < self.min_peak_distance:
            return False
        
        # Find the lowest point between the two peaks
        trough_section = prices[trough_start:trough_end]
        trough_idx = np.argmin(trough_section) + trough_start
        trough_value = trough_section.min()
        
        # Calculate the depth of the trough
        peak_avg = (recent_peak_values[0] + recent_peak_values[1]) / 2
        trough_depth = (peak_avg - trough_value) / peak_avg
        
        if trough_depth < self.min_trough_depth:
            return False
        
        # Check if the second peak is slightly lower (bearish signal)
        if recent_peak_values[1] > recent_peak_values[0]:
            return False
        
        # Find breakout point (break below trough)
        breakout_idx = None
        for i in range(trough_idx + 1, len(data)):
            if data['Close'].iloc[i] < trough_value:
                breakout_idx = i
                break
        
        if breakout_idx is None:
            return False
        
        # Run confirmations
        self.confirmations = self.confirmation_engine.double_top_confirmations(
            recent_peaks[0], recent_peaks[1], breakout_idx
        )
        
        # Calculate base confidence from pattern quality
        base_confidence = self._calculate_confidence(
            recent_peak_values, trough_value, trough_depth
        )
        
        # Calculate final confidence with confirmations
        self.confidence = self._calculate_confirmation_score(self.confirmations)
        
        # Store matched points for plotting
        self.matched_points = [
            (recent_peaks[0], recent_peak_values[0]),
            (trough_idx, trough_value),
            (recent_peaks[1], recent_peak_values[1]),
            (breakout_idx, data['Close'].iloc[breakout_idx])
        ]
        
        # Set formation dates
        self._set_formation_dates(data, recent_peaks[0], breakout_idx)
        self._set_pattern_dates(data)
        
        # Generate trade signal if pattern is valid
        if self.confidence > 0.6:
            self.trade_signal = self.generate_trade_signal(data)
        
        return self.confidence > 0.6
    
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        """
        Generate trading signal for double top pattern.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            TradeSignal or None if no valid signal
        """
        if not self.matched_points or len(self.matched_points) < 3:
            return None
        
        # Extract pattern points
        peak1_idx, peak1_price = self.matched_points[0]
        trough_idx, trough_price = self.matched_points[1]
        peak2_idx, peak2_price = self.matched_points[2]
        
        # Current price
        current_price = data['Close'].iloc[-1]
        
        # Entry: Break below the trough (neckline)
        entry_price = trough_price
        
        # Stop Loss: Above the second peak
        stop_loss = peak2_price * 1.02  # 2% above the peak
        
        # Calculate risk
        risk = stop_loss - entry_price
        
        # Targets based on risk-reward ratios
        target1 = entry_price - risk  # 1:1
        target2 = entry_price - (risk * 2)  # 1:2
        target3 = entry_price - (risk * 3)  # 1:3
        
        # Additional target at support level
        support_level = self._calculate_support_level(data)
        if support_level < target1:
            target4 = support_level
        else:
            target4 = target3 * 0.8  # 20% below 1:3 target
        
        targets = [target1, target2, target3, target4]
        
        # Calculate risk-reward ratio
        risk_reward_ratio = self._calculate_risk_reward_ratio(entry_price, stop_loss, targets)
        
        # Only generate signal if current price is near entry or has broken below
        if current_price > entry_price * 1.05:  # Price too far above entry
            return None
        
        return TradeSignal(
            signal_type=SignalType.SELL,
            entry_price=entry_price,
            stop_loss=stop_loss,
            targets=targets,
            confidence=self.confidence,
            risk_reward_ratio=risk_reward_ratio,
            pattern_name=self.name,
            entry_reason="Break below neckline (trough between peaks)",
            stop_loss_reason="Above second peak with 2% buffer",
            target_reasons=[
                "1:1 risk-reward ratio",
                "1:2 risk-reward ratio", 
                "1:3 risk-reward ratio",
                "Support level or extended target"
            ]
        )
    
    def _calculate_support_level(self, data: pd.DataFrame) -> float:
        """Calculate support level based on recent lows."""
        recent_lows = data['Low'].tail(20)
        support = recent_lows.min()
        return support
    
    def _calculate_confidence(self, peak_values: np.ndarray, trough_value: float, trough_depth: float) -> float:
        """
        Calculate confidence score for the double top pattern.
        
        Args:
            peak_values: Array of peak values
            trough_value: Value at the trough
            trough_depth: Depth of the trough as a fraction
            
        Returns:
            float: Confidence score between 0 and 1
        """
        # Base confidence
        confidence = 0.5
        
        # Bonus for similar peak heights
        peak_diff = abs(peak_values[0] - peak_values[1]) / max(peak_values[0], peak_values[1])
        if peak_diff < 0.01:  # Very similar peaks
            confidence += 0.2
        elif peak_diff < 0.02:  # Moderately similar peaks
            confidence += 0.1
        
        # Bonus for good trough depth
        if trough_depth > 0.08:  # Deep trough
            confidence += 0.15
        elif trough_depth > 0.05:  # Moderate trough
            confidence += 0.1
        
        # Bonus for bearish signal (second peak lower)
        if peak_values[1] < peak_values[0]:
            confidence += 0.15
        
        return min(confidence, 1.0)
    
    def get_pattern_info(self) -> dict:
        """
        Get detailed information about the detected pattern.
        
        Returns:
            dict: Pattern information including peaks, trough, and signals
        """
        if not self.matched_points:
            return {}
        
        peak1_idx, peak1_price = self.matched_points[0]
        trough_idx, trough_price = self.matched_points[1]
        peak2_idx, peak2_price = self.matched_points[2]
        
        info = {
            'pattern_type': 'Double Top',
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'first_peak': {
                'index': peak1_idx, 
                'price': peak1_price,
                'date': self.pattern_dates[0] if len(self.pattern_dates) > 0 else 'Unknown'
            },
            'trough': {
                'index': trough_idx, 
                'price': trough_price,
                'date': self.pattern_dates[1] if len(self.pattern_dates) > 1 else 'Unknown'
            },
            'second_peak': {
                'index': peak2_idx, 
                'price': peak2_price,
                'date': self.pattern_dates[2] if len(self.pattern_dates) > 2 else 'Unknown'
            },
            'signal': 'Bearish',
            'description': 'Potential reversal pattern - consider selling or going short',
            'formation_period_days': (pd.to_datetime(self.formation_end_date) - pd.to_datetime(self.formation_start_date)).days if self.formation_start_date and self.formation_end_date else None
        }
        
        # Add trading signal information
        if self.trade_signal:
            info.update({
                'trading_signal': self.trade_signal.signal_type.value,
                'entry_price': self.trade_signal.entry_price,
                'stop_loss': self.trade_signal.stop_loss,
                'targets': self.trade_signal.targets,
                'risk_reward_ratio': self.trade_signal.risk_reward_ratio,
                'entry_reason': self.trade_signal.entry_reason,
                'stop_loss_reason': self.trade_signal.stop_loss_reason,
                'target_reasons': self.trade_signal.target_reasons
            })
        
        return info

    def plot_pattern(self, data: pd.DataFrame, save_path: Optional[str] = None):
        """
        Plot the double top pattern with resistance line connecting the peaks.
        
        Args:
            data: DataFrame with OHLCV data
            save_path: Optional path to save the plot
        """
        if not self.matched_points:
            print(f"No pattern points to plot for {self.name}")
            return
            
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(15, 10))
        
        # Plot price data
        plt.plot(data.index, data['Close'], label='Close Price', color='blue', alpha=0.7, linewidth=1.5)
        
        # Plot pattern points
        colors = ['red', 'green', 'orange', 'blue']
        labels = ['First Peak', 'Trough (Neckline)', 'Second Peak', 'Breakout']
        for i, ((idx, price), date) in enumerate(zip(self.matched_points, self.pattern_dates)):
            if idx < len(data):
                color = colors[i] if i < len(colors) else 'black'
                label = labels[i] if i < len(labels) else f'Point {i+1}'
                plt.scatter(data.index[idx], price, color=color, s=150, zorder=5, label=label)
                
                # Add price annotation
                currency_symbol = "₹" if "NSE" in str(data.index[0]) or "INR" in str(data.index[0]) else "$"
                plt.annotate(f'{date}\n{currency_symbol}{price:.2f}', 
                           (data.index[idx], price),
                           xytext=(10, 10), textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                           fontsize=8, ha='left', va='bottom')
        
        # Draw resistance line connecting the peaks
        if len(self.matched_points) >= 2:
            peak1_idx, peak1_price = self.matched_points[0]
            peak2_idx, peak2_price = self.matched_points[2]
            
            if peak1_idx < len(data) and peak2_idx < len(data):
                plt.plot([data.index[peak1_idx], data.index[peak2_idx]], 
                        [peak1_price, peak2_price], 
                        color='red', linestyle='-', linewidth=2, alpha=0.8,
                        label='Resistance Line')
        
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
        
        # Add pattern information text box
        info_text = f"Pattern: {self.name}\nConfidence: {self.confidence:.2f}\nFormation: {self.formation_start_date} to {self.formation_end_date}"
        if self.trade_signal:
            info_text += f"\nSignal: {self.trade_signal.signal_type.value}\nEntry: {self.trade_signal.entry_price:.2f}\nR:R Ratio: {self.trade_signal.risk_reward_ratio:.2f}"
        plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close() 

    def _get_confirmation_weights(self) -> Dict[str, float]:
        """Get confirmation weights for Double Top pattern."""
        return {
            'volume_spike': 0.25,      # Volume spike on breakdown is crucial
            'rsi_divergence': 0.30,    # RSI divergence is very important for reversal
            'dma_break': 0.15,         # DMA break confirms trend change
            'trend_context': 0.15,     # Should occur after uptrend
            'macd_confirmation': 0.10, # MACD confirmation
            'volume_decline': 0.05,    # Volume decline during pattern
            'volatility_squeeze': 0.05, # Volatility squeeze
            'rsi_breakout': 0.05       # RSI breakout
        }
    
    def _get_min_confirmations(self) -> int:
        """Get minimum confirmations for Double Top pattern."""
        return 3  # Require at least 3 confirmations
    
    def _get_critical_confirmations(self) -> List[str]:
        """Get critical confirmations for Double Top pattern."""
        return ['rsi_divergence', 'volume_spike']  # These are critical 