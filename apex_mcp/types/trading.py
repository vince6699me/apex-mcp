"""
Trading types for Apex-MCP - Trade setups, logs, and analysis results
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class SignalDirection(str, Enum):
    BULLISH = "Bullish"
    BEARISH = "Bearish"
    NEUTRAL = "Neutral"


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class TradeSetup(BaseModel):
    """Trading setup with entry/exit levels"""
    id: str
    symbol: str
    direction: str  # "Bullish" or "Bearish"
    entry_price: float
    stop_loss: float
    take_profits: List[float]
    risk_reward: float
    confidence: int
    setup_type: str  # e.g., "Bullish OB", "FVG Fill", "Liquidity Grab"
    reasoning: str
    kill_zone: str
    premium_discount: str
    timeframe: str
    timestamp: int
    order_block_id: Optional[str] = None
    fvg_id: Optional[str] = None
    liquidity_zone: Optional[str] = None


class TradeLog(BaseModel):
    """Trade logging entry"""
    id: str
    symbol: str
    direction: str  # "long" or "short"
    entry_time: int
    exit_time: Optional[int] = None
    entry_price: float
    exit_price: Optional[float] = None
    stop_loss: float
    take_profit: Optional[float] = None
    position_size: float
    risk_amount: float
    reward_amount: Optional[float] = None
    pnl: Optional[float] = None
    pnl_percent: Optional[float] = None
    status: str  # "open", "closed", "cancelled"
    outcome: Optional[str] = None  # "win", "loss", "breakeven"
    risk_reward: Optional[float] = None
    
    # SMC Context
    setup: str  # e.g., "Bullish OB", "FVG Fill"
    timeframe: str
    kill_zone: Optional[str] = None
    order_block_id: Optional[str] = None
    fvg_id: Optional[str] = None
    liquidity_zone: Optional[str] = None
    
    # Market Context
    trend: str  # "bullish", "bearish", "ranging"
    structure: str  # e.g., "BOS", "CHOCH", "MSS"
    premium_discount: str  # "premium", "discount", "equilibrium"
    
    # Journal
    notes: str = ""
    screenshot: Optional[str] = None
    lessons: List[str] = []
    
    # Timestamps
    created_at: int
    updated_at: int


class TradeStats(BaseModel):
    """Trade statistics and performance metrics"""
    total_trades: int
    wins: int
    losses: int
    breakevens: int
    win_rate: float
    total_pnl: float
    total_pnl_percent: float
    average_win: float
    average_loss: float
    profit_factor: float
    average_risk_reward: float
    longest_win_streak: int
    longest_loss_streak: int
    current_streak: int
    average_trade_duration: float  # in hours
    best_trade: float
    worst_trade: float
    
    # SMC-specific stats
    setup_performance: Dict[str, Dict[str, Any]] = {}
    timeframe_performance: Dict[str, Dict[str, Any]] = {}
    kill_zone_performance: Dict[str, Dict[str, Any]] = {}


class BacktestConfig(BaseModel):
    """Backtest configuration"""
    symbol: str
    start_date: str  # YYYY-MM-DD
    end_date: str
    timeframe: str
    initial_balance: float = 10000
    risk_percent: float = 1.0
    strategy: str = "balanced"  # "conservative", "balanced", "aggressive"
    max_positions: int = 3
    stop_loss: float = 2.0  # percentage
    take_profit: float = 4.0  # percentage


class BacktestTrade(BaseModel):
    """Individual backtest trade"""
    id: str
    entry_index: int
    exit_index: int
    entry_time: int
    exit_time: int
    entry_price: float
    exit_price: float
    direction: str  # "long" or "short"
    pnl: float
    pnl_percent: float
    setup: str
    reason: str
    holding_period: int  # in hours


class BacktestResult(BaseModel):
    """Backtest results"""
    config: BacktestConfig
    total_trades: int
    wins: int
    losses: int
    breakevens: int
    win_rate: float
    profit_factor: float
    total_pnl: float
    total_pnl_percent: float
    average_win: float
    average_loss: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    average_trade_duration: float
    best_trade: float
    worst_trade: float
    consecutive_wins: int
    consecutive_losses: int
    trades: List[BacktestTrade] = []


class RiskMetrics(BaseModel):
    """Portfolio risk metrics"""
    value_at_risk_95: float
    value_at_risk_99: float
    conditional_var: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    max_drawdown_percent: float
    calmar_ratio: float
    beta: float
    alpha: float
    volatility: float


class PositionSizing(BaseModel):
    """Position sizing calculation"""
    method: str  # "fixed_fractional", "volatility", "kelly_criterion"
    account_size: float
    risk_percent: float
    stop_loss: float
    entry_price: float
    shares: float
    position_size: float
    risk_amount: float
