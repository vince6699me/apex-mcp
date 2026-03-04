"""
SMC Analysis Service for Apex-MCP
"""

import uuid
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..types.smc import (
    OrderBlock,
    FairValueGap,
    LiquidityZone,
    MarketStructure,
    BreakOfStructure,
    ChangeOfCharacter,
    PremiumDiscountZone,
    SwingPoint,
    SMCAnalysis,
    OptimalTradeEntry,
)
from ..utils.indicators import calculate_sma, calculate_atr

logger = logging.getLogger(__name__)


class SMCAnalysisService:
    """Smart Money Concepts Analysis Service"""

    def __init__(self):
        self.swing_window = 5
        self.ob_quality_threshold = 0.618

    async def analyze(
        self, symbol: str, candles: List[Dict[str, Any]], current_price: float
    ) -> SMCAnalysis:
        """Run comprehensive SMC analysis"""

        # Extract closes for calculations
        closes = [c["close"] for c in candles]
        highs = [c["high"] for c in candles]
        lows = [c["low"] for c in candles]

        # Run analyses
        order_blocks = self.detect_order_blocks(candles)
        fair_value_gaps = self.detect_fair_value_gaps(candles)
        liquidity_zones = self.detect_liquidity_zones(candles)
        swing_points = self.detect_swing_points(candles)
        market_structure = self.analyze_market_structure(candles, swing_points)
        premium_discount = self.calculate_premium_discount(candles, current_price)
        current_bias = self.determine_bias(market_structure, premium_discount)
        trend_strength = self.calculate_trend_strength(
            market_structure, order_blocks, fair_value_gaps
        )

        return SMCAnalysis(
            symbol=symbol,
            timestamp=int(datetime.utcnow().timestamp() * 1000),
            order_blocks=order_blocks,
            fair_value_gaps=fair_value_gaps,
            liquidity_zones=liquidity_zones,
            market_structure=market_structure,
            premium_discount=premium_discount,
            swing_points=swing_points,
            current_bias=current_bias,
            trend_strength=trend_strength,
        )

    def detect_order_blocks(self, candles: List[Dict[str, Any]]) -> List[OrderBlock]:
        """Detect bullish and bearish order blocks"""
        order_blocks = []

        for i in range(10, len(candles) - 5):
            candle = candles[i]

            # Bullish OB: Previous candle is bearish, followed by bullish momentum
            if candle["close"] < candle["open"]:  # Bearish candle
                # Look for bullish price action after
                if i + 2 < len(candles):
                    next_candle = candles[i + 1]
                    if next_candle["close"] > next_candle["open"]:
                        # Calculate OB range
                        ob_high = candle["high"]
                        ob_low = candle["low"]

                        # Quality assessment
                        body_size = abs(candle["close"] - candle["open"])
                        total_range = candle["high"] - candle["low"]
                        quality_ratio = body_size / total_range if total_range > 0 else 0

                        quality = (
                            "high"
                            if quality_ratio > 0.7
                            else "medium"
                            if quality_ratio > 0.4
                            else "low"
                        )

                        order_blocks.append(
                            OrderBlock(
                                id=f"ob-bullish-{i}-{uuid.uuid4().hex[:8]}",
                                symbol="",
                                type="bullish",
                                start_index=i,
                                end_index=i,
                                start_price=candle["open"],
                                end_price=candle["close"],
                                high=ob_high,
                                low=ob_low,
                                quality=quality,
                                is_proximal=True,
                                invalidation_price=ob_low,
                                timestamp=int(datetime.utcnow().timestamp() * 1000),
                            )
                        )

            # Bearish OB: Previous candle is bullish, followed by bearish momentum
            else:  # Bullish candle
                if i + 2 < len(candles):
                    next_candle = candles[i + 1]
                    if next_candle["close"] < next_candle["open"]:
                        ob_high = candle["high"]
                        ob_low = candle["low"]

                        body_size = abs(candle["close"] - candle["open"])
                        total_range = candle["high"] - candle["low"]
                        quality_ratio = body_size / total_range if total_range > 0 else 0

                        quality = (
                            "high"
                            if quality_ratio > 0.7
                            else "medium"
                            if quality_ratio > 0.4
                            else "low"
                        )

                        order_blocks.append(
                            OrderBlock(
                                id=f"ob-bearish-{i}-{uuid.uuid4().hex[:8]}",
                                symbol="",
                                type="bearish",
                                start_index=i,
                                end_index=i,
                                start_price=candle["open"],
                                end_price=candle["close"],
                                high=ob_high,
                                low=ob_low,
                                quality=quality,
                                is_proximal=True,
                                invalidation_price=ob_high,
                                timestamp=int(datetime.utcnow().timestamp() * 1000),
                            )
                        )

        return order_blocks[:20]  # Limit to 20 OBs

    def detect_fair_value_gaps(self, candles: List[Dict[str, Any]]) -> List[FairValueGap]:
        """Detect bullish and bearish fair value gaps"""
        fvgs = []

        for i in range(5, len(candles) - 2):
            prev_candle = candles[i - 1]
            curr_candle = candles[i]
            next_candle = candles[i + 1]

            # Bullish FVG: Current candle high > Next candle high, Current candle low < Next candle low
            bullish_fvg = (
                curr_candle["high"] > next_candle["high"]
                and curr_candle["low"] < next_candle["low"]
            )

            # Bearish FVG: Current candle low < Next candle low, Current candle high < Next candle high
            bearish_fvg = (
                curr_candle["low"] < next_candle["low"]
                and curr_candle["high"] < next_candle["high"]
            )

            if bullish_fvg:
                gap_high = max(curr_candle["high"], next_candle["high"])
                gap_low = min(curr_candle["low"], next_candle["low"])
                gap_size = gap_high - gap_low

                # Calculate strength based on gap size relative to ATR
                atr = calculate_atr(candles[: i + 1], 14).atr
                strength_ratio = gap_size / atr if atr > 0 else 1

                fvgs.append(
                    FairValueGap(
                        id=f"fvg-bullish-{i}-{uuid.uuid4().hex[:8]}",
                        symbol="",
                        type="bullish",
                        index=i,
                        high=gap_high,
                        low=gap_low,
                        size=gap_size,
                        strength="strong"
                        if strength_ratio > 1
                        else "medium"
                        if strength_ratio > 0.5
                        else "weak",
                        timestamp=int(datetime.utcnow().timestamp() * 1000),
                    )
                )

            elif bearish_fvg:
                gap_high = max(curr_candle["high"], next_candle["high"])
                gap_low = min(curr_candle["low"], next_candle["low"])
                gap_size = gap_high - gap_low

                atr = calculate_atr(candles[: i + 1], 14).atr
                strength_ratio = gap_size / atr if atr > 0 else 1

                fvgs.append(
                    FairValueGap(
                        id=f"fvg-bearish-{i}-{uuid.uuid4().hex[:8]}",
                        symbol="",
                        type="bearish",
                        index=i,
                        high=gap_high,
                        low=gap_low,
                        size=gap_size,
                        strength="strong"
                        if strength_ratio > 1
                        else "medium"
                        if strength_ratio > 0.5
                        else "weak",
                        timestamp=int(datetime.utcnow().timestamp() * 1000),
                    )
                )

        return fvgs[:30]

    def detect_liquidity_zones(self, candles: List[Dict[str, Any]]) -> List[LiquidityZone]:
        """Detect liquidity zones (highs, lows, equal highs, equal lows)"""
        zones = []

        highs = [c["high"] for c in candles]
        lows = [c["low"] for c in candles]

        # Find significant highs
        for i, high in enumerate(highs):
            touch_count = highs.count(high)
            if touch_count >= 2:  # Equal highs
                if high not in [z["price"] for z in zones]:
                    zones.append(
                        LiquidityZone(
                            id=f"liq-high-{i}-{uuid.uuid4().hex[:8]}",
                            symbol="",
                            type="equal_high" if touch_count > 2 else "high",
                            price=high,
                            strength="strong" if touch_count > 3 else "medium",
                            touch_count=touch_count,
                            last_touch_time=candles[i]["timestamp"] if i < len(candles) else 0,
                            grab_count=0,
                        )
                    )

        # Find significant lows
        for i, low in enumerate(lows):
            touch_count = lows.count(low)
            if touch_count >= 2:
                if low not in [z["price"] for z in zones]:
                    zones.append(
                        LiquidityZone(
                            id=f"liq-low-{i}-{uuid.uuid4().hex[:8]}",
                            symbol="",
                            type="equal_low" if touch_count > 2 else "low",
                            price=low,
                            strength="strong" if touch_count > 3 else "medium",
                            touch_count=touch_count,
                            last_touch_time=candles[i]["timestamp"] if i < len(candles) else 0,
                            grab_count=0,
                        )
                    )

        return sorted(zones, key=lambda x: x.touch_count, reverse=True)[:20]

    def detect_swing_points(self, candles: List[Dict[str, Any]]) -> List[SwingPoint]:
        """Detect swing highs and lows"""
        swings = []
        window = self.swing_window

        for i in range(window, len(candles) - window):
            highs = [c["high"] for c in candles[i - window : i + window + 1]]
            lows = [c["low"] for c in candles[i - window : i + window + 1]]

            # Swing high
            if candles[i]["high"] == max(highs):
                strength = highs.count(candles[i]["high"]) * 20
                swings.append(
                    SwingPoint(
                        type="high",
                        index=i,
                        price=candles[i]["high"],
                        timestamp=candles[i]["timestamp"],
                        strength=min(strength, 100),
                    )
                )

            # Swing low
            if candles[i]["low"] == min(lows):
                strength = lows.count(candles[i]["low"]) * 20
                swings.append(
                    SwingPoint(
                        type="low",
                        index=i,
                        price=candles[i]["low"],
                        timestamp=candles[i]["timestamp"],
                        strength=min(strength, 100),
                    )
                )

        return swings[-50:]  # Keep recent swings

    def analyze_market_structure(
        self, candles: List[Dict[str, Any]], swings: List[SwingPoint]
    ) -> MarketStructure:
        """Analyze market structure (BOS/CHOCH)"""

        if len(swings) < 2:
            return MarketStructure(
                symbol="",
                trend="ranging",
                current_swing="higher_low",
                structure_direction="neutral",
                last_swing_high=0,
                last_swing_low=0,
                current_price_position="equilibrium",
            )

        # Get recent swings
        recent_highs = [s for s in swings if s.type == "high"][-5:]
        recent_lows = [s for s in swings if s.type == "low"][-5:]

        if not recent_highs or not recent_lows:
            return MarketStructure(
                symbol="",
                trend="ranging",
                current_swing="higher_low",
                structure_direction="neutral",
                last_swing_high=0,
                last_swing_low=0,
                current_price_position="equilibrium",
            )

        last_high = recent_highs[-1].price
        last_low = recent_lows[-1].price
        current_price = candles[-1]["close"]

        # Determine trend
        trend = "ranging"
        structure = "neutral"

        if len(recent_highs) >= 2 and len(recent_lows) >= 2:
            higher_highs = all(
                recent_highs[i].price < recent_highs[i + 1].price
                for i in range(len(recent_highs) - 1)
            )
            higher_lows = all(
                recent_lows[i].price < recent_lows[i + 1].price for i in range(len(recent_lows) - 1)
            )

            if higher_highs and higher_lows:
                trend = "bullish"
                structure = "bullish"
            else:
                lower_highs = all(
                    recent_highs[i].price > recent_highs[i + 1].price
                    for i in range(len(recent_highs) - 1)
                )
                lower_lows = all(
                    recent_lows[i].price > recent_lows[i + 1].price
                    for i in range(len(recent_lows) - 1)
                )

                if lower_highs and lower_lows:
                    trend = "bearish"
                    structure = "bearish"

        # Current swing
        current_swing = "higher_low"
        if recent_lows[-1].index > recent_highs[-1].index:
            if len(recent_lows) >= 2:
                current_swing = (
                    "higher_low" if recent_lows[-1].price > recent_lows[-2].price else "lower_low"
                )
        else:
            if len(recent_highs) >= 2:
                current_swing = (
                    "higher_high"
                    if recent_highs[-1].price > recent_highs[-2].price
                    else "lower_high"
                )

        # Premium/Discount position
        avg_price = sum(c["close"] for c in candles[-20:]) / 20
        if current_price > avg_price * 1.02:
            position = "premium"
        elif current_price < avg_price * 0.98:
            position = "discount"
        else:
            position = "equilibrium"

        return MarketStructure(
            symbol="",
            trend=trend,
            current_swing=current_swing,
            structure_direction=structure,
            last_swing_high=last_high,
            last_swing_low=last_low,
            current_price_position=position,
        )

    def calculate_premium_discount(
        self, candles: List[Dict[str, Any]], current_price: float
    ) -> PremiumDiscountZone:
        """Calculate premium/discount zone"""

        if len(candles) < 20:
            return PremiumDiscountZone(
                position="equilibrium", description="Insufficient data", fair_value=current_price
            )

        # Calculate fair value using 20-period SMA
        closes = [c["close"] for c in candles]
        sma_20 = calculate_sma(closes[-20:], 20)

        deviation = (current_price - sma_20) / sma_20 * 100

        if deviation > 2:
            position = "premium"
            description = f"Price {deviation:.2f}% above fair value"
        elif deviation < -2:
            position = "discount"
            description = f"Price {abs(deviation):.2f}% below fair value"
        else:
            position = "equilibrium"
            description = "Price near fair value"

        return PremiumDiscountZone(
            position=position,
            description=description,
            fair_value=sma_20,
            current_discount=max(0, -deviation),
            current_premium=max(0, deviation),
        )

    def determine_bias(
        self, structure: MarketStructure, premium_discount: PremiumDiscountZone
    ) -> str:
        """Determine current market bias"""

        bullish_score = 0
        bearish_score = 0

        # Structure contributes 50%
        if structure.trend == "bullish":
            bullish_score += 50
        elif structure.trend == "bearish":
            bearish_score += 50

        # Premium/Discount contributes 50%
        if premium_discount.position == "discount":
            bullish_score += 50
        elif premium_discount.position == "premium":
            bearish_score += 50

        if bullish_score > bearish_score:
            return "Bullish"
        elif bearish_score > bullish_score:
            return "Bearish"
        return "Neutral"

    def calculate_trend_strength(
        self, structure: MarketStructure, order_blocks: List[OrderBlock], fvgs: List[FairValueGap]
    ) -> int:
        """Calculate trend strength (0-100)"""

        strength = 50  # Base strength

        # Structure clarity
        if structure.trend == "bullish":
            strength += 20
        elif structure.trend == "bearish":
            strength -= 20

        # Recent OBs aligned with trend
        if order_blocks:
            recent_aligned = sum(
                1
                for ob in order_blocks[-5:]
                if (structure.trend == "bullish" and ob.type == "bullish")
                or (structure.trend == "bearish" and ob.type == "bearish")
            )
            strength += recent_aligned * 5

        # Recent FVGs
        if fvgs:
            recent_fvgs = fvgs[-5:]
            aligned_fvgs = sum(
                1
                for fvg in recent_fvgs
                if (structure.trend == "bullish" and fvg.type == "bullish")
                or (structure.trend == "bearish" and fvg.type == "bearish")
            )
            strength += aligned_fvgs * 3

        return max(0, min(100, strength))

    def detect_silver_bullet(self, symbol: str, candles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect Silver Bullet setup (time/price window)"""

        if len(candles) < 20:
            return {"is_active": False, "direction": None, "confidence": 0}

        closes = [c["close"] for c in candles]
        current_price = closes[-1]
        range_high = max(closes[-20:])
        range_low = min(closes[-20:])

        at_high = current_price >= range_high * 0.998
        at_low = current_price <= range_low * 1.002

        if at_high:
            return {
                "is_active": True,
                "direction": "Bearish",
                "confidence": 75,
                "entry_zone": {
                    "high": range_high,
                    "low": range_high - (range_high - range_low) * 0.1,
                },
                "description": f"Price at range high ({range_high:.2f}) - reversal setup",
            }

        if at_low:
            return {
                "is_active": True,
                "direction": "Bullish",
                "confidence": 75,
                "entry_zone": {
                    "low": range_low,
                    "high": range_low + (range_high - range_low) * 0.1,
                },
                "description": f"Price at range low ({range_low:.2f}) - reversal setup",
            }

        return {"is_active": False, "direction": None, "confidence": 0}

    def detect_judas_swing(
        self, symbol: str, candles: List[Dict[str, Any]], liquidity_zones: List[LiquidityZone]
    ) -> Dict[str, Any]:
        """Detect Judas Swing (liquidity grab + reversal)"""

        if not liquidity_zones:
            return {"is_active": False, "direction": None, "confidence": 0}

        recent_grabs = [z for z in liquidity_zones if z.grab_count > 0]
        if not recent_grabs:
            return {"is_active": False, "direction": None, "confidence": 0}

        last_grab = recent_grabs[-1]
        current_price = candles[-1]["close"]
        avg_range = sum(c["high"] - c["low"] for c in candles[-20:]) / 20

        if (
            last_grab.type in ["high", "equal_high"]
            and current_price < last_grab.price - avg_range * 0.5
        ):
            return {
                "is_active": True,
                "direction": "Bullish",
                "confidence": 70,
                "description": f"Bearish grab at {last_grab.price:.2f} - reversal long",
            }

        if (
            last_grab.type in ["low", "equal_low"]
            and current_price > last_grab.price + avg_range * 0.5
        ):
            return {
                "is_active": True,
                "direction": "Bearish",
                "confidence": 70,
                "description": f"Bullish grab at {last_grab.price:.2f} - reversal short",
            }

        return {"is_active": False, "direction": None, "confidence": 0}

    def analyze_power_of_3(self, symbol: str, candles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Power of 3 Analysis (Accumulation, Manipulation, Distribution)"""

        if len(candles) < 50:
            return {"phase": "Unknown", "confidence": 50}

        recent = candles[-50:]
        range_high = max(c["high"] for c in recent)
        range_low = min(c["low"] for c in recent)
        volatility = (
            sum(c["high"] - c["low"] for c in recent) / (range_high - range_low) / len(recent)
            if range_high > range_low
            else 0
        )

        if volatility < 0.08:
            return {
                "phase": "Accumulation",
                "confidence": 75,
                "description": "Low volatility, ranging - institutional accumulation",
            }

        last_candle = recent[-1]
        is_large_body = (
            abs(last_candle["close"] - last_candle["open"]) > (range_high - range_low) * 0.02
        )

        if is_large_body:
            if last_candle["close"] > last_candle["open"]:
                return {
                    "phase": "Distribution",
                    "confidence": 70,
                    "description": "Large bullish candle - institutional selling",
                }
            else:
                return {
                    "phase": "Manipulation",
                    "confidence": 70,
                    "description": "Large bearish candle - stop run manipulation",
                }

        return {
            "phase": "Unknown",
            "confidence": 50,
            "description": "No clear AMD phase - consolidation",
        }
