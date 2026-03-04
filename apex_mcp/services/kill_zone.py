"""
Kill Zone Service for Apex-MCP
"""

import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from ..types.analysis import KillZone

logger = logging.getLogger(__name__)


class KillZoneService:
    """Trading Session/Kill Zone Service"""
    
    # Kill zone definitions (EST timezone)
    KILL_ZONES = [
        {
            "name": "Asian Kill Zone",
            "start": "21:00",
            "end": "04:00",
            "best_pairs": ["USD/JPY", "AUD/JPY", "EUR/JPY", "GBP/JPY"],
            "characteristics": "Lower volatility, range-bound trading, Tokyo session"
        },
        {
            "name": "London Kill Zone",
            "start": "03:00",
            "end": "05:00",
            "best_pairs": ["EUR/USD", "GBP/USD", "EUR/GBP", "USD/CHF"],
            "characteristics": "High liquidity, trend continuation, London open"
        },
        {
            "name": "London Open Kill Zone",
            "start": "02:50",
            "end": "04:00",
            "best_pairs": ["EUR/USD", "GBP/USD", "EUR/GBP", "USD/CHF", "AUD/USD"],
            "characteristics": "Highest volatility, institutional orders, liquidity grabs"
        },
        {
            "name": "New York Kill Zone",
            "start": "08:00",
            "end": "12:00",
            "best_pairs": ["EUR/USD", "GBP/USD", "USD/JPY", "EUR/JPY", "AUD/USD"],
            "characteristics": "High volatility, US session, news reactions"
        },
        {
            "name": "London Close Kill Zone",
            "start": "10:30",
            "end": "11:00",
            "best_pairs": ["EUR/USD", "GBP/USD", "EUR/GBP"],
            "characteristics": "Position closing, liquidity sweeps"
        }
    ]
    
    def __init__(self, timezone: str = "EST"):
        self.timezone = timezone
    
    def get_active_kill_zone(self) -> KillZone:
        """Get currently active kill zone"""
        
        now = self._get_current_time()
        current_time = now.strftime("%H:%M")
        
        for zone in self.KILL_ZONES:
            if self._is_in_zone(current_time, zone["start"], zone["end"]):
                return KillZone(
                    name=zone["name"],
                    start=zone["start"],
                    end=zone["end"],
                    best_pairs=zone["best_pairs"],
                    characteristics=zone["characteristics"],
                    is_active=True
                )
        
        # Return "Off Hours" zone
        return KillZone(
            name="Off Hours",
            start="00:00",
            end="00:00",
            best_pairs=[],
            characteristics="No active trading session",
            is_active=False
        )
    
    def get_kill_zone_schedule(self) -> List[KillZone]:
        """Get full kill zone schedule"""
        
        schedule = []
        now = self._get_current_time()
        current_time = now.strftime("%H:%M")
        
        for zone in self.KILL_ZONES:
            is_active = self._is_in_zone(current_time, zone["start"], zone["end"])
            
            schedule.append(KillZone(
                name=zone["name"],
                start=zone["start"],
                end=zone["end"],
                best_pairs=zone["best_pairs"],
                characteristics=zone["characteristics"],
                is_active=is_active
            ))
        
        return schedule
    
    def get_best_pairs_for_session(self) -> List[str]:
        """Get best trading pairs for current session"""
        
        active_zone = self.get_active_kill_zone()
        return active_zone.best_pairs
    
    def get_time_until_zone(self, zone_name: str) -> Optional[Dict[str, Any]]:
        """Get time until next kill zone"""
        
        now = self._get_current_time()
        current_minutes = now.hour * 60 + now.minute
        
        for zone in self.KILL_ZONES:
            if zone["name"] == zone_name:
                start_parts = zone["start"].split(":")
                start_minutes = int(start_parts[0]) * 60 + int(start_parts[1])
                
                # Handle midnight crossing
                if start_minutes <= current_minutes:
                    next_start = start_minutes + 24 * 60
                else:
                    next_start = start_minutes
                
                minutes_until = next_start - current_minutes
                hours = minutes_until // 60
                mins = minutes_until % 60
                
                return {
                    "zone_name": zone_name,
                    "starts_in": f"{hours}h {mins}m",
                    "start_time": zone["start"],
                    "end_time": zone["end"]
                }
        
        return None
    
    def get_session_characteristics(self, zone_name: str) -> Optional[Dict[str, Any]]:
        """Get characteristics for a specific session"""
        
        for zone in self.KILL_ZONES:
            if zone["name"] == zone_name:
                return {
                    "name": zone["name"],
                    "best_pairs": zone["best_pairs"],
                    "characteristics": zone["characteristics"],
                    "timezone": self.timezone,
                    "best_trading_hours": self._get_best_hours(zone["start"], zone["end"])
                }
        
        return None
    
    def _get_current_time(self) -> datetime:
        """Get current time in specified timezone"""
        # In production, would use pytz or dateutil
        return datetime.now()
    
    def _is_in_zone(self, current: str, start: str, end: str) -> bool:
        """Check if current time is in zone (handles midnight crossing)"""
        
        cur_h, cur_m = int(current.split(":")[0]), int(current.split(":")[1])
        start_h, start_m = int(start.split(":")[0]), int(start.split(":")[1])
        end_h, end_m = int(end.split(":")[0]), int(end.split(":")[1])
        
        cur_min = cur_h * 60 + cur_m
        start_min = start_h * 60 + start_m
        end_min = end_h * 60 + end_m
        
        # Handle zones crossing midnight
        if start_min > end_min:
            return cur_min >= start_min or cur_min <= end_min
        else:
            return start_min <= cur_min <= end_min
    
    def _get_best_hours(self, start: str, end: str) -> List[str]:
        """Get best trading hours within a zone"""
        
        # Returns optimal trading hours (middle of session for consolidation)
        start_h = int(start.split(":")[0])
        end_h = int(end.split(":")[0])
        
        best_start = start_h + 1
        best_end = end_h - 1
        
        if best_start > best_end:
            best_start = start_h
            best_end = end_h
        
        hours = []
        for h in range(max(0, best_start), min(24, best_end + 1)):
            hours.append(f"{h:02d}:00")
        
        return hours if hours else ["Full session"]
    
    def get_next_session_info(self) -> Dict[str, Any]:
        """Get information about next trading session"""
        
        now = self._get_current_time()
        current_minutes = now.hour * 60 + now.minute
        
        next_zone = None
        min_minutes = float("inf")
        
        for zone in self.KILL_ZONES:
            start_parts = zone["start"].split(":")
            start_minutes = int(start_parts[0]) * 60 + int(start_parts[1])
            
            # Handle midnight crossing
            if start_minutes <= current_minutes:
                start_minutes += 24 * 60
            
            if start_minutes > current_minutes and start_minutes < min_minutes:
                min_minutes = start_minutes
                next_zone = zone
        
        if next_zone:
            hours = min_minutes // 60
            mins = min_minutes % 60
            
            return {
                "next_session": next_zone["name"],
                "starts_in": f"{hours}h {mins}m",
                "best_pairs": next_zone["best_pairs"],
                "session_start": next_zone["start"],
                "session_end": next_zone["end"]
            }
        
        return {
            "next_session": "Asian Kill Zone",
            "starts_in": "Tomorrow",
            "best_pairs": ["USD/JPY", "AUD/JPY"],
            "session_start": "21:00",
            "session_end": "04:00"
        }
