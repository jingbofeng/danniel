from flask import Flask, render_template, jsonify, request
import requests
import json
import os
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
import atexit
import threading
import logging

app = Flask(__name__)

DATA_FILE = 'data.json'
LAST_FETCH_FILE = 'last_fetch.txt'
SCHEDULED_MINUTE = 21  # Configure the minute for hourly automatic fetches (0-59)

scheduler = BackgroundScheduler()
scheduler.start()
atexit.register(lambda: scheduler.shutdown())

data_lock = threading.Lock()

def load_config():
    """Load configuration from environment file"""
    config = {}
    try:
        with open('.env', 'r') as f:
            for line in f:
                if '=' in line and not line.strip().startswith('#'):
                    key, value = line.strip().split('=', 1)
                    config[key] = value
    except FileNotFoundError:
        print("Warning: .env file not found. Please create one with your cookie credentials.")
    return config

def get_current_data():
    """Load current data from file"""
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            # Sort data from oldest to latest based on fetch_time
            if 'data' in data and data['data']:
                data['data'] = sorted(data['data'], key=lambda x: x.get('fetch_time', '') if isinstance(x, dict) else '')
            return data
    except FileNotFoundError:
        return {"data": [], "last_updated": None, "status": "No data available"}

def save_data(data):
    """Save data to file with backup protection"""
    with data_lock:
        # Create backup before saving new data
        backup_file = f"{DATA_FILE}.backup"
        if os.path.exists(DATA_FILE):
            try:
                import shutil
                shutil.copy2(DATA_FILE, backup_file)
            except Exception as e:
                print(f"Warning: Could not create backup: {e}")
        
        # Validate data structure before saving
        if not isinstance(data, dict) or 'data' not in data or not isinstance(data['data'], list):
            print("ERROR: Invalid data structure, refusing to save to prevent data loss")
            return False
            
        try:
            # Write to temporary file first
            temp_file = f"{DATA_FILE}.tmp"
            with open(temp_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            # Only replace original if write succeeded
            import shutil
            shutil.move(temp_file, DATA_FILE)
            
            # Clean up backup if save was successful
            if os.path.exists(backup_file):
                os.remove(backup_file)
            
            return True
        except Exception as e:
            print(f"ERROR: Failed to save data: {e}")
            # Restore from backup if available
            if os.path.exists(backup_file):
                try:
                    import shutil
                    shutil.copy2(backup_file, DATA_FILE)
                    print("Restored data from backup")
                except Exception as restore_e:
                    print(f"ERROR: Could not restore from backup: {restore_e}")
            return False

def fetch_backend_data(force_save=False):
    """Fetch data from backend service
    
    Args:
        force_save: If True, always save the data even if it's duplicate (for scheduled fetches)
    """
    config = load_config()
    cookie = config.get('COOKIE')
    
    if not cookie:
        print("ERROR: Cookie not found in .env file. Please update your credentials.")
        return None
    
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "accept-language": "en-GB,en-US;q=0.9,en;q=0.8,zh-CN;q=0.7,zh;q=0.6",
        "cache-control": "no-cache",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "pragma": "no-cache",
        "sec-ch-ua": "\"Chromium\";v=\"142\", \"Google Chrome\";v=\"142\", \"Not_A Brand\";v=\"99\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "x-requested-with": "XMLHttpRequest",
        "Cookie": cookie
    }
    
    data = f"nightTags=&sortState=&roomIds=&channels=&accountIds=&date={today}%2C{today}&groupBy=day"
    
    try:
        response = requests.post(
            "https://www.bypms.cn/console/report/get",
            headers=headers,
            data=data,
            timeout=30
        )
        
        if response.status_code == 401 or response.status_code == 403:
            print("ERROR: Authentication failed. Please update your cookie in the .env file.")
            return None
            
        response.raise_for_status()
        result = response.json()
        
        # Validate response structure
        if not isinstance(result, dict) or 'data' not in result:
            print("ERROR: Invalid response structure from API")
            return None
        
        raw_data = result.get("data", {}).get("data", {}).get("rows", [])
        
        # Get current data to compare and append
        current_data_obj = get_current_data()
        existing_data = current_data_obj.get("data", [])
        
        # Create new record with timestamp
        fetch_time = datetime.now()
        
        new_records = []
        for row in raw_data:
            from collections import OrderedDict
            new_record = OrderedDict([
                ("fetch_time", fetch_time.isoformat()),
                ("Fetch Time / 获取时间", fetch_time.strftime("%Y-%m-%d %H:%M")),
                ("Net Room Revenue / 间夜金额净房费", row.get("priceClean", 0)),
                ("Average Net Rate / 均价净房费", row.get("priceCleanAvg", 0)),
                ("Net RevPAR / RevPAR净房费", row.get("revParClean", 0))
            ])
            
            # Check if this data already exists (only for manual refreshes)
            is_duplicate = False
            if not force_save:
                for existing_record in existing_data:
                    if (existing_record.get("Net Room Revenue / 间夜金额净房费") == new_record["Net Room Revenue / 间夜金额净房费"] and
                        existing_record.get("Average Net Rate / 均价净房费") == new_record["Average Net Rate / 均价净房费"] and
                        existing_record.get("Net RevPAR / RevPAR净房费") == new_record["Net RevPAR / RevPAR净房费"]):
                        is_duplicate = True
                        break
            
            if not is_duplicate:
                new_records.append(new_record)
        
        # Only save if we have new data
        if new_records:
            # Separate existing data into completed days and current day
            completed_days = []
            current_day_data = []
            new_record_date = new_records[0].get("fetch_time", "")[:10] if new_records else ""
            
            for record in existing_data:
                record_date = record.get("fetch_time", "")[:10]
                if record_date < new_record_date:
                    # This is from a previous day - keep as is (including daily totals)
                    completed_days.append(record)
                elif record_date == new_record_date and not record.get("Fetch Time / 获取时间", "").startswith("DAILY TOTAL"):
                    # This is from current day - exclude existing daily total for this day
                    current_day_data.append(record)
            
            # Combine completed days + current day data + new records
            all_data = completed_days + current_day_data + new_records
            
            # Sort by fetch_time (oldest to latest)
            all_data = sorted(all_data, key=lambda x: x.get('fetch_time', ''))
            
            # Only add daily total for the current day (last day in the data)
            if new_record_date:
                # Find all records for the new record date
                current_day_records = [r for r in all_data if r.get("fetch_time", "")[:10] == new_record_date and not r.get("Fetch Time / 获取时间", "").startswith("DAILY TOTAL")]
                
                if current_day_records:
                    # Remove any existing daily total for this day
                    all_data = [r for r in all_data if not (r.get("fetch_time", "")[:10] == new_record_date and r.get("Fetch Time / 获取时间", "").startswith("DAILY TOTAL"))]
                    
                    # Add new daily total for this day
                    last_record = current_day_records[-1]
                    daily_total = OrderedDict([
                        ("fetch_time", new_record_date + "T23:59:59"),  # Sort to end of day
                        ("Fetch Time / 获取时间", f"DAILY TOTAL {new_record_date} / 日总计 {new_record_date}"),
                        ("Net Room Revenue / 间夜金额净房费", last_record.get("Net Room Revenue / 间夜金额净房费", 0)),
                        ("Average Net Rate / 均价净房费", last_record.get("Average Net Rate / 均价净房费", 0)),
                        ("Net RevPAR / RevPAR净房费", last_record.get("Net RevPAR / RevPAR净房费", 0))
                    ])
                    all_data.append(daily_total)
                    
            # Final sort
            all_data = sorted(all_data, key=lambda x: x.get('fetch_time', ''))
            
            data_to_save = {
                "data": all_data,
                "last_updated": fetch_time.isoformat(),
                "status": "success"
            }
        else:
            # No new data, but update the last_updated timestamp
            current_data_obj['last_updated'] = fetch_time.isoformat()
            current_data_obj['status'] = "success"
            if not save_data(current_data_obj):
                print("ERROR: Failed to save updated timestamp")
            return current_data_obj
        
        if not save_data(data_to_save):
            print("ERROR: Failed to save new data")
            return None
        
        with open(LAST_FETCH_FILE, 'w') as f:
            f.write(datetime.now().isoformat())
        
        return data_to_save
        
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Failed to fetch data: {e}")
        return None
    except Exception as e:
        print(f"ERROR: Unexpected error processing data: {e}")
        return None

