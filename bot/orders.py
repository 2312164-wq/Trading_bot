"""
orders.py
Order placement orchestration: validates input, calls the client,
formats output, and handles/logs errors. Kept separate from the CLI
layer so this logic is reusable (e.g. from a future web UI or tests).
"""

from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import ConnectionError, Timeout, RequestException

from bot.client import BinanceFuturesTestnetClient
from bot.validators import validate_order_params
from bot.logging_config import get_logger

logger = get_logger()


class OrderResult:
    """Simple container for a formatted order outcome, used by the CLI layer."""

    def __init__(self, success: bool, message: str, raw_response: dict = None):
        self.success = success
        self.message = message
        self.raw_response = raw_response or {}


def print_order_summary(params: dict) -> None:
    print("\n--- Order Request Summary ---")
    print(f"  Symbol:     {params['symbol']}")
    print(f"  Side:       {params['side']}")
    print(f"  Type:       {params['order_type']}")
    print(f"  Quantity:   {params['quantity']}")
    if params["order_type"] in ("LIMIT", "STOP_LIMIT"):
        print(f"  Price:      {params['price']}")
    if params["order_type"] == "STOP_LIMIT":
        print(f"  Stop Price: {params['stop_price']}")
    print("------------------------------\n")


def print_order_response(response: dict) -> None:
    print("--- Order Response ---")
    print(f"  Order ID:      {response.get('orderId')}")
    print(f"  Status:        {response.get('status')}")
    print(f"  Executed Qty:  {response.get('executedQty')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"  Avg Price:     {avg_price}")
    print("-----------------------\n")


def _print_table(headers: list[str], rows: list[list[str]]) -> None:
    column_widths = [len(header) for header in headers]

    for row in rows:
        for index, item in enumerate(row):
            column_widths[index] = max(column_widths[index], len(str(item)))

    header_line = " | ".join(
        header.ljust(column_widths[index]) for index, header in enumerate(headers)
    )
    separator = "-+-".join("-" * width for width in column_widths)

    print(header_line)
    print(separator)

    for row in rows:
        print(" | ".join(str(item).ljust(column_widths[index]) for index, item in enumerate(row)))

    print()


def _handle_api_errors(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error("Binance API error: %s", str(e))
            print(f"❌ Binance API error: {e}\n")
            return OrderResult(success=False, message=f"Binance API error: {e}")

        except (ConnectionError, Timeout, RequestException) as e:
            logger.error("Network error: %s", str(e))
            print(f"❌ Network error: {e}\n")
            return OrderResult(success=False, message=f"Network error: {e}")

        except EnvironmentError as e:
            logger.error("Missing credentials: %s", str(e))
            print(f"❌ {e}\n")
            return OrderResult(success=False, message=str(e))

        except Exception as e:
            logger.exception("Unexpected error")
            print(f"❌ Unexpected error: {e}\n")
            return OrderResult(success=False, message=f"Unexpected error: {e}")

    return wrapper


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
    client: BinanceFuturesTestnetClient = None,
) -> OrderResult:
    """
    Validates input, places the order via the Binance testnet client,
    prints a clean summary/response, and returns an OrderResult.
    """
    try:
        params = validate_order_params(symbol, side, order_type, quantity, price, stop_price)
    except ValueError as e:
        logger.warning("Input validation failed: %s", str(e))
        print(f"❌ Invalid input: {e}")
        return OrderResult(success=False, message=str(e))

    print_order_summary(params)

    try:
        client = client or BinanceFuturesTestnetClient()
        response = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"],
        )
        print_order_response(response)
        print("✅ Order placed successfully.\n")
        return OrderResult(success=True, message="Order placed successfully.", raw_response=response)

    except (BinanceAPIException, BinanceOrderException) as e:
        logger.error("Order failed (Binance API error): %s", str(e))
        print(f"❌ Order failed: Binance API error - {e}\n")
        return OrderResult(success=False, message=f"Binance API error: {e}")

    except (ConnectionError, Timeout, RequestException) as e:
        logger.error("Order failed (network error): %s", str(e))
        print(f"❌ Order failed: Network error - {e}\n")
        return OrderResult(success=False, message=f"Network error: {e}")

    except EnvironmentError as e:
        logger.error("Order failed (missing credentials): %s", str(e))
        print(f"❌ Order failed: {e}\n")
        return OrderResult(success=False, message=str(e))

    except Exception as e:
        logger.exception("Order failed (unexpected error)")
        print(f"❌ Order failed: Unexpected error - {e}\n")
        return OrderResult(success=False, message=f"Unexpected error: {e}")


