"""
COT Analysis Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.cot_analysis import COTAnalysisService

cot_service = COTAnalysisService()


def get_cot_tools() -> list:
    """Get all COT analysis tools"""

    @Tool(description="Analyze COT (Commitment of Traders) data")
    async def analyze_cot(symbol: str) -> dict:
        """Analyze COT report - Commercial vs Large Spec positioning."""
        analysis = await cot_service.analyze(symbol)

        return {
            "symbol": symbol,
            "report_date": analysis.report_date,
            "commercial_position": analysis.commercial_position.dict(),
            "large_spec_position": analysis.large_spec_position.dict(),
            "sentiment_analysis": analysis.sentiment_analysis,
            "trade_setups": analysis.trade_setups,
            "divergence": analysis.divergence,
        }

    @Tool(description="Get COT trading signal")
    async def get_cot_signal(symbol: str) -> dict:
        """Generate COT-based trading signal."""
        cot_data = await cot_service.get_cot_data(symbol)
        signal = cot_service.get_signal(cot_data)

        return {"symbol": symbol, **signal.dict()}

    @Tool(description="Get Commercial trader position")
    async def get_commercial_position(symbol: str) -> dict:
        """Get Smart Money (Commercial) positioning analysis."""
        cot_data = await cot_service.get_cot_data(symbol)
        position = cot_service.analyze_position(
            cot_data.commercial_net,
            cot_data.commercial_long,
            cot_data.commercial_short,
            cot_data.total_open_interest,
        )

        return {"symbol": symbol, **position.dict()}

    @Tool(description="Get Large Spec position")
    async def get_large_spec_position(symbol: str) -> dict:
        """Get Large Speculator positioning analysis."""
        cot_data = await cot_service.get_cot_data(symbol)
        position = cot_service.analyze_position(
            cot_data.non_commercial_net,
            cot_data.non_commercial_long,
            cot_data.non_commercial_short,
            cot_data.total_open_interest,
        )

        return {"symbol": symbol, **position.dict()}

    return [analyze_cot, get_cot_signal, get_commercial_position, get_large_spec_position]
