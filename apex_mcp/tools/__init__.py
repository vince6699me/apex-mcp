"""
Tools package for Apex-MCP
"""

from .smc_tools import get_smc_tools
from .cot_tools import get_cot_tools
from .sentiment_tools import get_sentiment_tools
from .arbitrage_tools import get_arbitrage_tools
from .trade_tools import get_trade_tools
from .backtest_tools import get_backtest_tools
from .scan_tools import get_scan_tools
from .kill_zone_tools import get_kill_zone_tools


def get_all_tools() -> list:
    """Get all MCP tools."""
    tools = []
    tools.extend(get_smc_tools())
    tools.extend(get_cot_tools())
    tools.extend(get_sentiment_tools())
    tools.extend(get_arbitrage_tools())
    tools.extend(get_trade_tools())
    tools.extend(get_backtest_tools())
    tools.extend(get_scan_tools())
    tools.extend(get_kill_zone_tools())
    return tools
