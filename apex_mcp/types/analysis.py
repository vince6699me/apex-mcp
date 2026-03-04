"""
Analysis types for Apex-MCP - Signals, COT, Sentiment, and Arbitrage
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


# ============== INDICATOR SIGNALS ==============

class IndicatorValue(BaseModel):
    """Indicator value at a point in time"""
    timestamp: int
    value: float


class MACDResult(BaseModel):
    """MACD indicator result"""
    timestamp: int
    macd: float
    signal: float
    histogram: float


class BollingerBandsResult(BaseModel):
    """Bollinger Bands result"""
    timestamp: int
    upper: float
    middle: float
    lower: float


class IndicatorSignal(BaseModel):
    """Indicator signal"""
    indicator: str
    signal: str  # "Bullish", "Bearish", "Neutral"
    strength: int  # 0-100
    value: Optional[float] = None
    description: str


# ============== PATTERN DETECTION ==============

CandlestickPattern = str  # "Doji", "Hammer", "BullishEngulfing", etc.
ChartPattern = str  # "HeadAndShoulders", "DoubleTop", "DoubleBottom"


class PatternDetection(BaseModel):
    """Detected pattern"""
    pattern: str
    type: str  # "candlestick" or "chart"
    timestamp: int
    confidence: int  # 0-100
    direction: str  # "Bullish", "Bearish", "Neutral"
    description: str
    price_level: Optional[float] = None


class SupportResistanceLevel(BaseModel):
    """Support/Resistance level"""
    price: float
    strength: int  # 0-100
    touches: int
    type: str  # "support" or "resistance"
    last_tested: int
    volume: float


# ============== COT TYPES ==============

class COTData(BaseModel):
    """Commitment of Traders data"""
    report_date: str
    symbol: str
    commercial_long: int
    commercial_short: int
    commercial_net: int
    non_commercial_long: int
    non_commercial_short: int
    non_commercial_net: int
    non_reportable_long: int
    non_reportable_short: int
    total_open_interest: int
    commercials_percent_long: float
    commercials_percent_short: float
    large_specs_percent_long: float
    large_specs_percent_short: float


class COTPosition(BaseModel):
    """COT position analysis"""
    type: str  # "commercial", "non_commercial", "non_reportable"
    net_position: int
    percent_of_total: float
    sentiment: str  # "extreme_long", "extreme_short", "neutral"
    historical_context: Dict[str, Any] = {}


class COTAnalysis(BaseModel):
    """Complete COT analysis"""
    symbol: str
    report_date: str
    commercial_position: COTPosition
    large_spec_position: COTPosition
    sentiment_analysis: Dict[str, Any] = {}
    trade_setups: List[Dict[str, Any]] = []
    divergence: Dict[str, Any] = {}


class COTSignal(BaseModel):
    """COT trading signal"""
    indicator: str = "COT Analysis"
    signal: str  # "Bullish", "Bearish", "Neutral"
    strength: int  # 0-100
    value: str
    description: str
    commercial_net: int
    large_spec_net: int


# ============== SENTIMENT TYPES ==============

class SentimentData(BaseModel):
    """Sentiment data from a source"""
    source: str  # "twitter", "reddit", "news", "cot", "options"
    symbol: str
    timestamp: int
    sentiment_score: float  # -100 to 100
    volume: int
    confidence: int  # 0-100
    keywords: List[str] = []
    trending: bool = False


class CompositeSentiment(BaseModel):
    """Composite sentiment from multiple sources"""
    overall: float  # weighted average (-100 to 100)
    sentiment: str  # "extreme_fear", "fear", "neutral", "greed", "extreme_greed"
    confidence: int  # 0-100
    sources: Dict[str, SentimentData] = {}
    divergence: Dict[str, Any] = {}
    trend: str  # "improving", "stable", "declining"
    momentum: float


class FearGreedIndex(BaseModel):
    """Fear & Greed Index"""
    value: float  # 0-100
    label: str  # "Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"
    components: Dict[str, float] = {}  # volatility, momentum, etc.
    timestamp: int


class OptionsSentiment(BaseModel):
    """Options market sentiment"""
    symbol: str
    put_call_ratio: float
    put_volume: int
    call_volume: int
    put_call_ratio_percentile: float  # historical percentile
    sentiment: str  # "bullish", "bearish", "neutral"
    iv_percentile: float
    max_pain: float


class SentimentSignal(BaseModel):
    """Sentiment trading signal"""
    indicator: str = "Composite Sentiment"
    signal: str  # "Bullish", "Bearish", "Neutral"
    strength: int  # 0-100
    value: str
    description: str
    sentiment_score: float
    fear_greed_index: float


# ============== ARBITRAGE TYPES ==============

class PriceData(BaseModel):
    """Price data from an exchange"""
    symbol: str
    exchange: str
    bid: float
    ask: float
    last: float
    volume: float
    timestamp: int


class ArbitrageOpportunity(BaseModel):
    """Arbitrage opportunity"""
    id: str
    type: str  # "spatial", "triangular", "statistical", "merger"
    symbol: str
    exchanges: List[str] = []
    buy_exchange: str
    sell_exchange: str
    buy_price: float
    sell_price: float
    spread: float
    spread_percent: float
    profit_percent: float  # after fees
    confidence: int  # 0-100
    timestamp: int
    expiry: int
    requires_execution: bool = False


class TriangularArbitrageOpportunity(BaseModel):
    """Triangular arbitrage in forex/crypto"""
    id: str
    path: List[str]  # e.g., ["USD", "EUR", "GBP", "USD"]
    rates: List[float]
    buy_exchange: str
    sell_exchange: str
    initial_amount: float
    final_amount: float
    profit_percent: float
    confidence: int


class CorrelationPair(BaseModel):
    """Statistical arbitrage correlation pair"""
    symbol1: str
    symbol2: str
    correlation: float
    current_spread: float
    historical_spread_mean: float
    historical_spread_std: float
    z_score: float
    direction: str  # "pair_trade", "mean_reversion", "momentum"


# ============== COMPREHENSIVE ANALYSIS ==============

class ComprehensiveSignal(BaseModel):
    """Comprehensive trading signal combining all strategies"""
    symbol: str
    timestamp: int
    
    # SMC
    smc: Dict[str, Any] = {}
    
    # COT
    cot: Dict[str, Any] = {}
    
    # Sentiment
    sentiment: Dict[str, Any] = {}
    
    # Arbitrage
    arbitrage: Dict[str, Any] = {}
    
    # Overall
    overall_bias: str  # "Bullish", "Bearish", "Neutral"
    overall_confidence: int  # 0-100
    priority: str  # "high", "medium", "low"


class KillZone(BaseModel):
    """Trading session/kill zone"""
    name: str
    start: str  # HH:mm EST
    end: str
    best_pairs: List[str] = []
    characteristics: str = ""
    is_active: bool = False


class MultiTimeframeAnalysis(BaseModel):
    """Multi-timeframe analysis result"""
    timeframe: str
    trend: str  # "Bullish", "Bearish", "Neutral"
    signals: List[IndicatorSignal] = []
    overall_strength: int  # 0-100
    confidence: int  # 0-100


# ============== AI PATTERN TYPES ==============

class SmartMoneyPattern(BaseModel):
    """Smart money pattern detected"""
    id: str
    symbol: str
    concept: str  # e.g., "Order Block", "FVG", "Liquidity"
    bias: str  # "Bullish" or "Bearish"
    timeframe: str
    confidence: int  # 0-100
    zone: str
    description: str
    retested: str


class PatternScanResult(BaseModel):
    """Pattern scan result"""
    symbol: str
    direction: str
    score: int  # 0-100
    confidence: int  # 0-100
    patterns: List[SmartMoneyPattern] = []


class ConfluenceAnalysis(BaseModel):
    """Confluence analysis combining multiple signals"""
    symbol: str
    spot_price: float
    atr: float
    consensus_score: int  # 0-100
    technical_bias: Dict[str, Any] = {}
    ai_pattern_scan: Dict[str, Any] = {}
    summary: Dict[str, Any] = {}


class AnomalyAlert(BaseModel):
    """Market anomaly alert"""
    symbol: str
    severity: str  # "info", "warning", "critical"
    anomaly_type: str
    description: str
    timestamp: int
    recommended_action: str = ""


class PrioritySignal(BaseModel):
    """Priority trading signal"""
    symbol: str
    signal_type: str
    direction: str
    confidence: int
    entry_zone: Dict[str, float] = {}
    stop_loss: float
    take_profit: float
    risk_reward: float
    key_levels: Dict[str, float] = {}
    market_structure: Dict[str, Any] = {}
    timestamp: int
    expires_at: int
