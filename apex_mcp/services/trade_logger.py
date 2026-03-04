"""
Trade Logger Service for Apex-MCP
"""

import csv
import uuid
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from ..types.trading import TradeLog, TradeStats, BacktestTrade

logger = logging.getLogger(__name__)


class TradeLoggerService:
    """Trade Logging and Performance Tracking Service"""
    
    def __init__(self, data_dir: str = "./data"):
        self.data_dir = data_dir
        self.trades: List[TradeLog] = []
        self._load_trades()
    
    def _load_trades(self):
        """Load trades from storage"""
        try:
            # In production, would load from database
            pass
        except Exception as e:
            logger.error(f"Failed to load trades: {e}")
    
    def log_trade(self, trade_data: Dict[str, Any]) -> TradeLog:
        """Log a new trade"""
        
        now = int(datetime.utcnow().timestamp() * 1000)
        
        trade = TradeLog(
            id=trade_data.get("id", f"trade-{uuid.uuid4().hex[:8]}"),
            symbol=trade_data["symbol"],
            direction=trade_data["direction"],
            entry_time=trade_data["entry_time"],
            entry_price=trade_data["entry_price"],
            stop_loss=trade_data["stop_loss"],
            position_size=trade_data["position_size"],
            risk_amount=trade_data["risk_amount"],
            status=trade_data.get("status", "open"),
            setup=trade_data.get("setup", ""),
            timeframe=trade_data.get("timeframe", "1h"),
            trend=trade_data.get("trend", "ranging"),
            structure=trade_data.get("structure", ""),
            premium_discount=trade_data.get("premium_discount", "equilibrium"),
            notes=trade_data.get("notes", ""),
            created_at=now,
            updated_at=now
        )
        
        self.trades.append(trade)
        self._save_trade(trade)
        
        return trade
    
    def update_trade(self, trade_id: str, updates: Dict[str, Any]) -> Optional[TradeLog]:
        """Update an existing trade"""
        
        for trade in self.trades:
            if trade.id == trade_id:
                for key, value in updates.items():
                    setattr(trade, key, value)
                trade.updated_at = int(datetime.utcnow().timestamp() * 1000)
                
                # Calculate P&L if closed
                if trade.status == "closed" and trade.exit_price:
                    trade.pnl = (trade.exit_price - trade.entry_price) * trade.position_size
                    if trade.direction == "short":
                        trade.pnl = -trade.pnl
                    
                    trade.pnl_percent = (trade.pnl / (trade.entry_price * trade.position_size)) * 100
                    trade.outcome = "win" if trade.pnl > 0 else "loss" if trade.pnl < 0 else "breakeven"
                
                self._save_trade(trade)
                return trade
        
        return None
    
    def close_trade(self, trade_id: str, exit_price: float, 
                    exit_time: int = None) -> Optional[TradeLog]:
        """Close a trade"""
        
        now = int(datetime.utcnow().timestamp() * 1000)
        
        return self.update_trade(trade_id, {
            "status": "closed",
            "exit_price": exit_price,
            "exit_time": exit_time or now
        })
    
    def get_open_trades(self) -> List[TradeLog]:
        """Get all open trades"""
        return [t for t in self.trades if t.status == "open"]
    
    def get_trade_stats(self) -> TradeStats:
        """Calculate comprehensive trade statistics"""
        
        closed_trades = [t for t in self.trades if t.status == "closed"]
        wins = [t for t in closed_trades if t.outcome == "win"]
        losses = [t for t in closed_trades if t.outcome == "loss"]
        breakevens = [t for t in closed_trades if t.outcome == "breakeven"]
        
        total_trades = len(closed_trades)
        win_rate = (len(wins) / total_trades * 100) if total_trades > 0 else 0
        
        total_pnl = sum(t.pnl or 0 for t in closed_trades)
        total_pnl_percent = sum(t.pnl_percent or 0 for t in closed_trades)
        
        avg_win = sum(t.pnl or 0 for t in wins) / len(wins) if wins else 0
        avg_loss = sum(t.pnl or 0 for t in losses) / len(losses) if losses else 0
        
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else float("inf")
        
        # Calculate streaks
        current_streak = 0
        longest_win = 0
        longest_loss = 0
        
        for t in reversed(closed_trades):
            if t.outcome == "win":
                current_streak = current_streak + 1 if current_streak >= 0 else 1
                longest_win = max(longest_win, current_streak)
            else:
                current_streak = current_streak - 1 if current_streak <= 0 else -1
                longest_loss = max(longest_loss, abs(current_streak))
        
        # Calculate R:R
        avg_rr = []
        for t in closed_trades:
            if t.risk_amount and t.pnl and t.pnl > 0:
                avg_rr.append(t.pnl / t.risk_amount)
        avg_risk_reward = sum(avg_rr) / len(avg_rr) if avg_rr else 0
        
        # Best/Worst trades
        best_trade = max((t.pnl or 0 for t in closed_trades), default=0)
        worst_trade = min((t.pnl or 0 for t in closed_trades), default=0)
        
        # Calculate performance by setup
        setup_performance = {}
        for t in closed_trades:
            setup = t.setup or "Unknown"
            if setup not in setup_performance:
                setup_performance[setup] = {"wins": 0, "losses": 0, "total_pnl": 0}
            if t.outcome == "win":
                setup_performance[setup]["wins"] += 1
            else:
                setup_performance[setup]["losses"] += 1
            setup_performance[setup]["total_pnl"] += t.pnl or 0
        
        # Performance by timeframe
        tf_performance = {}
        for t in closed_trades:
            tf = t.timeframe or "Unknown"
            if tf not in tf_performance:
                tf_performance[tf] = {"wins": 0, "losses": 0, "total_pnl": 0}
            if t.outcome == "win":
                tf_performance[tf]["wins"] += 1
            else:
                tf_performance[tf]["losses"] += 1
            tf_performance[tf]["total_pnl"] += t.pnl or 0
        
        return TradeStats(
            total_trades=total_trades,
            wins=len(wins),
            losses=len(losses),
            breakevens=len(breakevens),
            win_rate=round(win_rate, 2),
            total_pnl=round(total_pnl, 2),
            total_pnl_percent=round(total_pnl_percent, 2),
            average_win=round(avg_win, 2),
            average_loss=round(avg_loss, 2),
            profit_factor=round(profit_factor, 2),
            average_risk_reward=round(avg_risk_reward, 2),
            longest_win_streak=longest_win,
            longest_loss_streak=longest_loss,
            current_streak=current_streak,
            average_trade_duration=0,  # Would calculate from timestamps
            best_trade=round(best_trade, 2),
            worst_trade=round(worst_trade, 2),
            setup_performance=setup_performance,
            timeframe_performance=tf_performance,
            kill_zone_performance={}
        )
    
    def get_recent_trades(self, limit: int = 10) -> List[TradeLog]:
        """Get recent trades"""
        return sorted(self.trades, key=lambda t: t.created_at, reverse=True)[:limit]
    
    def get_trades_by_setup(self, setup: str) -> List[TradeLog]:
        """Get trades by setup type"""
        return [t for t in self.trades if t.setup == setup]
    
    def get_trades_by_symbol(self, symbol: str) -> List[TradeLog]:
        """Get trades by symbol"""
        return [t for t in self.trades if t.symbol == symbol]
    
    def export_trades(self, format: str = "csv") -> str:
        """Export trades to specified format"""
        
        if format == "csv":
            return self._export_csv()
        
        return "Unsupported format"
    
    def _export_csv(self) -> str:
        """Export trades to CSV format"""
        
        output = []
        output.append("id,symbol,direction,entry_time,exit_time,entry_price,exit_price,position_size,risk_amount,pnl,pnl_percent,outcome,status,setup,timeframe,trend,structure")
        
        for t in self.trades:
            row = [
                t.id,
                t.symbol,
                t.direction,
                str(t.entry_time),
                str(t.exit_time or ""),
                str(t.entry_price),
                str(t.exit_price or ""),
                str(t.position_size),
                str(t.risk_amount),
                str(t.pnl or ""),
                str(t.pnl_percent or ""),
                t.outcome or "",
                t.status,
                t.setup,
                t.timeframe,
                t.trend,
                t.structure
            ]
            output.append(",".join(row))
        
        return "\n".join(output)
    
    def _save_trade(self, trade: TradeLog):
        """Save trade to storage"""
        try:
            # In production, would save to database
            pass
        except Exception as e:
            logger.error(f"Failed to save trade: {e}")
    
    def calculate_position_size(
        self,
        account_size: float,
        risk_percent: float,
        stop_loss: float,
        entry_price: float
    ) -> Dict[str, Any]:
        """Calculate optimal position size"""
        
        risk_amount = account_size * (risk_percent / 100)
        risk_per_unit = abs(stop_loss - entry_price)
        
        if risk_per_unit == 0:
            return {"shares": 0, "position_size": 0, "risk_amount": 0}
        
        shares = risk_amount / risk_per_unit
        position_size = shares * entry_price
        
        return {
            "method": "fixed_fractional",
            "account_size": account_size,
            "risk_percent": risk_percent,
            "stop_loss": stop_loss,
            "entry_price": entry_price,
            "shares": round(shares, 2),
            "position_size": round(position_size, 2),
            "risk_amount": round(risk_amount, 2)
        }
    
    def add_journal_entry(self, trade_id: str, notes: str, lessons: List[str] = None):
        """Add journal entry to a trade"""
        
        for trade in self.trades:
            if trade.id == trade_id:
                trade.notes = notes
                trade.lessons = lessons or []
                trade.updated_at = int(datetime.utcnow().timestamp() * 1000)
                break
