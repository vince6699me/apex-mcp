"""
Backtest Engine Service for Apex-MCP
"""

import uuid
import logging
from datetime import datetime
from typing import Dict, List, Any
from ..types.trading import BacktestConfig, BacktestTrade, BacktestResult

logger = logging.getLogger(__name__)


class BacktestEngine:
    """Strategy Backtesting Engine"""
    
    def __init__(self):
        pass
    
    async def run_backtest(
        self,
        config: BacktestConfig,
        candles: List[Dict[str, Any]]
    ) -> BacktestResult:
        """Run backtest with given configuration"""
        
        trades = []
        equity = [config.initial_balance]
        max_equity = config.initial_balance
        max_drawdown = 0
        
        # Strategy presets
        strategies = {
            "conservative": {
                "ob_quality": "high",
                "fvg_strength": "strong",
                "min_confidence": 75,
                "rr_target": 2.0
            },
            "balanced": {
                "ob_quality": "medium",
                "fvg_strength": "medium",
                "min_confidence": 65,
                "rr_target": 2.0
            },
            "aggressive": {
                "ob_quality": "low",
                "fvg_strength": "weak",
                "min_confidence": 55,
                "rr_target": 3.0
            }
        }
        
        strategy_params = strategies.get(config.strategy, strategies["balanced"])
        
        # Simulate trading
        position = None
        
        for i, candle in enumerate(candles[:-1]):
            if position is None:
                # Look for entry signal
                signal = self._check_entry_signal(candle, candles[i+1], strategy_params)
                
                if signal:
                    sl_pct = config.stop_loss / 100
                    tp_pct = config.take_profit / 100
                    
                    entry_price = candle["close"]
                    stop_loss = entry_price * (1 - sl_pct) if signal["direction"] == "long" else entry_price * (1 + sl_pct)
                    take_profit = entry_price * (1 + tp_pct) if signal["direction"] == "long" else entry_price * (1 - tp_pct)
                    
                    position_size = self._calculate_position_size(
                        equity[-1],
                        config.risk_percent,
                        abs(entry_price - stop_loss)
                    )
                    
                    position = {
                        "entry_price": entry_price,
                        "stop_loss": stop_loss,
                        "take_profit": take_profit,
                        "direction": signal["direction"],
                        "size": position_size,
                        "setup": signal["setup"],
                        "entry_index": i,
                        "entry_time": candle["timestamp"]
                    }
            
            else:
                # Check exit conditions
                exit_price = None
                exit_reason = ""
                
                # Stop loss hit
                if position["direction"] == "long":
                    if candle["low"] <= position["stop_loss"]:
                        exit_price = position["stop_loss"]
                        exit_reason = "stop_loss"
                    elif candle["high"] >= position["take_profit"]:
                        exit_price = position["take_profit"]
                        exit_reason = "take_profit"
                else:
                    if candle["high"] >= position["stop_loss"]:
                        exit_price = position["stop_loss"]
                        exit_reason = "stop_loss"
                    elif candle["low"] <= position["take_profit"]:
                        exit_price = position["take_profit"]
                        exit_reason = "take_profit"
                
                if exit_price:
                    pnl = (exit_price - position["entry_price"]) * position["size"]
                    if position["direction"] == "short":
                        pnl = -pnl
                    
                    trades.append(BacktestTrade(
                        id=f"bt-{uuid.uuid4().hex[:8]}",
                        entry_index=position["entry_index"],
                        exit_index=i,
                        entry_time=position["entry_time"],
                        exit_time=candle["timestamp"],
                        entry_price=position["entry_price"],
                        exit_price=exit_price,
                        direction=position["direction"],
                        pnl=round(pnl, 2),
                        pnl_percent=round((pnl / (position["entry_price"] * position["size"])) * 100, 2),
                        setup=position["setup"],
                        reason=exit_reason,
                        holding_period=0  # Would calculate hours
                    ))
                    
                    # Update equity
                    equity.append(equity[-1] + pnl)
                    
                    # Calculate drawdown
                    max_equity = max(max_equity, equity[-1])
                    drawdown = (max_equity - equity[-1]) / max_equity * 100
                    max_drawdown = max(max_drawdown, drawdown)
                    
                    position = None
        
        # Calculate statistics
        wins = [t for t in trades if t.pnl > 0]
        losses = [t for t in trades if t.pnl < 0]
        
        win_rate = len(wins) / len(trades) * 100 if trades else 0
        total_pnl = sum(t.pnl for t in trades)
        
        avg_win = sum(t.pnl for t in wins) / len(wins) if wins else 0
        avg_loss = abs(sum(t.pnl for t in losses) / len(losses)) if losses else 0
        
        profit_factor = avg_win / avg_loss if avg_loss > 0 else float("inf")
        
        return BacktestResult(
            config=config,
            total_trades=len(trades),
            wins=len(wins),
            losses=len(losses),
            breakevens=0,
            win_rate=round(win_rate, 2),
            profit_factor=round(profit_factor, 2),
            total_pnl=round(total_pnl, 2),
            total_pnl_percent=round((total_pnl / config.initial_balance) * 100, 2),
            average_win=round(avg_win, 2),
            average_loss=round(avg_loss, 2),
            max_drawdown=round(max_drawdown, 2),
            sharpe_ratio=0,  # Would calculate
            sortino_ratio=0,
            average_trade_duration=0,
            best_trade=max(t.pnl for t in trades) if trades else 0,
            worst_trade=min(t.pnl for t in trades) if trades else 0,
            consecutive_wins=0,
            consecutive_losses=0,
            trades=trades
        )
    
    def _check_entry_signal(
        self,
        candle: Dict[str, Any],
        next_candle: Dict[str, Any],
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check for entry signal"""
        
        # Simplified signal detection
        # In production, would use full SMC analysis
        
        is_bullish = candle["close"] > candle["open"]
        
        # Simple momentum signal
        body_size = abs(candle["close"] - candle["open"])
        total_range = candle["high"] - candle["low"]
        
        if total_range == 0:
            return None
        
        body_percent = body_size / total_range
        
        if is_bullish and body_percent > 0.5:
            return {"direction": "long", "setup": "Bullish Candle"}
        elif not is_bullish and body_percent > 0.5:
            return {"direction": "short", "setup": "Bearish Candle"}
        
        return None
    
    def _calculate_position_size(
        self,
        account_balance: float,
        risk_percent: float,
        risk_per_unit: float
    ) -> float:
        """Calculate position size based on risk"""
        
        if risk_per_unit == 0:
            return 0
        
        risk_amount = account_balance * (risk_percent / 100)
        return risk_amount / risk_per_unit
    
    async def optimize_parameters(
        self,
        symbol: str,
        base_config: Dict[str, Any],
        param_ranges: Dict[str, List[Any]]
    ) -> Dict[str, Any]:
        """Optimize strategy parameters"""
        
        best_result = None
        best_params = {}
        
        # Simplified optimization
        for stop_loss in param_ranges.get("stop_loss", [2.0]):
            for take_profit in param_ranges.get("take_profit", [4.0]):
                params = {**base_config, "stop_loss": stop_loss, "take_profit": take_profit}
                
                result = await self.run_backtest(
                    BacktestConfig(**params),
                    []  # Would pass real data
                )
                
                if best_result is None or result.profit_factor > best_result.profit_factor:
                    best_result = result
                    best_params = params
        
        return {
            "best_params": best_params,
            "best_result": best_result
        }
