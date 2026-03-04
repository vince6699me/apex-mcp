"""
Sentiment Analysis Service for Apex-MCP
"""

import random
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..types.analysis import (
    SentimentData, CompositeSentiment, FearGreedIndex, 
    OptionsSentiment, SentimentSignal
)

logger = logging.getLogger(__name__)


# Sentiment source weights
SENTIMENT_WEIGHTS = {
    "twitter": 0.15,
    "reddit": 0.1,
    "news": 0.2,
    "cot": 0.35,
    "options": 0.2
}


class SentimentAnalysisService:
    """Enhanced Sentiment Analysis Service"""
    
    def __init__(self):
        pass
    
    def calculate_fear_greed_index(
        self,
        volatility: float,
        momentum: float,
        call_put_ratio: float,
        social_sentiment: float,
        surveys: float
    ) -> FearGreedIndex:
        """Calculate Fear & Greed Index"""
        
        components = {
            "volatility": min(100, max(0, volatility)),
            "momentum": min(100, max(0, momentum)),
            "call_put_ratio": min(100, max(0, call_put_ratio * 50)),
            "social_sentiment": min(100, max(0, (social_sentiment + 100) / 2)),
            "surveys": min(100, max(0, surveys))
        }
        
        # Weighted average (inverse volatility for fear)
        value = (
            (100 - components["volatility"]) * 0.2 +
            components["momentum"] * 0.25 +
            components["call_put_ratio"] * 0.15 +
            components["social_sentiment"] * 0.25 +
            components["surveys"] * 0.15
        )
        
        value = round(value, 1)
        
        if value < 25:
            label = "Extreme Fear"
        elif value < 45:
            label = "Fear"
        elif value < 55:
            label = "Neutral"
        elif value < 75:
            label = "Greed"
        else:
            label = "Extreme Greed"
        
        return FearGreedIndex(
            value=value,
            label=label,
            components=components,
            timestamp=int(datetime.utcnow().timestamp() * 1000)
        )
    
    def analyze_options_sentiment(
        self,
        symbol: str,
        put_volume: int,
        call_volume: int,
        historical_ratios: List[float] = None
    ) -> OptionsSentiment:
        """Analyze options market sentiment"""
        
        if historical_ratios is None:
            historical_ratios = [random.uniform(0.7, 1.3) for _ in range(20)]
        
        put_call_ratio = put_volume / call_volume if call_volume > 0 else 1
        
        # Calculate percentile
        sorted_ratios = sorted(historical_ratios)
        percentile = 50
        for i, r in enumerate(sorted_ratios):
            if r >= put_call_ratio:
                percentile = (i / len(sorted_ratios)) * 100
                break
        
        sentiment = "neutral"
        if put_call_ratio > 1.2:
            sentiment = "bearish"
        elif put_call_ratio < 0.8:
            sentiment = "bullish"
        
        return OptionsSentiment(
            symbol=symbol,
            put_call_ratio=round(put_call_ratio, 3),
            put_volume=put_volume,
            call_volume=call_volume,
            put_call_ratio_percentile=round(percentile, 1),
            sentiment=sentiment,
            iv_percentile=50,  # Would need real IV data
            max_pain=0  # Would need options chain
        )
    
    def analyze_text_sentiment(self, texts: List[str]) -> Dict[str, Any]:
        """Analyze sentiment from text"""
        
        if not texts:
            return {
                "sentiment_score": 0,
                "confidence": 0,
                "keywords": [],
                "trending": False
            }
        
        # Bullish keywords
        bullish_kw = [
            "moon", "bullish", "buy", "long", "up", "pump",
            "breakout", "rally", "gain", "profit", "winning",
            "hodl", "accumulate", "support", "bottom", "reversal"
        ]
        
        # Bearish keywords
        bearish_kw = [
            "dump", "bearish", "sell", "short", "down", "crash",
            "breakdown", "selloff", "loss", "fear", "fud",
            "scam", "top", "rejection"
        ]
        
        bullish_count = 0
        bearish_count = 0
        keywords_found = []
        
        for text in texts:
            lower = text.lower()
            for kw in bullish_kw:
                if kw in lower:
                    bullish_count += 1
                    if kw not in keywords_found:
                        keywords_found.append(kw)
            for kw in bearish_kw:
                if kw in lower:
                    bearish_count += 1
                    if kw not in keywords_found:
                        keywords_found.append(kw)
        
        total = bullish_count + bearish_count
        sentiment_score = 0 if total == 0 else round(((bullish_count - bearish_count) / total) * 100, 1)
        
        consensus = total / len(texts) if texts else 0
        confidence = min(100, total * 5)
        trending = len(texts) > 10 and consensus > 0.5
        
        return {
            "sentiment_score": sentiment_score,
            "confidence": round(confidence, 1),
            "keywords": keywords_found[:10],
            "trending": trending
        }
    
    def calculate_composite_sentiment(
        self,
        sources: Dict[str, SentimentData]
    ) -> CompositeSentiment:
        """Calculate weighted composite sentiment"""
        
        total_weight = 0
        weighted_sum = 0
        
        # Twitter
        if "twitter" in sources:
            weighted_sum += sources["twitter"].sentiment_score * SENTIMENT_WEIGHTS["twitter"]
            total_weight += SENTIMENT_WEIGHTS["twitter"]
        
        # Reddit
        if "reddit" in sources:
            weighted_sum += sources["reddit"].sentiment_score * SENTIMENT_WEIGHTS["reddit"]
            total_weight += SENTIMENT_WEIGHTS["reddit"]
        
        # News
        if "news" in sources:
            weighted_sum += sources["news"].sentiment_score * SENTIMENT_WEIGHTS["news"]
            total_weight += SENTIMENT_WEIGHTS["news"]
        
        # COT
        if "cot" in sources:
            weighted_sum += sources["cot"].sentiment_score * SENTIMENT_WEIGHTS["cot"]
            total_weight += SENTIMENT_WEIGHTS["cot"]
        
        # Options
        if "options" in sources:
            weighted_sum += sources["options"].sentiment_score * SENTIMENT_WEIGHTS["options"]
            total_weight += SENTIMENT_WEIGHTS["options"]
        
        overall = 0 if total_weight == 0 else round(weighted_sum / total_weight, 1)
        
        # Sentiment label
        if overall < -60:
            sentiment = "extremeFear"
        elif overall < -20:
            sentiment = "fear"
        elif overall < 20:
            sentiment = "neutral"
        elif overall < 60:
            sentiment = "greed"
        else:
            sentiment = "extremeGreed"
        
        # Confidence
        confidences = [s.confidence for s in sources.values() if hasattr(s, "confidence")]
        confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Divergence detection
        divergence = self.detect_sentiment_divergence(sources)
        
        # Momentum
        momentum = overall * 0.1
        
        # Trend
        trend = "stable"
        if momentum > 5:
            trend = "improving"
        elif momentum < -5:
            trend = "declining"
        
        return CompositeSentiment(
            overall=overall,
            sentiment=sentiment,
            confidence=round(confidence, 1),
            sources=sources,
            divergence=divergence,
            trend=trend,
            momentum=round(momentum, 1)
        )
    
    def detect_sentiment_divergence(self, 
                                   sources: Dict[str, SentimentData]) -> Dict[str, Any]:
        """Detect divergences between sentiment sources"""
        
        # Fear/Greed divergence
        if "twitter" in sources and "cot" in sources:
            social = sources["twitter"].sentiment_score
            cot = sources["cot"].sentiment_score
            
            if (social > 30 and cot < -30) or (social < -30 and cot > 30):
                return {
                    "present": True,
                    "type": "fearGreed",
                    "description": f"Social ({social:+.0f}) diverges from COT ({cot:+.0f})"
                }
        
        return {"present": False, "type": "fearGreed", "description": "No divergence"}
    
    def get_sentiment_signal(self, composite: CompositeSentiment,
                           fear_greed: FearGreedIndex) -> SentimentSignal:
        """Generate sentiment trading signal"""
        
        signal = "Neutral"
        strength = 50
        description = "No clear sentiment signal"
        
        # Extreme conditions
        if composite.sentiment == "extremeFear" and fear_greed.value < 25:
            signal = "Bullish"
            strength = min(90, 70 + (25 - fear_greed.value) / 2)
            description = "Extreme fear - historically good buying opportunity"
        elif composite.sentiment == "extremeGreed" and fear_greed.value > 75:
            signal = "Bearish"
            strength = min(90, 70 + (fear_greed.value - 75) / 2)
            description = "Extreme greed - consider taking profits"
        elif composite.sentiment == "fear" and composite.trend == "improving":
            signal = "Bullish"
            strength = 65
            description = "Fear improving - potential bottom forming"
        elif composite.sentiment == "greed" and composite.trend == "declining":
            signal = "Bearish"
            strength = 65
            description = "Greed declining - top may be near"
        
        return SentimentSignal(
            indicator="Composite Sentiment",
            signal=signal,
            strength=strength,
            value=f"{composite.sentiment} ({composite.overall:+.0f})",
            description=description,
            sentiment_score=composite.overall,
            fear_greed_index=fear_greed.value
        )
    
    async def run_sentiment_analysis(
        self,
        symbol: str,
        tweets: List[str] = None,
        news_headlines: List[str] = None
    ) -> Dict[str, Any]:
        """Run comprehensive sentiment analysis"""
        
        # Analyze text
        twitter_sent = self.analyze_text_sentiment(tweets or [])
        news_sent = self.analyze_text_sentiment(news_headlines or [])
        
        # Create sentiment data
        twitter_data = SentimentData(
            source="twitter",
            symbol=symbol,
            timestamp=int(datetime.utcnow().timestamp() * 1000),
            sentiment_score=twitter_sent["sentiment_score"],
            volume=len(tweets or []),
            confidence=twitter_sent["confidence"],
            keywords=twitter_sent["keywords"],
            trending=twitter_sent["trending"]
        )
        
        news_data = SentimentData(
            source="news",
            symbol=symbol,
            timestamp=int(datetime.utcnow().timestamp() * 1000),
            sentiment_score=news_sent["sentiment_score"],
            volume=len(news_headlines or []),
            confidence=news_sent["confidence"],
            keywords=news_sent["keywords"],
            trending=False
        )
        
        # Options sentiment (simulated)
        options = self.analyze_options_sentiment(
            symbol,
            put_volume=random.randint(1000, 5000),
            call_volume=random.randint(1000, 5000)
        )
        options_data = SentimentData(
            source="options",
            symbol=symbol,
            timestamp=int(datetime.utcnow().timestamp() * 1000),
            sentiment_score=50 if options.sentiment == "neutral" else (80 if options.sentiment == "bullish" else -80),
            volume=options.put_volume + options.call_volume,
            confidence=70,
            keywords=[],
            trending=False
        )
        
        # Calculate composite
        composite = self.calculate_composite_sentiment({
            "twitter": twitter_data,
            "news": news_data,
            "options": options_data
        })
        
        # Fear & Greed
        fear_greed = self.calculate_fear_greed_index(
            volatility=random.uniform(20, 80),
            momentum=random.uniform(30, 70),
            call_put_ratio=options.put_call_ratio,
            social_sentiment=twitter_sent["sentiment_score"],
            surveys=random.uniform(40, 60)
        )
        
        # Signal
        signal = self.get_sentiment_signal(composite, fear_greed)
        
        return {
            "composite": composite,
            "fear_greed": fear_greed,
            "options": options,
            "signal": signal,
            "twitter_sentiment": twitter_sent,
            "news_sentiment": news_sent
        }
