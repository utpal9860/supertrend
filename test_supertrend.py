import pytest
import pandas as pd
import numpy as np
from supertrend import (
    calculate_true_range, 
    calculate_atr, 
    calculate_supertrend, 
    get_supertrend_signal,
    validate_supertrend_parameters
)


class TestTrueRange:
    """Test True Range calculations."""
    
    def test_basic_true_range(self):
        """Test basic True Range calculation."""
        data = pd.DataFrame({
            'High': [100, 105, 98, 102],
            'Low': [95, 100, 92, 98],
            'Close': [98, 103, 95, 100]
        })
        
        tr = calculate_true_range(data)
        
        # First value should be High - Low since no previous close
        assert tr.iloc[0] == 5.0  # 100 - 95
        
        # Second value should be max of (High-Low, High-PrevClose, Low-PrevClose)
        # tr1 = 105 - 100 = 5, tr2 = |105 - 98| = 7, tr3 = |100 - 98| = 2
        # max(5, 7, 2) = 7
        assert tr.iloc[1] == 7.0  # max(5, 7, 2) = 7
        
        assert len(tr) == 4
    
    def test_gap_up_true_range(self):
        """Test True Range with gap up scenario."""
        data = pd.DataFrame({
            'High': [100, 110, 105],
            'Low': [95, 105, 100],
            'Close': [98, 108, 102]
        })
        
        tr = calculate_true_range(data)
        
        # Second value should include gap up
        # tr1 = 110 - 105 = 5, tr2 = |110 - 98| = 12, tr3 = |105 - 98| = 7
        # max(5, 12, 7) = 12
        assert tr.iloc[1] == 12.0  # max(5, 12, 7) = 12
    
    def test_gap_down_true_range(self):
        """Test True Range with gap down scenario."""
        data = pd.DataFrame({
            'High': [100, 95, 98],
            'Low': [95, 90, 93],
            'Close': [98, 92, 95]
        })
        
        tr = calculate_true_range(data)
        
        # Second value should include gap down
        assert tr.iloc[1] == 8.0  # max(5, 3, 8) = 8


class TestATR:
    """Test Average True Range calculations."""
    
    def test_atr_calculation(self):
        """Test ATR calculation with known values."""
        data = pd.DataFrame({
            'High': [100, 105, 98, 102, 107, 103, 108],
            'Low': [95, 100, 92, 98, 102, 98, 103],
            'Close': [98, 103, 95, 100, 105, 100, 105]
        })
        
        atr = calculate_atr(data, period=3)
        
        # ATR should be positive
        assert all(atr > 0)
        
        # ATR should be less than or equal to max True Range
        tr = calculate_true_range(data)
        assert all(atr <= tr.max())
        
        # ATR should be smoother than True Range
        assert atr.std() < tr.std()
    
    def test_atr_period_effect(self):
        """Test that different ATR periods produce different results."""
        data = pd.DataFrame({
            'High': [100, 105, 98, 102, 107, 103, 108, 104, 109, 105],
            'Low': [95, 100, 92, 98, 102, 98, 103, 99, 104, 100],
            'Close': [98, 103, 95, 100, 105, 100, 105, 101, 106, 102]
        })
        
        atr_short = calculate_atr(data, period=3)
        atr_long = calculate_atr(data, period=7)
        
        # Longer period should be smoother
        assert atr_long.std() < atr_short.std()


