import pandas as pd
import numpy as np
from typing import Tuple, List, Optional, Dict
from .base_pattern import BasePattern, TradeSignal, SignalType
import matplotlib.pyplot as plt

class DescendingTriangleBreakoutPattern(BasePattern):
    """
    Detects Descending Triangle breakout patterns in price data with trading strategies and advanced plotting.
    """
    def __init__(self):
        super().__init__(
            name="Descending Triangle Breakout",
            description="Bearish pattern with descending resistance, flat support, and breakout below support."
        )
        self.min_touches = 4
        self.tolerance = 0.02
        self.resistance_tolerance = 0.01
        self.support_tolerance = 0.01

    def match(self, data: pd.DataFrame) -> bool:
        if len(data) < 30:
            return False
        self._initialize_confirmation_engine(data)
        highs = data['High'].values
        lows = data['Low'].values
        # Find support (flat line)
        support_level = self._find_support_level(data)
        if support_level is None:
            return False
        # Find resistance (descending line)
        resistance_points = self._find_resistance_points(data)
        if len(resistance_points) < 3:
            return False
        trendline_slope, trendline_intercept = self._fit_trendline(resistance_points)
        if trendline_slope >= 0:
            return False
        # Require multiple touches
        touches = self._count_touches(data, support_level, trendline_slope, trendline_intercept)
        if touches < self.min_touches:
            return False
        # Find breakout
        breakout_idx = self._find_breakout(data, support_level, 'below')
        if breakout_idx is None:
            return False
        # Confirmations
        self.confirmations = self.confirmation_engine.triangle_confirmations(
            resistance_points[0][0], breakout_idx, breakout_idx, 'descending')
        self.confidence = self._calculate_confirmation_score(self.confirmations)
        # Store matched points for plotting
        self.matched_points = [
            (resistance_points[0][0], resistance_points[0][1]),
            (resistance_points[-1][0], resistance_points[-1][1]),
            (breakout_idx, data['Close'].iloc[breakout_idx]),
            (len(data)-1, support_level)
        ]
        self._set_formation_dates(data, resistance_points[0][0], breakout_idx)
        self._set_pattern_dates(data)
        if self.confidence > 0.6:
            self.trade_signal = self.generate_trade_signal(data)
        return self.confidence > 0.6

    def generate_trade_signal(self, data: pd.DataFrame) -> Optional[TradeSignal]:
        if not self.matched_points:
            return None
        support_level = self._find_support_level(data)
        resistance_points = self._find_resistance_points(data)
        if support_level is None or len(resistance_points) < 2:
            return None
        current_price = data['Close'].iloc[-1]
        entry_price = support_level
        recent_resistance = resistance_points[-1][1]
        stop_loss = recent_resistance * 1.02
        risk = stop_loss - entry_price
        pattern_height = recent_resistance - support_level
        target1 = entry_price - pattern_height
        target2 = entry_price - (pattern_height * 1.5)
        target3 = entry_price - (pattern_height * 2)
        support_level_extended = data['Low'].tail(50).min()
        if support_level_extended < target1:
            target4 = support_level_extended
        else:
            target4 = target3 * 0.8
        targets = [target1, target2, target3, target4]
        risk_reward_ratio = self._calculate_risk_reward_ratio(entry_price, stop_loss, targets)
        if current_price > entry_price * 1.05:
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

    def _find_support_level(self, data: pd.DataFrame) -> Optional[float]:
        lows = data['Low'].values
        window = 30
        recent_lows = lows[-window:]
        troughs, _ = self._find_troughs(recent_lows, distance=3)
        if len(troughs) < 2:
            return None
        trough_values = [recent_lows[t] for t in troughs]
        avg_support = np.mean(trough_values)
        return avg_support

    def _find_resistance_points(self, data: pd.DataFrame) -> List[Tuple[int, float]]:
        highs = data['High'].values
        window = 30
        recent_highs = highs[-window:]
        peaks, peak_values = self._find_peaks(recent_highs, distance=3)
        if len(peaks) < 3:
            return []
        resistance_points = []
        for i, (peak_idx, value) in enumerate(zip(peaks, peak_values)):
            if i == 0 or value < resistance_points[-1][1]:
                abs_idx = len(highs) - window + peak_idx
                resistance_points.append((abs_idx, value))
        return resistance_points[:3]

    def plot_pattern(self, data: pd.DataFrame, save_path: Optional[str] = None):
        if not self.matched_points:
            print(f"No pattern points to plot for {self.name}")
            return
        plt.figure(figsize=(15, 10))
        plt.plot(data.index, data['Close'], label='Close Price', color='blue', alpha=0.7, linewidth=1.5)
        # Plot resistance trendline
        res_x = [data.index[self.matched_points[0][0]], data.index[self.matched_points[1][0]]]
        res_y = [self.matched_points[0][1], self.matched_points[1][1]]
        plt.plot(res_x, res_y, color='red', linestyle='-', linewidth=2, label='Descending Resistance')
        # Plot support line
        sup_x = [data.index[self.matched_points[0][0]], data.index[self.matched_points[3][0]]]
        sup_y = [self.matched_points[0][1], self.matched_points[3][1]]
        plt.plot(sup_x, [self.matched_points[3][1], self.matched_points[3][1]], color='green', linestyle='-', linewidth=2, label='Support Line')
        # Plot breakout arrow
        breakout_idx, breakout_price = self.matched_points[2]
        plt.scatter(data.index[breakout_idx], breakout_price, color='orange', s=180, zorder=5, label='Breakout')
        plt.annotate('Breakout', (data.index[breakout_idx], breakout_price), xytext=(0, 30), textcoords='offset points',
                     arrowprops=dict(facecolor='orange', shrink=0.05), fontsize=12, ha='center')
        # Plot entry/stop/targets if signal exists
        if self.trade_signal:
            self._plot_trading_levels(data)
            # Entry arrow
            plt.annotate('Entry', (data.index[breakout_idx], self.trade_signal.entry_price), xytext=(0, -40), textcoords='offset points',
                         arrowprops=dict(facecolor='blue', shrink=0.05), fontsize=12, ha='center', color='blue')
            # Stop loss arrow
            plt.annotate('Stop', (data.index[breakout_idx], self.trade_signal.stop_loss), xytext=(60, 0), textcoords='offset points',
                         arrowprops=dict(facecolor='red', shrink=0.05), fontsize=12, ha='left', color='red')
        # Highlight formation period
        if self.formation_start_date and self.formation_end_date:
            plt.axvspan(self.formation_start_date, self.formation_end_date, alpha=0.2, color='gray', label='Pattern Formation Period')
        plt.title(f"{self.name} Pattern Detection - Formation: {self.formation_start_date} to {self.formation_end_date}")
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