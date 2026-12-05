# Real-Time Stock Tracker

A Python Flask web app that displays real-time stock market data using yfinance.

## Features

- **Live price updates** - Current price, change, and percentage change
- **Intraday charts** - Multiple timeframes (1D, 5D, 1M, 3M, 1Y)
- **Key metrics** - Day range, 52-week range, volume, market cap
- **Market state indicator** - Shows Pre-market, Regular hours, After-hours, or Closed
- **Watchlist** - Quick-switch between popular tickers or add custom ones
- **Auto-refresh** - Updates every 30 seconds automatically

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
Navigate to `http://localhost:5000`

## Project Structure

```
stock_app/
├── app.py              # Flask backend with API endpoints
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Frontend (Tailwind CSS + Chart.js)
└── README.md
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Main dashboard |
| `GET /api/price/<ticker>` | Current price & metrics for a ticker |
| `GET /api/batch?tickers=AAPL,MSFT` | Batch prices for multiple tickers |
| `GET /api/history/<ticker>?period=1d&interval=1m` | Historical data for charts |

## Customization

### Add more default tickers
Edit `DEFAULT_TICKERS` list in `app.py`:
```python
DEFAULT_TICKERS = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'NVDA', 'AMZN', 'META', 'NFLX', 'YOUR_TICKER']
```

### Change refresh interval
Modify the interval in `index.html`:
```javascript
setInterval(() => { ... }, 30000); // 30 seconds (in milliseconds)
```

### Add more chart periods
Add buttons in the chart period selector and corresponding period/interval values.

## Notes

- Data sourced from Yahoo Finance via `yfinance` library
- Market hours: 9:30 AM - 4:00 PM ET (Regular), 4:00 AM - 9:30 AM ET (Pre), 4:00 PM - 8:00 PM ET (Post)
- Rate limits: yfinance has built-in rate limiting; avoid excessive requests
- For production, consider adding caching (Redis) and using a proper WSGI server (Gunicorn)