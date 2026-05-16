#!/usr/bin/env python3
"""
Quick Start Guide - Job Market Analytics Platform
Run this script to start the Streamlit dashboard
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Start the Streamlit frontend"""
    
    print("=" * 60)
    print("📊 Job Market Analytics Platform - Frontend Launcher")
    print("=" * 60)
    print()

    # Get the frontend directory
    frontend_dir = Path(__file__).parent / "frontend"

    if not frontend_dir.exists():
        print("❌ Error: Frontend directory not found!")
        print(f"   Expected at: {frontend_dir}")
        sys.exit(1)

    # Check if app.py exists
    app_file = frontend_dir / "app.py"
    if not app_file.exists():
        print("❌ Error: app.py not found in frontend directory!")
        sys.exit(1)

    print("✅ Frontend directory found")
    print(f"   Location: {frontend_dir}")
    print()

    # Check Python environment
    print("🔍 Checking Python environment...")
    print(f"   Python version: {sys.version.split()[0]}")
    print(f"   Python path: {sys.executable}")
    print()

    # Check required packages
    print("📦 Checking dependencies...")
    required_packages = ['streamlit', 'pandas', 'plotly', 'pyodbc']
    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} - NOT INSTALLED")
            missing_packages.append(package)

    if missing_packages:
        print()
        print("⚠️  Missing packages detected!")
        print(f"   Run: pip install {' '.join(missing_packages)}")
        print()
        response = input("Would you like to install missing packages? (y/n): ").lower()
        if response == 'y':
            print()
            print("Installing missing packages...")
            subprocess.run([
                sys.executable, '-m', 'pip', 'install',
                *missing_packages
            ])
        else:
            print("❌ Cannot continue without required packages")
            sys.exit(1)

    print()
    print("=" * 60)
    print("🚀 Starting Streamlit Dashboard")
    print("=" * 60)
    print()
    print("📌 Dashboard will be available at:")
    print("   http://localhost:8501")
    print()
    print("📝 Command line arguments:")
    print("   streamlit run frontend/app.py")
    print()
    print("🛑 Press Ctrl+C to stop the server")
    print()

    # Start Streamlit
    try:
        os.chdir(frontend_dir.parent)  # Change to project root
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run',
            str(app_file),
            '--logger.level=error',
            '--client.showErrorDetails=true'
        ])
    except KeyboardInterrupt:
        print("\n✅ Dashboard stopped")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting dashboard: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
