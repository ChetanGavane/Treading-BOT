"""
Main entry point for the Trading Bot
Command-line interface for interacting with the bot
"""

import argparse
import sys
import json
from trading_bot import BasicBot


def load_config(config_file='config.json'):
    """Load API credentials from config file"""
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print(f"Error: Config file '{config_file}' not found.")
        print("Please create a config.json file with your API credentials.")
        print("\nExample config.json:")
        print(json.dumps({
            "api_key": "your_api_key_here",
            "api_secret": "your_api_secret_here",
            "testnet": True
        }, indent=2))
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in '{config_file}'")
        sys.exit(1)


def main():
    """Main function with CLI interface"""
    parser = argparse.ArgumentParser(
        description='Simplified Trading Bot for Binance Futures Testnet',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python main.py market BTCUSDT BUY 0.001

  # Place a limit sell order
  python main.py limit BTCUSDT SELL 0.001 50000

  # Place a stop-limit order
  python main.py stop-limit BTCUSDT BUY 0.001 45000 45500

  # Check account balance
  python main.py balance

  # Get current price
  python main.py price BTCUSDT

  # Get symbol trading requirements
  python main.py requirements BTCUSDT

  # Check order status
  python main.py status BTCUSDT 12345678

  # Get all open orders
  python main.py open-orders

  # Cancel an order
  python main.py cancel BTCUSDT 12345678
        """
    )
    
    parser.add_argument(
        'action',
        choices=['market', 'limit', 'stop-limit', 'balance', 'price', 'requirements', 'status', 'open-orders', 'cancel'],
        help='Action to perform'
    )
    
    parser.add_argument(
        'params',
        nargs='*',
        help='Parameters for the action'
    )
    
    parser.add_argument(
        '--config',
        default='config.json',
        help='Path to config file (default: config.json)'
    )
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Initialize bot
    try:
        bot = BasicBot(
            api_key=config['api_key'],
            api_secret=config['api_secret'],
            testnet=config.get('testnet', True)
        )
    except KeyError as e:
        print(f"Error: Missing required config field: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error initializing bot: {e}")
        sys.exit(1)
    
    # Execute action
    try:
        if args.action == 'market':
            # Market order: symbol side quantity
            if len(args.params) < 3:
                print("Error: Market order requires: symbol side quantity")
                print("Example: python main.py market BTCUSDT BUY 0.001")
                sys.exit(1)
            
            symbol, side, quantity = args.params[0], args.params[1], float(args.params[2])
            bot.place_market_order(symbol, side, quantity)
        
        elif args.action == 'limit':
            # Limit order: symbol side quantity price
            if len(args.params) < 4:
                print("Error: Limit order requires: symbol side quantity price")
                print("Example: python main.py limit BTCUSDT SELL 0.001 50000")
                sys.exit(1)
            
            symbol, side, quantity, price = args.params[0], args.params[1], float(args.params[2]), float(args.params[3])
            bot.place_limit_order(symbol, side, quantity, price)
        
        elif args.action == 'stop-limit':
            # Stop-limit order: symbol side quantity stop_price limit_price
            if len(args.params) < 5:
                print("Error: Stop-limit order requires: symbol side quantity stop_price limit_price")
                print("Example: python main.py stop-limit BTCUSDT BUY 0.001 45000 45500")
                sys.exit(1)
            
            symbol, side, quantity = args.params[0], args.params[1], float(args.params[2])
            stop_price, limit_price = float(args.params[3]), float(args.params[4])
            bot.place_stop_limit_order(symbol, side, quantity, stop_price, limit_price)
        
        elif args.action == 'balance':
            # Get account balance
            bot.get_account_balance()
        
        elif args.action == 'price':
            # Get current price: symbol
            if len(args.params) < 1:
                print("Error: Price check requires: symbol")
                print("Example: python main.py price BTCUSDT")
                sys.exit(1)
            
            symbol = args.params[0]
            price = bot.get_current_price(symbol)
            if price:
                print(f"\nCurrent price for {symbol}: {price}")
        
        elif args.action == 'requirements':
            # Get symbol requirements: symbol
            if len(args.params) < 1:
                print("Error: Requirements check requires: symbol")
                print("Example: python main.py requirements BTCUSDT")
                sys.exit(1)
            
            symbol = args.params[0]
            bot.get_symbol_requirements(symbol)
        
        elif args.action == 'status':
            # Get order status: symbol order_id
            if len(args.params) < 2:
                print("Error: Status check requires: symbol order_id")
                print("Example: python main.py status BTCUSDT 12345678")
                sys.exit(1)
            
            symbol, order_id = args.params[0], int(args.params[1])
            bot.get_order_status(symbol, order_id)
        
        elif args.action == 'open-orders':
            # Get open orders: [symbol] (optional)
            symbol = args.params[0] if len(args.params) > 0 else None
            bot.get_open_orders(symbol)
        
        elif args.action == 'cancel':
            # Cancel order: symbol order_id
            if len(args.params) < 2:
                print("Error: Cancel requires: symbol order_id")
                print("Example: python main.py cancel BTCUSDT 12345678")
                sys.exit(1)
            
            symbol, order_id = args.params[0], int(args.params[1])
            bot.cancel_order(symbol, order_id)
    
    except ValueError as e:
        print(f"Error: Invalid parameter - {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
