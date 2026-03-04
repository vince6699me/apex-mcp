"""
Trade Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.trade_logger import TradeLoggerService

trade_service = TradeLoggerService()


def get_trade_tools() -> list:
    """Get all trade management tools"""

    @Tool(description="Log a new trade")
    async def log_trade(
        symbol: str,
        direction: str,
        entry_price: float,
        stop_loss: float,
        position_size: float,
        setup: str = "",
        timeframe: str = "1h",
    ) -> dict:
        """Log a new trade with entry details."""
        now = int(__import__("datetime").datetime.utcnow().timestamp() * 1000)
        risk_amount = abs(entry_price - stop_loss) * position_size

        trade = await trade_service.log_trade(
            {
                "symbol": symbol,
                "direction": direction,
                "entry_price": entry_price,
                "stop_loss": stop_loss,
                "position_size": position_size,
                "risk_amount": risk_amount,
                "entry_time": now,
                "setup": setup,
                "timeframe": timeframe,
            }
        )

        return {"trade": trade.dict()}

    @Tool(description="Close an open trade")
    async def close_trade(trade_id: str, exit_price: float) -> dict:
        """Close an open trade and calculate P&L."""
        trade = await trade_service.close_trade(trade_id, exit_price)
        if trade:
            return {"trade": trade.dict()}
        return {"error": "Trade not found"}

    @Tool(description="Get trade statistics")
    async def get_trade_stats() -> dict:
        """Get comprehensive trade statistics."""
        stats = trade_service.get_trade_stats()
        return stats.dict()

    @Tool(description="Get open trades")
    async def get_open_trades() -> dict:
        """Get all open trades."""
        trades = trade_service.get_open_trades()
        return {"trades": [t.dict() for t in trades], "count": len(trades)}

    @Tool(description="Calculate position size")
    async def calculate_position_size(
        account_size: float, risk_percent: float, stop_loss: float, entry_price: float
    ) -> dict:
        """Calculate optimal position size."""
        result = trade_service.calculate_position_size(
            account_size, risk_percent, stop_loss, entry_price
        )
        return result

    @Tool(description="Export trades to CSV")
    async def export_trades(format: str = "csv") -> dict:
        """Export trades to specified format."""
        data = trade_service.export_trades(format)
        return {"data": data}

    return [
        log_trade,
        close_trade,
        get_trade_stats,
        get_open_trades,
        calculate_position_size,
        export_trades,
    ]
