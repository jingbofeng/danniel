# BYPMS Data Dashboard - Windows Setup Guide

This guide will help you set up and run the BYPMS Data Dashboard on your Windows laptop, even if you're not a developer.

## Prerequisites

You'll need to install Python and a code editor on your Windows machine.

## Step 1: Install Python

1. **Download Python:**
   - Go to https://www.python.org/downloads/
   - Click "Download Python 3.x.x" (latest version)
   - **Important:** Make sure to check "Add Python to PATH" during installation

2. **Verify Installation:**
   - Press `Windows Key + R`, type `cmd`, press Enter
   - Type `python --version` and press Enter
   - You should see something like "Python 3.x.x"

## Step 2: Download the Application

1. **Get the App Files:**
   - Download all the app files to a folder (e.g., `C:\bypms-dashboard\`)
   - Make sure you have these files:
     - `app.py`
     - `requirements.txt`
     - `templates\index.html`
     - `.env.example`

## Step 3: Set Up Your Environment

1. **Open Command Prompt:**
   - Press `Windows Key + R`, type `cmd`, press Enter
   - Navigate to your app folder: `cd C:\bypms-dashboard`

2. **Create Virtual Environment:**
   ```cmd
   python -m venv venv
   ```

3. **Activate Virtual Environment:**
   ```cmd
   venv\Scripts\activate
   ```
   You should see `(venv)` at the beginning of your command line.

4. **Install Dependencies:**
   ```cmd
   pip install -r requirements.txt
   ```

## Step 4: Configure Your Credentials

1. **Copy the Example File:**
   - Copy `.env.example` and rename it to `.env`

2. **Get Your Cookie:**
   - Open Google Chrome or Edge
   - Go to https://www.bypms.cn and log in
   - Press `F12` to open Developer Tools
   - Go to the "Network" tab
   - Refresh the page or click around
   - Find any request and look for "Cookie" in the request headers
   - Copy the entire cookie value

3. **Update the .env File:**
   - Open `.env` in Notepad
   - Replace `your_cookie_value_here` with your actual cookie
   - Save the file

## Step 5: Run the Application

1. **Start the App:**
   ```cmd
   python app.py
   ```

2. **Access the Dashboard:**
   - Open your web browser
   - Go to: http://localhost:8000
   - You should see the BYPMS Data Dashboard

## Step 6: Configure Automatic Fetch Time (Optional)

If you want to change when the app automatically fetches data:

1. **Open app.py in Notepad**
2. **Find this line:**
   ```python
   SCHEDULED_MINUTE = 21  # Configure the minute for hourly automatic fetches (0-59)
   ```
3. **Change the number (0-59):**
   - `SCHEDULED_MINUTE = 15` → fetches at XX:15 every hour
   - `SCHEDULED_MINUTE = 30` → fetches at XX:30 every hour
4. **Save the file and restart the app**

## Daily Usage

### Starting the App:
1. Open Command Prompt
2. Navigate to your folder: `cd C:\bypms-dashboard`
3. Activate environment: `venv\Scripts\activate`
4. Start app: `python app.py`
5. Open browser: http://localhost:8000

### Stopping the App:
- Press `Ctrl + C` in the Command Prompt

## Troubleshooting

### "Python is not recognized"
- Reinstall Python and make sure to check "Add Python to PATH"

### "No module named Flask"
- Make sure you activated the virtual environment: `venv\Scripts\activate`
- Try installing again: `pip install -r requirements.txt`

### "Cookie not found" Error
- Check your `.env` file exists (not `.env.example`)
- Make sure your cookie is up to date (get a new one from the browser)

### Data Not Loading
- Check your internet connection
- Verify your bypms.cn account is working
- Check the Command Prompt for error messages

### Port 8000 Already in Use
- Close any other applications using port 8000
- Or change the port in `app.py` (last line): `app.run(debug=True, host='0.0.0.0', port=5000)`

## Features

- **Automatic Data Fetching:** The app automatically fetches new data every hour at the configured minute (default: XX:21)
- **Manual Refresh:** Click "Refresh Data" button anytime for immediate updates
- **Auto-Refresh Display:** The webpage automatically updates when scheduled data arrives
- **Data History:** All historical data is saved in `data.json` and persists between app restarts
- **Daily Totals:** The app automatically calculates and displays daily summary totals

## File Locations

- **Data Storage:** `data.json` (contains all historical data)
- **Configuration:** `.env` (contains your cookie credentials)
- **Logs:** Check the Command Prompt window for status messages

## Security Notes

- Keep your `.env` file private (contains your login credentials)
- Don't share your cookie value with others
- If your bypms.cn password changes, you'll need to get a new cookie

## Getting Help

If you encounter issues:
1. Check the Command Prompt for error messages
2. Verify your `.env` file has the correct cookie
3. Make sure you can log into bypms.cn in your browser
4. Try getting a fresh cookie from your browser