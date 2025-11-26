# Binance Futures Trading Bot

A simplified trading bot for Binance Futures Testnet (USDT-M) built with Python. This bot supports market orders, limit orders, and stop-limit orders with comprehensive logging and error handling.

## Features

✅ **Order Types Supported:**
- Market Orders (Buy/Sell)
- Limit Orders (Buy/Sell)
- Stop-Limit Orders (Buy/Sell) - Bonus Feature

✅ **Functionality:**
- Place orders on Binance Futures Testnet
- Check account balance
- Get current market prices
- Check order status
- View open orders
- Cancel orders
- Comprehensive logging (console + file)
- Input validation and error handling
- Command-line interface

## Prerequisites

- Python 3.7 or higher
- Binance Futures Testnet account
- API credentials (API Key and Secret)

## Setup Instructions

### 1. Register for Binance Testnet

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Register an account using your email
3. Generate API credentials:
   - Click on your email in top right
   - Go to "API Key"
   - Click "Generate API Key"
   - Save your API Key and Secret Key securely

### 2. Clone or Download the Project

```bash
cd c:\Users\cheta\Music\Desktop\intership\2nd
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Credentials

1. Copy the example config file:
```bash
cp config.json.example config.json
```

2. Edit `config.json` with your credentials:
```json
{
  "api_key": "your_actual_api_key_here",
  "api_secret": "your_actual_api_secret_here",
  "testnet": true
}
```

**Important:** Never commit `config.json` to version control!

## Usage

### Command-Line Interface

The bot provides a user-friendly CLI for all operations:

#### 1. Place a Market Order
```bash
# Note: Order value must be >= $100 (quantity × price >= 100)
python main.py market BTCUSDT BUY 0.002
python main.py market ETHUSDT SELL 0.05
```

#### 2. Place a Limit Order
```bash
# Note: Order value must be >= $100 (quantity × price >= 100)
python main.py limit BTCUSDT BUY 0.002 45000
python main.py limit ETHUSDT SELL 0.05 3000
```

#### 3. Place a Stop-Limit Order (Bonus)
```bash
python main.py stop-limit BTCUSDT BUY 0.002 45000 45500
```

#### 4. Check Account Balance
```bash
python main.py balance
```

#### 5. Get Current Price
```bash
python main.py price BTCUSDT
python main.py price ETHUSDT
```

#### 6. Get Symbol Trading Requirements
```bash
python main.py requirements BTCUSDT
```
This shows minimum/maximum quantities, price precision, and minimum order value.

#### 7. Check Order Status
```bash
python main.py status BTCUSDT 12345678
```

#### 8. View Open Orders
```bash
# All open orders
python main.py open-orders

# Open orders for specific symbol
python main.py open-orders BTCUSDT
```

#### 9. Cancel an Order
```bash
python main.py cancel BTCUSDT 12345678
```

### Using as a Python Module

You can also import and use the bot in your own Python scripts:

```python
from trading_bot import BasicBot

# Initialize bot
bot = BasicBot(
    api_key="your_api_key",
    api_secret="your_api_secret",
    testnet=True
)

# Place a market order
order = bot.place_market_order("BTCUSDT", "BUY", 0.002)

# Place a limit order
order = bot.place_limit_order("BTCUSDT", "SELL", 0.002, 50000)

# Place a stop-limit order
order = bot.place_stop_limit_order("BTCUSDT", "BUY", 0.002, 45000, 45500)

# Get account balance
balance = bot.get_account_balance()

# Get current price
price = bot.get_current_price("BTCUSDT")

# Check order status
status = bot.get_order_status("BTCUSDT", order_id)

# Get open orders
open_orders = bot.get_open_orders("BTCUSDT")

# Cancel order
bot.cancel_order("BTCUSDT", order_id)
```

## Project Structure

```
2nd/
├── trading_bot.py           # Main bot class with trading logic
├── main.py                  # CLI entry point
├── config.json              # API credentials (not in git)
├── config.json.example      # Example config file
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore file
├── README.md               # This file
└── trading_bot.log         # Log file (generated)
```

## Logging

The bot maintains comprehensive logs:

- **Console Output:** INFO level and above
- **File Output:** `trading_bot.log` - DEBUG level and above

Logs include:
- API requests and responses
- Order details and execution status
- Errors with detailed messages
- Account balance information
- Price checks

## Error Handling

The bot includes robust error handling:

- Input validation (symbol, side, quantity, price)
- Binance API exception handling
- Order exception handling
- Network error handling
- Detailed error logging

## Security Best Practices

1. ✅ Use Testnet for testing (never risk real funds)
2. ✅ Keep API credentials secure
3. ✅ Never commit `config.json` to version control
4. ✅ Use API keys with appropriate permissions
5. ✅ Regularly rotate API keys
6. ✅ Review logs for suspicious activity

## Testing

### Test with Small Amounts

Always test with small quantities first. **Note:** Binance Futures requires:
- Minimum quantity: 0.001 BTC for BTCUSDT
- Minimum order value (notional): $100 USDT

Calculate required quantity: `quantity × price >= $100`

For example, if BTC is $87,000:
- Minimum quantity: 100 / 87000 = 0.0012 BTC (rounded to 0.002 for safety)

```bash
# Check symbol requirements first
python main.py requirements BTCUSDT

# Check current price
python main.py price BTCUSDT

# Test market order with proper quantity
python main.py market BTCUSDT BUY 0.002

# Check balance
python main.py balance
```

### Verify Orders

Check your orders on the Binance Testnet website:
- [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
- Go to "Orders" section to see all orders

## Requirements Met

✅ **Language:** Python  
✅ **Trading Pairs:** USDT-M Futures (e.g., BTCUSDT)  
✅ **Order Types:** Market and Limit orders  
✅ **API:** Official Binance python-binance library  
✅ **Input Handling:** CLI with validation  
✅ **Output:** Detailed order information and status  
✅ **Logging:** Comprehensive logging to console and file  
✅ **Error Handling:** Robust exception handling  
✅ **Bonus:** Stop-Limit orders supported  

## Common Issues

### Issue: "Order's notional must be no smaller than 100"
**Solution:** The order value (quantity × price) must be at least $100 USDT. Calculate: `required_quantity = 100 / current_price` and round up to meet step size. Use `python main.py requirements BTCUSDT` to check requirements.

### Issue: "Quantity was not sent, was empty/null, or malformed"
**Solution:** Quantity doesn't meet the symbol's precision requirements. Check requirements with `python main.py requirements BTCUSDT`.

### Issue: "Invalid symbol"
**Solution:** Make sure you're using the correct symbol format (e.g., BTCUSDT, not BTC-USDT)

### Issue: "Insufficient balance"
**Solution:** Check your testnet account balance. You may need to get testnet funds.

### Issue: "API key invalid"
**Solution:** Verify your API credentials in `config.json` are correct.

### Issue: "Permission denied"
**Solution:** Ensure your API key has futures trading permissions enabled.

## Support

For issues or questions:
1. Check the logs in `trading_bot.log`
2. Verify your configuration in `config.json`
3. Test with the Binance Testnet website first
4. Review Binance API documentation

## Disclaimer

This bot is for educational purposes and uses the Binance Testnet. Always test thoroughly before using any trading bot with real funds. Trading involves risk, and you should never risk money you cannot afford to lose.

## License

This project is provided as-is for the Python Developer Task assessment.

---

**Created for:** Python Developer Task  
**Date:** November 26, 2025  
**Testnet URL:** https://testnet.binancefuture.com
