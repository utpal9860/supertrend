"""
Chart Pattern Scanner - Pattern Detection Module

This module contains various chart pattern detection classes that inherit from BasePattern.
Each pattern implements its own matching logic for technical analysis.
"""

from .base_pattern import BasePattern
from .double_top import DoubleTopPattern
from .double_bottom import DoubleBottomPattern
from .head_and_shoulders import HeadAndShouldersPattern
from .triangle_patterns import AscendingTrianglePattern, DescendingTrianglePattern
from .cup_and_handle import CupAndHandlePattern

__all__ = [
    'BasePattern',
    'DoubleTopPattern', 
    'DoubleBottomPattern',
    'HeadAndShouldersPattern',
    'AscendingTrianglePattern',
    'DescendingTrianglePattern'
] 