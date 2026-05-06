import yfinance as yf
from datetime import datetime
import pytz

def get_market_data(ticker_symbol):
    try:
        ticker = yf.Ticker(ticker_symbol)
        todays_data = ticker.history(period='5d')
        if len(todays_data) < 2:
            return None, None, None
        
        last_close = todays_data['Close'].iloc[-1]
        prev_close = todays_data['Close'].iloc[-2]
        
        change = last_close - prev_close
        pct_change = (change / prev_close) * 100
        
        return last_close, change, pct_change
    except Exception as e:
        return None, None, None

def format_index_data(name, symbol):
    last, change, pct = get_market_data(symbol)
    if last is None:
        return f"{name}: Data unavailable"
    
    direction = "▲" if change >= 0 else "▼"
    sign = "+" if change >= 0 else ""
    return f"{name}: {direction} {sign}{pct:.2f}% at {last:,.2f}"

def format_commodity_data(name, symbol):
    last, change, pct = get_market_data(symbol)
    if last is None:
        return f"{name}: Data unavailable"
    
    direction = "▲" if change >= 0 else "▼"
    sign = "+" if change >= 0 else ""
    return f"{name}: {last:,.2f} ({direction} {sign}{pct:.2f}%)"

def generate_report():
    # Set IST timezone
    ist = pytz.timezone('Asia/Kolkata')
    today = datetime.now(ist)
    date_str = today.strftime("%A, %B %d, %Y")

    dow = format_index_data("Dow Jones", "^DJI")
    nasdaq = format_index_data("Nasdaq", "^IXIC")
    sp500 = format_index_data("S&P 500", "^GSPC")
    
    nifty = format_index_data("Nifty 50", "^NSEI")
    
    crude = format_commodity_data("Crude Oil (WTI)", "CL=F")
    gold = format_commodity_data("Gold", "GC=F")
    usdinr = format_commodity_data("USD/INR", "INR=X")

    report = f"""Good Morning, Investors⭐

🗓 {date_str}

🌐 Global Market Snapshot

🇺🇸 U.S. Markets (Last Close):
{dow}
{nasdaq}
{sp500}

🌏 Asian Markets (India):
{nifty}

📊 Commodities & Currencies
🛢️ {crude}
🪙 {gold}
💰 {usdinr}

📌 Key Takeaways:
- U.S. markets showed recent movement as indicated above.
- Ensure to check local Indian markets opening cues based on global indices.
- Commodities remain dynamic; track USD/INR for currency impact.

✨ Quote of the Day:
> "The stock market is a device for transferring money from the impatient to the patient."
— Warren Buffett

Stay informed. Trade with conviction.
➖ The Alpha Analyst ✅
"""
    return report

if __name__ == "__main__":
    import sys
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    print("Fetching latest market data...\n")
    report = generate_report()
    print(report)
    with open("market_update_today.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("\nSaved report to market_update_today.txt")
