"""
Backtest Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.backtest import BacktestEngine
from ..services.market_data import MarketDataService

backtest_engine = BacktestEngine()
market_service = MarketDataService()


def get_backtest_tools() -> list:
    """Get all backtest tools"""

    @Tool(description="Run a strategy backtest")
    async def backtest_strategy(
        symbol: str,
        strategy: str = "balanced",
        start_date: str = None,
        end_date: str = None,
        initial_balance: float = 10000,
        risk_percent: float = 1.0,
        stop_loss: float = 2.0,
        take_profit: float = 4.0,
    ) -> dict:
        """Run a backtest with specified parameters."""
        from ..types.trading import BacktestConfig

        config = BacktestConfig(
            symbol=symbol,
            start_date=start_date or "2024-01-01",
            end_date=end_date or "2024-12-31",
            timeframe="1h",
            initial_balance=initial_balance,
            risk_percent=risk_percent,
            strategy=strategy,
            max_positions=3,
            stop_loss=stop_loss,
            take_profit=take_profit,
        )

        candles = await market_service.get_history(symbol, "1y", "1h")
        candles_dict = market_service.convert_to_dicts(candles)

        result = await backtest_engine.run_backtest(config, candles_dict)

        return {"config": config.dict(), **result.dict()}

    @Tool(description="Get backtest results")
    async def get_backtest_results() -> dict:
        """Get previous backtest results."""
        return {"message": "No backtests stored yet"}

    return [backtest_strategy, get_backtest_results]
