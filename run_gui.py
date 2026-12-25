#!/usr/bin/env python3
"""
Run the Directory Monitor GUI application
"""

import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from gui_monitor import main
    main()
except ImportError as e:
    print(f"Failed to import GUI module: {e}")
    print("Make sure all required files are present in the working directory.")
    sys.exit(1)
except Exception as e:
    print(f"Error running GUI application: {e}")
    sys.exit(1)