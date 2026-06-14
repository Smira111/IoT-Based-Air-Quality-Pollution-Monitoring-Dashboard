"""
IoT Air Quality & Pollution Monitoring — Python Simulation
===========================================================
Simulates MQ135, DHT22, and PM2.5/PM10 sensor readings.
Classifies AQI, generates alerts, logs to CSV, and saves charts.

Run:  python simulation.py
Deps: pip install pandas matplotlib
"""

import random
import time
import csv
import os
from datetime import datetime
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # headless / no display needed
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# ── Paths ─────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.join(BASE_DIR, "..", "data")
OUTPUT_DIR  = os.path.join(BASE_DIR, "..", "outputs")
os.makedirs(DATA_DIR,   exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

CSV_PATH    = os.path.join(DATA_DIR, "sensor_log.csv")
CHART_PATH  = os.path.join(OUTPUT_DIR, "aqi_chart.png")

# ── AQI Breakpoints (PM2.5, µg/m³) ──────────────────────────
AQI_BREAKPOINTS = [
    (0,   12,   0,   50,  "Good",       "🟢"),
    (12,  35,   51,  100, "Moderate",   "🟡"),
    (35,  55,   101, 150, "Unhealthy",  "🟠"),
    (55,  150,  151, 200, "Poor",       "🔴"),
    (150, 250,  201, 300, "Very Poor",  "🟣"),
    (250, 500,  301, 500, "Hazardous",  "⚫"),
]

def calculate_aqi(pm25: float) -> tuple[int, str, str]:
    """Return (aqi_value, category, emoji) for a PM2.5 concentration."""
    for c_lo, c_hi, i_lo, i_hi, cat, emoji in AQI_BREAKPOINTS:
        if c_lo <= pm25 <= c_hi:
            aqi = ((i_hi - i_lo) / (c_hi - c_lo)) * (pm25 - c_lo) + i_lo
            return int(aqi), cat, emoji
    return 500, "Hazardous", "⚫"

# ── Scenario Generator ────────────────────────────────────────
SCENARIOS = [
    ("Normal",     dict(pm25=(5, 12),  pm10=(10, 20), gas=(100, 200), temp=(22, 28), hum=(40, 60))),
    ("Moderate",   dict(pm25=(13, 35), pm10=(21, 50), gas=(201, 350), temp=(28, 33), hum=(55, 70))),
    ("Smoke Leak", dict(pm25=(36, 80), pm10=(51,120), gas=(351, 600), temp=(30, 38), hum=(60, 80))),
    ("Hazardous",  dict(pm25=(151,300),pm10=(200,400),gas=(601,900),  temp=(35, 45), hum=(70, 90))),
]

def read_sensors(scenario_name: str) -> dict:
    """Simulate sensor readings for the given scenario."""
    params = SCENARIOS[0][1]
    for name, p in SCENARIOS:
        if name == scenario_name:
            params = p
            break

    pm25 = round(random.uniform(*params["pm25"]), 1)
    pm10 = round(random.uniform(*params["pm10"]), 1)
    gas  = random.randint(*params["gas"])
    temp = round(random.uniform(*params["temp"]), 1)
    hum  = round(random.uniform(*params["hum"]),  1)
    aqi, category, emoji = calculate_aqi(pm25)

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "scenario":  scenario_name,
        "pm25":      pm25,
        "pm10":      pm10,
        "gas_raw":   gas,
        "temperature": temp,
        "humidity":  hum,
        "aqi":       aqi,
        "category":  category,
        "emoji":     emoji,
        "alert":     "YES" if category in ("Poor", "Very Poor", "Hazardous") else "NO",
    }

# ── Alert Engine ─────────────────────────────────────────────
def trigger_alert(reading: dict):
    if reading["alert"] == "YES":
        print(f"\n  ⚠️  ALERT! Air Quality {reading['category']} — AQI {reading['aqi']}")
        print(f"  PM2.5: {reading['pm25']} µg/m³ | PM10: {reading['pm10']} µg/m³")
        print(f"  Action: Limit outdoor exposure. Wear mask if necessary.\n")

# ── CSV Logger ────────────────────────────────────────────────
CSV_FIELDS = ["timestamp","scenario","pm25","pm10","gas_raw",
              "temperature","humidity","aqi","category","alert"]

def log_to_csv(reading: dict):
    write_header = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow({k: reading[k] for k in CSV_FIELDS})

