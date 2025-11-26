#!/usr/bin/env python3
"""
Monitor data.json file for changes and log when/how it changes.
This helps debug data loss issues.
"""

import json
import time
import os
from datetime import datetime

DATA_FILE = 'data.json'

def get_file_stats():
    """Get file stats and content summary"""
    try:
        stat = os.stat(DATA_FILE)
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
        
        return {
            'size': stat.st_size,
            'mtime': stat.st_mtime,
            'record_count': len(data.get('data', [])),
            'status': data.get('status'),
            'last_updated': data.get('last_updated')
        }
    except FileNotFoundError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def main():
    print(f"Monitoring {DATA_FILE} for changes...")
    print("Press Ctrl+C to stop")
    
    last_stats = get_file_stats()
    print(f"Initial state: {last_stats}")
    
    while True:
        try:
            time.sleep(2)  # Check every 2 seconds
            current_stats = get_file_stats()
            
            if current_stats != last_stats:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"\n[{timestamp}] File changed!")
                print(f"Before: {last_stats}")
                print(f"After:  {current_stats}")
                
                # Check if data was lost
                if (last_stats.get('record_count', 0) > current_stats.get('record_count', 0)):
                    print("*** WARNING: Data records decreased! Possible data loss! ***")
                
                last_stats = current_stats
                
        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            break
        except Exception as e:
            print(f"Error monitoring file: {e}")

if __name__ == '__main__':
    main()