"""
Market Scan Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.intelligence import AIIntelligenceService

intelligence_service = AIIntelligenceService()


def get_scan_tools() -> list:
    """Get all market scanning tools"""

    @Tool(description="Scan all strategies on a symbol")
    async def scan_all_strategies(symbol: str) -> dict:
        """Run comprehensive analysis using all strategies."""
        result = await intelligence_service.analyze_all_strategies(symbol)
        return result

    @Tool(description="Scan multiple symbols for opportunities")
    async def scan_market(symbols: list) -> dict:
        """Scan multiple symbols for trading opportunities."""
        result = await intelligence_service.scan_all_strategies(symbols)
        return result

    @Tool(description="Get quick market summary")
    async def get_market_summary(symbol: str) -> dict:
        """Get quick market summary for a symbol."""
        result = await intelligence_service.get_market_summary(symbol)
        return result

    return [scan_all_strategies, scan_market, get_market_summary]
