"""
validators.py
Input validation helpers for CLI order parameters.
"""

import re

VALID_SIDES = {"BUY", "SELL"}

VALID_ORDER_TYPES = {
    "MARKET",
    "LIMIT",
    "STOP_LIMIT",
}

SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{2,17}USDT$")


def validate_symbol(symbol):
    symbol = symbol.strip().upper()

    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError("Invalid trading symbol.")

    return symbol


def validate_side(side):
    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValueError("Side must be BUY or SELL.")

    return side


def validate_order_type(order_type):
    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Order type must be one of {VALID_ORDER_TYPES}"
        )

    return order_type


def validate_quantity(quantity):
    quantity = float(quantity)

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    return quantity


def validate_price(price):
    if price is None:
        raise ValueError("Price is required.")

    price = float(price)

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    return price


def validate_stop_price(stop_price):
    if stop_price is None:
        raise ValueError("Stop price is required.")

    stop_price = float(stop_price)

    if stop_price <= 0:
        raise ValueError("Stop price must be greater than zero.")

    return stop_price


def validate_order_params(
    symbol,
    side,
    order_type,
    quantity,
    price=None,
    stop_price=None,
):
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)

    if order_type == "LIMIT":
        price = validate_price(price)

    elif order_type == "STOP_LIMIT":
        price = validate_price(price)
        stop_price = validate_stop_price(stop_price)

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }