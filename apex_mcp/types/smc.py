"""
SMC (Smart Money Concepts) types for Apex-MCP
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class OrderBlock(BaseModel):
    """Order Block - institutional trading footprint"""
    id: str
    symbol: str
    type: str  # "bullish" or "bearish"
    start_index: int
    end_index: int
    start_price: float
    end_price: float
    high: float
    low: float
    quality: str  # "high", "medium", "low"
    is_proximal: bool
    invalidation_price: float
    target_price: Optional[float] = None
    timestamp: int
    filled_percent: float = 0.0
    is_mitigated: bool = False


class FairValueGap(BaseModel):
    """Fair Value Gap - imbalance between buyers/sellers"""
    id: str
    symbol: str
    type: str  # "bullish" or "bearish"
    index: int
    high: float
    low: float
    size: float
    strength: str  # "strong", "medium", "weak"
    is_mitigated: bool = False
    filled_percent: float = 0.0
    is_favorable_entry: bool = False
    timestamp: int


class LiquidityZone(BaseModel):
    """Liquidity zone - areas of stop runs/liquidation grabs"""
    id: str
    symbol: str
    type: str  # "high", "low", "equal_high", "equal_low"
    price: float
    strength: str  # "strong", "medium", "weak"
    touch_count: int
    last_touch_time: int
    is_swept: bool = False
    grab_count: int = 0


class MarketStructure(BaseModel):
    """Market structure analysis"""
    symbol: str
    trend: str  # "bullish", "bearish", "ranging"
    current_swing: str  # "higher_high", "higher_low", "lower_high", "lower_low"
    structure_direction: str  # "bullish", "bearish", "neutral"
    last_swing_high: float
    last_swing_low: float
    current_price_position: str  # "premium", "discount", "equilibrium"
    bos: List[Dict[str, Any]] = []
    choch: List[Dict[str, Any]] = []
    mss: Optional[Dict[str, Any]] = None


class BreakOfStructure(BaseModel):
    """Break of Structure - trend continuation signal"""
    type: str  # "bullish" or "bearish"
    index: int
    price: float
    timeframe: str
    confidence: int


class ChangeOfCharacter(BaseModel):
    """Change of Character - trend reversal signal"""
    type: str  # "bullish" or "bearish"
    index: int
    price: float
    description: str
    confidence: int


class PremiumDiscountZone(BaseModel):
    """Premium/Discount zone positioning"""
    position: str  # "premium", "discount", "equilibrium"
    description: str
    fair_value: float
    current_discount: float = 0.0
    current_premium: float = 0.0


class SwingPoint(BaseModel):
    """Swing high/low point"""
    type: str  # "high" or "low"
    index: int
    price: float
    timestamp: int
    strength: int  # 1-100


class SMCAnalysis(BaseModel):
    """Complete SMC analysis result"""
    symbol: str
    timestamp: int
    order_blocks: List[OrderBlock]
    fair_value_gaps: List[FairValueGap]
    liquidity_zones: List[LiquidityZone]
    market_structure: MarketStructure
    premium_discount: PremiumDiscountZone
    swing_points: List[SwingPoint]
    current_bias: str  # "Bullish", "Bearish", "Neutral"
    trend_strength: int  # 0-100


class OptimalTradeEntry(BaseModel):
    """Optimal Trade Entry analysis"""
    zone: str  # "discount", "premium", "equilibrium"
    entry_price: float
    stop_loss: float
    risk_reward_ratio: float
    confidence: int
    reasoning: str
