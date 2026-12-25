#!/usr/bin/env python3
"""
Build script for Directory Monitor GUI application using PyInstaller
"""

import subprocess
import sys
import os

def build_gui():
    """Build the GUI application into a standalone executable"""
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        except subprocess.CalledProcessError:
            print("Failed to install PyInstaller")
            return False
    
    # Build command
    build_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",           # Create single executable file
        "--windowed",          # No console window for GUI app
        "--name", "DirectoryMonitor",  # Executable name
        "--icon", "icon.ico",   # Icon for the executable itself
        # bundle the icon inside the exe so the window can use it too
        "--add-data", f"icon.ico{os.pathsep}.",
        "gui_monitor.py"       # Main script
    ]
    
    try:
        print("Building Directory Monitor GUI application...")
        subprocess.check_call(build_cmd)
        print("Build completed successfully!")
        print("Executable can be found in the 'dist' folder")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        return False

if __name__ == "__main__":
    build_gui()