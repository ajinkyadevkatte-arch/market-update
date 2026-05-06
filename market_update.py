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
    import random
    
    quotes = [
        ('"The stock market is a device for transferring money from the impatient to the patient."', "Warren Buffett"),
        ('"In investing, what is comfortable is rarely profitable."', "Robert Arnott"),
        ('"How many millionaires do you know who have become wealthy by investing in savings accounts? I rest my case."', "Robert G. Allen"),
        ('"The four most dangerous words in investing are: \'this time it\'s different.\'"', "Sir John Templeton"),
        ('"Know what you own, and know why you own it."', "Peter Lynch"),
        ('"Investing should be more like watching paint dry or watching grass grow. If you want excitement, take $800 and go to Las Vegas."', "Paul Samuelson"),
        ('"Risk comes from not knowing what you\'re doing."', "Warren Buffett"),
        ('"The individual investor should act consistently as an investor and not as a speculator."', "Ben Graham"),
        ('"It\'s not whether you\'re right or wrong that\'s important, but how much money you make when you\'re right and how much you lose when you\'re wrong."', "George Soros"),
        ('"Buy not on optimism, but on arithmetic."', "Benjamin Graham")
    ]
    
    selected_quote, author = random.choice(quotes)
    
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
> {selected_quote}
— {author}

Stay informed. Trade with conviction.
➖ The Alpha Analyst ✅
"""
    return report

if __name__ == "__main__":
    import sys
    import urllib.request
    import urllib.parse
    
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
        
    print("Fetching latest market data...\n")
    report = generate_report()
    print(report)
    
    with open("market_update_today.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("\n✅ Saved report to market_update_today.txt")
    
    print("\nGenerating shareable links...")
    try:
        # Generate dpaste link
        data = urllib.parse.urlencode({'content': report, 'syntax': 'text', 'expiry_days': 1}).encode('utf-8')
        req = urllib.request.Request('https://dpaste.com/api/v2/', data=data)
        response = urllib.request.urlopen(req)
        link = response.read().decode('utf-8').strip()
        
        # Generate WhatsApp link
        whatsapp_msg = urllib.parse.quote(report)
        whatsapp_link = f"https://wa.me/?text={whatsapp_msg}"
        
        print("\n=======================================================")
        print("🔗 SHARE WITH YOUR FRIEND:")
        print(f"Web Link: {link}")
        print(f"WhatsApp: {whatsapp_link}")
        print("=======================================================\n")
    except Exception as e:
        print("\nCould not generate shareable links. You can still copy from the text file.")
