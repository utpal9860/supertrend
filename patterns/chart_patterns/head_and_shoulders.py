"""
Head and Shoulders Pattern Detection

This module implements the Head and Shoulders pattern detection algorithm.
A head and shoulders pattern is a bearish reversal pattern that consists of
three peaks with the middle peak (head) being the highest.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List, Optional, Dict
from .base_pattern import BasePattern, TradeSignal, SignalType


class HeadAndShouldersPattern(BasePattern):
    """
    Detects Head and Shoulders patterns in price data with trading strategies.
    
    A head and shoulders pattern consists of:
    1. Left shoulder (first peak)
    2. Head (highest peak in the middle)
    3. Right shoulder (third peak, similar to left shoulder)
    4. Neckline connecting the troughs between shoulders and head
    
    Trading Strategy:
    - Entry: Break below the neckline
    - Stop Loss: Above the right shoulder
    - Targets: 1:1, 1:2, and 1:3 risk-reward ratios based on head height
    """
    
    def __init__(self):
        super().__init__(
            name="Head and Shoulders",
            description="Bearish reversal pattern with three peaks, middle being the highest"
        )
        self.min_peak_distance = 10
        self.price_tolerance = 0.05  # 5% tolerance for similar shoulder prices
        self.min_head_height = 0.03  # 3% minimum height for head above shoulders
        self.shoulder_tolerance = 0.02 # Tolerance for similar shoulder prices
        self.neckline_tolerance = 0.03 # Tolerance for similar neckline prices
        
    def match(self, data: pd.DataFrame) -> bool:
        """
        Check if a head and shoulders pattern exists in the data.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            bool: True if head and shoulders pattern is detected
        """
        if len(data) < 50:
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
        
        if len(peaks) < 3:
            return False
        
        # Look for three peaks that could form the pattern
        for i in range(len(peaks) - 2):
            left_shoulder_idx = peaks[i]
            head_idx = peaks[i + 1]
            right_shoulder_idx = peaks[i + 2]
            
            left_shoulder_price = peak_values[i]
            head_price = peak_values[i + 1]
            right_shoulder_price = peak_values[i + 2]
            
            # Check if head is higher than shoulders
            if head_price <= left_shoulder_price or head_price <= right_shoulder_price:
                continue
            
            # Check if shoulders are at similar levels
            if not self._is_similar_price(left_shoulder_price, right_shoulder_price, self.shoulder_tolerance):
                continue
            
            # Check if there's enough distance between peaks
            if (head_idx - left_shoulder_idx < self.min_peak_distance or 
                right_shoulder_idx - head_idx < self.min_peak_distance):
                continue
            
            # Find the neckline (troughs between peaks)
            left_trough_idx = self._find_trough_between(left_shoulder_idx, head_idx, prices)
            right_trough_idx = self._find_trough_between(head_idx, right_shoulder_idx, prices)
            
            if left_trough_idx is None or right_trough_idx is None:
                continue
            
            left_trough_price = prices[left_trough_idx]
            right_trough_price = prices[right_trough_idx]
            
            # Check if troughs are at similar levels (neckline)
            if not self._is_similar_price(left_trough_price, right_trough_price, self.neckline_tolerance):
                continue
            
            # Find breakout point (break below neckline)
            neckline_price = (left_trough_price + right_trough_price) / 2
            breakout_idx = None
            for j in range(right_shoulder_idx + 1, len(data)):
                if data['Close'].iloc[j] < neckline_price:
                    breakout_idx = j
                    break
            
            if breakout_idx is None:
                continue
            
            # Run confirmations
            self.confirmations = self.confirmation_engine.head_shoulders_confirmations(
                left_shoulder_idx, head_idx, right_shoulder_idx, breakout_idx
            )
            
            # Calculate base confidence from pattern quality
            base_confidence = self._calculate_confidence(
                left_shoulder_price, head_price, right_shoulder_price,
                left_trough_price, right_trough_price
            )
            
            # Calculate final confidence with confirmations
            self.confidence = self._calculate_confirmation_score(self.confirmations)
            
            # Store matched points for plotting
            self.matched_points = [
                (left_shoulder_idx, left_shoulder_price),
                (left_trough_idx, left_trough_price),
                (head_idx, head_price),
                (right_trough_idx, right_trough_price),
                (right_shoulder_idx, right_shoulder_price),
                (breakout_idx, data['Close'].iloc[breakout_idx])
            ]
            
            # Set formation dates
            self._set_formation_dates(data, left_shoulder_idx, breakout_idx)
            self._set_pattern_dates(data)
            
            # Generate trade signal if pattern is valid
            if self.confidence > 0.6:
                self.trade_signal = self.generate_trade_signal(data)
            
            return self.confidence > 0.6
        
        return False
    
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        """
        Generate trading signal for head and shoulders pattern.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            TradeSignal or None if no valid signal
        """
        if not self.matched_points or len(self.matched_points) < 5:
            return None
        
        # Extract pattern points
        left_shoulder_idx, left_shoulder_price = self.matched_points[0]
        left_trough_idx, left_trough_price = self.matched_points[1]
        head_idx, head_price = self.matched_points[2]
        right_trough_idx, right_trough_price = self.matched_points[3]
        right_shoulder_idx, right_shoulder_price = self.matched_points[4]
        
        # Current price
        current_price = data['Close'].iloc[-1]
        
        # Calculate neckline (average of troughs)
        neckline_price = (left_trough_price + right_trough_price) / 2
        
        # Entry: Break below the neckline
        entry_price = neckline_price
        
        # Stop Loss: Above the right shoulder
        stop_loss = right_shoulder_price * 1.02  # 2% above the shoulder
        
        # Calculate risk
        risk = stop_loss - entry_price
        
        # Calculate pattern height (head to neckline)
        pattern_height = head_price - neckline_price
        
        # Targets based on pattern height
        target1 = entry_price - pattern_height  # 1:1
        target2 = entry_price - (pattern_height * 1.5)  # 1:1.5
        target3 = entry_price - (pattern_height * 2)  # 1:2
        
        # Additional target at support level
        support_level = self._calculate_support_level(data)
        if support_level < target1:
            target4 = support_level
        else:
            target4 = target3 * 0.8  # 20% below 1:2 target
        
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
            entry_reason="Break below neckline (average of troughs)",
            stop_loss_reason="Above right shoulder with 2% buffer",
            target_reasons=[
                "1:1 pattern height projection",
                "1:1.5 pattern height projection", 
                "1:2 pattern height projection",
                "Support level or extended target"
            ]
        )
    
    def _calculate_support_level(self, data: pd.DataFrame) -> float:
        """Calculate support level based on recent lows."""
        recent_lows = data['Low'].tail(30)
        support = recent_lows.min()
        return support
    
    def _calculate_confidence(self, left_shoulder_price: float, head_price: float, right_shoulder_price: float, left_trough_price: float, right_trough_price: float) -> float:
        """
        Calculate base confidence score for the head and shoulders pattern.
        
        Args:
            left_shoulder_price: Price of the left shoulder
            head_price: Price of the head
            right_shoulder_price: Price of the right shoulder
            left_trough_price: Price of the left trough
            right_trough_price: Price of the right trough
            
        Returns:
            float: Base confidence score between 0 and 1
        """
        confidence = 0.5
        
        # Bonus for similar shoulder heights
        shoulder_diff = abs(left_shoulder_price - right_shoulder_price) / max(left_shoulder_price, right_shoulder_price)
        if shoulder_diff < 0.02:  # Very similar shoulders
            confidence += 0.2
        elif shoulder_diff < 0.05:  # Moderately similar shoulders
            confidence += 0.1
        
        # Bonus for good head height
        if head_price > 0.05:  # High head
            confidence += 0.15
        elif head_price > 0.03:  # Moderate head
            confidence += 0.1
        
        # Bonus for similar trough levels
        if left_trough_price > 0 and right_trough_price > 0:
            trough_diff = abs(left_trough_price - right_trough_price) / max(left_trough_price, right_trough_price)
            if trough_diff < 0.03:  # Similar troughs
                confidence += 0.15
        
        return min(confidence, 1.0)
    
    def _calculate_confirmation_score(self, confirmations: Dict[str, bool]) -> float:
        """
        Calculate final confidence score considering confirmations.
        
        Args:
            confirmations: Dictionary of confirmation results
            
        Returns:
            float: Final confidence score between 0 and 1
        """
        weights = self._get_confirmation_weights()
        total_weight = sum(weights.values())
        
        score = 0
        for key, weight in weights.items():
            if confirmations.get(key):
                score += weight
        
        return min(score / total_weight, 1.0)
    
    def _get_confirmation_weights(self) -> Dict[str, float]:
        """Get confirmation weights for Head and Shoulders pattern."""
        return {
            'volume_decline': 0.20,    # Volume decline during pattern formation
            'volume_spike': 0.25,       # Volume spike on neckline break
            'rsi_divergence': 0.20,     # RSI divergence is important
            'dma_break': 0.15,          # 200 DMA break is significant
            'trend_context': 0.15,      # Should occur after uptrend
            'macd_confirmation': 0.10,  # MACD confirmation
            'volatility_squeeze': 0.05  # Volatility squeeze
        }
    
    def _get_min_confirmations(self) -> int:
        """Get minimum confirmations for Head and Shoulders pattern."""
        return 3  # Require at least 3 confirmations
    
    def _get_critical_confirmations(self) -> List[str]:
        """Get critical confirmations for Head and Shoulders pattern."""
        return ['volume_spike', 'rsi_divergence']  # These are critical
    
    def get_pattern_info(self) -> dict:
        """
        Get detailed information about the detected pattern.
        
        Returns:
            dict: Pattern information including shoulders, head, and signals
        """
        if not self.matched_points:
            return {}
        
        left_shoulder_idx, left_shoulder_price = self.matched_points[0]
        left_trough_idx, left_trough_price = self.matched_points[1]
        head_idx, head_price = self.matched_points[2]
        right_trough_idx, right_trough_price = self.matched_points[3]
        right_shoulder_idx, right_shoulder_price = self.matched_points[4]
        
        info = {
            'pattern_type': 'Head and Shoulders',
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'left_shoulder': {
                'index': left_shoulder_idx, 
                'price': left_shoulder_price,
                'date': self.pattern_dates[0] if len(self.pattern_dates) > 0 else 'Unknown'
            },
            'left_trough': {
                'index': left_trough_idx, 
                'price': left_trough_price,
                'date': self.pattern_dates[1] if len(self.pattern_dates) > 1 else 'Unknown'
            },
            'head': {
                'index': head_idx, 
                'price': head_price,
                'date': self.pattern_dates[2] if len(self.pattern_dates) > 2 else 'Unknown'
            },
            'right_trough': {
                'index': right_trough_idx, 
                'price': right_trough_price,
                'date': self.pattern_dates[3] if len(self.pattern_dates) > 3 else 'Unknown'
            },
            'right_shoulder': {
                'index': right_shoulder_idx, 
                'price': right_shoulder_price,
                'date': self.pattern_dates[4] if len(self.pattern_dates) > 4 else 'Unknown'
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
        Plot the head and shoulders pattern with neckline.
        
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
        colors = ['red', 'green', 'orange', 'purple', 'brown']
        labels = ['Left Shoulder', 'Left Trough', 'Head', 'Right Trough', 'Right Shoulder']
        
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
        
        # Draw neckline connecting the troughs
        if len(self.matched_points) >= 3:
            left_trough_idx, left_trough_price = self.matched_points[1]
            right_trough_idx, right_trough_price = self.matched_points[3]
            
            if left_trough_idx < len(data) and right_trough_idx < len(data):
                plt.plot([data.index[left_trough_idx], data.index[right_trough_idx]], 
                        [left_trough_price, right_trough_price], 
                        color='red', linestyle='-', linewidth=2, alpha=0.8,
                        label='Neckline')
        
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

    def _find_trough_between(self, start_idx, end_idx, prices):
        """
        Find the index of the lowest price (trough) between two indices.
        """
        if start_idx >= end_idx:
            return None
        segment = prices[start_idx:end_idx+1]
        if len(segment) == 0:
            return None
        trough_idx = np.argmin(segment) + start_idx
        return trough_idx 