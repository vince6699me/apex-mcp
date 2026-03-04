"""
Arbitrage Analysis Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.arbitrage import ArbitrageService

arbitrage_service = ArbitrageService()


def get_arbitrage_tools() -> list:
    """Get all arbitrage analysis tools"""

    @Tool(description="Scan for arbitrage opportunities")
    async def scan_arbitrage(symbol: str) -> dict:
        """Scan for arbitrage opportunities across exchanges."""
        result = await arbitrage_service.analyze_arbitrage(symbol)
        return result

    @Tool(description="Find spatial arbitrage opportunities")
    async def find_spatial_arbitrage(symbol: str) -> dict:
        """Find price differences between exchanges."""
        result = await arbitrage_service.analyze_arbitrage(symbol)
        return {
            "symbol": symbol,
            "opportunities": [o.dict() for o in result.get("spatial", [])],
            "count": len(result.get("spatial", [])),
        }

    @Tool(description="Find triangular arbitrage opportunities")
    async def find_triangular_arbitrage(base_currency: str = "USD") -> dict:
        """Find triangular arbitrage in forex/crypto markets."""
        # Simulated rates
        rates = {
            "USD/EUR": 0.92,
            "EUR/GBP": 0.86,
            "GBP/USD": 1.27,
            "USD/JPY": 149.50,
            "EUR/JPY": 127.50,
            "USD/CHF": 0.88,
            "EUR/USD": 0.92,
        }

        opportunities = arbitrage_service.find_triangular_arbitrage(rates, base_currency)
        return {
            "base_currency": base_currency,
            "opportunities": [o.dict() for o in opportunities],
            "count": len(opportunities),
        }

    @Tool(description="Find statistical arbitrage opportunities")
    async def analyze_statistical_arbitrage(symbols: list) -> dict:
        """Analyze correlation-based arbitrage opportunities."""
        # Simplified - would need real price data
        return {
            "symbols": symbols,
            "opportunities": [],
            "message": "Statistical arbitrage requires historical price data",
        }

    return [
        scan_arbitrage,
        find_spatial_arbitrage,
        find_triangular_arbitrage,
        analyze_statistical_arbitrage,
    ]
