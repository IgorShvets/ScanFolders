#!/usr/bin/env python3
"""
Auto Directory Monitor - Automatically monitor directory changes at set intervals
"""

import time
import sys
from pathlib import Path

# Add the current directory to Python path so we can import file_monitor
sys.path.append(str(Path(__file__).parent))

from file_monitor import DirectoryMonitor

def auto_monitor(directory_path, interval_seconds=300):
    """
    Automatically monitor a directory at set intervals
    
    Args:
        directory_path (str): Path to directory to monitor
        interval_seconds (int): Time between checks in seconds (default 5 minutes)
    """
    
    print(f"Starting auto-monitoring of: {directory_path}")
    print(f"Checking every {interval_seconds} seconds")
    print("Press Ctrl+C to stop")
    print("-" * 50)
    
    monitor = DirectoryMonitor(directory_path)
    
    try:
        while True:
            # Save current state
            log_file = monitor.save_state()
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Saved state to {Path(log_file).name}")
            
            # Wait for next interval
            time.sleep(interval_seconds)
            
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user")
    except Exception as e:
        print(f"Error during monitoring: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        directory = sys.argv[1]
    else:
        directory = "."
    
    if len(sys.argv) > 2:
        interval = int(sys.argv[2])
    else:
        interval = 300  # 5 minutes
    
    auto_monitor(directory, interval)