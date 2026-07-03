# Trading Bot — Binance Futures Testnet (USDT-M)

A simplified CLI trading bot that places **Market** and **Limit** orders on
Binance Futures Testnet, with input validation, structured logging, and
clean error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance client wrapper (all API calls live here)
    orders.py           # Order placement orchestration + output formatting
    validators.py        # CLI input validation
    logging_config.py    # Centralized logging setup
  cli.py                 # CLI entry point (argparse)
  logs/
    trading_bot.log       # Generated at runtime
  .env.example
  requirements.txt
  README.md
```

## Setup

### 1. Create a Binance Futures Testnet account
- Go to https://testnet.binancefuture.com
- Register / log in with a GitHub account (this is a separate account from
  regular Binance — it uses fake funds for testing)

### 2. Generate API credentials
- On the testnet site, go to **API Key** management
- Generate an API Key and Secret Key
- Keep these safe — do not commit them anywhere

### 3. Clone/download this repo and install dependencies

```bash
git clone <your-repo-url>
cd trading_bot
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure credentials
Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

The `.env` file is loaded automatically via `python-dotenv` and is excluded
from git via `.gitignore`.

## How to Run

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

### CLI Arguments

| Argument     | Required          | Description                              |
|--------------|--------------------|-------------------------------------------|
| `--symbol`   | yes                | Trading pair, e.g. `BTCUSDT`              |
| `--side`     | yes                | `BUY` or `SELL`                            |
| `--type`     | yes                | `MARKET` or `LIMIT`                        |
| `--quantity` | yes                | Order quantity (float, > 0)               |
| `--price`    | required for LIMIT | Limit price (float, > 0)                  |

Invalid input (bad symbol format, negative quantity, missing price for a
LIMIT order, etc.) is rejected before any API call is made, with a clear
error message printed to the console.

## Sample Output

```
--- Order Request Summary ---
  Symbol:     BTCUSDT
  Side:       BUY
  Type:       MARKET
  Quantity:   0.01
------------------------------

--- Order Response ---
  Order ID:      123456789
  Status:        FILLED
  Executed Qty:  0.01
  Avg Price:     60123.40
-----------------------

✅ Order placed successfully.
```

## Logging

Every API request, response, and error is logged to `logs/trading_bot.log`
(rotating, 5MB per file, 3 backups kept). Console output shows INFO-level
messages only, keeping the terminal clean while the log file retains full
DEBUG detail for auditing.

Example log lines:

```
2026-07-03 10:15:02 | INFO     | trading_bot | CLI invoked with: symbol=BTCUSDT side=BUY type=MARKET quantity=0.01 price=None
2026-07-03 10:15:02 | INFO     | trading_bot | Sending order request: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-07-03 10:15:03 | INFO     | trading_bot | Order response received: {'orderId': 123456789, 'status': 'FILLED', ...}
```

## Error Handling

The bot handles and logs these failure categories distinctly:
- **Invalid input** — caught before any network call (`validators.py`)
- **Binance API errors** — e.g. insufficient testnet balance, invalid
  symbol, rate limits (`BinanceAPIException` / `BinanceOrderException`)
- **Network failures** — connection errors, timeouts
- **Missing credentials** — clear message if `.env` is not configured
- **Unexpected errors** — caught as a final fallback and logged with a full
  traceback via `logger.exception(...)`

## Assumptions

- Only **USDT-M Futures** symbols are supported (symbols must end in `USDT`).
- LIMIT orders use `timeInForce=GTC` (Good-Til-Cancelled) since the task
  spec didn't require configurable time-in-force.
- Quantity/price precision (tick size, lot size) is assumed to already
  match the symbol's exchange filters — the bot does not auto-round to
  exchange step sizes, since that's outside the "simplified" scope.
- One-way position mode is assumed on the testnet account (default). If
  hedge mode is enabled on your testnet account, order calls may need a
  `positionSide` parameter, which isn't included here.
- API keys are read from environment variables / `.env` only — no
  interactive key entry, to keep secrets out of shell history.

## Bonus Ideas (not implemented, noted for future work)

- Stop-Limit order type support (`STOP` order type via the same client
  wrapper, just extending `validators.py` and `orders.py`)
- Richer CLI UX using `Typer`/`Click` with interactive prompts
- A minimal web UI on top of `bot/orders.py` (the layer is already UI-agnostic)
