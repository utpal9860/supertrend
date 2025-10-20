"""
Cup and Handle Pattern Detection

This module implements the Cup and Handle pattern detection algorithm.
A cup and handle is a bullish continuation pattern with a rounded bottom (cup)
followed by a short pullback (handle) and a breakout.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List, Optional, Dict
from .base_pattern import BasePattern, TradeSignal, SignalType

class CupAndHandlePattern(BasePattern):
    """
    Detects Cup and Handle patterns in price data with trading strategies.
    
    Pattern Structure:
    - Cup: Rounded bottom, two rims at similar price, bottom at least 10% below rims
    - Handle: Short pullback after right rim, not below cup midpoint, breakout above right rim
    
    Trading Strategy:
    - Entry: Breakout above right rim
    - Stop Loss: Below handle low
    - Targets: Cup depth projected upward from breakout (1x, 1.5x, 2x)
    """
    def __init__(self):
        super().__init__(
            name="Cup and Handle",
            description="Bullish continuation pattern with a rounded bottom and handle"
        )
        self.min_cup_width = 15   # Minimum bars for cup
        self.max_cup_width = 60   # Maximum bars for cup
        self.min_cup_depth = 0.10 # 10% depth
        self.rim_tolerance = 0.05 # 5% for rim similarity
        self.max_handle_width = 0.33 # Handle < 1/3 cup width
        self.handle_depth_limit = 0.5 # Handle should not drop below cup midpoint
    
    def match(self, data: pd.DataFrame) -> bool:
        if len(data) < self.min_cup_width * 2:
            return False
        
        # Initialize confirmation engine
        self._initialize_confirmation_engine(data)
        
        closes = data['Close'].values
        n = len(closes)
        found = False
        for cup_start in range(0, n - self.min_cup_width * 2):
            for cup_end in range(cup_start + self.min_cup_width, min(cup_start + self.max_cup_width, n - self.min_cup_width)):
                left_rim = closes[cup_start]
                right_rim = closes[cup_end]
                # Rims must be similar
                if not self._is_similar_price(left_rim, right_rim, self.rim_tolerance):
                    continue
                cup_bottom_idx = cup_start + np.argmin(closes[cup_start:cup_end+1])
                cup_bottom = closes[cup_bottom_idx]
                # Cup must be deep enough
                rim_avg = (left_rim + right_rim) / 2
                cup_depth = (rim_avg - cup_bottom) / rim_avg
                if cup_depth < self.min_cup_depth:
                    continue
                # Handle: after right rim, short pullback
                handle_start = cup_end + 1
                max_handle_len = int((cup_end - cup_start) * self.max_handle_width)
                handle_end = min(handle_start + max_handle_len, n - 1)
                if handle_end <= handle_start:
                    continue
                handle_min_idx = handle_start + np.argmin(closes[handle_start:handle_end+1])
                handle_min = closes[handle_min_idx]
                # Handle must not drop below cup midpoint
                cup_mid = (rim_avg + cup_bottom) / 2
                if handle_min < cup_mid:
                    continue
                # Breakout: price closes above right rim after handle
                breakout_idx = None
                for i in range(handle_end+1, min(handle_end+10, n)):
                    if closes[i] > right_rim:
                        breakout_idx = i
                        break
                if breakout_idx is None:
                    continue
                
                # Run confirmations
                self.confirmations = self.confirmation_engine.cup_handle_confirmations(
                    cup_start, cup_end, handle_end, breakout_idx
                )
                
                # Calculate base confidence from pattern quality
                base_confidence = self._calculate_confidence(cup_depth, handle_min, rim_avg, cup_bottom)
                
                # Calculate final confidence with confirmations
                self.confidence = self._calculate_confirmation_score(self.confirmations)
                
                # Pattern found
                self.matched_points = [
                    (cup_start, left_rim),
                    (cup_bottom_idx, cup_bottom),
                    (cup_end, right_rim),
                    (handle_min_idx, handle_min),
                    (breakout_idx, closes[breakout_idx])
                ]
                self._set_formation_dates(data, cup_start, breakout_idx)
                self._set_pattern_dates(data)
                found = True
                break
            if found:
                break
        if found and self.confidence > 0.6:
            self.trade_signal = self.generate_trade_signal(data)
        return found and self.confidence > 0.6
    
    def _calculate_confidence(self, cup_depth, handle_min, rim_avg, cup_bottom):
        conf = 0.5
        if cup_depth > 0.15:
            conf += 0.2
        elif cup_depth > 0.10:
            conf += 0.1
        # Handle not too deep
        if handle_min > (rim_avg + cup_bottom) / 1.5:
            conf += 0.1
        return min(conf, 1.0)
    
    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        if not self.matched_points or len(self.matched_points) < 5:
            return None
        cup_start_idx, left_rim = self.matched_points[0]
        cup_bottom_idx, cup_bottom = self.matched_points[1]
        cup_end_idx, right_rim = self.matched_points[2]
        handle_min_idx, handle_min = self.matched_points[3]
        breakout_idx, breakout_price = self.matched_points[4]
        # Entry: Breakout price
        entry_price = breakout_price
        # Stop Loss: Below handle low
        stop_loss = handle_min * 0.98
        # Target: Cup depth projected upward
        cup_depth = ((left_rim + right_rim) / 2) - cup_bottom
        target1 = entry_price + cup_depth
        target2 = entry_price + cup_depth * 1.5
        target3 = entry_price + cup_depth * 2
        targets = [target1, target2, target3]
        risk_reward_ratio = self._calculate_risk_reward_ratio(entry_price, stop_loss, targets)
        return TradeSignal(
            signal_type=SignalType.BUY,
            entry_price=entry_price,
            stop_loss=stop_loss,
            targets=targets,
            confidence=self.confidence,
            risk_reward_ratio=risk_reward_ratio,
            pattern_name=self.name,
            entry_reason="Breakout above right rim after handle",
            stop_loss_reason="Below handle low with 2% buffer",
            target_reasons=[
                "Cup depth projection",
                "1.5x cup depth projection",
                "2x cup depth projection"
            ]
        )
    
    def get_pattern_info(self) -> dict:
        if not self.matched_points:
            return {}
        cup_start_idx, left_rim = self.matched_points[0]
        cup_bottom_idx, cup_bottom = self.matched_points[1]
        cup_end_idx, right_rim = self.matched_points[2]
        handle_min_idx, handle_min = self.matched_points[3]
        breakout_idx, breakout_price = self.matched_points[4]
        info = {
            'pattern_type': 'Cup and Handle',
            'confidence': self.confidence,
            'formation_start': self.formation_start_date,
            'formation_end': self.formation_end_date,
            'left_rim': {'index': cup_start_idx, 'price': left_rim},
            'cup_bottom': {'index': cup_bottom_idx, 'price': cup_bottom},
            'right_rim': {'index': cup_end_idx, 'price': right_rim},
            'handle_low': {'index': handle_min_idx, 'price': handle_min},
            'breakout': {'index': breakout_idx, 'price': breakout_price},
            'signal': 'Bullish',
            'description': 'Cup and handle breakout',
            'formation_period_days': (pd.to_datetime(self.formation_end_date) - pd.to_datetime(self.formation_start_date)).days if self.formation_start_date and self.formation_end_date else None
        }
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
        if not self.matched_points or len(self.matched_points) < 5:
            print(f"No pattern points to plot for {self.name}")
            return
        import matplotlib.pyplot as plt
        plt.figure(figsize=(15, 10))
        plt.plot(data.index, data['Close'], label='Close Price', color='blue', alpha=0.7, linewidth=1.5)
        # Plot pattern points
        colors = ['red', 'orange', 'red', 'green', 'purple']
        labels = ['Left Rim', 'Cup Bottom', 'Right Rim', 'Handle Low', 'Breakout']
        for i, ((idx, price), label) in enumerate(zip(self.matched_points, labels)):
            plt.scatter(data.index[idx], price, color=colors[i], s=150, zorder=5, label=label)
            plt.annotate(f'{label}\n{price:.2f}', (data.index[idx], price),
                         xytext=(10, 10), textcoords='offset points',
                         bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                         fontsize=8, ha='left', va='bottom')
        # Draw cup and handle lines
        cup_start_idx, _ = self.matched_points[0]
        cup_end_idx, _ = self.matched_points[2]
        plt.plot(data.index[cup_start_idx:cup_end_idx+1], data['Close'][cup_start_idx:cup_end_idx+1], color='red', linestyle='--', linewidth=2, label='Cup')
        handle_start = cup_end_idx + 1
        handle_end = self.matched_points[4][0]
        if handle_end > handle_start:
            plt.plot(data.index[handle_start:handle_end+1], data['Close'][handle_start:handle_end+1], color='green', linestyle='--', linewidth=2, label='Handle')
        # Plot trading levels if signal exists
        if self.trade_signal:
            self._plot_trading_levels(data)
        if self.formation_start_date and self.formation_end_date:
            plt.axvspan(self.formation_start_date, self.formation_end_date, alpha=0.2, color='gray', label='Pattern Formation Period')
        plt.title(f"{self.name} Pattern Detection - Formation Period: {self.formation_start_date} to {self.formation_end_date}")
        plt.xlabel('Date')
        plt.ylabel('Price (₹/$)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        info_text = f"Pattern: {self.name}\nConfidence: {self.confidence:.2f}\nFormation: {self.formation_start_date} to {self.formation_end_date}"
        if self.trade_signal:
            info_text += f"\nSignal: {self.trade_signal.signal_type.value}\nEntry: {self.trade_signal.entry_price:.2f}\nR:R Ratio: {self.trade_signal.risk_reward_ratio:.2f}"
        plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        plt.close() 

    def _get_confirmation_weights(self) -> Dict[str, float]:
        """Get confirmation weights for Cup and Handle pattern."""
        return {
            'cup_volume_decline': 0.10,  # Volume decline during cup formation
            'volume_spike': 0.30,         # Volume spike on breakout is crucial
            'macd_confirmation': 0.20,    # MACD bullish crossover
            'rsi_breakout': 0.15,         # RSI breakout from downtrend
            'trend_context': 0.20,        # Strong prior uptrend required
            'dma_break': 0.05,            # DMA break
            'volatility_squeeze': 0.05,   # Volatility squeeze
            'adx_trend_strength': 0.20    # ADX trend strength
        }
    
    def _get_min_confirmations(self) -> int:
        """Get minimum confirmations for Cup and Handle pattern."""
        return 3  # Require at least 3 confirmations
    
    def _get_critical_confirmations(self) -> List[str]:
        """Get critical confirmations for Cup and Handle pattern."""
        return ['volume_spike', 'trend_context']  # These are critical 