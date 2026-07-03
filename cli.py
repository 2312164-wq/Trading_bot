"""
cli.py

CLI entry point for the trading bot.

Usage Examples:

Market Order:
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Limit Order:
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 58000

Stop Limit Order:
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --price 59000 --stop-price 59500
"""

import argparse
import sys

from bot.logging_config import setup_logging, get_logger
from bot.orders import (
    cancel_order,
    get_balance,
    get_open_orders,
    get_order_status,
    get_positions,
    place_order,
)


def build_root_parser():
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Simplified Trading Bot"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # ---------------- Place Order ----------------
    place = subparsers.add_parser(
        "place",
        help="Place a new order"
    )

    place.add_argument("--symbol", required=True)
    place.add_argument("--side", required=True,
                       choices=["BUY", "SELL"])
    place.add_argument("--type", dest="order_type",
                       required=True,
                       choices=["MARKET", "LIMIT", "STOP_LIMIT"])
    place.add_argument("--quantity",
                       required=True,
                       type=float)
    place.add_argument("--price",
                       type=float)
    place.add_argument("--stop-price",
                       dest="stop_price",
                       type=float)

    # ---------------- Status ----------------
    status = subparsers.add_parser("status")
    status.add_argument("--symbol", required=True)
    status.add_argument("--order-id", required=True, type=int)

    # ---------------- Cancel ----------------
    cancel = subparsers.add_parser("cancel")
    cancel.add_argument("--symbol", required=True)
    cancel.add_argument("--order-id", required=True, type=int)

    # ---------------- Balance ----------------
    subparsers.add_parser("balance")

    # ---------------- Positions ----------------
    subparsers.add_parser("positions")

    # ---------------- Open Orders ----------------
    open_orders = subparsers.add_parser("open-orders")
    open_orders.add_argument("--symbol", required=True)

    return parser


def main():
    setup_logging()
    logger = get_logger()

    parser = build_root_parser()
    args = parser.parse_args()

    # ---------------- PLACE ORDER ----------------
    if args.command == "place":
        logger.info(
            "CLI invoked with: symbol=%s side=%s type=%s quantity=%s price=%s stop_price=%s",
            args.symbol,
            args.side,
            args.order_type,
            args.quantity,
            args.price,
            args.stop_price,
        )

        result = place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        if result.success:
            print("✅ Order placed successfully.")
        else:
            print(f"❌ {result.message}")
            sys.exit(1)

    # ---------------- ORDER STATUS ----------------
    elif args.command == "status":
        result = get_order_status(
            symbol=args.symbol,
            order_id=args.order_id,
        )
        print(result)

    # ---------------- CANCEL ORDER ----------------
    elif args.command == "cancel":
        result = cancel_order(
            symbol=args.symbol,
            order_id=args.order_id,
        )
        print(result)

    # ---------------- BALANCE ----------------
    elif args.command == "balance":
        result = get_balance()
        print(result)

    # ---------------- POSITIONS ----------------
    elif args.command == "positions":
        result = get_positions()
        print(result)

    # ---------------- OPEN ORDERS ----------------
    elif args.command == "open-orders":
        result = get_open_orders(args.symbol)
        print(result)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()