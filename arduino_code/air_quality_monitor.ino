/*
 * IoT-Based Air Quality & Pollution Monitoring Dashboard
 * ESP32 Firmware — Reads MQ135, DHT22, SDS011 (PM2.5/PM10)
 * Publishes JSON data via MQTT to HiveMQ broker
 * Also prints to Serial Monitor for debugging
 *
 * Libraries Required:
 *   - PubSubClient  (Nick O'Leary)
 *   - DHT sensor library (Adafruit)
 *   - WiFi (built-in ESP32)
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include "DHT.h"

// ── Pin Definitions ──────────────────────────────────────────
#define DHTPIN       4       // DHT22 data pin
#define DHTTYPE      DHT22
#define MQ135_PIN    34      // MQ135 analog output (ADC)
#define BUZZER_PIN   26      // Active buzzer
#define LED_GREEN    27      // Green LED  — Good
#define LED_YELLOW   14      // Yellow LED — Moderate
#define LED_RED      12      // Red LED    — Poor / Hazardous
#define RX2          16      // SDS011 TX → ESP32 RX2
#define TX2          17      // SDS011 RX → ESP32 TX2

// ── Credentials (replace before flashing) ────────────────────
const char* WIFI_SSID    = "Your_WiFi_SSID";
const char* WIFI_PASS    = "Your_WiFi_Password";
const char* MQTT_BROKER  = "broker.hivemq.com";
const int   MQTT_PORT    = 1883;
const char* MQTT_TOPIC   = "airquality/node1/data";
const char* CLIENT_ID    = "ESP32_AirNode1";

// ── AQI Thresholds (PM2.5 µg/m³) ────────────────────────────
#define AQI_GOOD       50
#define AQI_MODERATE   100
#define AQI_POOR       200

// ── Objects ──────────────────────────────────────────────────
DHT dht(DHTPIN, DHTTYPE);
WiFiClient   espClient;
PubSubClient mqttClient(espClient);

// ── Helpers ──────────────────────────────────────────────────
void connectWiFi() {
  Serial.print("[WiFi] Connecting to ");
  Serial.print(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n[WiFi] Connected. IP: " + WiFi.localIP().toString());
}

void reconnectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("[MQTT] Attempting connection...");
    if (mqttClient.connect(CLIENT_ID)) {
      Serial.println(" connected.");
    } else {
      Serial.print(" failed, rc=");
      Serial.print(mqttClient.state());
      Serial.println(" retrying in 3 s");
      delay(3000);
    }
  }
}

String classifyAQI(int pm25) {
  if (pm25 <= AQI_GOOD)      return "Good";
  if (pm25 <= AQI_MODERATE)  return "Moderate";
  if (pm25 <= AQI_POOR)      return "Poor";
  return "Hazardous";
}

void setLEDs(String category) {
  digitalWrite(LED_GREEN,  LOW);
  digitalWrite(LED_YELLOW, LOW);
  digitalWrite(LED_RED,    LOW);
  if      (category == "Good")     digitalWrite(LED_GREEN,  HIGH);
  else if (category == "Moderate") digitalWrite(LED_YELLOW, HIGH);
  else                             digitalWrite(LED_RED,    HIGH);
}

void triggerBuzzer(String category) {
  if (category == "Poor" || category == "Hazardous") {
    // Three short beeps
    for (int i = 0; i < 3; i++) {
      digitalWrite(BUZZER_PIN, HIGH);
      delay(200);
      digitalWrite(BUZZER_PIN, LOW);
      delay(200);
    }
  }
}

// ── Setup ─────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, RX2, TX2);   // SDS011

  pinMode(MQ135_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_GREEN,  OUTPUT);
  pinMode(LED_YELLOW, OUTPUT);
  pinMode(LED_RED,    OUTPUT);

  dht.begin();
  connectWiFi();
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  Serial.println("[System] Air Quality Monitor Ready.");
}

// ── Main Loop ─────────────────────────────────────────────────
void loop() {
  if (!mqttClient.connected()) reconnectMQTT();
  mqttClient.loop();

  // Read DHT22
  float temperature = dht.readTemperature();
  float humidity    = dht.readHumidity();
  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("[DHT] Read failed — skipping.");
    delay(5000);
    return;
  }

  // Read MQ135 (raw ADC 0-4095)
  int gasValue = analogRead(MQ135_PIN);

  // Read SDS011 PM2.5 / PM10
  int pm25 = 0, pm10 = 0;
  if (Serial2.available() >= 10) {
    byte buf[10];
    if (Serial2.readBytes(buf, 10) == 10 && buf[0] == 0xAA && buf[1] == 0xC0) {
      pm25 = (buf[2] + buf[3] * 256) / 10;
      pm10 = (buf[4] + buf[5] * 256) / 10;
    }
  }

  String category = classifyAQI(pm25);
  setLEDs(category);
  triggerBuzzer(category);

  // Build JSON payload
  char payload[300];
  snprintf(payload, sizeof(payload),
    "{\"temperature\":%.1f,\"humidity\":%.1f,\"gas\":%d,\"pm25\":%d,\"pm10\":%d,\"category\":\"%s\"}",
    temperature, humidity, gasValue, pm25, pm10, category.c_str()
  );

  // Publish to MQTT
  bool ok = mqttClient.publish(MQTT_TOPIC, payload);
  Serial.printf("[MQTT] %s → %s\n", ok ? "Published" : "FAILED", payload);

  // Serial monitor table
  Serial.println("┌─────────────────────────────────────┐");
  Serial.printf ("│ Temp: %.1f°C  Humidity: %.1f%%       \n", temperature, humidity);
  Serial.printf ("│ Gas (MQ135): %d   PM2.5: %d µg/m³   \n", gasValue, pm25);
  Serial.printf ("│ PM10: %d µg/m³    Category: %s       \n", pm10, category.c_str());
  Serial.println("└─────────────────────────────────────┘");

  delay(5000);  // Publish every 5 seconds
}
