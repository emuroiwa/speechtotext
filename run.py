#!/usr/bin/env python3
"""
Simple launcher script for Real-Time Call Transcription Application
"""

import sys
import os
import subprocess
from pathlib import Path


def check_dependencies():
    """Quick check for essential dependencies"""
    try:
        import tkinter
        import numpy
        import pyaudio
        import speech_recognition
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False


def main():
    """Main launcher function"""
    print("🎙️  Real-Time Call Transcription Application")
    print("=" * 50)
    
    # Check if we're in the right directory
    current_dir = Path(__file__).parent.absolute()
    main_file = current_dir / "main.py"
    
    if not main_file.exists():
        print("❌ main.py not found in current directory")
        print(f"Expected location: {main_file}")
        return 1
    
    # Quick dependency check
    print("Checking dependencies...")
    if not check_dependencies():
        return 1
    
    print("✅ Dependencies OK")
    print("🚀 Starting application...")
    print("-" * 50)
    
    # Launch the main application
    try:
        # Use the same Python interpreter that's running this script
        os.execv(sys.executable, [sys.executable, str(main_file)] + sys.argv[1:])
    except Exception as e:
        print(f"❌ Failed to start application: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())