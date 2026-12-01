"""
HousePriceAI — Interactive Dashboard Launcher
Starts the FastAPI server (07_Backend) serving the PropMetric India SPA (08_Frontend)
and opens the dashboard in the default web browser.
"""
import os
import subprocess
import sys
import time
import webbrowser

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, "07_Backend")


def main():
    print("=" * 65)
    print("  PropMetric India — HousePriceAI Interactive Dashboard")
    print("=" * 65)
    print("Starting FastAPI + Frontend SPA on http://localhost:8000 ...")
    cmd = [
        sys.executable, "-m", "uvicorn", "app.main:app",
        "--host", "0.0.0.0", "--port", "8000",
    ]
    proc = subprocess.Popen(cmd, cwd=BACKEND_DIR)
    time.sleep(3)
    webbrowser.open("http://localhost:8000/#/dashboard")
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()


if __name__ == "__main__":
    main()
