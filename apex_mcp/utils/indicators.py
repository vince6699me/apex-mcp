"""
Technical indicators utility functions
"""

import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class EMAResult:
    """EMA calculation result"""
    ema: float
    previous_ema: Optional[float] = None
    trend: str = "neutral"  # "bullish", "bearish", "neutral"


@dataclass
class RSIResult:
    """RSI calculation result"""
    rsi: float
    signal: str  # "overbought", "oversold", "neutral"
    previous_rsi: Optional[float] = None


@dataclass
class MACDResult:
    """MACD calculation result"""
    macd: float
    signal: float
    histogram: float
    trend: str  # "bullish", "bearish", "neutral"


@dataclass
class BollingerBandsResult:
    """Bollinger Bands calculation result"""
    upper: float
    middle: float
    lower: float
    position: float  # 0-1, position within bands
    bandwidth: float


@dataclass
class ATRResult:
    """Average True Range result"""
    atr: float
    true_range: float
    atr_percent: float


def calculate_ema(prices: List[float], period: int) -> EMAResult:
    """Calculate Exponential Moving Average"""
    if len(prices) < period:
        return EMAResult(ema=prices[-1] if prices else 0)
    
    multiplier = 2 / (period + 1)
    ema = prices[0]
    
    for price in prices[1:]:
        ema = (price * multiplier) + (ema * (1 - multiplier))
    
    # Calculate trend
    ema_values = []
    ema_val = prices[0]
    for price in prices:
        ema_val = (price * multiplier) + (ema_val * (1 - multiplier))
        ema_values.append(ema_val)
    
    trend = "neutral"
    if len(ema_values) >= 2:
        if ema_values[-1] > ema_values[-2] > ema_values[-3]:
            trend = "bullish"
        elif ema_values[-1] < ema_values[-2] < ema_values[-3]:
            trend = "bearish"
    
    return EMAResult(ema=ema, trend=trend)


def calculate_sma(prices: List[float], period: int) -> float:
    """Calculate Simple Moving Average"""
    if len(prices) < period:
        return prices[-1] if prices else 0
    return sum(prices[-period:]) / period


def calculate_rsi(prices: List[float], period: int = 14) -> RSIResult:
    """Calculate Relative Strength Index"""
    if len(prices) < period + 1:
        return RSIResult(rsi=50, signal="neutral")
    
    # Calculate price changes
    changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    
    # Separate gains and losses
    gains = [max(0, change) for change in changes]
    losses = [max(0, -change) for change in changes]
    
    # Calculate average gain and loss
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    # Calculate RS and RSI
    if avg_loss == 0:
        rsi = 100
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
    
    # Determine signal
    signal = "neutral"
    if rsi >= 70:
        signal = "overbought"
    elif rsi <= 30:
        signal = "oversold"
    
    return RSIResult(rsi=rsi, signal=signal)


def calculate_macd(
    prices: List[float],
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9
) -> MACDResult:
    """Calculate MACD (Moving Average Convergence Divergence)"""
    if len(prices) < slow_period + signal_period:
        return MACDResult(macd=0, signal=0, histogram=0, trend="neutral")
    
    # Calculate EMAs
    fast_ema = calculate_ema(prices, fast_period).ema
    slow_ema = calculate_ema(prices, slow_period).ema
    
    macd_line = fast_ema - slow_ema
    
    # Calculate signal line (EMA of MACD line)
    macd_values = []
    multiplier = 2 / (signal_period + 1)
    signal_val = macd_line
    for _ in range(signal_period):
        signal_val = (macd_line * multiplier) + (signal_val * (1 - multiplier))
        macd_values.append(signal_val)
    
    signal_line = signal_val
    histogram = macd_line - signal_line
    
    # Determine trend
    trend = "neutral"
    if macd_line > signal_line and histogram[-1] if isinstance(histogram, list) else histogram > 0:
        trend = "bullish"
    elif macd_line < signal_line and histogram[-1] if isinstance(histogram, list) else histogram < 0:
        trend = "bearish"
    
    return MACDResult(macd=macd_line, signal=signal_line, histogram=histogram, trend=trend)


