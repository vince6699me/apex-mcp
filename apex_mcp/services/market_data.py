"""
Market Data Service for Apex-MCP
"""

import yfinance
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from ..types.market import OHLCV, Quote

logger = logging.getLogger(__name__)


class MarketDataService:
    """Market Data Fetching Service"""
    
    def __init__(self):
        self.cache = {}
        self.cache_duration = 60  # seconds
    
    async def get_history(
        self,
        symbol: str,
        period: str = "1mo",
        interval: str = "1h"
    ) -> List[OHLCV]:
        """Fetch historical price data using yfinance"""
        
        try:
            ticker = yfinance.Ticker(symbol)
            hist = ticker.history(period=period, interval=interval)
            
            candles = []
            for idx, row in hist.iterrows():
                candles.append(OHLCV(
                    timestamp=int(idx.timestamp() * 1000),
                    datetime=idx.to_pydatetime(),
                    open=row["Open"],
                    high=row["High"],
                    low=row["Low"],
                    close=row["Close"],
                    volume=int(row["Volume"])
                ))
            
            return candles
        
        except Exception as e:
            logger.error(f"Failed to fetch history for {symbol}: {e}")
            return []
    
    async def get_quote(self, symbol: str) -> Optional[Quote]:
        """Get real-time quote"""
        
        try:
            ticker = yfinance.Ticker(symbol)
            info = ticker.info
            
            return Quote(
                symbol=symbol,
                price=info.get("currentPrice", 0),
                change=info.get("regularMarketChange", 0),
                change_percent=info.get("regularMarketChangePercent", 0),
                volume=str(info.get("volume", 0)),
                high=info.get("dayHigh", 0),
                low=info.get("dayLow", 0),
                open=info.get("regularMarketOpen", 0),
                previous_close=info.get("previousClose", 0),
                timestamp=int(datetime.utcnow().timestamp() * 1000)
            )
        
        except Exception as e:
            logger.error(f"Failed to fetch quote for {symbol}: {e}")
            return None
    
    async def get_multiple_quotes(self, symbols: List[str]) -> List[Quote]:
        """Get quotes for multiple symbols"""
        
        quotes = []
        for symbol in symbols:
            quote = await self.get_quote(symbol)
            if quote:
                quotes.append(quote)
        return quotes
    
    def convert_to_dicts(self, candles: List[OHLCV]) -> List[Dict[str, Any]]:
        """Convert OHLCV to dict format for analysis"""
        return [
            {
                "timestamp": c.timestamp,
                "open": c.open,
                "high": c.high,
                "low": c.low,
                "close": c.close,
                "volume": c.volume
            }
            for c in candles
        ]
