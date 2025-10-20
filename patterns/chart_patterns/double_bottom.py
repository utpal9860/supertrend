"""
Double Bottom Pattern Detection

This module implements the Double Bottom pattern detection algorithm.
A double bottom is a bullish reversal pattern that forms when the price reaches
two similar lows with a moderate peak in between.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List, Optional, Dict
from .base_pattern import BasePattern, TradeSignal, SignalType


class DoubleBottomPattern(BasePattern):
    """
    Detects Double Bottom patterns in price data with trading strategies.
    
    A double bottom pattern consists of:
    1. Two troughs at similar price levels
    2. A peak between the troughs
    3. The second trough should be slightly higher than the first (bullish)
    
    Trading Strategy:
    - Entry: Break above the peak between the two troughs
    - Stop Loss: Below the second trough
    - Targets: 1:1, 1:2, and 1:3 risk-reward ratios
    """
    
    def __init__(self):
        super().__init__(
            name="Double Bottom",
            description="Bullish reversal pattern with two similar lows separated by a moderate rise"
        )
        self.min_trough_distance = 10
        self.price_tolerance = 0.03  # 3% tolerance for similar prices
        self.min_peak_height = 0.05  # 5% minimum height for the peak
        
    def match(self, data: pd.DataFrame) -> bool:
        """
        Check if a double bottom pattern exists in the data.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            bool: True if double bottom pattern is detected
        """
        if len(data) < 30:
            return False
        
        # Initialize confirmation engine
        self._initialize_confirmation_engine(data)
            
        prices = data['Close'].values
        lows = data['Low'].values
        
        # Find troughs in the low prices
        troughs, trough_values = self._find_troughs(
            lows, 
            distance=self.min_trough_distance,
            prominence=np.std(prices) * 0.5
        )
        
        if len(troughs) < 2:
            return False
        
        # Look for the most recent two troughs
        recent_troughs = troughs[-2:]
        recent_trough_values = trough_values[-2:]
        
        # Check if the two troughs are at similar price levels
        if not self._is_similar_price(recent_trough_values[0], recent_trough_values[1], self.price_tolerance):
            return False
        
        # Check if there's a peak between the troughs
        peak_start = recent_troughs[0]
        peak_end = recent_troughs[1]
        
        if peak_end - peak_start < self.min_trough_distance:
            return False
        
        # Find the highest point between the two troughs
        peak_section = prices[peak_start:peak_end]
        peak_idx = np.argmax(peak_section) + peak_start
        peak_value = peak_section.max()
        
        # Calculate the height of the peak
        trough_avg = (recent_trough_values[0] + recent_trough_values[1]) / 2
        peak_height = (peak_value - trough_avg) / trough_avg
        
        if peak_height < self.min_peak_height:
            return False
        
        # Check if the second trough is slightly higher (bullish signal)
        if recent_trough_values[1] < recent_trough_values[0]:
            return False
        
        # Find breakout point (break above peak)
        breakout_idx = None
        for i in range(peak_idx + 1, len(data)):
            if data['Close'].iloc[i] > peak_value:
                breakout_idx = i
                break
        
        if breakout_idx is None:
            return False
        
        # Run confirmations
        self.confirmations = self.confirmation_engine.double_bottom_confirmations(
            recent_troughs[0], recent_troughs[1], breakout_idx
        )
        
        # Calculate base confidence from pattern quality
        base_confidence = self._calculate_confidence(
            recent_trough_values, peak_value, peak_height
        )
        
        # Calculate final confidence with confirmations
        self.confidence = self._calculate_confirmation_score(self.confirmations)
        
        # Store matched points for plotting
        self.matched_points = [
            (recent_troughs[0], recent_trough_values[0]),
            (peak_idx, peak_value),
            (recent_troughs[1], recent_trough_values[1]),
            (breakout_idx, data['Close'].iloc[breakout_idx])
        ]
        
        # Set formation dates
        self._set_formation_dates(data, recent_troughs[0], breakout_idx)
        self._set_pattern_dates(data)
        
        # Generate trade signal if pattern is valid
        if self.confidence > 0.6:
            self.trade_signal = self.generate_trade_signal(data)
        
        return self.confidence > 0.6
    
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        """
        Generate trading signal for double bottom pattern.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            TradeSignal or None if no valid signal
        """
        if not self.matched_points or len(self.matched_points) < 3:
            return None
        
        # Extract pattern points
        trough1_idx, trough1_price = self.matched_points[0]
        peak_idx, peak_price = self.matched_points[1]
        trough2_idx, trough2_price = self.matched_points[2]
        
        # Current price
        current_price = data['Close'].iloc[-1]
        
        # Entry: Break above the peak (neckline)
        entry_price = peak_price
        
        # Stop Loss: Below the second trough
        stop_loss = trough2_price * 0.98  # 2% below the trough
        
        # Calculate risk
        risk = entry_price - stop_loss
        
        # Targets based on risk-reward ratios
        target1 = entry_price + risk  # 1:1
        target2 = entry_price + (risk * 2)  # 1:2
        target3 = entry_price + (risk * 3)  # 1:3
        
        # Additional target at resistance level
        resistance_level = self._calculate_resistance_level(data)
        if resistance_level > target1:
            target4 = resistance_level
        else:
            target4 = target3 * 1.2  # 20% beyond 1:3 target
        
        targets = [target1, target2, target3, target4]
        
        # Calculate risk-reward ratio
        risk_reward_ratio = self._calculate_risk_reward_ratio(entry_price, stop_loss, targets)
        
        # Only generate signal if current price is near entry or has broken above
        if current_price < entry_price * 0.95:  # Price too far below entry
            return None
        
        return TradeSignal(
            signal_type=SignalType.BUY,
            entry_price=entry_price,
            stop_loss=stop_loss,
            targets=targets,
            confidence=self.confidence,
            risk_reward_ratio=risk_reward_ratio,
            pattern_name=self.name,
            entry_reason="Break above neckline (peak between troughs)",
            stop_loss_reason="Below second trough with 2% buffer",
            target_reasons=[
                "1:1 risk-reward ratio",
                "1:2 risk-reward ratio", 
                "1:3 risk-reward ratio",
                "Resistance level or extended target"
            ]
        )
    
    def _calculate_resistance_level(self, data: pd.DataFrame) -> float:
        """Calculate resistance level based on recent highs."""
        recent_highs = data['High'].tail(20)
        resistance = recent_highs.max()
        return resistance
    
    def _calculate_confidence(self, trough_values: np.ndarray, peak_value: float, peak_height: float) -> float:
        """
        Calculate confidence score for the double bottom pattern.
        
        Args:
            trough_values: Array of trough values
            peak_value: Value at the peak
            peak_height: Height of the peak as a fraction
            
        Returns:
            float: Confidence score between 0 and 1
        """
        # Base confidence
        confidence = 0.5
        
        # Bonus for similar trough depths
        trough_diff = abs(trough_values[0] - trough_values[1]) / max(trough_values[0], trough_values[1])
        if trough_diff < 0.01:  # Very similar troughs
            confidence += 0.2
        elif trough_diff < 0.02:  # Moderately similar troughs
            confidence += 0.1
        
        # Bonus for good peak height
        if peak_height > 0.08:  # High peak
            confidence += 0.15
        elif peak_height > 0.05:  # Moderate peak
            confidence += 0.1
        
        # Bonus for bullish signal (second trough higher)
        if trough_values[1] > trough_values[0]:
            confidence += 0.15
        
        return min(confidence, 1.0)
    
    def _get_confirmation_weights(self) -> Dict[str, float]:
        """Get confirmation weights for Double Bottom pattern."""
        return {
            'volume_spike': 0.25,      # Volume spike on breakout is crucial
            'rsi_divergence': 0.30,    # RSI bullish divergence is very important
            'dma_break': 0.15,         # DMA break confirms trend change
            'trend_context': 0.15,     # Should occur after downtrend
            'macd_confirmation': 0.10, # MACD confirmation
            'volume_decline': 0.05,    # Volume decline during pattern
            'volatility_squeeze': 0.05, # Volatility squeeze
            'rsi_breakout': 0.05       # RSI breakout
        }
    
    def _get_min_confirmations(self) -> int:
        """Get minimum confirmations for Double Bottom pattern."""
        return 3  # Require at least 3 confirmations
    
    def _get_critical_confirmations(self) -> List[str]:
        """Get critical confirmations for Double Bottom pattern."""
        return ['rsi_divergence', 'volume_spike']  # These are critical
    
    def get_pattern_info(self) -> dict:
        """
        Get detailed information about the detected pattern.
        
        Returns:
            dict: Pattern information including troughs, peak, and signals
        """
        if not self.matched_points:
            return {}
        
        trough1_idx, trough1_price = self.matched_points[0]
        peak_idx, peak_price = self.matched_points[1]
        trough2_idx, trough2_price = self.matched_points[2]
        
        info = {
            'pattern_type': 'Double Bottom',
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'first_trough': {
                'index': trough1_idx, 
                'price': trough1_price,
                'date': self.pattern_dates[0] if len(self.pattern_dates) > 0 else 'Unknown'
            },
            'peak': {
                'index': peak_idx, 
                'price': peak_price,
                'date': self.pattern_dates[1] if len(self.pattern_dates) > 1 else 'Unknown'
            },
            'second_trough': {
                'index': trough2_idx, 
                'price': trough2_price,
                'date': self.pattern_dates[2] if len(self.pattern_dates) > 2 else 'Unknown'
            },
            'signal': 'Bullish',
            'description': 'Potential reversal pattern - consider buying or going long',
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
        Plot the double bottom pattern with support line connecting the troughs.
        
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
        colors = ['red', 'green', 'orange']
        labels = ['First Trough', 'Peak (Neckline)', 'Second Trough']
        
        for i, ((idx, price), date) in enumerate(zip(self.matched_points, self.pattern_dates)):
            if idx < len(data):
                plt.scatter(data.index[idx], price, color=colors[i], s=150, zorder=5, label=labels[i])
                
                # Add price annotation
                currency_symbol = "₹" if "NSE" in str(data.index[0]) or "INR" in str(data.index[0]) else "$"
                plt.annotate(f'{date}\n{currency_symbol}{price:.2f}', 
                           (data.index[idx], price),
                           xytext=(10, 10), textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                           fontsize=8, ha='left', va='bottom')
        
        # Draw support line connecting the troughs
        if len(self.matched_points) >= 2:
            trough1_idx, trough1_price = self.matched_points[0]
            trough2_idx, trough2_price = self.matched_points[2]
            
            if trough1_idx < len(data) and trough2_idx < len(data):
                plt.plot([data.index[trough1_idx], data.index[trough2_idx]], 
                        [trough1_price, trough2_price], 
                        color='green', linestyle='-', linewidth=2, alpha=0.8,
                        label='Support Line')
        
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