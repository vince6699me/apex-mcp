"""
Apex-MCP: Multi-Strategy Trading Analysis MCP Server

A comprehensive trading intelligence platform providing:
- Smart Money Concepts (SMC) Analysis
- Commitment of Traders (COT) Analysis
- Enhanced Sentiment Analysis
- Arbitrage Detection
- Trade Logging & Backtesting
"""

__version__ = "1.0.0"
__author__ = "Vincent"

from .server import mcp

__all__ = ["mcp"]
