"""
main.py — IoT Air Quality & Pollution Monitoring Dashboard
===========================================================
Entry point. Runs the full pipeline:
  1. Python sensor simulation
  2. Report & chart generation
  3. Launches the local web dashboard (dashboard/app.py)

Usage:
  python main.py              # full run
  python main.py --sim-only   # only simulation
  python main.py --dash-only  # only dashboard (needs existing data)
"""

import sys
import os

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "python_simulation"))

def run_simulation():
    print("\n" + "="*60)
    print("  STEP 1: Running Sensor Simulation")
    print("="*60)
    from simulation import run_simulation as sim
    sim(cycles_per_scenario=8, delay_sec=0.1)

def run_reports():
    print("\n" + "="*60)
    print("  STEP 2: Generating Reports & Charts")
    print("="*60)
    from report_generator import main as rpt
    rpt()

def run_dashboard():
    print("\n" + "="*60)
    print("  STEP 3: Launching Web Dashboard")
    print("  Open http://localhost:5000 in your browser")
    print("="*60)
    dashboard_path = os.path.join(BASE, "dashboard", "app.py")
    os.system(f"python {dashboard_path}")

if __name__ == "__main__":
    args = sys.argv[1:]

    if "--dash-only" in args:
        run_dashboard()
    elif "--sim-only" in args:
        run_simulation()
    elif "--report-only" in args:
        run_reports()
    else:
        run_simulation()
        run_reports()
        print("\n" + "="*60)
        print("  All steps complete!")
        print(f"  CSV log    : data/sensor_log.csv")
        print(f"  AQI chart  : outputs/aqi_chart.png")
        print(f"  Pie chart  : outputs/category_distribution.png")
        print(f"  Text report: reports/air_quality_report.txt")
        print(f"  Dashboard  : run  python main.py --dash-only")
        print("="*60)
