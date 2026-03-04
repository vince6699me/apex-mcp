"""
Apex-MCP: Multi-Strategy Trading Analysis Server

A FastMCP server providing AI-powered trading analysis tools.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from fastmcp import FastMCP
from .services.smc_analysis import SMCAnalysisService
from .services.cot_analysis import COTAnalysisService
from .services.sentiment import SentimentAnalysisService
from .services.arbitrage import ArbitrageService
from .services.trade_logger import TradeLoggerService
from .services.backtest import BacktestEngine
from .services.market_data import MarketDataService
from .services.intelligence import AIIntelligenceService
from .services.kill_zone import KillZoneService

# Create MCP server
mcp = FastMCP("Apex-Trading-MCP")

# Initialize services
smc_service = SMCAnalysisService()
cot_service = COTAnalysisService()
sentiment_service = SentimentAnalysisService()
arbitrage_service = ArbitrageService()
trade_service = TradeLoggerService()
backtest_engine = BacktestEngine()
market_service = MarketDataService()
intelligence_service = AIIntelligenceService()
kill_zone_service = KillZoneService()


@mcp.tool()
async def get_server_info() -> dict:
    """Get server information."""
    return {
        "name": "Apex-Trading-MCP",
        "version": "1.0.0",
        "description": "AI-powered multi-strategy trading analysis platform",
        "strategies": [
            "SMC (Smart Money Concepts)",
            "COT (Commitment of Traders)",
            "Sentiment Analysis",
            "Arbitrage Detection",
        ],
        "features": [
            "Order Block Detection",
            "Fair Value Gap Analysis",
            "Liquidity Zone Mapping",
            "Market Structure Analysis",
            "COT Sentiment Analysis",
            "Fear & Greed Index",
            "Trade Logging & Statistics",
            "Strategy Backtesting",
            "Kill Zone Timing",
            "Multi-Timeframe Analysis",
        ],
    }


@mcp.tool()
async def analyze_smc(symbol: str, timeframe: str = "1h") -> dict:
    """Analyze SMC (Smart Money Concepts) for a symbol - Order Blocks, FVGs, Liquidity, Market Structure"""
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


@mcp.tool()
async def get_order_blocks(symbol: str) -> dict:
    """Get Order Blocks for a symbol"""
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


@mcp.tool()
async def get_fair_value_gaps(symbol: str) -> dict:
    """Get Fair Value Gaps for a symbol"""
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


@mcp.tool()
async def get_market_structure(symbol: str) -> dict:
    """Get Market Structure for a symbol"""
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


@mcp.tool()
async def detect_silver_bullet(symbol: str) -> dict:
    """Detect Silver Bullet setup"""
    candles = await market_service.get_history(symbol, "1mo", "1h")
    if not candles:
        return {"error": f"Failed to fetch data for {symbol}"}

    candles_dict = market_service.convert_to_dicts(candles)
    result = smc_service.detect_silver_bullet(symbol, candles_dict)

    return {"symbol": symbol, **result}


@mcp.tool()
async def detect_judas_swing(symbol: str) -> dict:
    """Detect Judas Swing setup"""
    candles = await market_service.get_history(symbol, "1mo", "1h")
    if not candles:
        return {"error": f"Failed to fetch data for {symbol}"}

    candles_dict = market_service.convert_to_dicts(candles)
    liquidity = smc_service.detect_liquidity_zones(candles_dict)
    result = smc_service.detect_judas_swing(symbol, candles_dict, liquidity)

    return {"symbol": symbol, **result}


@mcp.tool()
async def analyze_power_of_3(symbol: str) -> dict:
    """Analyze Power of 3 (AMD)"""
    candles = await market_service.get_history(symbol, "3mo", "4h")
    if not candles:
        return {"error": f"Failed to fetch data for {symbol}"}

    candles_dict = market_service.convert_to_dicts(candles)
    result = smc_service.analyze_power_of_3(symbol, candles_dict)

    return {"symbol": symbol, **result}


@mcp.tool()
async def analyze_cot(symbol: str) -> dict:
    """Analyze COT (Commitment of Traders) data for a symbol"""
    analysis = await cot_service.analyze(symbol)
    return analysis


@mcp.tool()
async def get_cot_signal(symbol: str) -> dict:
    """Get COT trading signal for a symbol"""
    signal = await cot_service.get_signal(symbol)
    return signal


@mcp.tool()
async def get_commercial_position(symbol: str) -> dict:
    """Get commercial trader positioning for a symbol"""
    position = await cot_service.get_commercial_position(symbol)
    return position


@mcp.tool()
async def analyze_sentiment(symbol: str, tweets: list = None) -> dict:
    """Analyze sentiment for a symbol using news and social media"""
    if tweets is None:
        tweets = []
    analysis = await sentiment_service.analyze_sentiment(symbol, tweets)
    return analysis


@mcp.tool()
async def get_fear_greed_index() -> dict:
    """Get current Fear & Greed Index"""
    return await sentiment_service.get_fear_greed_index()


@mcp.tool()
async def get_composite_sentiment(symbol: str) -> dict:
    """Get composite sentiment analysis for a symbol"""
    return await sentiment_service.get_composite_sentiment(symbol)


@mcp.tool()
async def get_options_sentiment(symbol: str) -> dict:
    """Get options-based sentiment for a symbol"""
    return await sentiment_service.get_options_sentiment(symbol)


@mcp.tool()
async def scan_arbitrage(symbol: str) -> dict:
    """Scan for arbitrage opportunities for a symbol"""
    opportunities = arbitrage_service.scan_arbitrage(symbol)
    return {"symbol": symbol, "opportunities": opportunities}


@mcp.tool()
async def find_spatial_arbitrage(symbol: str) -> dict:
    """Find spatial arbitrage opportunities for a symbol"""
    result = arbitrage_service.find_spatial_arbitrage(symbol)
    return result


@mcp.tool()
async def find_triangular_arbitrage(base_symbol: str) -> dict:
    """Find triangular arbitrage opportunities for a base symbol"""
    result = arbitrage_service.find_triangular_arbitrage(base_symbol)
    return result


@mcp.tool()
async def log_trade(
    symbol: str,
    direction: str,
    entry_price: float,
    stop_loss: float,
    position_size: float,
    risk_amount: float,
    setup: str = "",
    timeframe: str = "1h",
) -> dict:
    """Log a new trade for tracking"""
    trade_data = {
        "symbol": symbol,
        "direction": direction,
        "entry_time": 0,
        "entry_price": entry_price,
        "stop_loss": stop_loss,
        "position_size": position_size,
        "risk_amount": risk_amount,
        "setup": setup,
        "timeframe": timeframe,
    }
    trade = trade_service.log_trade(trade_data)
    return {"message": "Trade logged successfully", "trade_id": trade.id}


@mcp.tool()
async def close_trade(trade_id: str, exit_price: float) -> dict:
    """Close an existing trade"""
    trade = trade_service.close_trade(trade_id, exit_price)
    if trade:
        return {"message": "Trade closed", "pnl": trade.pnl}
    return {"error": "Trade not found"}


@mcp.tool()
async def get_trade_stats() -> dict:
    """Get trading statistics and performance metrics"""
    stats = trade_service.get_trade_stats()
    return stats.dict()


@mcp.tool()
async def get_open_trades() -> list:
    """Get all open trades"""
    trades = trade_service.get_open_trades()
    return [t.dict() for t in trades]


@mcp.tool()
async def backtest_strategy(
    symbol: str,
    strategy: str = "balanced",
    initial_balance: float = 10000,
) -> dict:
    """Backtest a trading strategy on historical data"""
    result = backtest_engine.backtest(symbol, strategy, initial_balance)
    return result


@mcp.tool()
async def scan_all_strategies(symbol: str) -> dict:
    """Scan all strategies for a symbol"""
    result = intelligence_service.scan_all_strategies(symbol)
    return result


@mcp.tool()
async def scan_market(symbols: list) -> dict:
    """Scan multiple symbols with all strategies"""
    result = intelligence_service.scan_market(symbols)
    return result


@mcp.tool()
async def get_market_summary(symbol: str) -> dict:
    """Get market summary for a symbol"""
    return await intelligence_service.get_market_summary(symbol)


@mcp.tool()
async def get_active_kill_zone() -> dict:
    """Get currently active trading session (Kill Zone)"""
    return kill_zone_service.get_active_kill_zone()


@mcp.tool()
async def get_kill_zone_schedule() -> dict:
    """Get complete Kill Zone schedule"""
    return kill_zone_service.get_kill_zone_schedule()


@mcp.tool()
async def get_best_pairs_for_session() -> dict:
    """Get best currency pairs for current session"""
    return kill_zone_service.get_best_pairs_for_session()


if __name__ == "__main__" or __name__ == "apex_mcp.server":
    # Wrap FastMCP with Flask for standard HTTP access
    from flask import Flask, request, jsonify
    import asyncio

    app = Flask(__name__)

    # Initialize services
    from .services.smc_analysis import SMCAnalysisService
    from .services.cot_analysis import COTAnalysisService
    from .services.sentiment import SentimentAnalysisService
    from .services.arbitrage import ArbitrageService
    from .services.trade_logger import TradeLoggerService
    from .services.backtest import BacktestEngine
    from .services.market_data import MarketDataService
    from .services.intelligence import AIIntelligenceService
    from .services.kill_zone import KillZoneService

    smc_service = SMCAnalysisService()
    cot_service = COTAnalysisService()
    sentiment_service = SentimentAnalysisService()
    arbitrage_service = ArbitrageService()
    trade_service = TradeLoggerService()
    backtest_engine = BacktestEngine()
    market_service = MarketDataService()
    intelligence_service = AIIntelligenceService()
    kill_zone_service = KillZoneService()

    # Tool function mapping
    TOOL_FUNCTIONS = {}

    def to_dict(obj):
        """Convert object to dict for JSON serialization"""
        if hasattr(obj, "dict"):
            return obj.dict()
        elif hasattr(obj, "__dict__"):
            return obj.__dict__
        return str(obj)

    def safe_dict(obj):
        """Convert object to JSON-serializable dict (recursive)"""
        if obj is None:
            return None
        elif isinstance(obj, (str, int, float, bool)):
            return obj
        elif isinstance(obj, list):
            return [safe_dict(item) for item in obj]
        elif hasattr(obj, "model_dump"):
            return obj.model_dump()
        elif hasattr(obj, "dict"):
            return obj.dict()
        elif hasattr(obj, "__dict__"):
            return obj.__dict__
        return str(obj)

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "server": "Apex-MCP"})

    # Register tools - bind to service instances
    # Server info
    TOOL_FUNCTIONS["get_server_info"] = lambda: {
        "name": "Apex-Trading-MCP",
        "version": "1.0.0",
        "description": "Multi-strategy trading analysis platform",
        "tools": list(TOOL_FUNCTIONS.keys()),
    }

    # Kill Zone tools
    TOOL_FUNCTIONS["get_active_kill_zone"] = lambda: kill_zone_service.get_active_kill_zone()
    TOOL_FUNCTIONS["get_kill_zone_schedule"] = lambda: kill_zone_service.get_kill_zone_schedule()
    TOOL_FUNCTIONS["get_best_pairs_for_session"] = (
        lambda: kill_zone_service.get_best_pairs_for_session()
    )

    # Fear & Greed - fetch from API
    def get_fear_greed_index():
        try:
            import requests

            resp = requests.get("https://api.alternative.me/fng/?limit=1", timeout=5).json()
            data = resp["data"][0]
            return {
                "value": int(data["value"]),
                "classification": data["value_classification"],
                "timestamp": data["timestamp"],
            }
        except Exception as e:
            return {"error": str(e)}

    TOOL_FUNCTIONS["get_fear_greed_index"] = get_fear_greed_index

    # Trade tools
    TOOL_FUNCTIONS["get_trade_stats"] = lambda: trade_service.get_trade_stats().dict()
    TOOL_FUNCTIONS["get_open_trades"] = lambda: [t.dict() for t in trade_service.get_open_trades()]

    # Trade logging
    def log_trade_func(
        symbol: str,
        direction: str,
        entry_price: float,
        stop_loss: float,
        position_size: float,
        risk_amount: float,
        setup: str = "",
        timeframe: str = "1h",
    ):
        try:
            trade_data = {
                "symbol": symbol,
                "direction": direction,
                "entry_time": 0,
                "entry_price": entry_price,
                "stop_loss": stop_loss,
                "position_size": position_size,
                "risk_amount": risk_amount,
                "setup": setup,
                "timeframe": timeframe,
            }
            trade = trade_service.log_trade(trade_data)
            return {"message": "Trade logged", "trade_id": trade.id}
        except Exception as e:
            return {"error": str(e)}

    TOOL_FUNCTIONS["log_trade"] = log_trade_func

    def close_trade_func(trade_id: str, exit_price: float):
        try:
            trade = trade_service.close_trade(trade_id, exit_price)
            if trade:
                return {"message": "Trade closed", "pnl": trade.pnl}
            return {"error": "Trade not found"}
        except Exception as e:
            return {"error": str(e)}

    TOOL_FUNCTIONS["close_trade"] = close_trade_func

    # COT Analysis
    async def analyze_cot(symbol: str):
        return await cot_service.analyze(symbol)

    async def get_cot_signal(symbol: str):
        return await cot_service.get_signal(symbol)

    async def get_commercial_position(symbol: str):
        return await cot_service.get_commercial_position(symbol)

    # Sentiment
    async def analyze_sentiment_func(symbol: str, tweets: list = None):
        if tweets is None:
            tweets = []
        return await sentiment_service.analyze_sentiment(symbol, tweets)

    async def get_composite_sentiment_func(symbol: str):
        return await sentiment_service.get_composite_sentiment(symbol)

    async def get_options_sentiment_func(symbol: str):
        return await sentiment_service.get_options_sentiment(symbol)

    # Arbitrage
    def scan_arbitrage_func(symbol: str):
        return arbitrage_service.scan_arbitrage(symbol)

    def find_spatial_arbitrage_func(symbol: str):
        return arbitrage_service.find_spatial_arbitrage(symbol)

    def find_triangular_arbitrage_func(base_symbol: str):
        return arbitrage_service.find_triangular_arbitrage(base_symbol)

    # Backtest
    def backtest_strategy_func(
        symbol: str, strategy: str = "balanced", initial_balance: float = 10000
    ):
        return backtest_engine.backtest(symbol, strategy, initial_balance)

    TOOL_FUNCTIONS["backtest_strategy"] = backtest_strategy_func

    # Intelligence
    async def scan_all_strategies_func(symbol: str):
        return await intelligence_service.scan_all_strategies(symbol)

    async def scan_market_func(symbols: list):
        return await intelligence_service.scan_market(symbols)

    async def get_market_summary_func(symbol: str):
        return await intelligence_service.get_market_summary(symbol)

    # SMC Analysis tools
    async def get_order_blocks_func(symbol: str):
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

    async def get_fair_value_gaps_func(symbol: str):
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

    async def get_market_structure_func(symbol: str):
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}
        candles_dict = market_service.convert_to_dicts(candles)
        swings = smc_service.detect_swing_points(candles_dict)
        structure = smc_service.analyze_market_structure(candles_dict, swings)
        structure = smc_service.analyze_market_structure(candles_dict, swings)
        return {
            "symbol": symbol,
            "structure": structure.dict(),
            "swing_points": [s.dict() for s in swings[-10:]],
        }

    async def detect_silver_bullet_func(symbol: str):
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}
        candles_dict = market_service.convert_to_dicts(candles)
        return smc_service.detect_silver_bullet(symbol, candles_dict)

    async def detect_judas_swing_func(symbol: str):
        candles = await market_service.get_history(symbol, "1mo", "1h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}
        candles_dict = market_service.convert_to_dicts(candles)
        liquidity = smc_service.detect_liquidity_zones(candles_dict)
        return smc_service.detect_judas_swing(symbol, candles_dict, liquidity)

    async def analyze_power_of_3_func(symbol: str):
        candles = await market_service.get_history(symbol, "3mo", "4h")
        if not candles:
            return {"error": f"Failed to fetch data for {symbol}"}
        candles_dict = market_service.convert_to_dicts(candles)
        return smc_service.analyze_power_of_3(symbol, candles_dict)

    # SMC - simplified
    async def analyze_smc_func(symbol: str, timeframe: str = "1h"):
        try:
            candles = await market_service.get_history(symbol, "1mo", timeframe)
            if not candles:
                return {"error": f"Failed to fetch data for {symbol}"}
            candles_dict = market_service.convert_to_dicts(candles)
            current_price = candles[-1].close if candles else 0
            return {
                "symbol": symbol,
                "current_price": round(current_price, 5),
                "candles_fetched": len(candles),
                "timeframe": timeframe,
            }
        except Exception as e:
            return {"error": str(e)}

    # Register all async functions
    async_tools = {
        "analyze_cot": analyze_cot,
        "get_cot_signal": get_cot_signal,
        "get_commercial_position": get_commercial_position,
        "analyze_sentiment": analyze_sentiment_func,
        "get_composite_sentiment": get_composite_sentiment_func,
        "get_options_sentiment": get_options_sentiment_func,
        "scan_all_strategies": scan_all_strategies_func,
        "scan_market": scan_market_func,
        "get_market_summary": get_market_summary_func,
        "get_order_blocks": get_order_blocks_func,
        "get_fair_value_gaps": get_fair_value_gaps_func,
        "get_market_structure": get_market_structure_func,
        "detect_silver_bullet": detect_silver_bullet_func,
        "detect_judas_swing": detect_judas_swing_func,
        "analyze_power_of_3": analyze_power_of_3_func,
        "analyze_smc": analyze_smc_func,
    }

    all_tools = list(TOOL_FUNCTIONS.keys()) + list(async_tools.keys())

    def handle_tool_call():
        data = request.get_json()
        tool_name = data.get("name")
        arguments = data.get("arguments", {})

        # Check async tools first
        if tool_name in async_tools:
            try:
                func = async_tools[tool_name]
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    result = loop.run_until_complete(func(**arguments))
                finally:
                    loop.close()
                result = safe_dict(result)
                return jsonify(result)
            except Exception as e:
                return jsonify({"error": str(e)})

        # Sync tools
        if tool_name not in TOOL_FUNCTIONS:
            return jsonify({"error": f"Tool {tool_name} not found"}), 404

        try:
            func = TOOL_FUNCTIONS[tool_name]
            result = func(**arguments)
            result = safe_dict(result)
            return jsonify(result)
        except Exception as e:
            import traceback

            return jsonify({"error": str(e), "trace": traceback.format_exc()[-500:]})

    app.add_url_rule("/tools/call", view_func=handle_tool_call, methods=["POST"])

    @app.route("/tools", methods=["GET"])
    def list_tools():
        return jsonify({"tools": [{"name": name} for name in all_tools]})

    port = int(os.getenv("MCP_PORT", "8000"))
    print(f"Starting Flask wrapper on port {port}...")
    print(f"Registered tools: {list(TOOL_FUNCTIONS.keys())}")

if __name__ == "__main__":
    port = int(os.getenv("MCP_PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
