"""
Sentiment Analysis Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.sentiment import SentimentAnalysisService

sentiment_service = SentimentAnalysisService()


def get_sentiment_tools() -> list:
    """Get all sentiment analysis tools"""

    @Tool(description="Analyze market sentiment for a symbol")
    async def analyze_sentiment(symbol: str, tweets: list = None) -> dict:
        """Run comprehensive sentiment analysis."""
        result = await sentiment_service.run_sentiment_analysis(symbol, tweets=tweets or [])
        return result

    @Tool(description="Get Fear & Greed Index")
    async def get_fear_greed_index() -> dict:
        """Get current Fear & Greed Index."""
        result = sentiment_service.calculate_fear_greed_index(
            volatility=50, momentum=50, call_put_ratio=1.0, social_sentiment=0, surveys=50
        )
        return result.dict()

    @Tool(description="Get composite sentiment score")
    async def get_composite_sentiment(symbol: str) -> dict:
        """Get weighted composite sentiment."""
        result = await sentiment_service.run_sentiment_analysis(symbol)
        return {"symbol": symbol, **result["composite"].dict()}

    @Tool(description="Get options market sentiment")
    async def get_options_sentiment(symbol: str) -> dict:
        """Analyze options market sentiment (put/call ratio)."""
        result = await sentiment_service.run_sentiment_analysis(symbol)
        return {"symbol": symbol, **result["options"].dict()}

    return [analyze_sentiment, get_fear_greed_index, get_composite_sentiment, get_options_sentiment]
