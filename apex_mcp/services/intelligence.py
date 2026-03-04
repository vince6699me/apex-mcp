"""
AI Intelligence Service for Apex-MCP
"""

import logging
from datetime import datetime
from typing import List, Dict, Any
from .smc_analysis import SMCAnalysisService
from .cot_analysis import COTAnalysisService
from .sentiment import SentimentAnalysisService
from .arbitrage import ArbitrageService
from .kill_zone import KillZoneService
from .market_data import MarketDataService
from .backtest import BacktestEngine
from ..types.analysis import ComprehensiveSignal

logger = logging.getLogger(__name__)


class AIIntelligenceService:
    """Unified AI Intelligence Service"""
    
    def __init__(self):
        self.smc = SMCAnalysisService()
        self.cot = COTAnalysisService()
        self.sentiment = SentimentAnalysisService()
        self.arbitrage = ArbitrageService()
        self.kill_zone = KillZoneService()
        self.market_data = MarketDataService()
        self.backtest = BacktestEngine()
    
    async def analyze_all_strategies(self, symbol: str) -> Dict[str, Any]:
        """Run comprehensive analysis across all strategies"""
        
        # Fetch market data
        candles = await self.market_data.get_history(symbol, "1mo", "1h")
        quotes = await self.market_data.get_quote(symbol)
        
        if not candles:
            return {"error": "Failed to fetch market data"}
        
        candles_dict = self.market_data.convert_to_dicts(candles)
        current_price = candles[-1].close if candles else 0
        
        # Run all analyses
        smc_analysis = await self.smc.analyze(symbol, candles_dict, current_price)
        cot_analysis = await self.cot.analyze(symbol)
        sentiment_analysis = await self.sentiment.run_sentiment_analysis(symbol)
        arbitrage_analysis = await self.arbitrage.analyze_arbitrage(symbol)
        kill_zone = self.kill_zone.get_active_kill_zone()
        
        # Generate comprehensive signal
        signal = self._generate_comprehensive_signal(
            symbol, smc_analysis, cot_analysis, 
            sentiment_analysis, arbitrage_analysis
        )
        
        return {
            "symbol": symbol,
            "timestamp": int(datetime.utcnow().timestamp() * 1000),
            "smc_analysis": smc_analysis.dict() if hasattr(smc_analysis, "dict") else smc_analysis,
            "cot_analysis": cot_analysis.dict() if hasattr(cot_analysis, "dict") else cot_analysis,
            "sentiment_analysis": sentiment_analysis,
            "arbitrage": arbitrage_analysis,
            "kill_zone": kill_zone.dict() if hasattr(kill_zone, "dict") else kill_zone,
            "signal": signal
        }
    
    def _generate_comprehensive_signal(
        self,
        symbol: str,
        smc: Dict[str, Any],
        cot: Dict[str, Any],
        sentiment: Dict[str, Any],
        arbitrage: Dict[str, Any]
    ) -> ComprehensiveSignal:
        """Generate unified signal from all strategies"""
        
        # Get biases
        smc_bias = smc.get("current_bias", "Neutral")
        cot_bias = cot.get("sentiment_analysis", {}).get("overall", "Neutral")
        sent_score = sentiment.get("composite", {}).get("overall", 0)
        sentiment_bias = "Bullish" if sent_score > 20 else "Bearish" if sent_score < -20 else "Neutral"
        
        arbitrage_opps = arbitrage.get("spatial", [])
        
        # Weighted voting
        bullish_score = 0
        bearish_score = 0
        
        if smc_bias == "Bullish":
            bullish_score += 35
        elif smc_bias == "Bearish":
            bearish_score += 35
        
        if cot_bias == "Bullish":
            bullish_score += 35
        elif cot_bias == "Bearish":
            bearish_score += 35
        
        if sentiment_bias == "Bullish":
            bullish_score += 15
        elif sentiment_bias == "Bearish":
            bearish_score += 15
        
        if arbitrage_opps:
            bullish_score += 15
        
        if bullish_score > bearish_score:
            overall_bias = "Bullish"
            confidence = min(90, 50 + (bullish_score - bearish_score))
        elif bearish_score > bullish_score:
            overall_bias = "Bearish"
            confidence = min(90, 50 + (bearish_score - bullish_score))
        else:
            overall_bias = "Neutral"
            confidence = 50
        
        priority = "high" if confidence > 75 else "medium" if confidence > 55 else "low"
        
        return ComprehensiveSignal(
            symbol=symbol,
            timestamp=int(datetime.utcnow().timestamp() * 1000),
            smc={"bias": smc_bias, "trend_strength": smc.get("trend_strength", 50)},
            cot={"sentiment": cot_bias, "confidence": cot.get("sentiment_analysis", {}).get("confidence", 50)},
            sentiment={"composite_score": sent_score, "fear_greed": sentiment.get("fear_greed", {}).get("value", 50)},
            arbitrage={"opportunities": len(arbitrage_opps)},
            overall_bias=overall_bias,
            overall_confidence=confidence,
            priority=priority
        )
    
    async def scan_all_strategies(self, symbols: List[str]) -> Dict[str, Any]:
        """Scan multiple symbols with all strategies"""
        
        results = []
        
        for symbol in symbols:
            try:
                analysis = await self.analyze_all_strategies(symbol)
                results.append({
                    "symbol": symbol,
                    "analysis": analysis
                })
            except Exception as e:
                logger.error(f"Failed to analyze {symbol}: {e}")
                results.append({
                    "symbol": symbol,
                    "error": str(e)
                })
        
        # Sort by confidence
        valid_results = [r for r in results if "error" not in r]
        valid_results.sort(
            key=lambda x: x["analysis"]["signal"]["overall_confidence"] 
            if isinstance(x["analysis"], dict) and "signal" in x["analysis"] 
            else 0,
            reverse=True
        )
        
        return {
            "results": valid_results,
            "timestamp": int(datetime.utcnow().timestamp() * 1000)
        }
    
    async def get_market_summary(self, symbol: str) -> Dict[str, Any]:
        """Get quick market summary"""
        
        quote = await self.market_data.get_quote(symbol)
        candles = await self.market_data.get_history(symbol, "5d", "1h")
        
        kill_zone = self.kill_zone.get_active_kill_zone()
        
        return {
            "symbol": symbol,
            "quote": quote.dict() if quote else None,
            "candles_count": len(candles),
            "kill_zone": kill_zone.dict() if hasattr(kill_zone, "dict") else kill_zone,
            "timestamp": int(datetime.utcnow().timestamp() * 1000)
        }
