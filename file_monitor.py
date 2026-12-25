import os
import hashlib
import json
import datetime
from pathlib import Path

class DirectoryMonitor:
    def __init__(self, directory_path=None):
        # Load configuration
        max_history = 100
        try:
            with open('config.json') as f:
                config = json.load(f)
            default_dir = config.get('default_directory', '.')
            log_dir = config.get('log_directory', 'monitor_logs')
            max_history = config.get('max_history', 100)
        except FileNotFoundError:
            default_dir = '.'
            log_dir = 'monitor_logs'
        try:
            self.max_history = max(1, int(max_history))
        except (TypeError, ValueError):
            self.max_history = 100
        
        if directory_path is None:
            directory_path = default_dir
            
        self.directory_path = Path(directory_path)
        self.log_directory = self.directory_path / log_dir
        self.log_directory.mkdir(exist_ok=True)
    
    def get_file_hash(self, file_path):
        """Calculate SHA256 hash of a file"""
        hash_sha256 = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception as e:
            print(f"Error calculating hash for {file_path}: {e}")
            return None
    
    def get_directory_state(self, progress=None):
        """Get current state of directory with file hashes.

        progress: optional callable receiving an int percent (0-100).
        """
        state = {
            "timestamp": datetime.datetime.now().isoformat(),
            "files": {}
        }

        files = [p for p in self.directory_path.rglob("*") if p.is_file()]
        total = len(files)

        for index, file_path in enumerate(files, start=1):
            if progress is not None and (index % 20 == 0 or index == total):
                progress(int(index * 100 / total) if total else 100)
            relative_path = file_path.relative_to(self.directory_path)
            file_hash = self.get_file_hash(file_path)

            if file_hash:
                state["files"][str(relative_path)] = {
                    "size": file_path.stat().st_size,
                    "hash": file_hash,
                    "modified_time": datetime.datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                }
        
        return state
    
    def save_state(self, progress=None):
        """Save current directory state to log file.

        progress: optional callable receiving an int percent (0-100).
        """
        state = self.get_directory_state(progress=progress)
        return self.save_state_object(state)

    def prune_history(self):
        """Delete oldest snapshot files beyond max_history. Returns count removed."""
        try:
            limit = max(1, int(self.max_history))
        except (TypeError, ValueError):
            limit = 100
        snapshots = sorted(self.log_directory.glob("state_*.json"))
        excess = len(snapshots) - limit
        removed = 0
        if excess > 0:
            for old_file in snapshots[:excess]:
                try:
                    old_file.unlink()
                    removed += 1
                except OSError as e:
                    print(f"Error removing old snapshot {old_file}: {e}")
        if removed:
            print(f"Pruned {removed} old snapshot(s); keeping newest {limit}")
        return removed

    def save_state_object(self, state):
        """Write an already-computed state dict to a timestamped log file."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        log_file = self.log_directory / f"state_{timestamp}.json"
        
        with open(log_file, 'w') as f:
            json.dump(state, f, indent=2)
        
        self.prune_history()
        print(f"State saved to {log_file}")
        return str(log_file)
    
    def get_log_files(self):
        """Get list of all log files"""
        log_files = list(self.log_directory.glob("state_*.json"))
        return sorted(log_files, key=lambda x: x.name)
    
    def load_state(self, log_file_path):
        """Load directory state from log file"""
        with open(log_file_path, 'r') as f:
            return json.load(f)
    
    def compare_states(self, old_state, new_state):
        """Compare two states and return differences"""
        old_files = set(old_state["files"].keys())
        new_files = set(new_state["files"].keys())
        
        added_files = new_files - old_files
        removed_files = old_files - new_files
        modified_files = set()
        
        # Check for modified files
        for file_path in old_files & new_files:
            if (old_state["files"][file_path]["hash"] != 
                new_state["files"][file_path]["hash"]):
                modified_files.add(file_path)
        
        return {
            "added": list(added_files),
            "removed": list(removed_files),
            "modified": list(modified_files)
        }
    
    def compare_with_previous(self, progress=None):
        """Compare current state with previous saved states.

        progress: optional callable receiving an int percent (0-100).
        """
        log_files = self.get_log_files()
        
        if len(log_files) < 2:
            print("Not enough log files for comparison")
            return None
        
        # Compare current state with the most recent log
        current_state = self.get_directory_state(progress=progress)
        latest_log_file = log_files[-1]
        previous_state = self.load_state(latest_log_file)
        
        differences = self.compare_states(previous_state, current_state)
        
        print("=== Directory Change Analysis ===")
        print(f"Comparison: Current vs {latest_log_file.name}")
        print(f"Timestamp (Current): {current_state['timestamp']}")
        print(f"Timestamp (Previous): {previous_state['timestamp']}")
        print()
        
        if differences["added"]:
            print("Added files:")
            for file in differences["added"]:
                print(f"  - {file}")
        else:
            print("No new files added")
            
        if differences["removed"]:
            print("\nRemoved files:")
            for file in differences["removed"]:
                print(f"  - {file}")
        else:
            print("\nNo files removed")
            
        if differences["modified"]:
            print("\nModified files:")
            for file in differences["modified"]:
                print(f"  - {file}")
        else:
            print("\nNo files modified")
        
        return differences
    
    def run_monitoring(self):
        """Run the monitoring process"""
        print("Starting directory monitoring...")
        print(f"Monitoring directory: {self.directory_path}")
        print()
        
        # Save current state
        self.save_state()
        
        print("Monitoring complete. Use compare_with_previous() to check changes.")
    
    def list_history(self):
        """List all saved states with timestamps"""
        log_files = self.get_log_files()
        
        if not log_files:
            print("No history available")
            return
        
        print("=== Directory History ===")
        for log_file in reversed(log_files):  # Show newest first
            timestamp = log_file.name.replace('state_', '').replace('.json', '')
            print(f"- {timestamp} ({log_file.name})")

def main():
    # Get directory path from user or use current directory as default
    directory_path = input("Enter directory to monitor (or press Enter for current): ").strip()
    
    if not directory_path:
        directory_path = None  # Will use config default
    
    try:
        monitor = DirectoryMonitor(directory_path)
        
        while True:
            print("\n=== Directory Monitor Menu ===")
            print("1. Save current state")
            print("2. Compare with previous state")
            print("3. List history")
            print("4. Exit")
            
            choice = input("Choose an option (1-4): ").strip()
            
            if choice == "1":
                monitor.save_state()
            elif choice == "2":
                monitor.compare_with_previous()
            elif choice == "3":
                monitor.list_history()
            elif choice == "4":
                print("Exiting...")
                break
            else:
                print("Invalid option. Please try again.")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()