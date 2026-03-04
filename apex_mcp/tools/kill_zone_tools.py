"""
Kill Zone Tools for Apex-MCP
"""

from fastmcp.tools import Tool
from ..services.kill_zone import KillZoneService

kill_zone_service = KillZoneService()


def get_kill_zone_tools() -> list:
    """Get all kill zone tools"""

    @Tool(description="Get currently active kill zone")
    async def get_active_kill_zone() -> dict:
        """Get the currently active trading session/kill zone."""
        zone = kill_zone_service.get_active_kill_zone()
        return zone.dict()

    @Tool(description="Get complete kill zone schedule")
    async def get_kill_zone_schedule() -> dict:
        """Get the complete trading session schedule."""
        schedule = kill_zone_service.get_kill_zone_schedule()
        return {"schedule": [z.dict() for z in schedule]}

    @Tool(description="Get best trading pairs for current session")
    async def get_best_pairs_for_session() -> dict:
        """Get best trading pairs for the current session."""
        pairs = kill_zone_service.get_best_pairs_for_session()
        return {"pairs": pairs, "count": len(pairs)}

    @Tool(description="Get time until next session")
    async def get_time_until_next_session() -> dict:
        """Get time until the next trading session."""
        info = kill_zone_service.get_next_session_info()
        return info

    return [
        get_active_kill_zone,
        get_kill_zone_schedule,
        get_best_pairs_for_session,
        get_time_until_next_session,
    ]
