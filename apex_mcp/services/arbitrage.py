"""
Arbitrage Analysis Service for Apex-MCP
"""

import uuid
import random
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime
from ..types.analysis import (
    PriceData, ArbitrageOpportunity, 
    TriangularArbitrageOpportunity, CorrelationPair
)

logger = logging.getLogger(__name__)


# Arbitrage configuration
ARBITRAGE_CONFIG = {
    "min_spread_percent": 0.1,
    "max_execution_time": 5000,  # ms
    "fee_percent": 0.1,
    "slippage_percent": 0.05,
    "min_profit_percent": 0.05,
    "max_position_size": 10000
}


class ArbitrageService:
    """Arbitrage Analysis Service"""
    
    def __init__(self, config: Dict = None):
        self.config = config or ARBITRAGE_CONFIG
    
    def find_spatial_arbitrage(self, prices: Dict[str, Dict[str, PriceData]]) -> List[ArbitrageOpportunity]:
        """Find spatial arbitrage between exchanges"""
        
        opportunities = []
        
        for symbol, exchanges in prices.items():
            price_list = list(exchanges.values())
            
            if len(price_list) < 2:
                continue
            
            # Find best bid and ask
            best_bid = {"price": 0, "exchange": ""}
            best_ask = {"price": float("inf"), "exchange": ""}
            
            for data in price_list:
                if data.bid > best_bid["price"]:
                    best_bid = {"price": data.bid, "exchange": data.exchange}
                if data.ask < best_ask["price"]:
                    best_ask = {"price": data.ask, "exchange": data.exchange}
            
            # Calculate spread
            spread = best_bid["price"] - best_ask["price"]
            spread_percent = (spread / best_ask["price"]) * 100
            profit_percent = spread_percent - (self.config["fee_percent"] * 2) - self.config["slippage_percent"]
            
            if profit_percent >= self.config["min_profit_percent"]:
                opportunities.append(ArbitrageOpportunity(
                    id=f"spatial-{symbol}-{uuid.uuid4().hex[:8]}",
                    type="spatial",
                    symbol=symbol,
                    exchanges=[p.exchange for p in price_list],
                    buy_exchange=best_ask["exchange"],
                    sell_exchange=best_bid["exchange"],
                    buy_price=best_ask["price"],
                    sell_price=best_bid["price"],
                    spread=spread,
                    spread_percent=round(spread_percent, 4),
                    profit_percent=round(profit_percent, 4),
                    confidence=min(100, profit_percent * 10 + 50),
                    timestamp=int(datetime.utcnow().timestamp() * 1000),
                    expiry=int(datetime.utcnow().timestamp() * 1000) + self.config["max_execution_time"],
                    requires_execution=True
                ))
        
        return sorted(opportunities, key=lambda x: x.profit_percent, reverse=True)
    
    def find_triangular_arbitrage(
        self,
        rates: Dict[str, float],
        base_currency: str = "USD"
    ) -> List[TriangularArbitrageOpportunity]:
        """Find triangular arbitrage in forex/crypto"""
        
        opportunities = []
        currencies = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD"]
        pairs = []
        
        # Generate pairs
        for i in range(len(currencies)):
            for j in range(len(currencies)):
                if i != j:
                    pairs.append((currencies[i], currencies[j]))
        
        # Check triangular combinations
        for c1, c2 in pairs:
            for c2, c3 in pairs:
                if c2 == c3:
                    continue
                for c3, c1_check in pairs:
                    if c3 == c1_check or c1_check != c1:
                        continue
                    
                    rate1 = rates.get(f"{c1}/{c2}")
                    rate2 = rates.get(f"{c2}/{c3}")
                    rate3 = rates.get(f"{c3}/{c1}")
                    
                    if rate1 and rate2 and rate3:
                        initial = 1
                        step1 = initial * rate1
                        step2 = step1 * rate2
                        step3 = step2 * rate3
                        profit_percent = ((step3 - initial) / initial) * 100
                        
                        if profit_percent > self.config["min_profit_percent"]:
                            opportunities.append(TriangularArbitrageOpportunity(
                                id=f"triangular-{c1}-{c2}-{c3}-{uuid.uuid4().hex[:8]}",
                                path=[c1, c2, c3, c1],
                                rates=[rate1, rate2, rate3],
                                buy_exchange="Forex Market",
                                sell_exchange="Forex Market",
                                initial_amount=initial,
                                final_amount=step3,
                                profit_percent=round(profit_percent, 4),
                                confidence=min(100, profit_percent * 5 + 30)
                            ))
        
        return sorted(opportunities, key=lambda x: x.profit_percent, reverse=True)
    
    def find_statistical_arbitrage(
        self,
        prices: Dict[str, List[float]]
    ) -> List[CorrelationPair]:
        """Find statistical arbitrage based on correlations"""
        
        pairs = []
        symbols = list(prices.keys())
        
        for i in range(len(symbols)):
            for j in range(i + 1, len(symbols)):
                s1, s2 = symbols[i], symbols[j]
                p1, p2 = prices[s1], prices[s2]
                
                if len(p1) < 20 or len(p2) < 20:
                    continue
                
                # Calculate correlation
                if len(p1) != len(p2):
                    min_len = min(len(p1), len(p2))
                    p1, p2 = p1[-min_len:], p2[-min_len:]
                
                if len(p1) < 20:
                    continue
                
                # Simple correlation
                mean1, mean2 = sum(p1) / len(p1), sum(p2) / len(p2)
                covariance = sum((x - mean1) * (y - mean2) for x, y in zip(p1, p2)) / len(p1)
                std1, std2 = (sum((x - mean1) ** 2 for x in p1) / len(p1)) ** 0.5, (sum((y - mean2) ** 2 for y in p2) / len(p2)) ** 0.5
                correlation = covariance / (std1 * std2) if std1 * std2 > 0 else 0
                
                if abs(correlation) < 0.5:
                    continue
                
                # Calculate spread statistics
                spreads = [p1[k] / p2[k] for k in range(len(p1))]
                spread_mean = sum(spreads) / len(spreads)
                spread_std = (sum((s - spread_mean) ** 2 for s in spreads) / len(spreads)) ** 0.5
                
                current_spread = spreads[-1]
                z_score = (current_spread - spread_mean) / spread_std if spread_std > 0 else 0
                
                # Direction
                if z_score > 2:
                    direction = "pair_trade"
                elif z_score < -2:
                    direction = "pair_trade"
                elif abs(z_score) < 1:
                    direction = "momentum"
                else:
                    direction = "mean_reversion"
                
                pairs.append(CorrelationPair(
                    symbol1=s1,
                    symbol2=s2,
                    correlation=round(correlation, 3),
                    current_spread=round(current_spread, 4),
                    historical_spread_mean=round(spread_mean, 4),
                    historical_spread_std=round(spread_std, 4),
                    z_score=round(z_score, 2),
                    direction=direction
                ))
        
        return [p for p in pairs if abs(p.z_score) > 1.5]
    
    def generate_summary(self, symbol: str,
                      opportunities: List[ArbitrageOpportunity]) -> str:
        """Generate arbitrage summary"""
        
        if not opportunities:
            return f"No arbitrage opportunities detected for {symbol}. Markets appear efficient."
        
        avg_spread = sum(o.spread_percent for o in opportunities) / len(opportunities)
        
        return (f"Found {len(opportunities)} arbitrage opportunity(ies) for {symbol}. "
                f"Avg spread: {avg_spread:.3f}%. "
                f"Note: These are typically short-lived and require rapid execution.")
    
    async def analyze_arbitrage(self, symbol: str) -> Dict[str, Any]:
        """Run arbitrage analysis for a symbol"""
        
        # Generate simulated exchange prices
        prices = {}
        exchanges = ["Binance", "Coinbase", "Kraken"]
        
        for exchange in exchanges:
            base_price = random.uniform(100, 200)
            prices[f"{symbol}-{exchange}"] = PriceData(
                symbol=symbol,
                exchange=exchange,
                bid=base_price + random.uniform(-0.1, 0.1),
                ask=base_price + random.uniform(-0.05, 0.15),
                last=base_price,
                volume=random.uniform(100000, 1000000),
                timestamp=int(datetime.utcnow().timestamp() * 1000)
            )
        
        # Format for spatial arbitrage
        prices_dict = {symbol: {k: v for k, v in prices.items()}}
        
        spatial = self.find_spatial_arbitrage(prices_dict)
        summary = self.generate_summary(symbol, spatial)
        
        return {
            "symbol": symbol,
            "spatial": spatial[:5],
            "triangular": [],
            "statistical": [],
            "summary": summary
        }
    
    def estimate_max_position(self, opportunity: ArbitrageOpportunity,
                            account_balance: float) -> float:
        """Estimate maximum position size for arbitrage"""
        
        risk_amount = account_balance * 0.01
        risk_per_unit = opportunity.sell_price - opportunity.buy_price
        
        if risk_per_unit <= 0:
            return 0
        
        size_from_risk = risk_amount / risk_per_unit
        return min(size_from_risk, self.config["max_position_size"], account_balance * 0.1)
    
    def is_opportunity_valid(self, opportunity: ArbitrageOpportunity,
                           current_prices: Dict[str, float]) -> bool:
        """Check if arbitrage opportunity is still valid"""
        
        if datetime.utcnow().timestamp() * 1000 > opportunity.expiry:
            return False
        
        return True