def calculate_bollinger_bands(
    prices: List[float],
    period: int = 20,
    std_dev: float = 2.0
) -> BollingerBandsResult:
    """Calculate Bollinger Bands"""
    if len(prices) < period:
        middle = prices[-1] if prices else 0
        return BollingerBandsResult(
            upper=middle, middle=middle, lower=middle, position=0.5, bandwidth=0
        )
    
    middle = calculate_sma(prices, period)
    std = np.std(prices[-period:])
    
    upper = middle + (std * std_dev)
    lower = middle - (std * std_dev)
    
    # Calculate position within bands
    current_price = prices[-1]
    position = (current_price - lower) / (upper - lower) if upper != lower else 0.5
    
    # Bandwidth (volatility measure)
    bandwidth = (upper - lower) / middle if middle != 0 else 0
    
    return BollingerBandsResult(
        upper=upper, middle=middle, lower=lower, position=position, bandwidth=bandwidth
    )


def calculate_atr(candles: List[Dict[str, float]], period: int = 14) -> ATRResult:
    """Calculate Average True Range"""
    if len(candles) < 2:
        return ATRResult(atr=0, true_range=0, atr_percent=0)
    
    # Calculate True Range for each candle
    true_ranges = []
    for i, candle in enumerate(candles):
        high = candle["high"]
        low = candle["low"]
        
        if i > 0:
            prev_close = candles[i-1]["close"]
            tr = max(
                high - low,
                abs(high - prev_close),
                abs(low - prev_close)
            )
        else:
            tr = high - low
        
        true_ranges.append(tr)
    
    # Calculate ATR
    atr = sum(true_ranges[-period:]) / period if len(true_ranges) >= period else sum(true_ranges) / len(true_ranges)
    
    # ATR as percentage of current price
    current_price = candles[-1]["close"]
    atr_percent = (atr / current_price * 100) if current_price != 0 else 0
    
    return ATRResult(
        atr=atr,
        true_range=true_ranges[-1] if true_ranges else 0,
        atr_percent=atr_percent
    )


def calculate_support_resistance(
    prices: List[float],
    window: int = 5,
    threshold: float = 0.02
) -> Dict[str, List[float]]:
    """Calculate support and resistance levels"""
    if len(prices) < window * 2:
        return {"support": [], "resistance": []}
    
    # Find local minima and maxima
    support_levels = []
    resistance_levels = []
    
    for i in range(window, len(prices) - window):
        window_prices = prices[i-window:i+window+1]
        
        # Check for local minimum (support)
        if prices[i] == min(window_prices):
            # Verify it's not a spike
            if prices[i] <= min(window_prices) * (1 + threshold):
                support_levels.append(prices[i])
        
        # Check for local maximum (resistance)
        if prices[i] == max(window_prices):
            # Verify it's not a spike
            if prices[i] >= max(window_prices) * (1 - threshold):
                resistance_levels.append(prices[i])
    
    # Remove duplicates and sort
    support_levels = sorted(set(support_levels))
    resistance_levels = sorted(set(resistance_levels), reverse=True)
    
    return {
        "support": support_levels[:10],  # Top 10 support levels
        "resistance": resistance_levels[:10]  # Top 10 resistance levels
    }


def calculate_momentum(prices: List[float], period: int = 10) -> float:
    """Calculate price momentum"""
    if len(prices) < period:
        return 0
    return prices[-1] - prices[-period]


def calculate_rate_of_change(prices: List[float], period: int = 10) -> float:
    """Calculate Rate of Change"""
    if len(prices) < period or prices[-period] == 0:
        return 0
    return ((prices[-1] - prices[-period]) / prices[-period]) * 100


def calculate_volatility(prices: List[float], period: int = 20) -> float:
    """Calculate historical volatility (standard deviation of returns)"""
    if len(prices) < period:
        return 0
    
    returns = [(prices[i] - prices[i-1]) / prices[i-1] for i in range(1, len(prices))]
    returns = returns[-period:]
    
    if len(returns) < 2:
        return 0
    
    return np.std(returns) * np.sqrt(252) * 100  # Annualized volatility


def calculate_correlation(series1: List[float], series2: List[float]) -> float:
    """Calculate correlation between two series"""
    if len(series1) != len(series2) or len(series1) < 2:
        return 0
    
    n = len(series1)
    mean1 = sum(series1) / n
    mean2 = sum(series2) / n
    
    covariance = sum((x - mean1) * (y - mean2) for x, y in zip(series1, series2)) / n
    std1 = np.std(series1)
    std2 = np.std(series2)
    
    if std1 == 0 or std2 == 0:
        return 0
    
    return covariance / (std1 * std2)
