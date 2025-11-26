"""
Simplified Trading Bot for Binance Futures Testnet
Author: Python Developer Task
Date: November 26, 2025
"""

import logging
import sys
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from datetime import datetime
import json


class BasicBot:
    """
    A simplified trading bot for Binance Futures Testnet (USDT-M)
    Supports market and limit orders with comprehensive logging
    """
    
    def __init__(self, api_key, api_secret, testnet=True):
        """
        Initialize the trading bot
        
        Args:
            api_key (str): Binance API key
            api_secret (str): Binance API secret
            testnet (bool): Use testnet if True, live trading if False
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        
        # Initialize Binance client
        self.client = Client(api_key, api_secret, testnet=testnet)
        
        # Set testnet base URL if using testnet
        if testnet:
            self.client.API_URL = 'https://testnet.binancefuture.com'
        
        # Setup logging
        self._setup_logging()
        
        self.logger.info("=" * 60)
        self.logger.info("Trading Bot Initialized")
        self.logger.info(f"Mode: {'TESTNET' if testnet else 'LIVE TRADING'}")
        self.logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info("=" * 60)
    
    def _setup_logging(self):
        """Setup logging configuration"""
        # Create logger
        self.logger = logging.getLogger('TradingBot')
        self.logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        self.logger.handlers = []
        
        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Create file handler
        file_handler = logging.FileHandler('trading_bot.log')
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Add formatter to handlers
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)
    
    def _log_request(self, action, params):
        """Log API request details"""
        self.logger.info(f"API REQUEST: {action}")
        self.logger.debug(f"Parameters: {json.dumps(params, indent=2)}")
    
    def _log_response(self, response):
        """Log API response details"""
        self.logger.info(f"API RESPONSE: Success")
        self.logger.debug(f"Response: {json.dumps(response, indent=2)}")
    
    def _log_error(self, error):
        """Log error details"""
        self.logger.error(f"ERROR: {type(error).__name__}")
        self.logger.error(f"Message: {str(error)}")
    
    def get_symbol_info(self, symbol):
        """
        Get symbol trading information including filters
        
        Args:
            symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        
        Returns:
            dict: Symbol information or None if not found
        """
        try:
            info = self.client.futures_exchange_info()
            
            for s in info['symbols']:
                if s['symbol'] == symbol.upper():
                    return s
            
            return None
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def validate_symbol(self, symbol):
        """
        Validate if symbol exists and is tradeable
        
        Args:
            symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            self.logger.info(f"Validating symbol: {symbol}")
            symbol_info = self.get_symbol_info(symbol)
            
            if symbol_info and symbol_info['status'] == 'TRADING':
                self.logger.info(f"Symbol {symbol} is valid and tradeable")
                return True
            
            self.logger.warning(f"Symbol {symbol} is not valid or not tradeable")
            return False
            
        except Exception as e:
            self._log_error(e)
            return False
    
    def format_quantity(self, symbol, quantity):
        """
        Format quantity according to symbol's LOT_SIZE filter
        
        Args:
            symbol (str): Trading pair symbol
            quantity (float): Raw quantity
        
        Returns:
            float: Formatted quantity
        """
        try:
            symbol_info = self.get_symbol_info(symbol)
            if not symbol_info:
                return quantity
            
            # Find LOT_SIZE filter
            for f in symbol_info['filters']:
                if f['filterType'] == 'LOT_SIZE':
                    step_size = float(f['stepSize'])
                    min_qty = float(f['minQty'])
                    max_qty = float(f['maxQty'])
                    
                    # Check minimum quantity
                    if quantity < min_qty:
                        self.logger.error(f"Quantity {quantity} is below minimum {min_qty}")
                        raise ValueError(f"Quantity must be at least {min_qty}")
                    
                    # Check maximum quantity
                    if quantity > max_qty:
                        self.logger.error(f"Quantity {quantity} exceeds maximum {max_qty}")
                        raise ValueError(f"Quantity cannot exceed {max_qty}")
                    
                    # Format to proper precision
                    if step_size >= 1:
                        precision = 0
                    else:
                        precision = len(str(step_size).rstrip('0').split('.')[1])
                    
                    formatted_qty = round(quantity - (quantity % step_size), precision)
                    
                    self.logger.debug(f"Formatted quantity from {quantity} to {formatted_qty}")
                    return formatted_qty
            
            return quantity
            
        except ValueError:
            raise
        except Exception as e:
            self._log_error(e)
            return quantity
    
    def format_price(self, symbol, price):
        """
        Format price according to symbol's PRICE_FILTER
        
        Args:
            symbol (str): Trading pair symbol
            price (float): Raw price
        
        Returns:
            float: Formatted price
        """
        try:
            symbol_info = self.get_symbol_info(symbol)
            if not symbol_info:
                return price
            
            # Find PRICE_FILTER
            for f in symbol_info['filters']:
                if f['filterType'] == 'PRICE_FILTER':
                    tick_size = float(f['tickSize'])
                    
                    # Format to proper precision
                    if tick_size >= 1:
                        precision = 0
                    else:
                        precision = len(str(tick_size).rstrip('0').split('.')[1])
                    
                    formatted_price = round(price - (price % tick_size), precision)
                    
                    self.logger.debug(f"Formatted price from {price} to {formatted_price}")
                    return formatted_price
            
            return price
            
        except Exception as e:
            self._log_error(e)
            return price
    
    def get_account_balance(self):
        """
        Get account balance for futures account
        
        Returns:
            dict: Account balance information
        """
        try:
            self.logger.info("Fetching account balance...")
            balance = self.client.futures_account_balance()
            
            self.logger.info("Account Balance:")
            for asset in balance:
                if float(asset['balance']) > 0:
                    self.logger.info(f"  {asset['asset']}: {asset['balance']}")
            
            return balance
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def place_market_order(self, symbol, side, quantity):
        """
        Place a market order
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
        
        Returns:
            dict: Order response or None if failed
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'MARKET',
            'quantity': quantity
        }
        
        self._log_request('PLACE_MARKET_ORDER', params)
        
        try:
            # Validate inputs
            if side.upper() not in ['BUY', 'SELL']:
                raise ValueError("Side must be 'BUY' or 'SELL'")
            
            if quantity <= 0:
                raise ValueError("Quantity must be greater than 0")
            
            if not self.validate_symbol(symbol):
                raise ValueError(f"Invalid symbol: {symbol}")
            
            # Format quantity according to symbol requirements
            formatted_quantity = self.format_quantity(symbol, quantity)
            
            # Check notional value
            current_price = self.get_current_price(symbol)
            if current_price:
                notional = formatted_quantity * current_price
                min_notional = 100  # Default for Binance Futures
                
                # Try to get actual min notional from symbol info
                symbol_info = self.get_symbol_info(symbol)
                if symbol_info:
                    for f in symbol_info['filters']:
                        if f['filterType'] == 'MIN_NOTIONAL':
                            min_notional = float(f['notional'])
                            break
                
                if notional < min_notional:
                    self.logger.error(f"Order notional {notional:.2f} is below minimum {min_notional}")
                    raise ValueError(
                        f"Order value too small. Order value: ${notional:.2f}, "
                        f"Minimum required: ${min_notional}. "
                        f"Increase quantity to at least {min_notional/current_price:.4f}"
                    )
            
            # Place order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='MARKET',
                quantity=formatted_quantity
            )
            
            self._log_response(order)
            self._print_order_details(order)
            
            return order
            
        except BinanceAPIException as e:
            self._log_error(e)
            self.logger.error(f"Binance API Error Code: {e.code}")
            self.logger.error(f"Binance API Error Message: {e.message}")
            return None
            
        except BinanceOrderException as e:
            self._log_error(e)
            self.logger.error(f"Order Error Code: {e.code}")
            self.logger.error(f"Order Error Message: {e.message}")
            return None
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def place_limit_order(self, symbol, side, quantity, price):
        """
        Place a limit order
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
            price (float): Limit price
        
        Returns:
            dict: Order response or None if failed
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'LIMIT',
            'quantity': quantity,
            'price': price,
            'timeInForce': 'GTC'
        }
        
        self._log_request('PLACE_LIMIT_ORDER', params)
        
        try:
            # Validate inputs
            if side.upper() not in ['BUY', 'SELL']:
                raise ValueError("Side must be 'BUY' or 'SELL'")
            
            if quantity <= 0:
                raise ValueError("Quantity must be greater than 0")
            
            if price <= 0:
                raise ValueError("Price must be greater than 0")
            
            if not self.validate_symbol(symbol):
                raise ValueError(f"Invalid symbol: {symbol}")
            
            # Format quantity and price according to symbol requirements
            formatted_quantity = self.format_quantity(symbol, quantity)
            formatted_price = self.format_price(symbol, price)
            
            # Check notional value
            notional = formatted_quantity * formatted_price
            min_notional = 100  # Default for Binance Futures
            
            # Try to get actual min notional from symbol info
            symbol_info = self.get_symbol_info(symbol)
            if symbol_info:
                for f in symbol_info['filters']:
                    if f['filterType'] == 'MIN_NOTIONAL':
                        min_notional = float(f['notional'])
                        break
            
            if notional < min_notional:
                self.logger.error(f"Order notional {notional:.2f} is below minimum {min_notional}")
                raise ValueError(
                    f"Order value too small. Order value: ${notional:.2f}, "
                    f"Minimum required: ${min_notional}. "
                    f"Increase quantity to at least {min_notional/formatted_price:.4f}"
                )
            
            # Place order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='LIMIT',
                timeInForce='GTC',
                quantity=formatted_quantity,
                price=formatted_price
            )
            
            self._log_response(order)
            self._print_order_details(order)
            
            return order
            
        except BinanceAPIException as e:
            self._log_error(e)
            self.logger.error(f"Binance API Error Code: {e.code}")
            self.logger.error(f"Binance API Error Message: {e.message}")
            return None
            
        except BinanceOrderException as e:
            self._log_error(e)
            self.logger.error(f"Order Error Code: {e.code}")
            self.logger.error(f"Order Error Message: {e.message}")
            return None
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def place_stop_limit_order(self, symbol, side, quantity, stop_price, limit_price):
        """
        Place a stop-limit order (Bonus feature)
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): 'BUY' or 'SELL'
            quantity (float): Order quantity
            stop_price (float): Stop price to trigger the order
            limit_price (float): Limit price after trigger
        
        Returns:
            dict: Order response or None if failed
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'STOP',
            'quantity': quantity,
            'stopPrice': stop_price,
            'price': limit_price,
            'timeInForce': 'GTC'
        }
        
        self._log_request('PLACE_STOP_LIMIT_ORDER', params)
        
        try:
            # Validate inputs
            if side.upper() not in ['BUY', 'SELL']:
                raise ValueError("Side must be 'BUY' or 'SELL'")
            
            if quantity <= 0:
                raise ValueError("Quantity must be greater than 0")
            
            if stop_price <= 0 or limit_price <= 0:
                raise ValueError("Prices must be greater than 0")
            
            if not self.validate_symbol(symbol):
                raise ValueError(f"Invalid symbol: {symbol}")
            
            # Format quantity and prices according to symbol requirements
            formatted_quantity = self.format_quantity(symbol, quantity)
            formatted_stop_price = self.format_price(symbol, stop_price)
            formatted_limit_price = self.format_price(symbol, limit_price)
            
            # Place order
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='STOP',
                timeInForce='GTC',
                quantity=formatted_quantity,
                price=formatted_limit_price,
                stopPrice=formatted_stop_price
            )
            
            self._log_response(order)
            self._print_order_details(order)
            
            return order
            
        except BinanceAPIException as e:
            self._log_error(e)
            self.logger.error(f"Binance API Error Code: {e.code}")
            self.logger.error(f"Binance API Error Message: {e.message}")
            return None
            
        except BinanceOrderException as e:
            self._log_error(e)
            self.logger.error(f"Order Error Code: {e.code}")
            self.logger.error(f"Order Error Message: {e.message}")
            return None
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def _print_order_details(self, order):
        """Print order details in a formatted way"""
        print("\n" + "=" * 60)
        print("ORDER EXECUTED SUCCESSFULLY")
        print("=" * 60)
        print(f"Symbol:          {order.get('symbol', 'N/A')}")
        print(f"Order ID:        {order.get('orderId', 'N/A')}")
        print(f"Client Order ID: {order.get('clientOrderId', 'N/A')}")
        print(f"Side:            {order.get('side', 'N/A')}")
        print(f"Type:            {order.get('type', 'N/A')}")
        print(f"Status:          {order.get('status', 'N/A')}")
        print(f"Quantity:        {order.get('origQty', 'N/A')}")
        
        if 'price' in order and order['price'] != '0':
            print(f"Price:           {order.get('price', 'N/A')}")
        
        if 'stopPrice' in order and order['stopPrice'] != '0':
            print(f"Stop Price:      {order.get('stopPrice', 'N/A')}")
        
        if 'executedQty' in order:
            print(f"Executed Qty:    {order.get('executedQty', 'N/A')}")
        
        if 'cumQuote' in order:
            print(f"Cumulative Quote: {order.get('cumQuote', 'N/A')}")
        
        print(f"Time in Force:   {order.get('timeInForce', 'N/A')}")
        print(f"Timestamp:       {datetime.fromtimestamp(order.get('updateTime', 0) / 1000).strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60 + "\n")
    
    def get_order_status(self, symbol, order_id):
        """
        Get status of an order
        
        Args:
            symbol (str): Trading pair
            order_id (int): Order ID
        
        Returns:
            dict: Order status or None if failed
        """
        try:
            self.logger.info(f"Fetching order status for Order ID: {order_id}")
            order = self.client.futures_get_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
            
            self._log_response(order)
            self._print_order_details(order)
            
            return order
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def cancel_order(self, symbol, order_id):
        """
        Cancel an open order
        
        Args:
            symbol (str): Trading pair
            order_id (int): Order ID
        
        Returns:
            dict: Cancellation response or None if failed
        """
        try:
            self.logger.info(f"Cancelling order: {order_id}")
            result = self.client.futures_cancel_order(
                symbol=symbol.upper(),
                orderId=order_id
            )
            
            self._log_response(result)
            self.logger.info(f"Order {order_id} cancelled successfully")
            
            return result
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def get_open_orders(self, symbol=None):
        """
        Get all open orders
        
        Args:
            symbol (str, optional): Filter by symbol
        
        Returns:
            list: List of open orders
        """
        try:
            self.logger.info(f"Fetching open orders for {symbol if symbol else 'all symbols'}")
            
            if symbol:
                orders = self.client.futures_get_open_orders(symbol=symbol.upper())
            else:
                orders = self.client.futures_get_open_orders()
            
            self.logger.info(f"Found {len(orders)} open orders")
            
            for order in orders:
                self._print_order_details(order)
            
            return orders
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def get_current_price(self, symbol):
        """
        Get current market price for a symbol
        
        Args:
            symbol (str): Trading pair
        
        Returns:
            float: Current price or None if failed
        """
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol.upper())
            price = float(ticker['price'])
            self.logger.info(f"Current price for {symbol}: {price}")
            return price
            
        except Exception as e:
            self._log_error(e)
            return None
    
    def get_symbol_requirements(self, symbol):
        """
        Get and display trading requirements for a symbol
        
        Args:
            symbol (str): Trading pair
        
        Returns:
            dict: Symbol requirements or None if failed
        """
        try:
            symbol_info = self.get_symbol_info(symbol)
            if not symbol_info:
                self.logger.error(f"Symbol {symbol} not found")
                return None
            
            requirements = {
                'symbol': symbol_info['symbol'],
                'status': symbol_info['status'],
                'baseAsset': symbol_info['baseAsset'],
                'quoteAsset': symbol_info['quoteAsset']
            }
            
            # Extract filter information
            for f in symbol_info['filters']:
                if f['filterType'] == 'LOT_SIZE':
                    requirements['minQty'] = float(f['minQty'])
                    requirements['maxQty'] = float(f['maxQty'])
                    requirements['stepSize'] = float(f['stepSize'])
                elif f['filterType'] == 'PRICE_FILTER':
                    requirements['minPrice'] = float(f['minPrice'])
                    requirements['maxPrice'] = float(f['maxPrice'])
                    requirements['tickSize'] = float(f['tickSize'])
                elif f['filterType'] == 'MIN_NOTIONAL':
                    requirements['minNotional'] = float(f['notional'])
            
            # Display requirements
            print(f"\n{'='*60}")
            print(f"Trading Requirements for {symbol}")
            print(f"{'='*60}")
            print(f"Status: {requirements['status']}")
            print(f"Base Asset: {requirements['baseAsset']}")
            print(f"Quote Asset: {requirements['quoteAsset']}")
            print(f"\nQuantity Rules:")
            print(f"  Min Quantity: {requirements.get('minQty', 'N/A')}")
            print(f"  Max Quantity: {requirements.get('maxQty', 'N/A')}")
            print(f"  Step Size: {requirements.get('stepSize', 'N/A')}")
            print(f"\nPrice Rules:")
            print(f"  Min Price: {requirements.get('minPrice', 'N/A')}")
            print(f"  Max Price: {requirements.get('maxPrice', 'N/A')}")
            print(f"  Tick Size: {requirements.get('tickSize', 'N/A')}")
            if 'minNotional' in requirements:
                print(f"\nMin Notional: {requirements['minNotional']} USDT")
            print(f"{'='*60}\n")
            
            self.logger.info(f"Retrieved requirements for {symbol}")
            return requirements
            
        except Exception as e:
            self._log_error(e)
            return None
