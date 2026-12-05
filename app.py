from flask import Flask, render_template, jsonify, request
import yfinance as yf
from datetime import datetime
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Popular tickers for quick access
DEFAULT_TICKERS = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'NVDA', 'AMZN', 'META', 'NFLX']

@app.route('/')
def index():
    return render_template('index.html', default_tickers=DEFAULT_TICKERS)


def _fetch_ticker_data(ticker):
    """Helper to fetch data for a single ticker with fallbacks"""
    stock = yf.Ticker(ticker)
    fast_info = stock.fast_info

    # Get current price with fallback to history
    current_price = fast_info.get('last_price') or fast_info.get('regular_market_price')
    if current_price is None:
        hist = stock.history(period='1d', interval='1m')
        if not hist.empty:
            current_price = hist['Close'].iloc[-1]

    # Get previous close with fallback
    prev_close = fast_info.get('previous_close')
    if prev_close is None:
        hist_daily = stock.history(period='2d', interval='1d')
        if len(hist_daily) >= 2:
            prev_close = hist_daily['Close'].iloc[-2]

    change = None
    change_pct = None
    if current_price and prev_close:
        change = current_price - prev_close
        change_pct = (change / prev_close) * 100

    return {
        'price': round(current_price, 2) if current_price else None,
        'change': round(change, 2) if change else None,
        'change_pct': round(change_pct, 2) if change_pct else None,
        'prev_close': round(prev_close, 2) if prev_close else None,
        'currency': fast_info.get('currency', 'USD'),
        'market_state': fast_info.get('market_state', 'UNKNOWN'),
        'market_cap': fast_info.get('market_cap'),
        'volume': fast_info.get('last_volume') or fast_info.get('regular_market_volume'),
        'day_high': round(fast_info.get('day_high'), 2) if fast_info.get('day_high') else None,
        'day_low': round(fast_info.get('day_low'), 2) if fast_info.get('day_low') else None,
        'year_high': round(fast_info.get('year_high'), 2) if fast_info.get('year_high') else None,
        'year_low': round(fast_info.get('year_low'), 2) if fast_info.get('year_low') else None,
    }


@app.route('/api/batch')
def get_batch_prices():
    """Get prices for multiple tickers at once"""
    tickers = request.args.get('tickers', '').upper().split(',')
    tickers = [t.strip() for t in tickers if t.strip()]

    if not tickers:
        tickers = DEFAULT_TICKERS

    results = {}
    for ticker in tickers[:10]:  # Limit to 10
        try:
            results[ticker] = _fetch_ticker_data(ticker)
        except Exception as e:
            logger.error(f"Error fetching {ticker}: {e}")
            results[ticker] = {'error': str(e)}

    return jsonify(results)


@app.route('/api/price/<ticker>')
def get_price(ticker):
    """Get current price and key metrics for a ticker"""
    try:
        data = _fetch_ticker_data(ticker.upper())
        data['ticker'] = ticker.upper()
        data['timestamp'] = datetime.now().isoformat()
        return jsonify(data)
    except Exception as e:
        logger.error(f"Error fetching {ticker}: {e}")
        return jsonify({'error': str(e), 'ticker': ticker.upper()}), 500

@app.route('/api/history/<ticker>')
def get_history(ticker):
    """Get intraday history for charting"""
    period = request.args.get('period', '1d')
    interval = request.args.get('interval', '1m')

    try:
        stock = yf.Ticker(ticker.upper())
        hist = stock.history(period=period, interval=interval)

        if hist.empty:
            return jsonify({'error': 'No data available'}), 404

        data = []
        for idx, row in hist.iterrows():
            data.append({
                'time': idx.isoformat(),
                'open': round(row['Open'], 2),
                'high': round(row['High'], 2),
                'low': round(row['Low'], 2),
                'close': round(row['Close'], 2),
                'volume': int(row['Volume']) if row['Volume'] else 0
            })

        return jsonify({
            'ticker': ticker.upper(),
            'data': data
        })
    except Exception as e:
        logger.error(f"Error fetching history for {ticker}: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)