def scheduled_fetch():
    """Function to be called by scheduler"""
    print(f"Scheduled fetch started at {datetime.now()}")
    result = fetch_backend_data(force_save=True)  # Always save data for scheduled fetches
    if result:
        print(f"Scheduled fetch completed successfully - new data saved")
    else:
        print(f"Scheduled fetch failed")

@app.route('/')
def home():
    """Home page with data table"""
    data = get_current_data()
    return render_template('index.html', data=data)

@app.route('/api/data')
def api_data():
    """API endpoint to get current data"""
    return jsonify(get_current_data())

@app.route('/api/refresh', methods=['POST'])
def api_refresh():
    """API endpoint to manually refresh data"""
    result = fetch_backend_data()
    if result:
        return jsonify({"status": "success", "message": "Data refreshed successfully"})
    else:
        return jsonify({"status": "error", "message": "Failed to refresh data"}), 500

@app.route('/api/config')
def api_config():
    """API endpoint to get app configuration"""
    return jsonify({
        "scheduled_minute": SCHEDULED_MINUTE,
        "scheduled_description": f"Automatic fetch every hour at :{SCHEDULED_MINUTE:02d}"
    })

if __name__ == '__main__':
    import os
    
    # Only run scheduler in main process (not in reloader process)
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        try:
            # Remove existing job if it exists
            scheduler.remove_job('hourly_fetch')
        except:
            pass
        
        scheduler.add_job(
            func=scheduled_fetch,
            trigger="cron",
            minute=SCHEDULED_MINUTE,
            id='hourly_fetch'
        )
        print(f"Scheduler configured: automatic fetch at :{SCHEDULED_MINUTE:02d} every hour")
    
    app.run(debug=True, host='0.0.0.0', port=8000)