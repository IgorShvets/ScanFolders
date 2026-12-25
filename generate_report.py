#!/usr/bin/env python3
"""
Generate report of directory changes over time.

The core logic lives in build_report(), which returns structured data
suitable for both the CLI and the GUI.
"""

import sys
from pathlib import Path

# Add the current directory to Python path so we can import file_monitor
sys.path.append(str(Path(__file__).parent))

from file_monitor import DirectoryMonitor


def build_report(directory_path):
    """
    Build a comprehensive report of changes across all saved snapshots.

    Args:
        directory_path (str): Path to the monitored directory

    Returns:
        dict with keys:
            directory       - monitored directory path
            snapshots       - total number of snapshots
            unique_files    - total unique files tracked
            avg_files       - average files per snapshot
            timeline        - list of entries:
                              {timestamp, log_file, added, removed, modified,
                               hashes: {path: sha256}}
                             (timeline is empty when there is a single snapshot)
    """
    monitor = DirectoryMonitor(directory_path)
    log_files = monitor.get_log_files()

    timeline = []
    unique_files = set()
    total_files = 0

    previous_state = None
    for log_file in log_files:
        state = monitor.load_state(log_file)

        total_files += len(state["files"])
        unique_files.update(state["files"].keys())

        if previous_state is not None:
            differences = monitor.compare_states(previous_state, state)
            # Collect SHA-256 hashes for all changed files
            hashes = {}
            for path in (list(differences["added"])
                         + list(differences["modified"])):
                hashes[path] = state["files"][path]["hash"]
            for path in differences["removed"]:
                hashes[path] = previous_state["files"][path]["hash"]
            timeline.append({
                "timestamp": state["timestamp"],
                "log_file": log_file.name,
                "added": differences["added"],
                "removed": differences["removed"],
                "modified": differences["modified"],
                "hashes": hashes,
            })

        previous_state = state

    return {
        "directory": str(Path(directory_path).resolve()),
        "snapshots": len(log_files),
        "unique_files": len(unique_files),
        "avg_files": (total_files / len(log_files)) if log_files else 0.0,
        "timeline": timeline,
    }


def format_report(report):
    """Render a report dict into plain text (used by CLI and as fallback)."""
    lines = []
    lines.append("Directory Change Report")
    lines.append("=" * 50)
    lines.append(f"Directory: {report['directory']}")
    lines.append(f"Total snapshots: {report['snapshots']}")
    lines.append("")

    if report["timeline"]:
        for entry in report["timeline"]:
            hashes = entry.get("hashes", {})
            lines.append(f"Changes at {entry['timestamp']} ({entry['log_file']}):")

            added = entry["added"]
            removed = entry["removed"]
            modified = entry["modified"]

            if added or removed or modified:
                if added:
                    lines.append(f"  Added: {len(added)} files")
                if removed:
                    lines.append(f"  Removed: {len(removed)} files")
                if modified:
                    lines.append(f"  Modified: {len(modified)} files")
            else:
                lines.append("  No changes detected")

            for label, items in (("Added files", added),
                                 ("Removed files", removed),
                                 ("Modified files", modified)):
                if items:
                    lines.append(f"    {label} (with SHA-256):")
                    for path in items:
                        lines.append(f"      - {path}  [{hashes.get(path, '—')}]")

            lines.append("")
    else:
        lines.append("No timeline data available (only one snapshot)")
        lines.append("")

    lines.append("Summary:")
    lines.append(f"  Total files tracked: {report['unique_files']}")
    lines.append(f"  Average files per snapshot: {report['avg_files']:.1f}")

    return "\n".join(lines)


def generate_report(directory_path, output_file=None):
    """
    Generate a comprehensive report of changes in directory history.

    Args:
        directory_path (str): Path to directory that was monitored
        output_file (str): Optional path for output report file
    """
    report = build_report(directory_path)

    if report["snapshots"] == 0:
        print("No history found for this directory")
        return

    print(f"Generating report for {report['snapshots']} snapshots...")
    print("-" * 50)

    text = format_report(report)

    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Report saved to {output_file}")
    else:
        print(text)


if __name__ == "__main__":
    directory_path = "."
    output_file = None

    if len(sys.argv) > 1:
        directory_path = sys.argv[1]

    if len(sys.argv) > 2:
        output_file = sys.argv[2]

    generate_report(directory_path, output_file)