# Apex-MCP: Multi-Strategy Trading Analysis Server

A FastMCP server providing AI-powered trading analysis tools for Smart Money Concepts, COT analysis, Sentiment analysis, and Arbitrage detection.

## Features

- **SMC Analysis**: Order Blocks, Fair Value Gaps, Liquidity Zones, Market Structure
- **COT Analysis**: Commercial vs Large Spec positioning, contrarian signals
- **Sentiment Analysis**: Fear & Greed Index, composite sentiment
- **Arbitrage**: Spatial, triangular, and statistical arbitrage detection
- **Trade Logging**: Track trades with P&L and statistics
- **Backtesting**: Strategy testing with historical data
- **Kill Zones**: Trading session timing

## Installation

```bash
# Using uv (recommended)
uv venv
uv pip install -e .

# Or using pip
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

pip install -e .
```

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
# Edit .env with your API keys
```

## Usage

### Run HTTP Server

```bash
python -m apex_mcp.server
# Server runs on http://localhost:8000
```

### HTTP API Endpoints

- `GET /health` - Health check
- `GET /tools` - List available tools
- `POST /tools/call` - Call a tool

```bash
# Health check
curl http://localhost:8000/health

# List tools
curl http://localhost:8000/tools

# Call a tool
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_server_info", "arguments": {}}'
```

### Run as MCP Server (stdio mode)

```bash
python -c "from apex_mcp.server import mcp; import asyncio; asyncio.run(mcp.run_stdio_async())"
```

### Available Tools

```python
# SMC Analysis
analyze_smc("AAPL", timeframe="1h")
get_order_blocks("BTC")
get_fair_value_gaps("TSLA")
get_market_structure("NVDA")
detect_silver_bullet("AMD")
detect_judas_swing("META")
analyze_power_of_3("SPY")

# COT Analysis
analyze_cot("ES")
get_cot_signal("GC")
get_commercial_position("CL")

# Sentiment Analysis
analyze_sentiment("BTC", tweets=[...])
get_fear_greed_index()
get_composite_sentiment("ETH")
get_options_sentiment("SPY")

# Arbitrage
scan_arbitrage("BTC")
find_spatial_arbitrage("ETH")
find_triangular_arbitrage("USD")

# Trade Management
log_trade(symbol="AAPL", direction="long", entry_price=150, stop_loss=145, position_size=100)
close_trade("trade-id", exit_price=155)
get_trade_stats()
get_open_trades()

# Backtesting
backtest_strategy(symbol="AAPL", strategy="balanced", initial_balance=10000)

# Market Scanning
scan_all_strategies("AAPL")
scan_market(["AAPL", "TSLA", "NVDA"])
get_market_summary("SPY")

# Kill Zones
get_active_kill_zone()
get_kill_zone_schedule()
get_best_pairs_for_session()
```

## API Keys (Optional)

- **AlphaVantage**: For real stock quotes
- **NewsAPI**: For market news sentiment
- **Twitter**: For social sentiment

Yahoo Finance is enabled by default (free).

## Project Structure

```
apex-mcp/
├── apex_mcp/
│   ├── __init__.py
│   ├── server.py           # FastMCP server
│   ├── config.py           # Configuration
│   ├── types/             # Type definitions
│   │   ├── market.py      # OHLCV, Quote types
│   │   ├── smc.py        # SMC types
│   │   ├── trading.py     # Trade types
│   │   └── analysis.py   # Analysis types
│   ├── services/          # Business logic
│   │   ├── smc_analysis.py
│   │   ├── cot_analysis.py
│   │   ├── sentiment.py
│   │   ├── arbitrage.py
│   │   ├── kill_zone.py
│   │   ├── trade_logger.py
│   │   ├── backtest.py
│   │   ├── market_data.py
│   │   └── intelligence.py
│   ├── tools/             # MCP tools
│   │   ├── smc_tools.py
│   │   ├── cot_tools.py
│   │   ├── sentiment_tools.py
│   │   ├── arbitrage_tools.py
│   │   ├── trade_tools.py
│   │   ├── backtest_tools.py
│   │   ├── scan_tools.py
│   │   └── kill_zone_tools.py
│   └── utils/             # Utilities
│       ├── indicators.py
│       └── patterns.py
├── pyproject.toml
├── requirements.txt
├── .env.example
└── README.md
```

## Dependencies

- fastmcp >= 0.2.0
- pydantic >= 2.0
- numpy >= 1.24
- pandas >= 2.0
- requests >= 2.31
- python-dotenv >= 1.0
- yfinance >= 0.2
- flask >= 2.0
- aiohttp >= 3.9

## License

MIT
