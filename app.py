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

def format_data(name, last, change, pct, is_index=True):
    if last is None:
        return f"{name}: Data unavailable"
    direction = "▲" if change >= 0 else "▼"
    sign = "+" if change >= 0 else ""
    if is_index:
        return f"{name}: {direction} {sign}{pct:.2f}% at {last:,.2f}"
    else:
        return f"{name}: {last:,.2f} ({direction} {sign}{pct:.2f}%)"

def generate_report():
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

    dow_last, dow_change, dow_pct = get_market_data("^DJI")
    nasdaq_last, nasdaq_change, nasdaq_pct = get_market_data("^IXIC")
    sp500_last, sp500_change, sp500_pct = get_market_data("^GSPC")
    
    nifty_last, nifty_change, nifty_pct = get_market_data("^NSEI")
    
    crude_last, crude_change, crude_pct = get_market_data("CL=F")
    gold_last, gold_change, gold_pct = get_market_data("GC=F")
    usdinr_last, usdinr_change, usdinr_pct = get_market_data("INR=X")

    dow = format_data("Dow Jones", dow_last, dow_change, dow_pct, True)
    nasdaq = format_data("Nasdaq", nasdaq_last, nasdaq_change, nasdaq_pct, True)
    sp500 = format_data("S&P 500", sp500_last, sp500_change, sp500_pct, True)
    
    nifty = format_data("Nifty 50", nifty_last, nifty_change, nifty_pct, True)
    
    crude = format_data("Crude Oil (WTI)", crude_last, crude_change, crude_pct, False)
    gold = format_data("Gold", gold_last, gold_change, gold_pct, False)
    usdinr = format_data("USD/INR", usdinr_last, usdinr_change, usdinr_pct, False)

    # Dynamic Key Takeaways
    takeaways = []
    
    if dow_pct is not None and nasdaq_pct is not None:
        if dow_pct > 0 and nasdaq_pct > 0:
            takeaways.append("Bullish momentum in U.S. markets as both Dow and Nasdaq trade in the green.")
        elif dow_pct < 0 and nasdaq_pct < 0:
            takeaways.append("U.S. markets face selling pressure with major indices trending downwards.")
        else:
            takeaways.append("Mixed sentiment in U.S. markets as major indices show diverging trends.")
            
    if nifty_pct is not None:
        if nifty_pct > 0.5:
            takeaways.append("Strong positive cues from Indian markets with Nifty showing solid gains.")
        elif nifty_pct < -0.5:
            takeaways.append("Indian markets are experiencing a pullback, reflecting cautious investor sentiment.")
        else:
            takeaways.append("Indian markets are trading relatively flat, consolidating near current levels.")
            
    if crude_pct is not None:
        if crude_pct > 1.5:
            takeaways.append("Crude oil prices are surging, which could impact inflation expectations globally.")
        elif crude_pct < -1.5:
            takeaways.append("Cooling crude oil prices might provide relief to import-heavy economies.")
            
    if gold_pct is not None and gold_pct > 1.0:
        takeaways.append("Gold is rallying, indicating investors are seeking safe-haven assets.")
        
    if usdinr_pct is not None and usdinr_pct > 0.5:
        takeaways.append("The US Dollar is strengthening against the Rupee, potentially affecting import costs.")

    if not takeaways:
        takeaways.append("Markets are showing typical volatility. Watch out for upcoming macroeconomic data.")
        
    takeaways_text = "\n".join([f"- {t}" for t in takeaways])

    report = f"""Good Morning, Investors⭐

🗓 {date_str}

🌐 Global Market Snapshot

🇺🇸 U.S. Markets (Live/Last Close):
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
{takeaways_text}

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
            button { flex: 1; background: #007bff; color: white; border: none; padding: 10px 20px; font-size: 16px; border-radius: 5px; cursor: pointer; font-weight: bold; }
            button:hover { background: #0056b3; }
            .button-group { display: flex; gap: 10px; margin-top: 20px; width: 100%; }
            #share-btn { background: #28a745; }
            #share-btn:hover { background: #218838; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2 style="text-align: center; margin-top: 0;">📈 Live Market Update</h2>
            <pre id="report-text">{{ report }}</pre>
            <div class="button-group">
                <button onclick="copyText()">📋 Copy</button>
                <button id="share-btn" onclick="shareText()">📤 Share</button>
            </div>
            <script>
                function copyText() {
                    const text = document.getElementById("report-text").innerText;
                    navigator.clipboard.writeText(text).then(() => {
                        alert("Copied successfully!");
                    });
                }
                
                async function shareText() {
                    const text = document.getElementById("report-text").innerText;
                    if (navigator.share) {
                        try {
                            await navigator.share({
                                title: 'Daily Market Update',
                                text: text
                            });
                        } catch (err) {
                            console.error('Error sharing:', err);
                        }
                    } else {
                        alert("Web Share is not supported on this browser.");
                    }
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