class TestSupertrend:
    """Test Supertrend indicator calculations."""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample OHLC data for testing."""
        return pd.DataFrame({
            'Open': [100, 101, 99, 102, 103, 101, 104, 105, 103, 106],
            'High': [102, 103, 101, 104, 105, 103, 106, 107, 105, 108],
            'Low': [98, 99, 97, 100, 101, 99, 102, 103, 101, 104],
            'Close': [101, 99, 102, 103, 101, 104, 105, 103, 106, 107]
        })
    
    def test_supertrend_columns(self, sample_data):
        """Test that Supertrend adds all required columns."""
        result = calculate_supertrend(sample_data)
        
        required_columns = ['TR', 'ATR', 'upper_basic', 'lower_basic', 
                          'upper_band', 'lower_band', 'in_uptrend']
        
        for col in required_columns:
            assert col in result.columns
    
    def test_supertrend_basic_bands(self, sample_data):
        """Test basic band calculations."""
        result = calculate_supertrend(sample_data, factor=2.0, atr_period=3)
        
        # Basic bands should be calculated correctly
        hl2 = (sample_data['High'] + sample_data['Low']) / 2
        expected_upper = hl2 + 2.0 * result['ATR']
        expected_lower = hl2 - 2.0 * result['ATR']
        
        pd.testing.assert_series_equal(result['upper_basic'], expected_upper, check_names=False)
        pd.testing.assert_series_equal(result['lower_basic'], expected_lower, check_names=False)
    
    def test_supertrend_final_bands(self, sample_data):
        """Test final band calculations."""
        result = calculate_supertrend(sample_data, factor=2.0, atr_period=3)
        
        # Final bands should be continuous (no gaps)
        upper_diff = result['upper_band'].diff()
        lower_diff = result['lower_band'].diff()
        
        # Bands should only change when conditions are met
        assert not upper_diff.isna().all()
        assert not lower_diff.isna().all()
    
    def test_supertrend_trend_direction(self, sample_data):
        """Test trend direction calculation."""
        result = calculate_supertrend(sample_data, factor=2.0, atr_period=3)
        
        # Trend should be boolean
        assert result['in_uptrend'].dtype == bool
        
        # All values should be either True or False
        assert all(result['in_uptrend'].isin([True, False]))
    
    def test_supertrend_parameters(self):
        """Test Supertrend with different parameters."""
        data = pd.DataFrame({
            'High': [100, 105, 98, 102, 107],
            'Low': [95, 100, 92, 98, 102],
            'Close': [98, 103, 95, 100, 105]
        })
        
        # Test with different factors
        result1 = calculate_supertrend(data, factor=2.0, atr_period=3)
        result2 = calculate_supertrend(data, factor=3.0, atr_period=3)
        
        # Higher factor should result in wider bands
        assert result2['upper_basic'].mean() > result1['upper_basic'].mean()
        assert result2['lower_basic'].mean() < result1['lower_basic'].mean()


class TestSupertrendSignal:
    """Test Supertrend signal generation."""
    
    def test_buy_signal(self):
        """Test BUY signal generation."""
        data = pd.DataFrame({
            'in_uptrend': [False, False, True]  # Trend changes from False to True
        })
        
        signal = get_supertrend_signal(data)
        assert signal == 'BUY'
    
    def test_sell_signal(self):
        """Test SELL signal generation."""
        data = pd.DataFrame({
            'in_uptrend': [True, True, False]  # Trend changes from True to False
        })
        
        signal = get_supertrend_signal(data)
        assert signal == 'SELL'
    
    def test_no_signal_uptrend_continues(self):
        """Test no signal when uptrend continues."""
        data = pd.DataFrame({
            'in_uptrend': [True, True, True]  # Uptrend continues
        })
        
        signal = get_supertrend_signal(data)
        assert signal == 'NONE'
    
    def test_no_signal_downtrend_continues(self):
        """Test no signal when downtrend continues."""
        data = pd.DataFrame({
            'in_uptrend': [False, False, False]  # Downtrend continues
        })
        
        signal = get_supertrend_signal(data)
        assert signal == 'NONE'
    
    def test_insufficient_data(self):
        """Test signal generation with insufficient data."""
        data = pd.DataFrame({
            'in_uptrend': [True]  # Only one data point
        })
        
        signal = get_supertrend_signal(data)
        assert signal == 'NONE'
    
    def test_empty_data(self):
        """Test signal generation with empty data."""
        data = pd.DataFrame()
        
        signal = get_supertrend_signal(data)
        assert signal == 'NONE'


class TestParameterValidation:
    """Test parameter validation."""
    
    def test_valid_parameters(self):
        """Test valid parameter combinations."""
        is_valid, error_msg = validate_supertrend_parameters(3.0, 10)
        assert is_valid
        assert error_msg == ""
    
    def test_invalid_factor(self):
        """Test invalid factor values."""
        is_valid, error_msg = validate_supertrend_parameters(0.0, 10)
        assert not is_valid
        assert "positive" in error_msg
        
        is_valid, error_msg = validate_supertrend_parameters(-1.0, 10)
        assert not is_valid
        assert "positive" in error_msg
    
    def test_invalid_atr_period(self):
        """Test invalid ATR period values."""
        is_valid, error_msg = validate_supertrend_parameters(3.0, 0)
        assert not is_valid
        assert "positive" in error_msg
        
        is_valid, error_msg = validate_supertrend_parameters(3.0, -5)
        assert not is_valid
        assert "positive" in error_msg
    
    def test_atr_period_too_large(self):
        """Test ATR period that's too large."""
        is_valid, error_msg = validate_supertrend_parameters(3.0, 101)
        assert not is_valid
        assert "exceed" in error_msg


class TestIntegration:
    """Integration tests for complete Supertrend workflow."""
    
    def test_complete_workflow(self):
        """Test complete Supertrend calculation and signal generation."""
        # Create realistic sample data
        data = pd.DataFrame({
            'Open': [100, 101, 99, 102, 103, 101, 104, 105, 103, 106, 107, 105, 108],
            'High': [102, 103, 101, 104, 105, 103, 106, 107, 105, 108, 109, 107, 110],
            'Low': [98, 99, 97, 100, 101, 99, 102, 103, 101, 104, 105, 103, 106],
            'Close': [101, 99, 102, 103, 101, 104, 105, 103, 106, 107, 105, 108, 109]
        })
        
        # Calculate Supertrend
        result = calculate_supertrend(data, factor=3.0, atr_period=5)
        
        # Verify all required columns exist
        required_columns = ['TR', 'ATR', 'upper_basic', 'lower_basic', 
                          'upper_band', 'lower_band', 'in_uptrend']
        for col in required_columns:
            assert col in result.columns
        
        # Verify data integrity
        assert len(result) == len(data)
        assert not result['ATR'].isna().all()
        assert not result['in_uptrend'].isna().all()
        
        # Generate signal
        signal = get_supertrend_signal(result)
        assert signal in ['BUY', 'SELL', 'NONE']
    
    def test_edge_cases(self):
        """Test edge cases and boundary conditions."""
        # Test with minimal data
        minimal_data = pd.DataFrame({
            'Open': [100, 101],
            'High': [102, 103],
            'Low': [98, 99],
            'Close': [101, 102]
        })
        
        result = calculate_supertrend(minimal_data, factor=3.0, atr_period=2)
        assert len(result) == 2
        
        # Test with constant prices
        constant_data = pd.DataFrame({
            'Open': [100] * 10,
            'High': [100] * 10,
            'Low': [100] * 10,
            'Close': [100] * 10
        })
        
        result = calculate_supertrend(constant_data, factor=3.0, atr_period=5)
        assert len(result) == 10
        assert all(result['TR'] == 0)  # True Range should be 0 for constant prices


if __name__ == "__main__":
    pytest.main([__file__]) 