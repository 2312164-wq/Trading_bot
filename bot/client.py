"""
client.py

Thin wrapper around python-binance's Client, scoped to Binance Futures Testnet.

Keeps all direct SDK/API interaction in one place so the rest of the app
never talks to python-binance directly.
"""

import os
import time

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from dotenv import load_dotenv

from bot.logging_config import get_logger

load_dotenv()

logger = get_logger()

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesTestnetClient:
    """
    Wrapper around python-binance Client configured for Binance Futures Testnet.
    """

    def __init__(self, api_key: str = None, api_secret: str = None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise EnvironmentError(
                "Missing API credentials. Please set BINANCE_API_KEY and "
                "BINANCE_API_SECRET in your .env file."
            )

        self.client = Client(
            self.api_key,
            self.api_secret,
            testnet=True,
        )

        # Force Futures Testnet URL
        self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

        self._sync_server_time()

        logger.info("Connected to Binance Futures Testnet.")

    def _sync_server_time(self):
        """
        Synchronize local timestamp with Binance server timestamp
        to avoid timestamp-related errors.
        """
        try:
            server_time = self.client.futures_time()["serverTime"]
            local_time = int(time.time() * 1000)

            self.client.timestamp_offset = server_time - local_time

            logger.info(
                "Timestamp offset synchronized: %sms",
                self.client.timestamp_offset,
            )

        except Exception as e:
            logger.warning(
                "Could not synchronize server time: %s",
                str(e),
            )

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        stop_price: float = None,
    ) -> dict:
        """
        Places MARKET, LIMIT, or STOP_LIMIT orders on Binance Futures Testnet.
        """

        order_kwargs = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            order_kwargs.update(
                {
                    "price": price,
                    "timeInForce": "GTC",
                }
            )

        elif order_type == "STOP_LIMIT":
            order_kwargs.update(
                {
                    "price": price,
                    "stopPrice": stop_price,
                    "timeInForce": "GTC",
                }
            )

        logger.info("Sending order request: %s", order_kwargs)

        try:
            response = self.client.futures_create_order(**order_kwargs)

            logger.info("Order response received: %s", response)

            return response

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(
                "Binance API error while placing order: %s",
                str(e),
            )
            raise

        except Exception as e:
            logger.error(
                "Unexpected error while placing order: %s",
                str(e),
            )
            raise
    def cancel_order(self, symbol: str, order_id: int) -> dict:
        """
        Cancel an open futures order.
        """
        try:
            response = self.client.futures_cancel_order(
                symbol=symbol,
                orderId=order_id,
            )
            logger.info("Order cancellation response received: %s", response)
            return response

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(
                "Binance API error while canceling order: %s",
                str(e),
            )
            raise

        except Exception as e:
            logger.error(
                "Unexpected error while canceling order: %s",
                str(e),
            )
            raise

    def get_balance(self) -> list:
        """
        Return futures wallet balance details.
        """
        try:
            response = self.client.futures_account_balance()
            logger.info("Fetched futures wallet balance: %s", response)
            return response

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(
                "Binance API error while fetching balance: %s",
                str(e),
            )
            raise

        except Exception as e:
            logger.error(
                "Unexpected error while fetching balance: %s",
                str(e),
            )
            raise

    def get_positions(self) -> list:
        """
        Return all futures position information.
        """
        try:
            response = self.client.futures_position_information()
            logger.info("Fetched futures positions: %s", response)
            return response

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(
                "Binance API error while fetching positions: %s",
                str(e),
            )
            raise

        except Exception as e:
            logger.error(
                "Unexpected error while fetching positions: %s",
                str(e),
            )
            raise

    def get_open_orders(self, symbol: str) -> list:
        """
        Return all open futures orders for a given symbol.
        """
        try:
            response = self.client.futures_get_open_orders(symbol=symbol)
            logger.info("Fetched open orders for %s: %s", symbol, response)
            return response

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(
                "Binance API error while fetching open orders: %s",
                str(e),
            )
            raise

        except Exception as e:
            logger.error(
                "Unexpected error while fetching open orders: %s",
                str(e),
            )
            raise
    def get_order_status(self, symbol: str, order_id: int) -> dict:
        """
        Fetch the latest status of an order.
        """

        try:
            response = self.client.futures_get_order(
                symbol=symbol,
                orderId=order_id,
            )

            logger.info("Fetched order status: %s", response)

            return response

        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(
                "Binance API error while fetching order status: %s",
                str(e),
            )
            raise

        except Exception as e:
            logger.error(
                "Unexpected error while fetching order status: %s",
                str(e),
            )
            raise