@_handle_api_errors
def get_order_status(
    symbol: str,
    order_id: int,
    client: BinanceFuturesTestnetClient = None,
) -> OrderResult:
    """
    Retrieve and display a futures order status.
    """
    client = client or BinanceFuturesTestnetClient()
    response = client.get_order_status(symbol=symbol, order_id=order_id)

    headers = [
        "Symbol",
        "Order ID",
        "Status",
        "Executed Qty",
        "Avg Price",
        "Side",
        "Type",
    ]
    rows = [
        [
            response.get("symbol", "N/A"),
            response.get("orderId", "N/A"),
            response.get("status", "N/A"),
            response.get("executedQty", "N/A"),
            response.get("avgPrice", "N/A"),
            response.get("side", "N/A"),
            response.get("type", "N/A"),
        ]
    ]

    print("\n--- Order Status ---")
    _print_table(headers, rows)
    return OrderResult(success=True, message="Order status retrieved.", raw_response=response)


@_handle_api_errors
def cancel_order(
    symbol: str,
    order_id: int,
    client: BinanceFuturesTestnetClient = None,
) -> OrderResult:
    """
    Cancel an existing futures order.
    """
    client = client or BinanceFuturesTestnetClient()
    response = client.cancel_order(symbol=symbol, order_id=order_id)

    print("\n✅ Order canceled successfully.")
    print(f"  Symbol:   {response.get('symbol', 'N/A')}")
    print(f"  Order ID: {response.get('orderId', 'N/A')}\n")

    return OrderResult(success=True, message="Order canceled successfully.", raw_response=response)


@_handle_api_errors
def get_balance(
    client: BinanceFuturesTestnetClient = None,
) -> OrderResult:
    """
    Retrieve and display futures wallet balance.
    """
    client = client or BinanceFuturesTestnetClient()
    response = client.get_balance()

    headers = [
        "Asset",
        "Wallet Balance",
        "Available Balance",
        "Unrealized PNL",
    ]
    rows = [
        [
            row.get("asset", "N/A"),
            row.get("walletBalance", "N/A"),
            row.get("availableBalance", "N/A"),
            row.get("unrealizedProfit", "N/A"),
        ]
        for row in response
    ]

    print("\n--- Futures Wallet Balance ---")
    _print_table(headers, rows)
    return OrderResult(success=True, message="Balance retrieved.", raw_response={"balance": response})


@_handle_api_errors
def get_positions(
    client: BinanceFuturesTestnetClient = None,
) -> OrderResult:
    """
    Retrieve and display open futures positions.
    """
    client = client or BinanceFuturesTestnetClient()
    response = client.get_positions()

    filtered_positions = [
        pos
        for pos in response
        if float(pos.get("positionAmt", 0)) != 0.0
    ]

    headers = [
        "Symbol",
        "Position Amount",
        "Entry Price",
        "Unrealized PNL",
        "Position Side",
    ]
    rows = [
        [
            pos.get("symbol", "N/A"),
            pos.get("positionAmt", "N/A"),
            pos.get("entryPrice", "N/A"),
            pos.get("unrealizedProfit", "N/A"),
            pos.get("positionSide", "N/A"),
        ]
        for pos in filtered_positions
    ]

    print("\n--- Open Futures Positions ---")
    if rows:
        _print_table(headers, rows)
    else:
        print("No open futures positions found.\n")

    return OrderResult(success=True, message="Positions retrieved.", raw_response={"positions": response})


@_handle_api_errors
def get_open_orders(
    symbol: str,
    client: BinanceFuturesTestnetClient = None,
) -> OrderResult:
    """
    Retrieve and display all open futures orders for a symbol.
    """
    client = client or BinanceFuturesTestnetClient()
    response = client.get_open_orders(symbol=symbol)

    headers = [
        "Symbol",
        "Order ID",
        "Type",
        "Side",
        "Price",
        "Quantity",
        "Status",
    ]
    rows = [
        [
            order.get("symbol", "N/A"),
            order.get("orderId", "N/A"),
            order.get("type", "N/A"),
            order.get("side", "N/A"),
            order.get("price", "N/A"),
            order.get("origQty", "N/A"),
            order.get("status", "N/A"),
        ]
        for order in response
    ]

    print(f"\n--- Open Orders for {symbol.upper()} ---")
    if rows:
        _print_table(headers, rows)
    else:
        print("No open orders found.\n")

    return OrderResult(success=True, message="Open orders retrieved.", raw_response={"open_orders": response})
