import os
import re
import sys
import hashlib
import json
import datetime
from pathlib import Path

# --------------------------------------------------------------------------
# Registry of scanned directories (stored in config.json)
# --------------------------------------------------------------------------
def _read_config_file():
    try:
        with open('config.json', encoding='utf-8') as f:
            cfg = json.load(f)
        return cfg if isinstance(cfg, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_config_file(cfg):
    try:
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(cfg, f, indent=4, ensure_ascii=False)
    except OSError as e:
        print(f"Error writing config: {e}")


def safe_name_for(path):
    """Filesystem-safe unique folder name for a directory path."""
    resolved = Path(path).resolve()
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", resolved.name)
    name = name.strip().rstrip(". ")
    if not name:
        name = "root"
    digest = hashlib.sha1(str(resolved).lower().encode("utf-8"))
    return f"{name}_{digest.hexdigest()[:8]}"


def resolve_log_dir(log_dir, directory_path):
    """Resolve the snapshot storage location for a directory path.

    ``log_dir`` follows the same rules as the ``log_directory`` config
    value: a relative name goes inside the monitored directory, ``@app``
    resolves next to the program, an absolute path is used as the base —
    with a per-directory subfolder for the latter two.
    """
    value = str(log_dir or "").strip()
    if not value:
        value = "@app"
    if value.lower() == "@app":
        if getattr(sys, "frozen", False):
            base = Path(sys.executable).resolve().parent
        else:
            base = Path(__file__).resolve().parent
        return base / "monitor_logs" / safe_name_for(directory_path)
    candidate = Path(value)
    if candidate.is_absolute():
        return candidate / safe_name_for(directory_path)
    return Path(directory_path) / value


def log_dir_for(directory_path):
    """Snapshot folder for a directory, using the current config."""
    cfg = _read_config_file()
    return resolve_log_dir(cfg.get('log_directory', '@app'),
                           directory_path)


def register_scanned_directory(path, files_count, bytes_total):
    """Remember (or update) a scanned directory in config.json."""
    key = str(Path(path).resolve())
    cfg = _read_config_file()
    entries = cfg.get('scanned_directories')
    if not isinstance(entries, dict):
        entries = {}
    entry = entries.get(key)
    if not isinstance(entry, dict):
        entry = {}
    entry['path'] = key
    entry['scans'] = int(entry.get('scans', 0)) + 1
    entry['files'] = int(files_count)
    entry['bytes'] = int(bytes_total)
    entry['last_scan'] = datetime.datetime.now().isoformat()
    entries[key] = entry
    cfg['scanned_directories'] = entries
    _write_config_file(cfg)


def get_scanned_directories():
    """All remembered directories, newest scan first."""
    cfg = _read_config_file()
    entries = cfg.get('scanned_directories')
    if not isinstance(entries, dict):
        return []
    result = []
    for key, entry in entries.items():
        if not isinstance(entry, dict):
            continue
        result.append({
            'path': str(entry.get('path', key)),
            'scans': int(entry.get('scans', 0)),
            'files': int(entry.get('files', 0)),
            'bytes': int(entry.get('bytes', 0)),
            'last_scan': str(entry.get('last_scan', '')),
        })
    result.sort(key=lambda e: e['last_scan'], reverse=True)
    return result


def rename_scanned_directory(old_path, new_path):
    """Move a registry entry to a new path; returns True on change."""
    old_key = str(Path(old_path).resolve())
    new_key = str(Path(new_path).resolve())
    if old_key == new_key:
        return False
    cfg = _read_config_file()
    entries = cfg.get('scanned_directories')
    if not isinstance(entries, dict) or old_key not in entries:
        return False
    entry = entries.pop(old_key)
    entry['path'] = new_key
    entries.setdefault(new_key, entry)
    cfg['scanned_directories'] = entries
    _write_config_file(cfg)
    return True


def unregister_scanned_directory(path):
    """Forget a directory from the registry; returns True if removed."""
    key = str(Path(path).resolve())
    cfg = _read_config_file()
    entries = cfg.get('scanned_directories')
    if not isinstance(entries, dict) or key not in entries:
        return False
    entries.pop(key)
    cfg['scanned_directories'] = entries
    _write_config_file(cfg)
    return True


class DirectoryMonitor:
    def __init__(self, directory_path=None):
        # Load configuration
        max_history = 100
        try:
            with open('config.json') as f:
                config = json.load(f)
            default_dir = config.get('default_directory', '.')
            log_dir = config.get('log_directory', '@app')
            max_history = config.get('max_history', 100)
        except FileNotFoundError:
            default_dir = '.'
            log_dir = '@app'
        try:
            self.max_history = max(1, int(max_history))
        except (TypeError, ValueError):
            self.max_history = 100
        
        if directory_path is None:
            directory_path = default_dir
            
        self.directory_path = Path(directory_path)
        self.log_directory = self._resolve_log_dir(log_dir)
        self.log_directory.mkdir(parents=True, exist_ok=True)

    def _resolve_log_dir(self, log_dir):
        """Resolve the snapshot storage location from config value.

        Supported values of ``log_dir``:
        - "@app"  -> folder ``monitor_logs`` next to the program
          (next to the .exe when frozen, next to this module otherwise),
          with a per-monitored-directory subfolder inside it;
        - absolute path -> used as the storage base, again with a
          per-monitored-directory subfolder inside it;
        - anything else -> treated as a folder name inside the
          monitored directory (classic behaviour).

        The per-directory subfolder keeps snapshots of different scanned
        directories apart: each scan only ever shows its own history.
        """
        return resolve_log_dir(log_dir, self.directory_path)

    def _safe_dir_name(self):
        """Filesystem-safe unique folder name for the monitored directory.

        Combines the sanitized last path component with a short hash of
        the resolved absolute path, so two different directories never
        share one snapshot folder even if they have the same name.
        """
        return safe_name_for(self.directory_path)
    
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
    
    def _is_own_log_file(self, file_path):
        """True if file lives inside the program's own log folder.

        Such files are excluded from scans: otherwise every scan would
        add its own snapshot to the monitored directory and pollute
        change reports (feedback loop).
        """
        try:
            file_path.resolve().relative_to(self.log_directory.resolve())
            return True
        except (ValueError, OSError):
            return False

    def get_directory_state(self, progress=None):
        """Get current state of directory with file hashes.

        Files inside the program's own log folder (monitor_logs) are
        excluded from the state, so the program never counts its own
        snapshots as changes.

        progress: optional callable receiving an int percent (0-100).
        """
        state = {
            "timestamp": datetime.datetime.now().isoformat(),
            "files": {}
        }

        files = [p for p in self.directory_path.rglob("*")
                 if p.is_file() and not self._is_own_log_file(p)]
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
        self._register_in_config(state)
        print(f"State saved to {log_file}")
        return str(log_file)

    def _register_in_config(self, state):
        """Update the scanned-directories registry in config.json."""
        files = state.get('files', {})
        bytes_total = sum(int(info.get('size', 0)) for info in files.values())
        try:
            register_scanned_directory(str(self.directory_path),
                                       len(files), bytes_total)
        except Exception as e:
            print(f"Error updating directory registry: {e}")
    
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