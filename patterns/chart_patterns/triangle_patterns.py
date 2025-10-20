"""
Triangle Pattern Detection

This module implements triangle pattern detection algorithms including
Ascending Triangle and Descending Triangle patterns with trading strategies.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List, Optional, Dict
from .base_pattern import BasePattern, TradeSignal, SignalType


class AscendingTrianglePattern(BasePattern):
    """
    Detects Ascending Triangle patterns in price data with trading strategies.
    
    An ascending triangle pattern consists of:
    1. A horizontal resistance line (upper trendline)
    2. An ascending support line (lower trendline)
    3. Price action converging between these lines
    
    Trading Strategy:
    - Entry: Break above the horizontal resistance line
    - Stop Loss: Below the ascending support line
    - Targets: 1:1, 1:2, and 1:3 risk-reward ratios based on pattern height
    """
    
    def __init__(self):
        super().__init__(
            name="Ascending Triangle",
            description="Bullish continuation pattern with horizontal resistance and rising support"
        )
        self.min_touches = 4  # Require at least 4 touches for both lines
        self.min_pattern_length = 20  # Minimum bars for pattern
        self.resistance_tolerance = 0.01  # 1% tolerance for flat resistance
        self.support_tolerance = 0.01  # 1% tolerance for rising support
        
    def match(self, data: pd.DataFrame) -> bool:
        """
        Check if an ascending triangle pattern exists in the data.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            bool: True if ascending triangle pattern is detected
        """
        if len(data) < 30:
            return False
        
        # Initialize confirmation engine
        self._initialize_confirmation_engine(data)
            
        prices = data['Close'].values
        highs = data['High'].values
        lows = data['Low'].values
        
        # Find resistance level (horizontal line)
        resistance_level = self._find_resistance_level(data)
        if resistance_level is None:
            return False
        
        # Find support trendline (ascending line)
        support_points = self._find_support_points(data)
        if len(support_points) < 3:
            return False
        
        # Fit ascending trendline to support points
        trendline_slope, trendline_intercept = self._fit_trendline(support_points)
        if trendline_slope <= 0:  # Must be ascending
            return False
        
        # Check if price touches both lines multiple times
        touches = self._count_touches(data, resistance_level, trendline_slope, trendline_intercept)
        if touches < 4:  # Need at least 4 touches
            return False
        
        # Find breakout point
        breakout_idx = self._find_breakout(data, resistance_level, 'above')
        if breakout_idx is None:
            return False
        
        # Run confirmations
        self.confirmations = self.confirmation_engine.triangle_confirmations(
            support_points[0][0], breakout_idx, breakout_idx, 'ascending'
        )
        
        # Calculate base confidence from pattern quality
        base_confidence = self._calculate_confidence(touches, trendline_slope)
        
        # Calculate final confidence with confirmations
        self.confidence = self._calculate_confirmation_score(self.confirmations)
        
        # Store matched points for plotting
        self.matched_points = [
            (support_points[0][0], support_points[0][1]),  # First support
            (support_points[-1][0], support_points[-1][1]), # Last support
            (breakout_idx, data['Close'].iloc[breakout_idx]) # Breakout
        ]
        
        # Set formation dates
        self._set_formation_dates(data, support_points[0][0], breakout_idx)
        self._set_pattern_dates(data)
        
        # Generate trade signal if pattern is valid
        if self.confidence > 0.6:
            self.trade_signal = self.generate_trade_signal(data)
        
        return self.confidence > 0.6
    
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        """
        Generate trading signal for ascending triangle pattern.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            TradeSignal or None if no valid signal
        """
        if not self.matched_points:
            return None
        
        # Extract resistance and support levels
        resistance_level = self._find_resistance_level(data)
        support_points = self._find_ascending_support(data['Low'].values)
        
        if resistance_level is None or len(support_points) < 2:
            return None
        
        # Current price
        current_price = data['Close'].iloc[-1]
        
        # Entry: Break above the horizontal resistance line
        entry_price = resistance_level
        
        # Stop Loss: Below the ascending support line (use recent support level)
        recent_support = support_points[-1][1]
        stop_loss = recent_support * 0.98  # 2% below support
        
        # Calculate risk
        risk = entry_price - stop_loss
        
        # Calculate pattern height (resistance to support)
        pattern_height = resistance_level - recent_support
        
        # Targets based on pattern height
        target1 = entry_price + pattern_height  # 1:1
        target2 = entry_price + (pattern_height * 1.5)  # 1:1.5
        target3 = entry_price + (pattern_height * 2)  # 1:2
        
        # Additional target at resistance level
        resistance_level_extended = self._calculate_extended_resistance(data)
        if resistance_level_extended > target1:
            target4 = resistance_level_extended
        else:
            target4 = target3 * 1.2  # 20% beyond 1:2 target
        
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
            entry_reason="Break above horizontal resistance line",
            stop_loss_reason="Below ascending support line with 2% buffer",
            target_reasons=[
                "1:1 pattern height projection",
                "1:1.5 pattern height projection", 
                "1:2 pattern height projection",
                "Extended resistance level or target"
            ]
        )
    
    def _calculate_extended_resistance(self, data: pd.DataFrame) -> float:
        """Calculate extended resistance level based on historical highs."""
        recent_highs = data['High'].tail(50)
        resistance = recent_highs.max()
        return resistance
    
    def _find_resistance_level(self, data: pd.DataFrame) -> Optional[float]:
        """Find horizontal resistance level."""
        highs = data['High'].values
        window = 30
        recent_highs = highs[-window:]
        peaks, _ = self._find_peaks(recent_highs, distance=3)
        if len(peaks) < 2:
            return None
        
        # Find flat resistance level
        peak_values = [recent_highs[p] for p in peaks]
        avg_resistance = np.mean(peak_values)
        return avg_resistance
    
    def _find_support_points(self, data: pd.DataFrame) -> List[Tuple[int, float]]:
        """Find ascending support points."""
        lows = data['Low'].values
        window = 30
        recent_lows = lows[-window:]
        troughs, trough_values = self._find_troughs(recent_lows, distance=3)
        if len(troughs) < 3:
            return []
        
        # Find ascending sequence
        support_points = []
        for i, (trough_idx, value) in enumerate(zip(troughs, trough_values)):
            if i == 0 or value > support_points[-1][1]:
                abs_idx = len(lows) - window + trough_idx
                support_points.append((abs_idx, value))
        
        return support_points[:3]  # Return first 3 points
    
    def _count_touches(self, data: pd.DataFrame, resistance_level: float, 
                       slope: float, intercept: float) -> int:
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
    
    def _find_ascending_support(self, lows: np.ndarray):
        window = 30
        recent_lows = lows[-window:]
        troughs, trough_values = self._find_troughs(recent_lows, distance=3)
        if len(troughs) < self.min_touches:
            return []
        # Find strictly rising sequence of troughs
        support_points = [(troughs[0], trough_values[0])]
        for i in range(1, len(troughs)):
            if trough_values[i] > support_points[-1][1] and \
               (trough_values[i] - support_points[-1][1]) / support_points[-1][1] > self.support_tolerance:
                support_points.append((troughs[i], trough_values[i]))
            if len(support_points) == self.min_touches:
                break
        if len(support_points) == self.min_touches:
            # Convert to absolute indices
            abs_points = [(len(lows) - window + idx, price) for idx, price in support_points]
            return abs_points
        return []
    
    def _check_convergence(self, resistance: float, support_points: List[Tuple[int, float]]) -> bool:
        """Check if the pattern is converging."""
        if len(support_points) < 2:
            return False
        
        # Check if support line is approaching resistance
        first_support = support_points[0][1]
        last_support = support_points[-1][1]
        
        # Support should be rising but not too close to resistance
        if last_support <= first_support:
            return False
        
        # Check if pattern is converging (support approaching resistance)
        convergence_ratio = (resistance - last_support) / (resistance - first_support)
        return 0.1 < convergence_ratio < 0.8
    
    def _get_plot_points(self, resistance: float, support_points: List[Tuple[int, float]], data_length: int) -> List[Tuple[int, float]]:
        """Get points for plotting the pattern."""
        points = []
        
        # Add resistance line points
        start_idx = max(0, data_length - 30)
        end_idx = data_length - 1
        points.append((start_idx, resistance))
        points.append((end_idx, resistance))
        
        # Add support line points
        for idx, price in support_points:
            points.append((idx, price))
        
        return points

    def plot_pattern(self, data: pd.DataFrame, save_path: Optional[str] = None):
        """
        Plot the ascending triangle pattern with resistance and support trendlines.
        
        Args:
            data: DataFrame with OHLCV data
            save_path: Optional path to save the plot
        """
        if not self.matched_points or len(self.matched_points) < 3:
            print(f"No valid ascending triangle pattern to plot for {self.name}")
            return
            
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(15, 10))
        
        # Plot price data
        plt.plot(data.index, data['Close'], label='Close Price', color='blue', alpha=0.7, linewidth=1.5)
        
        # Extract pattern points
        first_support_idx, first_support_price = self.matched_points[0]
        last_support_idx, last_support_price = self.matched_points[1]
        breakout_idx, breakout_price = self.matched_points[2]
        
        # Get resistance level for plotting
        resistance_level = self._find_resistance_level(data)
        if resistance_level is None:
            resistance_level = max(data['High'].iloc[first_support_idx:last_support_idx+1])
        
        # Plot pattern points
        colors = ['green', 'green', 'red']
        labels = ['First Support', 'Last Support', 'Breakout']
        dates = []
        
        for i, ((idx, price), label) in enumerate(zip(self.matched_points, labels)):
            if idx < len(data):
                color = colors[i] if i < len(colors) else 'black'
                plt.scatter(data.index[idx], price, color=color, s=150, zorder=5, label=label)
                
                # Add price annotation
                currency_symbol = "₹" if "NSE" in str(data.index[0]) or "INR" in str(data.index[0]) else "$"
                date_str = str(data.index[idx])[:10] if idx < len(data) else 'Unknown'
                plt.annotate(f'{date_str}\n{currency_symbol}{price:.2f}', 
                           (data.index[idx], price),
                           xytext=(10, 10), textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                           fontsize=8, ha='left', va='bottom')
                dates.append(date_str)
        
        # Draw horizontal resistance line
        if first_support_idx < len(data) and last_support_idx < len(data):
            plt.plot([data.index[first_support_idx], data.index[last_support_idx]], 
                    [resistance_level, resistance_level], 
                    color='red', linestyle='-', linewidth=2, alpha=0.8,
                    label='Resistance Line')
        
        # Draw ascending support line
        if first_support_idx < len(data) and last_support_idx < len(data):
            plt.plot([data.index[first_support_idx], data.index[last_support_idx]], 
                    [first_support_price, last_support_price], 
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
    
    def get_pattern_info(self) -> dict:
        """
        Get detailed information about the detected pattern.
        
        Returns:
            dict: Pattern information including resistance, support, and signals
        """
        if not self.matched_points:
            return {}
        
        info = {
            'pattern_type': 'Ascending Triangle',
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'signal': 'Bullish',
            'description': 'Continuation pattern - consider buying on breakout',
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


class DescendingTrianglePattern(BasePattern):
    """
    Detects Descending Triangle patterns in price data with trading strategies.
    
    Pattern Structure:
    - Horizontal support line
    - Descending resistance line
    - Price squeezes between the lines
    - Breakout below support (bearish)
    
    Trading Strategy:
    - Entry: Break below support line
    - Stop Loss: Above resistance line
    - Targets: Triangle height projected downward
    """
    
    def __init__(self):
        super().__init__(
            name="Descending Triangle",
            description="Bearish continuation pattern with horizontal support and descending resistance"
        )
        self.min_touches = 4
        self.tolerance = 0.02
        
    def match(self, data: pd.DataFrame) -> bool:
        """
        Check if a descending triangle pattern exists in the data.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            bool: True if descending triangle pattern is detected
        """
        if len(data) < 30:
            return False
        
        # Initialize confirmation engine
        self._initialize_confirmation_engine(data)
            
        prices = data['Close'].values
        highs = data['High'].values
        lows = data['Low'].values
        
        # Find support level (horizontal line)
        support_level = self._find_support_level(data)
        if support_level is None:
            return False
        
        # Find resistance trendline (descending line)
        resistance_points = self._find_resistance_points(data)
        if len(resistance_points) < 3:
            return False
        
        # Fit descending trendline to resistance points
        trendline_slope, trendline_intercept = self._fit_trendline(resistance_points)
        if trendline_slope >= 0:  # Must be descending
            return False
        
        # Check if price touches both lines multiple times
        touches = self._count_touches(data, support_level, trendline_slope, trendline_intercept)
        if touches < 4:  # Need at least 4 touches
            return False
        
        # Find breakout point
        breakout_idx = self._find_breakout(data, support_level, 'below')
        if breakout_idx is None:
            return False
        
        # Run confirmations
        self.confirmations = self.confirmation_engine.triangle_confirmations(
            resistance_points[0][0], breakout_idx, breakout_idx, 'descending'
        )
        
        # Calculate base confidence from pattern quality
        base_confidence = self._calculate_confidence(touches, abs(trendline_slope))
        
        # Calculate final confidence with confirmations
        self.confidence = self._calculate_confirmation_score(self.confirmations)
        
        # Store matched points for plotting
        self.matched_points = [
            (resistance_points[0][0], resistance_points[0][1]),  # First resistance
            (resistance_points[-1][0], resistance_points[-1][1]), # Last resistance
            (breakout_idx, data['Close'].iloc[breakout_idx]) # Breakout
        ]
        
        # Set formation dates
        self._set_formation_dates(data, resistance_points[0][0], breakout_idx)
        self._set_pattern_dates(data)
        
        # Generate trade signal if pattern is valid
        if self.confidence > 0.6:
            self.trade_signal = self.generate_trade_signal(data)
        
        return self.confidence > 0.6
    
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        """
        Generate trading signal for descending triangle pattern.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            TradeSignal or None if no valid signal
        """
        if not self.matched_points:
            return None
        
        # Extract support and resistance levels
        support_level, _ = self._find_support_level(data['Low'].values)
        resistance_points = self._find_descending_resistance(data['High'].values)
        
        if support_level is None or len(resistance_points) < 2:
            return None
        
        # Current price
        current_price = data['Close'].iloc[-1]
        
        # Entry: Break below the horizontal support line
        entry_price = support_level
        
        # Stop Loss: Above the descending resistance line (use recent resistance level)
        recent_resistance = resistance_points[-1][1]
        stop_loss = recent_resistance * 1.02  # 2% above resistance
        
        # Calculate risk
        risk = stop_loss - entry_price
        
        # Calculate pattern height (resistance to support)
        pattern_height = recent_resistance - support_level
        
        # Targets based on pattern height
        target1 = entry_price - pattern_height  # 1:1
        target2 = entry_price - (pattern_height * 1.5)  # 1:1.5
        target3 = entry_price - (pattern_height * 2)  # 1:2
        
        # Additional target at support level
        support_level_extended = self._calculate_extended_support(data)
        if support_level_extended < target1:
            target4 = support_level_extended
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
            entry_reason="Break below horizontal support line",
            stop_loss_reason="Above descending resistance line with 2% buffer",
            target_reasons=[
                "1:1 pattern height projection",
                "1:1.5 pattern height projection", 
                "1:2 pattern height projection",
                "Extended support level or target"
            ]
        )
    
    def _calculate_extended_support(self, data: pd.DataFrame) -> float:
        """Calculate extended support level based on historical lows."""
        recent_lows = data['Low'].tail(50)
        support = recent_lows.min()
        return support
    
    def _find_support_level(self, data: pd.DataFrame) -> Optional[float]:
        """Find horizontal support level."""
        lows = data['Low'].values
        window = 30
        recent_lows = lows[-window:]
        troughs, _ = self._find_troughs(recent_lows, distance=3)
        if len(troughs) < 2:
            return None
        
        # Find flat support level
        trough_values = [recent_lows[t] for t in troughs]
        avg_support = np.mean(trough_values)
        return avg_support
    
    def _find_resistance_points(self, data: pd.DataFrame) -> List[Tuple[int, float]]:
        """Find descending resistance points."""
        highs = data['High'].values
        window = 30
        recent_highs = highs[-window:]
        peaks, peak_values = self._find_peaks(recent_highs, distance=3)
        if len(peaks) < 3:
            return []
        
        # Find descending sequence
        resistance_points = []
        for i, (peak_idx, value) in enumerate(zip(peaks, peak_values)):
            if i == 0 or value < resistance_points[-1][1]:
                abs_idx = len(highs) - window + peak_idx
                resistance_points.append((abs_idx, value))
        
        return resistance_points[:3]  # Return first 3 points
    
    def _find_descending_resistance(self, highs: np.ndarray):
        recent_highs = highs[-30:]
        peaks, peak_values = self._find_peaks(recent_highs, distance=3)
        if len(peaks) < self.min_touches:
            return []
        # Check if peaks are descending
        resistance_points = []
        for i in range(len(peaks)):
            group = [peaks[i]]
            for j in range(i+1, len(peaks)):
                if abs(recent_highs[peaks[i]] - recent_highs[peaks[j]]) / recent_highs[peaks[i]] < self.resistance_tolerance:
                    group.append(peaks[j])
            if len(group) >= self.min_touches:
                resistance = np.mean([recent_highs[p] for p in group])
                resistance_points = [(p, recent_highs[p]) for p in group]
                return resistance_points
        return []
    
    def _check_convergence(self, support: float, resistance_points: List[Tuple[int, float]]) -> bool:
        """Check if the pattern is converging."""
        if len(resistance_points) < 2:
            return False
        
        # Check if resistance line is approaching support
        first_resistance = resistance_points[0][1]
        last_resistance = resistance_points[-1][1]
        
        # Resistance should be falling but not too close to support
        if last_resistance >= first_resistance:
            return False
        
        # Check if pattern is converging (resistance approaching support)
        convergence_ratio = (last_resistance - support) / (first_resistance - support)
        return 0.1 < convergence_ratio < 0.8
    
    def _get_plot_points(self, support: float, resistance_points: List[Tuple[int, float]], data_length: int) -> List[Tuple[int, float]]:
        """Get points for plotting the pattern."""
        points = []
        
        # Add support line points
        start_idx = max(0, data_length - 30)
        end_idx = data_length - 1
        points.append((start_idx, support))
        points.append((end_idx, support))
        
        # Add resistance line points
        for idx, price in resistance_points:
            points.append((idx, price))
        
        return points

    def plot_pattern(self, data: pd.DataFrame, save_path: Optional[str] = None):
        """
        Plot the descending triangle pattern with support and resistance lines.
        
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
        
        # Extract support and resistance points
        support_points = []
        resistance_points = []
        
        for i, (idx, price) in enumerate(self.matched_points):
            if idx < len(data):
                if i < 2:  # First two points are support line
                    support_points.append((data.index[idx], price))
                else:  # Remaining points are resistance line
                    resistance_points.append((data.index[idx], price))
        
        # Draw horizontal support line
        if len(support_points) >= 2:
            support_x = [point[0] for point in support_points]
            support_y = [point[1] for point in support_points]
            plt.plot(support_x, support_y, color='green', linestyle='-', linewidth=3, 
                   label='Support Line', alpha=0.8)
        
        # Draw descending resistance line
        if len(resistance_points) >= 2:
            resistance_x = [point[0] for point in resistance_points]
            resistance_y = [point[1] for point in resistance_points]
            plt.plot(resistance_x, resistance_y, color='red', linestyle='-', linewidth=3, 
                   label='Resistance Line', alpha=0.8)
        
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
    
    def get_pattern_info(self) -> dict:
        """
        Get detailed information about the detected pattern.
        
        Returns:
            dict: Pattern information including support, resistance, and signals
        """
        if not self.matched_points:
            return {}
        
        info = {
            'pattern_type': 'Descending Triangle',
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'signal': 'Bearish',
            'description': 'Continuation pattern - consider selling on breakdown',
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

    def _get_confirmation_weights(self) -> Dict[str, float]:
        """Get confirmation weights for Triangle patterns."""
        return {
            'volume_decline': 0.15,     # Volume decline during pattern
            'volume_spike': 0.25,        # Volume spike on breakout is crucial
            'macd_confirmation': 0.15,   # MACD confirmation
            'volatility_squeeze': 0.15,  # Bollinger squeeze is important
            'trend_context': 0.15,       # Should match pattern direction
            'dma_break': 0.10,           # DMA break
            'rsi_divergence': 0.05,      # RSI divergence
            'rsi_breakout': 0.05,        # RSI breakout
            'adx_trend_strength': 0.20   # ADX trend strength
        } 

    def _get_min_confirmations(self) -> int:
        """Get minimum confirmations for Triangle patterns."""
        return 3  # Require at least 3 confirmations
    
    def _get_critical_confirmations(self) -> List[str]:
        """Get critical confirmations for Triangle patterns."""
        return ['volume_spike', 'volatility_squeeze']  # These are critical 