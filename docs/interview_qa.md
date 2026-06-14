# 🎤 Interview Preparation — IoT Air Quality Monitoring Project

---

## Q1. Explain your project.

**Answer:**

I built an IoT-based Air Quality & Pollution Monitoring Dashboard. The system uses three sensors — MQ135 for gas/CO₂ detection, SDS011 for particulate matter (PM2.5 and PM10), and DHT22 for temperature and humidity. An ESP32 microcontroller reads all sensor data, calculates the Air Quality Index (AQI) using the EPA standard formula, classifies air quality into categories (Good, Moderate, Unhealthy, Poor, Hazardous), and triggers LED and buzzer alerts when pollution crosses safe thresholds. The sensor data is published via MQTT protocol to a cloud broker, and a real-time Flask web dashboard displays live charts, gauges, and historical logs. A Python simulation module allows the full system to be tested without physical hardware, making it practical for both academic and industry demonstration.

---

## Q2. What problem does this project solve?

**Answer:**

The project solves the problem of manual, expensive, and slow air pollution monitoring. Traditional air quality stations cost lakhs of rupees and are limited in geographic coverage. This IoT system provides a low-cost, automated, and real-time alternative that can be deployed densely across cities, schools, hospitals, or industrial zones. It enables citizens, environmental agencies, and smart city planners to monitor pollution continuously, receive instant alerts, and make data-driven decisions to protect public health.

---

## Q3. Which sensors are used and why?

**Answer:**

- **MQ135** — Detects multiple gases including CO₂, NH₃, NOₓ, and benzene. It works on the principle of chemiresistance — gas concentration changes the sensor's resistance, which changes the analog output voltage.
- **SDS011** — A laser particle counter sensor that uses laser scattering to measure PM2.5 and PM10 particle concentrations accurately via UART serial communication.
- **DHT22** — Measures ambient temperature and humidity using a capacitive humidity sensor and thermistor. Temperature data is important because it affects gas sensor readings and helps calibrate AQI values.

---

## Q4. Which microcontroller did you use and why?

**Answer:**

I used the **ESP32** because it has built-in dual-band Wi-Fi and Bluetooth, two hardware UART interfaces (needed for SDS011), multiple ADC pins (for MQ135), I2C support (for OLED), and runs at 240 MHz — all in a compact, affordable package. This eliminates the need for an external Wi-Fi module unlike Arduino UNO, and allows direct MQTT publishing to cloud platforms without any additional hardware.

---

## Q5. How does the AQI alert system work?

**Answer:**

The system continuously reads sensor values. After calculating the AQI using the EPA piecewise linear formula with PM2.5 breakpoints, it compares the result against five predefined thresholds:

| AQI | Category | Action |
|-----|----------|--------|
| 0–50 | Good | Green LED ON |
| 51–100 | Moderate | Yellow LED ON |
| 101–200 | Poor | Red LED ON + buzzer beeps |
| 200+ | Hazardous | Red LED + continuous alert + MQTT notification |

On the web dashboard, an alert banner appears in red when the category is Poor, Very Poor, or Hazardous, showing the AQI value and PM2.5 concentration.

---

## Q6. How is IoT used in this project?

**Answer:**

IoT is the backbone of this project. Sensors (Things) collect real-world environmental data. The ESP32 acts as the edge device, processing sensor readings and connecting to the internet via Wi-Fi. It uses the MQTT protocol — a lightweight publish-subscribe messaging protocol — to send JSON payloads to a cloud broker (HiveMQ). The Flask dashboard subscribes to this data and displays it in real time. This complete loop of physical sensing → cloud transmission → remote visualization is the core IoT architecture.

---

## Q7. What output does the project generate?

**Answer:**

- **Live dashboard**: Real-time gauges, line charts (PM2.5, AQI, temperature, humidity), category distribution donut chart, and data table
- **Alert banners**: Visual web alert + LED + buzzer when pollution is high
- **CSV log**: Timestamped records of all sensor readings in `data/sensor_log.csv`
- **AQI trend chart**: PNG chart showing PM2.5, PM10, and AQI over time
- **Category pie chart**: Distribution of Good/Moderate/Poor readings
- **Text report**: Human-readable summary with statistics in `reports/`

---

## Q8. Why is data logging important in this project?

**Answer:**

Data logging is critical for several reasons: (1) It allows historical trend analysis — identifying which hours, days, or seasons have higher pollution. (2) It provides evidence for regulatory compliance or environmental reports. (3) It enables machine learning models to be trained for pollution forecasting. (4) It allows comparison before and after pollution control measures. In this project, every reading is appended to a CSV file with a timestamp, making it easy to load into Excel, Pandas, or a database for further analysis.

---

## Q9. What challenges did you face in this project?

**Answer:**

Key challenges included:

1. **Sensor calibration** — MQ135 readings drift with temperature and humidity, requiring compensation logic.
2. **UART conflict** — SDS011 uses UART which must not conflict with the Serial Monitor UART on the same ESP32 pins; this was solved using Serial2 (hardware UART2).
3. **False alerts** — Fluctuating MQ135 readings caused false alerts, solved by averaging 5 consecutive readings.
4. **Real-time dashboard** — Keeping the Flask dashboard responsive with auto-refresh without page reloads required using JavaScript `setInterval` with the Fetch API.
5. **No hardware access** — The Python simulation was built to replicate all four scenarios (Normal, Moderate, Smoke Leak, Hazardous) realistically for virtual demonstration.

---

## Q10. How can this project be improved further?

**Answer:**

Future improvements include:

- **GPS integration** for geo-tagged pollution mapping on a Leaflet.js city map
- **TinyML / TensorFlow Lite** on ESP32 for on-device pollution prediction without cloud dependency
- **Multi-node deployment** with Grafana + InfluxDB for aggregating data from 100+ nodes across a city
- **Mobile app** (Flutter/React Native) with push notifications via Firebase
- **CO and NO₂ sensors** (MQ-7, MICS-2714) for full EPA-compliant AQI calculation
- **Solar + battery power** with deep-sleep mode for outdoor autonomous deployment
- **Public API** endpoint to share real-time data with citizens and researchers

---

*These answers are designed for IoT/Embedded Systems/Python/Full-Stack placement interviews.*
