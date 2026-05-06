from flask import Flask, render_template_string
import yfinance as yf
from datetime import datetime
import pytz
import random

app = Flask(__name__)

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
    quotes = [
        ('"The stock market is a device for transferring money from the impatient to the patient."', "Warren Buffett"),
        ('"In investing, what is comfortable is rarely profitable."', "Robert Arnott"),
        ('"How many millionaires do you know who have become wealthy by investing in savings accounts? I rest my case."', "Robert G. Allen"),
        ('"The four most dangerous words in investing are: \\'this time it\\'s different.\\'"', "Sir John Templeton"),
        ('"Know what you own, and know why you own it."', "Peter Lynch"),
        ('"Investing should be more like watching paint dry or watching grass grow. If you want excitement, take $800 and go to Las Vegas."', "Paul Samuelson"),
        ('"Risk comes from not knowing what you\\'re doing."', "Warren Buffett"),
        ('"The individual investor should act consistently as an investor and not as a speculator."', "Ben Graham"),
        ('"It\\'s not whether you\\'re right or wrong that\\'s important, but how much money you make when you\\'re right and how much you lose when you\\'re wrong."', "George Soros"),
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

@app.route('/')
def home():
    report = generate_report()
    # Simple HTML template to display it cleanly with a "Copy" button
    html = '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Daily Market Update</title>
        <style>
            body { font-family: system-ui, -apple-system, sans-serif; background-color: #f4f4f9; color: #333; padding: 20px; display: flex; justify-content: center; }
            .container { background: #fff; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); max-width: 600px; width: 100%; }
            pre { white-space: pre-wrap; font-family: inherit; font-size: 16px; line-height: 1.5; }
            button { background: #007bff; color: white; border: none; padding: 10px 20px; font-size: 16px; border-radius: 5px; cursor: pointer; margin-top: 20px; width: 100%; font-weight: bold; }
            button:hover { background: #0056b3; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2 style="text-align: center; margin-top: 0;">📈 Live Market Update</h2>
            <pre id="report-text">{{ report }}</pre>
            <button onclick="copyText()">📋 Copy to Clipboard</button>
            <script>
                function copyText() {
                    const text = document.getElementById("report-text").innerText;
                    navigator.clipboard.writeText(text).then(() => {
                        alert("Copied successfully!");
                    });
                }
            </script>
        </div>
    </body>
    </html>
    '''
    return render_template_string(html, report=report)

@app.route('/api')
def api():
    # Return raw text if you just want to fetch the text
    from flask import Response
    return Response(generate_report(), mimetype='text/plain')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
