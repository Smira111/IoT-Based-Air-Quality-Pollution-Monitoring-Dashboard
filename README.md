# 🌿 IoT-Based Air Quality & Pollution Monitoring Dashboard

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![ESP32](https://img.shields.io/badge/Hardware-ESP32-red?logo=espressif)
![Flask](https://img.shields.io/badge/Dashboard-Flask-lightgrey?logo=flask)
![MQTT](https://img.shields.io/badge/Protocol-MQTT-purple)
![License](https://img.shields.io/badge/License-MIT-green)

A complete **IoT project** that measures air quality parameters (PM2.5, PM10, CO₂/gas, temperature, humidity) in real time using ESP32 + MQ135 + SDS011 + DHT22, transmits data to a cloud dashboard, classifies AQI levels, and generates alerts when pollution exceeds safe limits.

> **Student-friendly** | **Industry-relevant** | **GitHub-ready** | **Hardware + Virtual Simulation**

---

## 📋 Table of Contents

- [Problem Statement](#-problem-statement)
- [Features](#-features)
- [System Architecture](#-system-architecture)
- [Components](#-components)
- [Tech Stack](#-tech-stack)
- [Folder Structure](#-folder-structure)
- [Setup & Installation](#-setup--installation)
- [Running the Project](#-running-the-project)
- [Cloud Dashboard (ThingSpeak/Blynk)](#-cloud-dashboard)
- [AQI Classification](#-aqi-classification)
- [Sample Output](#-sample-output)
- [Screenshots Checklist](#-screenshots-checklist)
- [Future Improvements](#-future-improvements)
- [Interview Q&A](#-interview-qa)
- [Learning Outcomes](#-learning-outcomes)

---

## 🔴 Problem Statement

Indoor and outdoor air pollution is responsible for over **7 million deaths annually** (WHO). Manual air quality monitoring is expensive, slow, and impractical at scale. This project solves that by providing a **low-cost, IoT-based, real-time air monitoring system** accessible via a web dashboard from anywhere.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌡️ Multi-sensor monitoring | PM2.5, PM10, MQ135 gas, temperature, humidity |
| 📊 Real-time web dashboard | Live charts, gauges, and data table |
| 🚨 Alert system | Visual (LED), audio (buzzer), and web banner alerts |
| 📁 Data logging | Auto-saves readings to CSV for trend analysis |
| 📈 Report generation | Text report + pie chart + AQI trend charts |
| 💻 Python simulation | Full virtual simulation — no hardware needed |
| 🔌 ESP32 firmware | Production-ready MQTT publishing code |
| ☁️ Cloud-ready | MQTT → HiveMQ → Node-RED / ThingSpeak / Blynk |

---

## 🏗 System Architecture

```
┌────────────────────────────────────────────────────────┐
│              SENSOR LAYER                              │
│  MQ135 (Gas)  ·  SDS011 (PM2.5/PM10)  ·  DHT22 (T/H) │
└───────────────────────┬────────────────────────────────┘
                        │ Analog / UART / Digital
                        ▼
┌────────────────────────────────────────────────────────┐
│          MICROCONTROLLER — ESP32                       │
│  Read sensors → AQI calc → threshold check → alert    │
└───────────────────────┬────────────────────────────────┘
                        │ Wi-Fi / MQTT / HTTP
                        ▼
┌────────────────────────────────────────────────────────┐
│              CLOUD / BROKER LAYER                      │
│       HiveMQ MQTT  ·  ThingSpeak  ·  Blynk            │
└───────────────────────┬────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────┐
│              DASHBOARD & ALERTS                        │
│   Flask Web Dashboard  ·  Node-RED  ·  Telegram Bot   │
└───────────────────────┬────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────┐
│           REPORTS & VISUALIZATION                      │
│       CSV Log  ·  AQI Charts  ·  PDF Report            │
└────────────────────────────────────────────────────────┘
```

---

## 🔧 Components

### Hardware
| Component | Purpose | Pin |
|---|---|---|
| ESP32 DevKit v1 | Main microcontroller with Wi-Fi | — |
| MQ135 Sensor | Detects CO₂, NH₃, NOₓ, Benzene | GPIO 34 (ADC) |
| SDS011 Particle Sensor | Measures PM2.5 and PM10 | GPIO 16/17 (UART) |
| DHT22 | Temperature & humidity | GPIO 4 |
| Active Buzzer | Audio alert for high pollution | GPIO 26 |
| Green LED | Indicates Good air quality | GPIO 27 |
| Yellow LED | Indicates Moderate pollution | GPIO 14 |
| Red LED | Indicates Poor/Hazardous level | GPIO 12 |
| OLED Display (optional) | Local display of values | GPIO 21/22 (I2C) |

### Software
| Layer | Technology |
|---|---|
| Firmware | Arduino C++ (ESP32) |
| Simulation | Python 3 |
| Dashboard | Flask + Chart.js |
| Cloud | MQTT (HiveMQ) / ThingSpeak / Blynk |
| Visualization | Matplotlib / Chart.js |

---

## 📁 Folder Structure

```
IoT-Air-Quality-Pollution-Monitoring-Dashboard/
│
├── arduino_code/
│   └── air_quality_monitor.ino     # ESP32 firmware
│
├── python_simulation/
│   ├── simulation.py               # Virtual sensor simulation
│   └── report_generator.py         # CSV + chart + text reports
│
├── dashboard/
│   ├── app.py                      # Flask web server
│   └── index.html                  # Real-time web dashboard UI
│
├── data/
│   └── sensor_log.csv              # Auto-generated sensor readings
│
├── outputs/
│   ├── aqi_chart.png               # AQI trend chart
│   └── category_distribution.png  # Category pie chart
│
├── circuit_diagram/
│   └── wiring_diagram.txt          # ASCII wiring guide
│
├── reports/
│   ├── air_quality_report.txt
│   └── air_quality_report_summary.csv
│
├── docs/
│   └── interview_qa.md             # Interview preparation
│
├── images/                         # Screenshots for README
├── main.py                         # Entry point
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Setup & Installation

### Option A — Python Simulation (No hardware needed)

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/IoT-Air-Quality-Pollution-Monitoring-Dashboard.git
cd IoT-Air-Quality-Pollution-Monitoring-Dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run full pipeline (simulation + reports + dashboard info)
python main.py
```

### Option B — With Real ESP32 Hardware

1. Open `arduino_code/air_quality_monitor.ino` in Arduino IDE
2. Install libraries: `PubSubClient`, `DHT sensor library`, `Adafruit Unified Sensor`
3. Update `WIFI_SSID`, `WIFI_PASS` in the sketch
4. Select board: **ESP32 Dev Module**, upload
5. Open Serial Monitor at 115200 baud

---

## 🚀 Running the Project

```bash
# Full pipeline: simulation → reports
python main.py

# Simulation only
python main.py --sim-only

# Reports only (needs existing data)
python main.py --report-only

# Web dashboard (open http://localhost:5000)
python main.py --dash-only
# OR directly:
python dashboard/app.py
```

---

## ☁️ Cloud Dashboard

### ThingSpeak Setup
1. Create free account at [thingspeak.com](https://thingspeak.com)
2. New Channel → add fields: PM2.5, PM10, Gas, Temperature, Humidity, AQI
3. Copy API Write Key → paste in ESP32 code
4. View live charts at `https://thingspeak.com/channels/YOUR_CHANNEL_ID`

### Blynk Setup
1. Download Blynk app → create new project
2. Add widgets: Gauge (V1=PM2.5), Value Display (V3=Gas), SuperChart (V4=Temp)
3. Copy Auth Token → paste in ESP32 code

### Node-RED Alert Rule
```javascript
if (msg.payload.pm25 > 100 || msg.payload.gas > 250) {
    return { payload: "⚠️ Air Quality Alert: Pollution Level High" };
}
return null;
```

---

## 📊 AQI Classification

| AQI Range | Category | Color | Action |
|---|---|---|---|
| 0 – 50 | Good | 🟢 Green | No action needed |
| 51 – 100 | Moderate | 🟡 Yellow | Sensitive groups take care |
| 101 – 150 | Unhealthy | 🟠 Orange | Limit prolonged outdoor exertion |
| 151 – 200 | Poor | 🔴 Red | Avoid outdoor activity |
| 201 – 300 | Very Poor | 🟣 Purple | Stay indoors |
| 300+ | Hazardous | ⚫ Black | Emergency conditions |

**AQI Formula (PM2.5):**

```
AQI = ((I_hi - I_lo) / (C_hi - C_lo)) × (C - C_lo) + I_lo
```

---

## 📸 Screenshots Checklist

- [ ] Project folder structure screenshot
- [ ] `python main.py` terminal output
- [ ] `data/sensor_log.csv` open in Excel/viewer
- [ ] `outputs/aqi_chart.png` (AQI trend)
- [ ] `outputs/category_distribution.png` (pie chart)
- [ ] Flask dashboard at `http://localhost:5000`
- [ ] Dashboard alert banner (Hazardous scenario)
- [ ] Circuit diagram / Wokwi simulation screenshot
- [ ] Serial Monitor output (if using real hardware)
- [ ] GitHub repository preview

---

## 🔮 Future Improvements

- [ ] GPS module for location-tagged pollution mapping
- [ ] Mobile app (Flutter) with push notifications
- [ ] TinyML model on ESP32 for pollution prediction
- [ ] Solar-powered deployment with deep sleep optimization
- [ ] Multi-node city-level monitoring with Grafana map panel
- [ ] CO sensor (MQ-7) and NO₂ sensor for full AQI compliance
- [ ] Public API endpoint for citizen science data sharing

---

## 🎤 Interview Q&A

See `docs/interview_qa.md` for 10 detailed questions and answers.

---

## 🎓 Learning Outcomes

- Understand IoT sensor interfacing (analog, UART, I2C)
- Implement MQTT publish/subscribe protocol
- Build real-time web dashboards with Flask + Chart.js
- Calculate AQI using standard EPA breakpoint formulas
- Structure a professional GitHub IoT project
- Design alert and notification systems
- Perform data logging and visualization with Python

---

## 🏭 Industry Relevance

Similar systems are deployed by **Bosch**, **Honeywell**, **AQMesh**, and municipal agencies under India's **National Clean Air Programme (NCAP)**. The global air quality monitoring market is projected to reach **USD 9.7 billion by 2030**.

---

## 📄 License

MIT License — free to use, modify, and share with attribution.

---

*Built as part of IoT Course Project | GitHub Proof-of-Work Portfolio*
