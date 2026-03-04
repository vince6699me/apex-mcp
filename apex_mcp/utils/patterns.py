"""
Pattern recognition utilities
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class CandlePattern:
    """Detected candlestick pattern"""
    name: str
    bullish: bool
    confidence: int  # 0-100
    description: str


def identify_candlestick_pattern(
    open_price: float,
    high: float,
    low: float,
    close: float
) -> CandlePattern:
    """Identify candlestick pattern from OHLC data"""
    
    body = close - open_price
    body_size = abs(body)
    upper_wick = high - max(open_price, close)
    lower_wick = min(open_price, close) - low
    total_range = high - low
    
    # Avoid division by zero
    if total_range == 0:
        return CandlePattern(
            name="Doji",
            bullish=False,
            confidence=50,
            description="Incomplete candle data"
        )
    
    body_percent = body_size / total_range
    upper_wick_percent = upper_wick / total_range
    lower_wick_percent = lower_wick / total_range
    
    is_bullish = close > open_price
    
    # Doji - very small body
    if body_percent < 0.1:
        if upper_wick_percent > 0.6 and lower_wick_percent > 0.6:
            return CandlePattern(
                name="Doji Dragonfly",
                bullish=is_bullish,
                confidence=70,
                description="Long lower wick indicates buying pressure"
            )
        elif upper_wick_percent > 0.6:
            return CandlePattern(
                name="Doji Gravestone",
                bullish=False,
                confidence=70,
                description="Long upper wick indicates rejection of higher prices"
            )
        else:
            return CandlePattern(
                name="Doji",
                bullish=False,
                confidence=60,
                description="Indecision between buyers and sellers"
            )
    
    # Hammer / Inverted Hammer
    if is_bullish:
        if lower_wick_percent > 2 * body_percent and upper_wick_percent < body_percent:
            return CandlePattern(
                name="Hammer",
                bullish=True,
                confidence=75,
                description="Long lower wick with small body at top - reversal signal"
            )
        elif upper_wick_percent > 2 * body_percent and lower_wick_percent < body_percent:
            return CandlePattern(
                name="Inverted Hammer",
                bullish=True,
                confidence=65,
                description="Long upper wick - potential reversal if confirmed"
            )
    else:
        if lower_wick_percent > 2 * body_percent and upper_wick_percent < body_percent:
            return CandlePattern(
                name="Hanging Man",
                bullish=False,
                confidence=75,
                description="Long lower wick - potential reversal signal"
            )
        elif upper_wick_percent > 2 * body_percent and lower_wick_percent < body_percent:
            return CandlePattern(
                name="Shooting Star",
                bullish=False,
                confidence=70,
                description="Long upper wick - rejection of higher prices"
            )
    
    # Engulfing patterns
    return CandlePattern(
        name="None",
        bullish=False,
        confidence=0,
        description="No specific pattern detected"
    )


def detect_engulfing_pattern(
    prev_open: float,
    prev_close: float,
    curr_open: float,
    curr_close: float
) -> Optional[CandlePattern]:
    """Detect engulfing pattern between two candles"""
    
    prev_body = prev_close - prev_open
    curr_body = curr_close - curr_open
    
    if prev_body == 0 or curr_body == 0:
        return None
    
    prev_bullish = prev_body > 0
    curr_bullish = curr_body > 0
    
    # Check for engulfing
    prev_body_size = abs(prev_body)
    curr_body_size = abs(curr_body)
    
    if curr_body_size < prev_body_size:
        return None
    
    # Bullish engulfing
    if not prev_bullish and curr_bullish:
        if curr_open <= prev_close and curr_close >= prev_open:
            return CandlePattern(
                name="Bullish Engulfing",
                bullish=True,
                confidence=75,
                description="Current bullish candle engulfs previous bearish candle - strong reversal signal"
            )
    
    # Bearish engulfing
    if prev_bullish and not curr_bullish:
        if curr_open >= prev_close and curr_close <= prev_open:
            return CandlePattern(
                name="Bearish Engulfing",
                bullish=False,
                confidence=75,
                description="Current bearish candle engulfs previous bullish candle - strong reversal signal"
            )
    
    return None


def detect_pin_bar(open_price: float, high: float, low: float, close: float) -> Tuple[bool, str]:
    """Detect pin bar (pinocchio bar) pattern"""
    
    body = close - open_price
    body_size = abs(body)
    total_range = high - low
    
    if total_range == 0:
        return False, ""
    
    body_percent = body_size / total_range
    upper_wick = high - max(open_price, close)
    lower_wick = min(open_price, close) - low
    upper_wick_percent = upper_wick / total_range
    lower_wick_percent = lower_wick / total_range
    
    # Pin bar criteria: body < 30% of total range, wick > 60%
    is_bullish_pin = (
        body_percent < 0.3 and
        lower_wick_percent > 0.6 and
        close > open_price
    )
    
    is_bearish_pin = (
        body_percent < 0.3 and
        upper_wick_percent > 0.6 and
        close < open_price
    )
    
    if is_bullish_pin:
        return True, "bullish"
    elif is_bearish_pin:
        return True, "bearish"
    
    return False, ""


def detect_doji(open_price: float, high: float, low: float, close: float) -> bool:
    """Detect doji pattern"""
    
    body = close - open_price
    body_size = abs(body)
    total_range = high - low
    
    if total_range == 0:
        return False
    
    body_percent = body_size / total_range
    
    # Doji: body less than 10% of total range
    return body_percent < 0.1


def detect_morning_star(
    candle1: Dict[str, float],
    candle2: Dict[str, float],
    candle3: Dict[str, float]
) -> bool:
    """Detect morning star (bullish reversal) pattern"""
    
    # Candle 1: Bearish candle
    bearish1 = candle1["close"] < candle1["open"]
    body1 = candle1["close"] - candle1["open"]
    
    # Candle 2: Small body (doji or small candle)
    body2 = candle2["close"] - candle2["open"]
    body2_size = abs(body2)
    range2 = candle2["high"] - candle2["low"]
    small_body = range2 > 0 and body2_size / range2 < 0.3
    
    # Candle 3: Bullish candle that closes above midpoint of candle 1
    bullish3 = candle3["close"] > candle3["open"]
    midpoint1 = (candle1["open"] + candle1["close"]) / 2
    closes_above_mid = candle3["close"] > midpoint1
    
    return bearish1 and small_body and bullish3 and closes_above_mid


def detect_evening_star(
    candle1: Dict[str, float],
    candle2: Dict[str, float],
    candle3: Dict[str, float]
) -> bool:
    """Detect evening star (bearish reversal) pattern"""
    
    # Candle 1: Bullish candle
    bullish1 = candle1["close"] > candle1["open"]
    
    # Candle 2: Small body
    body2 = candle2["close"] - candle2["open"]
    body2_size = abs(body2)
    range2 = candle2["high"] - candle2["low"]
    small_body = range2 > 0 and body2_size / range2 < 0.3
    
    # Candle 3: Bearish candle that closes below midpoint of candle 1
    bearish3 = candle3["close"] < candle3["open"]
    midpoint1 = (candle1["open"] + candle1["close"]) / 2
    closes_below_mid = candle3["close"] < midpoint1
    
    return bullish1 and small_body and bearish3 and closes_below_mid


def detect_head_and_shoulders(
    shoulders: List[Dict[str, float]],
    head: Dict[str, float]
) -> Tuple[bool, str]:
    """Detect head and shoulders pattern"""
    
    if len(shoulders) < 2:
        return False, ""
    
    left_shoulder = shoulders[0]
    right_shoulder = shoulders[1]
    
    # Head should be higher than both shoulders
    head_higher = head["close"] > left_shoulder["close"] and head["close"] > right_shoulder["close"]
    
    # Shoulders should be roughly equal (within 3%)
    shoulders_equal = abs(left_shoulder["close"] - right_shoulder["close"]) / left_shoulder["close"] < 0.03
    
    # Neckline: Connect lows between shoulders
    left_neck = min(left_shoulder["low"], head["low"])
    right_neck = min(head["low"], right_shoulder["low"])
    
    if head_higher and shoulders_equal:
        return True, "head_and_shoulders"
    
    # Inverse head and shoulders
    head_lower = head["close"] < left_shoulder["close"] and head["close"] < right_shoulder["close"]
    
    if head_lower and shoulders_equal:
        return True, "inverse_head_and_shoulders"
    
    return False, ""


def detect_double_top_or_bottom(
    highs: List[float],
    lows: List[float]
) -> Tuple[bool, str, float]:
    """Detect double top or bottom pattern"""
    
    if len(highs) < 3 or len(lows) < 3:
        return False, "", 0
    
    # Find two significant highs
    top1 = max(highs[:-1])
    top2_index = highs[:-1].index(top1)
    top2 = max([h for i, h in enumerate(highs[:-1]) if i != top2_index])
    
    # Check if tops are roughly equal
    if len(highs) > 0:
        tolerance = highs[-1] * 0.03  # 3% tolerance
        if abs(top1 - top2) <= tolerance:
            return True, "double_top", max(top1, top2)
    
    # Find two significant lows
    bottom1 = min(lows[:-1])
    bottom2_index = lows[:-1].index(bottom1)
    bottom2 = min([l for i, l in enumerate(lows[:-1]) if i != bottom2_index])
    
    # Check if bottoms are roughly equal
    if len(lows) > 0:
        tolerance = lows[-1] * 0.03
        if abs(bottom1 - bottom2) <= tolerance:
            return True, "double_bottom", min(bottom1, bottom2)
    
    return False, "", 0
