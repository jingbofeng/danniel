# BYPMS Data Dashboard

A Python web application that automatically fetches data from bypms.cn and displays it in a clean table format.

## Features

- **Automated hourly data fetching** from bypms.cn backend service
- **Web dashboard** with data table display
- **Manual refresh button** for on-demand data updates
- **Cookie-based authentication** with environment configuration
- **Error handling** with notifications for invalid credentials

## Setup

1. **Set up virtual environment and install dependencies:**
   ```bash
   # Activate existing virtual environment
   source venv/bin/activate
   pip install -r requirements.txt
   ```
   
   Or if you need to create a fresh virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure credentials:**
   - Copy `.env.example` to `.env`
   - Update the `COOKIE` value in `.env` with your actual bypms.cn session cookie

   To get your cookie:
   - Login to https://www.bypms.cn in your browser
   - Open browser dev tools (F12)
   - Go to Network tab
   - Make a request to the site
   - Find the Cookie header in the request and copy its value

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the dashboard:**
   Open http://localhost:5000 in your browser

## How it works

- The application automatically fetches data every hour at the top of the hour
- Data is stored locally in `data.json`
- The web interface displays the latest data in a responsive table
- Click "Refresh Data" to manually fetch the latest information
- If your cookie expires, check the console logs for error messages and update the `.env` file

## API Endpoints

- `GET /` - Home page with data table
- `GET /api/data` - JSON endpoint for current data
- `POST /api/refresh` - Manually trigger data refresh

## File Structure

```
.
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── .env               # Environment configuration (create from .env.example)
├── .env.example       # Example environment file
├── templates/
│   └── index.html     # Web dashboard template
├── data.json          # Cached data (auto-generated)
└── last_fetch.txt     # Last fetch timestamp (auto-generated)
```