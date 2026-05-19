#!/usr/bin/env python3
"""
School Management System - Easy Launcher
Just double-click this file to start the system!
"""

import os
import sys
import subprocess
import webbrowser
import time
import platform

def main():
    print("🏫 School Management System")
    print("=" * 30)
    print("Starting the system...")
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("Error: app.py not found!")
        print("Please run this script from the project folder.")
        input("Press Enter to exit...")
        return
    
    # Install requirements if needed
    try:
        import flask
        import flask_sqlalchemy
        print("✅ Dependencies found")
    except ImportError:
        print("📦 Installing requirements...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Requirements installed")
    
    # Open browser after delay
    def open_browser():
        time.sleep(3)
        webbrowser.open('http://localhost:5000')
        print("�� Opening browser...")
    
    import threading
    threading.Thread(target=open_browser).start()
    
    # Run the Flask app
    print("🚀 Starting web server...")
    print("The system will open in your browser automatically.")
    print("Press Ctrl+C to stop the server.")
    print("=" * 30)
    
    try:
        subprocess.run([sys.executable, 'app.py'])
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")

if __name__ == "__main__":
    main()
