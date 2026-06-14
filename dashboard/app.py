"""
dashboard/app.py — Flask Web Dashboard
=======================================
Live dashboard for IoT Air Quality Monitoring.
Reads from data/sensor_log.csv and serves a real-time web UI.

Install: pip install flask pandas
Run    : python dashboard/app.py
Open   : http://localhost:5000
"""

import os
import json
import random
import csv
from datetime import datetime
from flask import Flask, render_template, jsonify, send_from_directory

# ── Path setup ────────────────────────────────────────────────
BASE      = os.path.dirname(os.path.abspath(__file__))
ROOT      = os.path.dirname(BASE)
DATA_DIR  = os.path.join(ROOT, "data")
CSV_PATH  = os.path.join(DATA_DIR, "sensor_log.csv")
os.makedirs(DATA_DIR, exist_ok=True)

app = Flask(__name__, template_folder=BASE, static_folder=BASE)

# ── AQI helper ────────────────────────────────────────────────
AQI_BP = [
    (0,12,0,50,"Good","#40c057"),
    (12,35,51,100,"Moderate","#fab005"),
    (35,55,101,150,"Unhealthy","#fd7e14"),
    (55,150,151,200,"Poor","#fa5252"),
    (150,250,201,300,"Very Poor","#cc5de8"),
    (250,500,301,500,"Hazardous","#212529"),
]

def calc_aqi(pm25):
    for c_lo,c_hi,i_lo,i_hi,cat,color in AQI_BP:
        if c_lo <= pm25 <= c_hi:
            aqi = int(((i_hi-i_lo)/(c_hi-c_lo))*(pm25-c_lo)+i_lo)
            return aqi, cat, color
    return 500,"Hazardous","#212529"

# ── Simulate one reading (fallback if no CSV) ─────────────────
SCENARIOS = [
    ("Normal",   (5,12),  (10,22), (100,200),(22,28),(40,60)),
    ("Moderate", (13,35), (21,50), (201,350),(28,33),(55,70)),
    ("Poor",     (36,80), (51,120),(351,600),(30,38),(60,80)),
    ("Hazardous",(151,300),(200,400),(601,900),(35,45),(70,90)),
]

def simulate_reading():
    name, pm25r, pm10r, gasr, tempr, humr = random.choice(SCENARIOS)
    pm25 = round(random.uniform(*pm25r),1)
    pm10 = round(random.uniform(*pm10r),1)
    aqi, cat, color = calc_aqi(pm25)
    return {
        "timestamp":   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "scenario":    name,
        "pm25":        pm25,
        "pm10":        pm10,
        "gas_raw":     random.randint(*gasr),
        "temperature": round(random.uniform(*tempr),1),
        "humidity":    round(random.uniform(*humr),1),
        "aqi":         aqi,
        "category":    cat,
        "color":       color,
        "alert":       "YES" if cat in ("Poor","Very Poor","Hazardous") else "NO",
    }

def log_reading(r):
    fields = ["timestamp","scenario","pm25","pm10","gas_raw","temperature","humidity","aqi","category","alert"]
    write_hdr = not os.path.exists(CSV_PATH)
    with open(CSV_PATH,"a",newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if write_hdr: w.writeheader()
        w.writerow({k:r[k] for k in fields})

def load_history(n=50):
    if not os.path.exists(CSV_PATH):
        return []
    rows = []
    with open(CSV_PATH) as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows[-n:]

# ── Routes ────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/live")
def api_live():
    """Return a fresh simulated reading (and log it)."""
    r = simulate_reading()
    log_reading(r)
    return jsonify(r)

@app.route("/api/history")
def api_history():
    return jsonify(load_history(60))

@app.route("/api/stats")
def api_stats():
    hist = load_history(200)
    if not hist:
        return jsonify({})
    aqi_vals = [int(r["aqi"]) for r in hist]
    pm25_vals = [float(r["pm25"]) for r in hist]
    from collections import Counter
    cats = Counter(r["category"] for r in hist)
    return jsonify({
        "total":      len(hist),
        "avg_aqi":    round(sum(aqi_vals)/len(aqi_vals),1),
        "max_aqi":    max(aqi_vals),
        "avg_pm25":   round(sum(pm25_vals)/len(pm25_vals),1),
        "alerts":     sum(1 for r in hist if r["alert"]=="YES"),
        "categories": dict(cats),
    })

if __name__ == "__main__":
    print("[Dashboard] Starting at http://localhost:5000")
    app.run(debug=True, port=5000)
