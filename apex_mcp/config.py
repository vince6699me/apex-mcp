"""
Configuration for Apex-MCP
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
APP_DIR = Path(__file__).parent.parent
DATA_DIR = APP_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


class Config:
    """Application configuration."""
    
    # Server
    MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
    MCP_PORT = int(os.getenv("MCP_PORT", "8000"))
    MCP_DEBUG = os.getenv("MCP_DEBUG", "false").lower() == "true"
    
    # Market Data
    ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    YAHOO_FINANCE_ENABLED = os.getenv("YAHOO_FINANCE_ENABLED", "true").lower() == "true"
    
    # News
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
    
    # Social
    TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")
    
    # Trading
    DEFAULT_RISK_PERCENT = float(os.getenv("DEFAULT_RISK_PERCENT", "1.0"))
    MAX_POSITION_SIZE = float(os.getenv("MAX_POSITION_SIZE", "10000"))
    MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", "-500"))
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = APP_DIR / os.getenv("LOG_FILE", "apex_mcp.log")
    
    # Data
    TRADE_HISTORY_FILE = DATA_DIR / "trades.csv"
    BACKTEST_RESULTS_DIR = DATA_DIR / "backtests"
    BACKTEST_RESULTS_DIR.mkdir(exist_ok=True)


config = Config()
