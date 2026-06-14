"""
Air Quality Report Generator
=============================
Reads sensor_log.csv and produces:
  - reports/air_quality_report.txt
  - reports/air_quality_report.csv  (filtered/summary)
  - outputs/aqi_summary_chart.png
  - (optional PDF via reportlab)

Run: python report_generator.py
"""

import os
import csv
from datetime import datetime
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.join(BASE_DIR, "..", "data")
REPORT_DIR  = os.path.join(BASE_DIR, "..", "reports")
OUTPUT_DIR  = os.path.join(BASE_DIR, "..", "outputs")
os.makedirs(REPORT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

CSV_PATH    = os.path.join(DATA_DIR,   "sensor_log.csv")
TXT_REPORT  = os.path.join(REPORT_DIR, "air_quality_report.txt")
CSV_REPORT  = os.path.join(REPORT_DIR, "air_quality_report_summary.csv")
PIE_CHART   = os.path.join(OUTPUT_DIR, "category_distribution.png")

CATEGORY_COLORS = {
    "Good":      "#40c057",
    "Moderate":  "#fab005",
    "Unhealthy": "#fd7e14",
    "Poor":      "#fa5252",
    "Very Poor": "#cc5de8",
    "Hazardous": "#212529",
}

def load_data() -> pd.DataFrame:
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"Run simulation.py first to generate {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df

def generate_text_report(df: pd.DataFrame) -> str:
    now   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = len(df)
    alerts= (df["alert"] == "YES").sum()

    lines = [
        "=" * 60,
        "   IoT AIR QUALITY & POLLUTION MONITORING REPORT",
        "=" * 60,
        f"  Generated  : {now}",
        f"  Records    : {total}",
        f"  Period     : {df['timestamp'].min()} → {df['timestamp'].max()}",
        "=" * 60,
        "",
        "SUMMARY STATISTICS",
        "-" * 40,
        f"  Avg AQI         : {df['aqi'].mean():.1f}",
        f"  Max AQI         : {df['aqi'].max()}  ({df.loc[df['aqi'].idxmax(),'timestamp']})",
        f"  Min AQI         : {df['aqi'].min()}",
        f"  Avg PM2.5       : {df['pm25'].mean():.1f} µg/m³",
        f"  Max PM2.5       : {df['pm25'].max()} µg/m³",
        f"  Avg Temperature : {df['temperature'].mean():.1f} °C",
        f"  Avg Humidity    : {df['humidity'].mean():.1f} %",
        f"  Total Alerts    : {alerts} / {total} readings  ({100*alerts/total:.1f}%)",
        "",
        "CATEGORY DISTRIBUTION",
        "-" * 40,
    ]

    cat_counts = df["category"].value_counts()
    for cat, count in cat_counts.items():
        pct = 100 * count / total
        bar = "█" * int(pct / 5)
        lines.append(f"  {cat:<12} {bar:<20} {count:3d}  ({pct:.1f}%)")

    lines += [
        "",
        "DETAILED LOG (last 20 readings)",
        "-" * 40,
        f"  {'Timestamp':<20} {'PM2.5':>6} {'PM10':>6} {'AQI':>5} {'Temp':>5} {'Hum':>5} {'Category':<12} {'Alert'}",
    ]
    for _, row in df.tail(20).iterrows():
        lines.append(
            f"  {str(row['timestamp']):<20} {row['pm25']:>6.1f} {row['pm10']:>6.1f} "
            f"{row['aqi']:>5} {row['temperature']:>5.1f} {row['humidity']:>5.1f} "
            f"{row['category']:<12} {row['alert']}"
        )

    lines += ["", "=" * 60, "  END OF REPORT", "=" * 60]
    return "\n".join(lines)

def generate_summary_csv(df: pd.DataFrame):
    summary = df.groupby("category").agg(
        count=("aqi","count"),
        avg_aqi=("aqi","mean"),
        avg_pm25=("pm25","mean"),
        avg_pm10=("pm10","mean"),
        avg_temp=("temperature","mean"),
        avg_hum=("humidity","mean"),
        alerts=("alert", lambda x: (x=="YES").sum()),
    ).reset_index().round(2)
    summary.to_csv(CSV_REPORT, index=False)
    print(f"[Report] Summary CSV → {CSV_REPORT}")

def generate_pie_chart(df: pd.DataFrame):
    cat_counts = df["category"].value_counts()
    colors = [CATEGORY_COLORS.get(c, "#aaa") for c in cat_counts.index]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), facecolor="#0d1117")
    fig.suptitle("Air Quality Category Distribution", color="white", fontsize=14, fontweight="bold")

    # Pie
    wedges, texts, autotexts = ax1.pie(
        cat_counts.values, labels=cat_counts.index,
        autopct="%1.1f%%", colors=colors,
        textprops={"color": "white"}, startangle=90,
        wedgeprops={"edgecolor": "#0d1117", "linewidth": 2}
    )
    for at in autotexts:
        at.set_fontsize(9)
    ax1.set_facecolor("#0d1117")
    ax1.set_title("Category Share", color="white")

    # Bar: avg AQI per category
    ax2.set_facecolor("#161b22")
    bar_colors = [CATEGORY_COLORS.get(c, "#aaa") for c in cat_counts.index]
    summary = df.groupby("category")["aqi"].mean().reindex(cat_counts.index)
    bars = ax2.bar(summary.index, summary.values, color=bar_colors, edgecolor="#0d1117", linewidth=1.5)
    ax2.set_ylabel("Average AQI", color="white")
    ax2.set_title("Average AQI per Category", color="white")
    ax2.tick_params(colors="white", axis="both")
    ax2.spines[:].set_color("#30363d")
    for bar, val in zip(bars, summary.values):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                 f"{val:.0f}", ha="center", color="white", fontsize=9)

    plt.tight_layout()
    plt.savefig(PIE_CHART, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    plt.close()
    print(f"[Chart] Pie chart → {PIE_CHART}")

def main():
    print("[Report Generator] Loading data...")
    df = load_data()

    report_text = generate_text_report(df)
    with open(TXT_REPORT, "w") as f:
        f.write(report_text)
    print(f"[Report] Text report → {TXT_REPORT}")
    print(report_text)

    generate_summary_csv(df)
    generate_pie_chart(df)
    print("\n[Done] All reports generated.")

if __name__ == "__main__":
    main()