# ── Chart Generator ───────────────────────────────────────────
def generate_charts():
    if not os.path.exists(CSV_PATH):
        print("[Chart] No data yet.")
        return

    df = pd.read_csv(CSV_PATH)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    fig, axes = plt.subplots(3, 1, figsize=(14, 10), facecolor="#0d1117")
    fig.suptitle("IoT Air Quality Monitoring — Sensor Dashboard",
                 fontsize=16, color="white", fontweight="bold", y=0.98)

    colors = {"pm25": "#ff6b6b", "pm10": "#ffa94d",
              "aqi": "#74c0fc", "temperature": "#63e6be", "humidity": "#da77f2"}

    # PM2.5 & PM10
    ax = axes[0]
    ax.set_facecolor("#161b22")
    ax.plot(df["timestamp"], df["pm25"], color=colors["pm25"], label="PM2.5 (µg/m³)", linewidth=2)
    ax.plot(df["timestamp"], df["pm10"], color=colors["pm10"], label="PM10 (µg/m³)",  linewidth=2, linestyle="--")
    ax.axhline(35, color="#ff6b6b", linestyle=":", alpha=0.5, label="PM2.5 Moderate Threshold")
    ax.set_ylabel("Particulate Matter", color="white")
    ax.legend(facecolor="#0d1117", labelcolor="white", fontsize=8)
    ax.tick_params(colors="white"); ax.spines[:].set_color("#30363d")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))

    # AQI
    ax = axes[1]
    ax.set_facecolor("#161b22")
    ax.plot(df["timestamp"], df["aqi"], color=colors["aqi"], linewidth=2, label="AQI")
    ax.fill_between(df["timestamp"], df["aqi"], alpha=0.2, color=colors["aqi"])
    for threshold, label in [(50,"Good"),(100,"Moderate"),(200,"Poor"),(300,"Hazardous")]:
        ax.axhline(threshold, linestyle=":", alpha=0.4, color="white")
        ax.text(df["timestamp"].iloc[-1], threshold+2, label, color="white", fontsize=7, ha="right")
    ax.set_ylabel("AQI Value", color="white")
    ax.legend(facecolor="#0d1117", labelcolor="white", fontsize=8)
    ax.tick_params(colors="white"); ax.spines[:].set_color("#30363d")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))

    # Temperature & Humidity
    ax = axes[2]
    ax.set_facecolor("#161b22")
    ax2 = ax.twinx()
    ax.plot(df["timestamp"],  df["temperature"], color=colors["temperature"], label="Temp (°C)", linewidth=2)
    ax2.plot(df["timestamp"], df["humidity"],    color=colors["humidity"],    label="Humidity (%)", linewidth=2, linestyle="--")
    ax.set_ylabel("Temperature (°C)", color=colors["temperature"])
    ax2.set_ylabel("Humidity (%)",    color=colors["humidity"])
    ax.tick_params(colors="white"); ax2.tick_params(colors="white")
    ax.spines[:].set_color("#30363d"); ax2.spines[:].set_color("#30363d")
    ax.set_facecolor("#161b22")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    lines1, l1 = ax.get_legend_handles_labels()
    lines2, l2 = ax2.get_legend_handles_labels()
    ax.legend(lines1+lines2, l1+l2, facecolor="#0d1117", labelcolor="white", fontsize=8)

    plt.tight_layout()
    plt.savefig(CHART_PATH, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    plt.close()
    print(f"[Chart] Saved → {CHART_PATH}")

# ── Main Simulation Loop ──────────────────────────────────────
def run_simulation(cycles_per_scenario: int = 5, delay_sec: float = 0.5):
    print("=" * 56)
    print("  IoT Air Quality Monitor — Python Simulation")
    print("=" * 56)

    all_readings = []
    for scenario_name, _ in SCENARIOS:
        print(f"\n{'─'*56}")
        print(f"  Scenario: {scenario_name}")
        print(f"{'─'*56}")
        for i in range(cycles_per_scenario):
            reading = read_sensors(scenario_name)
            log_to_csv(reading)
            all_readings.append(reading)

            print(f"  [{reading['timestamp']}] "
                  f"AQI:{reading['aqi']:3d} {reading['emoji']}  "
                  f"PM2.5:{reading['pm25']:5.1f}  PM10:{reading['pm10']:5.1f}  "
                  f"Temp:{reading['temperature']}°C  Hum:{reading['humidity']}%  "
                  f"Gas:{reading['gas_raw']}")
            trigger_alert(reading)
            time.sleep(delay_sec)

    generate_charts()
    print(f"\n[Done] {len(all_readings)} readings logged → {CSV_PATH}")
    return all_readings

if __name__ == "__main__":
    run_simulation(cycles_per_scenario=6, delay_sec=0.3)
