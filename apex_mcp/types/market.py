"""
Market data types for Apex-MCP
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, ConfigDict


class OHLCV(BaseModel):
    """OHLCV candle data"""

    model_config = ConfigDict(
        populate_by_name=True, json_encoders={datetime: lambda v: v.isoformat()}
    )

    timestamp: int
    datetime: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class Quote(BaseModel):
    """Real-time quote for a symbol"""

    model_config = ConfigDict(
        populate_by_name=True, json_encoders={datetime: lambda v: v.isoformat()}
    )

    symbol: str
    price: float
    change: float
    change_percent: float
    volume: str
    high: float
    low: float
    open: float
    previous_close: float
    timestamp: int


class Position(BaseModel):
    """Trading position"""

    symbol: str
    shares: float
    avg_cost: float
    current_price: float
    value: float
    pnl: float
    pnl_percent: float
    allocation: float


class WatchlistItem(BaseModel):
    """Watchlist item with indicators"""

    symbol: str
    name: str
    price: float
    change: float
    rsi: float
    macd: str  # "Bullish", "Bearish", "Neutral"
    sma50: float
    ema20: float


# Timeframe type
Timeframe = Literal["1m", "5m", "15m", "1h", "4h", "1d", "1w", "1M"]
