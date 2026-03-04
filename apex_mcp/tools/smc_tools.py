"""
SMC Analysis Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.smc_analysis import SMCAnalysisService
from ..services.market_data import MarketDataService

smc_service = SMCAnalysisService()
market_service = MarketDataService()


def get_smc_tools() -> list:
    """Get all SMC analysis tools"""

    @Tool(
        description="Analyze SMC (Smart Money Concepts) for a symbol - Order Blocks, FVGs, Liquidity, Market Structure"
    )
    async def analyze_smc(symbol: str, timeframe: str = "1h") -> dict:
        """Run comprehensive SMC analysis on a symbol.

        Analyzes Order Blocks, Fair Value Gaps, Liquidity Zones, and Market Structure.
        Returns trade setups with entry/exit levels and confidence scores.
        """
        candles = await market_service.get_history(symbol, "1mo", timeframe)
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        current_price = candles[-1].close if candles else 0

        analysis = await smc_service.analyze(symbol, candles_dict, current_price)

        return {
            "symbol": symbol,
            "current_price": current_price,
            "bias": analysis.current_bias,
            "trend_strength": analysis.trend_strength,
            "order_blocks": [ob.dict() for ob in analysis.order_blocks],
            "fair_value_gaps": [fvg.dict() for fvg in analysis.fair_value_gaps],
            "liquidity_zones": [lz.dict() for lz in analysis.liquidity_zones],
            "market_structure": analysis.market_structure.dict(),
            "premium_discount": analysis.premium_discount.dict(),
        }

    @Tool(description="Get Order Blocks for a symbol")
    async def get_order_blocks(symbol: str) -> dict:
        """Detect bullish and bearish order blocks for a symbol."""
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        order_blocks = smc_service.detect_order_blocks(candles_dict)

        return {
            "symbol": symbol,
            "order_blocks": [ob.dict() for ob in order_blocks],
            "count": len(order_blocks),
        }

    @Tool(description="Get Fair Value Gaps for a symbol")
    async def get_fair_value_gaps(symbol: str) -> dict:
        """Detect Fair Value Gaps (imbalances) for a symbol."""
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        fvgs = smc_service.detect_fair_value_gaps(candles_dict)

        return {
            "symbol": symbol,
            "fair_value_gaps": [fvg.dict() for fvg in fvgs],
            "count": len(fvgs),
        }

    @Tool(description="Get Market Structure for a symbol")
    async def get_market_structure(symbol: str) -> dict:
        """Analyze market structure - trend, BOS/CHOCH, current position."""
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        swings = smc_service.detect_swing_points(candles_dict)
        structure = smc_service.analyze_market_structure(candles_dict, swings)

        return {
            "symbol": symbol,
            "structure": structure.dict(),
            "swing_points": [s.dict() for s in swings[-10:]],
        }

    @Tool(description="Detect Silver Bullet setup")
    async def detect_silver_bullet(symbol: str) -> dict:
        """Detect Silver Bullet setup - time/price window reversal."""
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        result = smc_service.detect_silver_bullet(symbol, candles_dict)

        return {"symbol": symbol, **result}

    @Tool(description="Detect Judas Swing setup")
    async def detect_judas_swing(symbol: str) -> dict:
        """Detect Judas Swing - liquidity grab reversal."""
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        liquidity = smc_service.detect_liquidity_zones(candles_dict)
        result = smc_service.detect_judas_swing(symbol, candles_dict, liquidity)

        return {"symbol": symbol, **result}

    @Tool(description="Analyze Power of 3 (AMD)")
    async def analyze_power_of_3(symbol: str) -> dict:
        """Analyze Power of 3 - Accumulation, Manipulation, Distribution."""
        candles = await market_service.get_history(symbol, "3mo", "4h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}

        candles_dict = market_service.convert_to_dicts(candles)
        result = smc_service.analyze_power_of_3(symbol, candles_dict)

        return {"symbol": symbol, **result}

    return [
        analyze_smc,
        get_order_blocks,
        get_fair_value_gaps,
        get_market_structure,
        detect_silver_bullet,
        detect_judas_swing,
        analyze_power_of_3,
    ]
