"""
Example usage of the Trading Bot
Demonstrates various bot functionalities
"""

from trading_bot import BasicBot

# Example configuration
API_KEY = "your_api_key_here"
API_SECRET = "your_api_secret_here"

def example_usage():
    """Example of how to use the trading bot"""
    
    # Initialize the bot
    print("Initializing Trading Bot...")
    bot = BasicBot(
        api_key=API_KEY,
        api_secret=API_SECRET,
        testnet=True
    )
    
    # Example 1: Check account balance
    print("\n=== Example 1: Check Account Balance ===")
    bot.get_account_balance()
    
    # Example 2: Get current price
    print("\n=== Example 2: Get Current Price ===")
    price = bot.get_current_price("BTCUSDT")
    if price:
        print(f"Current BTC price: ${price:,.2f}")
    
    # Example 3: Place a market buy order (COMMENTED OUT - uncomment to execute)
    # print("\n=== Example 3: Place Market Buy Order ===")
    # order = bot.place_market_order("BTCUSDT", "BUY", 0.001)
    
    # Example 4: Place a limit sell order (COMMENTED OUT - uncomment to execute)
    # print("\n=== Example 4: Place Limit Sell Order ===")
    # order = bot.place_limit_order("BTCUSDT", "SELL", 0.001, 55000)
    
    # Example 5: Place a stop-limit order (COMMENTED OUT - uncomment to execute)
    # print("\n=== Example 5: Place Stop-Limit Order ===")
    # order = bot.place_stop_limit_order("BTCUSDT", "BUY", 0.001, 45000, 45500)
    
    # Example 6: Get open orders
    print("\n=== Example 6: Get Open Orders ===")
    bot.get_open_orders("BTCUSDT")
    
    # Example 7: Check order status (replace with actual order ID)
    # print("\n=== Example 7: Check Order Status ===")
    # bot.get_order_status("BTCUSDT", 12345678)
    
    # Example 8: Cancel an order (replace with actual order ID)
    # print("\n=== Example 8: Cancel Order ===")
    # bot.cancel_order("BTCUSDT", 12345678)
    
    print("\n=== Bot Examples Complete ===")


if __name__ == "__main__":
    # Make sure to set your API credentials above before running
    if API_KEY == "your_api_key_here":
        print("ERROR: Please set your API credentials in this file first!")
        print("Or use the CLI interface: python main.py --help")
    else:
        example_usage()
