/*
 * ============================================================
 *  Smart Home Energy Monitoring System — ESP32 Firmware
 *  File   : smart_energy_monitor.ino
 *  Target : ESP32 DevKit V1  (240 MHz, 4 MB flash)
 *  Author : Your Name
 *  Course : IoT Course Project
 * ============================================================
 *
 *  HARDWARE CONNECTIONS
 *  ─────────────────────────────────────────────────────────
 *  ACS712 Current Sensor (30A variant)
 *    VCC  → ESP32 3.3V
 *    GND  → ESP32 GND
 *    OUT  → ESP32 GPIO 34 (ADC1_CH6 – input-only pin)
 *
 *  ZMPT101B Voltage Sensor
 *    VCC  → ESP32 3.3V
 *    GND  → ESP32 GND
 *    OUT  → ESP32 GPIO 35 (ADC1_CH7)
 *
 *  0.96" OLED (I2C)
 *    VCC  → ESP32 3.3V
 *    GND  → ESP32 GND
 *    SDA  → ESP32 GPIO 21
 *    SCL  → ESP32 GPIO 22
 *
 *  Relay Module (Active LOW)
 *    IN   → ESP32 GPIO 26
 *    VCC  → ESP32 5V (via VIN pin)
 *    GND  → ESP32 GND
 *
 *  Buzzer
 *    +    → ESP32 GPIO 27
 *    –    → GND
 *
 *  LED Indicators
 *    Green LED  → GPIO 32 (safe power)
 *    Amber LED  → GPIO 33 (moderate power)
 *    Red   LED  → GPIO 25 (overload / alert)
 *    (All via 220Ω resistors to GND)
 *
 *  DEPENDENCIES (install via Arduino Library Manager)
 *  ─────────────────────────────────────────────────────────
 *    - Adafruit SSD1306       (OLED display)
 *    - Adafruit GFX Library   (graphics primitives)
 *    - PubSubClient           (MQTT)
 *    - ArduinoJson            (JSON payload)
 *    - WiFi.h                 (built-in)
 * ============================================================
 */

// ── Library Includes ──────────────────────────────────────
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ── Wi-Fi & MQTT Config ────────────────────────────────────
const char* WIFI_SSID     = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* MQTT_BROKER   = "broker.hivemq.com";   // free public broker
const int   MQTT_PORT     = 1883;
const char* MQTT_TOPIC    = "iot/home/energy";
const char* MQTT_CLIENT   = "ESP32_EnergyMonitor";

// ── Pin Definitions ────────────────────────────────────────
#define PIN_CURRENT       34    // ACS712 OUT
#define PIN_VOLTAGE       35    // ZMPT101B OUT
#define PIN_RELAY         26    // Relay IN (active LOW)
#define PIN_BUZZER        27    // Buzzer
#define PIN_LED_GREEN     32    // Safe indicator
#define PIN_LED_AMBER     33    // Moderate indicator
#define PIN_LED_RED       25    // Alert indicator

// ── OLED ──────────────────────────────────────────────────
#define OLED_W            128
#define OLED_H            64
#define OLED_RESET        -1    // share Arduino reset
Adafruit_SSD1306 oled(OLED_W, OLED_H, &Wire, OLED_RESET);

// ── ACS712 Calibration ─────────────────────────────────────
/*
 * ACS712-30A: sensitivity = 66 mV/A
 * Quiescent output at 0A = VCC/2 = ~1.65 V
 * ESP32 ADC: 12-bit (0–4095) over 0–3.3 V
 * mV_per_ADC_count = 3300 / 4095 ≈ 0.8058 mV
 */
const float ACS_SENSITIVITY    = 0.066;   // V/A  (66 mV/A)
const float ACS_ZERO_OFFSET    = 2048;    // ADC counts at 0A (midpoint)
const float ADC_mV_PER_COUNT   = 3300.0 / 4095.0;

// ── ZMPT101B Calibration ───────────────────────────────────
/*
 * Calibration factor depends on the trimpot setting.
 * Measure actual mains voltage with multimeter, adjust VFACTOR.
 * Typical range: 0.3 – 0.7
 */
const float VFACTOR            = 0.45;    // empirical calibration

// ── Energy & Cost ─────────────────────────────────────────
const float TARIFF_PER_KWH     = 8.0;     // ₹ per kWh (India avg)
const float ALERT_THRESHOLD_W  = 2000.0;  // Watts – triggers alert
const float POWER_FACTOR       = 0.9;     // typical mixed load

// ── Timing ────────────────────────────────────────────────
const unsigned long SAMPLE_INTERVAL_MS   = 1000;  // 1 second
const unsigned long MQTT_PUBLISH_MS      = 5000;  // publish every 5s
const unsigned long OLED_REFRESH_MS      = 500;   // OLED every 500ms
const int           ADC_SAMPLES          = 500;   // RMS samples per reading

// ── State ─────────────────────────────────────────────────
float    voltageRMS    = 0.0;
float    currentRMS    = 0.0;
float    powerW        = 0.0;
float    energyKwh     = 0.0;
float    costINR       = 0.0;
bool     alertActive   = false;
uint32_t alertCount    = 0;

unsigned long lastSampleMs    = 0;
unsigned long lastPublishMs   = 0;
unsigned long lastOledMs      = 0;
unsigned long sessionStartMs  = 0;

WiFiClient   wifiClient;
PubSubClient mqtt(wifiClient);

// ═══════════════════════════════════════════════════════════
//  SETUP
// ═══════════════════════════════════════════════════════════
void setup() {
  Serial.begin(115200);
  delay(200);

  Serial.println("\n=== Smart Home Energy Monitor ===");

  // ── GPIO init ───────────────────────────────────────────
  pinMode(PIN_RELAY,     OUTPUT); digitalWrite(PIN_RELAY, HIGH);  // relay OFF
  pinMode(PIN_BUZZER,    OUTPUT); digitalWrite(PIN_BUZZER, LOW);
  pinMode(PIN_LED_GREEN, OUTPUT);
  pinMode(PIN_LED_AMBER, OUTPUT);
  pinMode(PIN_LED_RED,   OUTPUT);

  // Startup LED flash
  blinkAllLEDs(3, 100);

  // ── OLED init ───────────────────────────────────────────
  Wire.begin(21, 22);   // SDA, SCL
  if (!oled.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("[WARN] OLED not found – continuing without display");
  } else {
    oledSplash();
  }

  // ── ADC config ──────────────────────────────────────────
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);  // 0–3.3 V range

  // ── Wi-Fi ───────────────────────────────────────────────
  connectWiFi();

  // ── MQTT ────────────────────────────────────────────────
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);
  mqtt.setBufferSize(512);

  sessionStartMs = millis();
  Serial.println("[OK] Setup complete. Starting main loop.\n");
}

// ═══════════════════════════════════════════════════════════
//  LOOP
// ═══════════════════════════════════════════════════════════
void loop() {
  unsigned long now = millis();

  // ── Reconnect logic ─────────────────────────────────────
  if (WiFi.status() != WL_CONNECTED) connectWiFi();
  if (!mqtt.connected()) connectMQTT();
  mqtt.loop();

  // ── Sensor sampling ─────────────────────────────────────
  if (now - lastSampleMs >= SAMPLE_INTERVAL_MS) {
    lastSampleMs = now;
    readSensors();
    calculateEnergy();
    checkAlert();
    updateLEDs();
    printSerial();
  }

  // ── OLED refresh ────────────────────────────────────────
  if (now - lastOledMs >= OLED_REFRESH_MS) {
    lastOledMs = now;
    updateOLED();
  }

  // ── MQTT publish ────────────────────────────────────────
  if (now - lastPublishMs >= MQTT_PUBLISH_MS) {
    lastPublishMs = now;
    publishMQTT();
  }
}

// ═══════════════════════════════════════════════════════════
//  SENSOR READING – True RMS
// ═══════════════════════════════════════════════════════════
void readSensors() {
  // ── Current (ACS712) – True RMS ─────────────────────────
  double sumI = 0.0;
  for (int i = 0; i < ADC_SAMPLES; i++) {
    int raw  = analogRead(PIN_CURRENT);
    float mV = raw * ADC_mV_PER_COUNT;
    float I  = (mV - (ACS_ZERO_OFFSET * ADC_mV_PER_COUNT)) / (ACS_SENSITIVITY * 1000.0);
    sumI += I * I;
    delayMicroseconds(50);
  }
  currentRMS = sqrt(sumI / ADC_SAMPLES);
  if (currentRMS < 0.05) currentRMS = 0.0;  // noise floor

  // ── Voltage (ZMPT101B) – True RMS ───────────────────────
  double sumV = 0.0;
  for (int i = 0; i < ADC_SAMPLES; i++) {
    int   raw  = analogRead(PIN_VOLTAGE);
    float adc  = (raw - 2048) * ADC_mV_PER_COUNT;
    float V    = adc * VFACTOR;
    sumV += V * V;
    delayMicroseconds(50);
  }
  voltageRMS = sqrt(sumV / ADC_SAMPLES);
  if (voltageRMS < 5.0) voltageRMS = 230.0;  // fallback when sensor is absent
}

// ═══════════════════════════════════════════════════════════
//  ENERGY & COST CALCULATION
// ═══════════════════════════════════════════════════════════
void calculateEnergy() {
  // Apparent Power = V_rms × I_rms
  // Real Power     = Apparent × Power Factor
  powerW   = voltageRMS * currentRMS * POWER_FACTOR;

  // Energy (kWh) = Power (kW) × time (h)
  // Called every SAMPLE_INTERVAL_MS milliseconds
  float dt_h = SAMPLE_INTERVAL_MS / 3600000.0;
  energyKwh += (powerW / 1000.0) * dt_h;

  costINR = energyKwh * TARIFF_PER_KWH;
}

// ═══════════════════════════════════════════════════════════
//  ALERT ENGINE
// ═══════════════════════════════════════════════════════════
void checkAlert() {
  bool wasAlert = alertActive;
  alertActive   = (powerW >= ALERT_THRESHOLD_W);

  if (alertActive && !wasAlert) {
    // Rising edge – new alert
    alertCount++;
    triggerAlertBuzzer();
    Serial.printf("\n  ⚠ ALERT #%u  Power=%.1fW  (threshold=%.0fW)\n\n",
                  alertCount, powerW, ALERT_THRESHOLD_W);
  }

  // Auto cut-off relay on sustained overload (>3 consecutive seconds)
  static uint8_t overloadTicks = 0;
  if (alertActive) {
    overloadTicks++;
    if (overloadTicks >= 3) {
      digitalWrite(PIN_RELAY, LOW);   // cut power (active LOW)
      Serial.println("  [RELAY] Circuit cut – sustained overload!");
    }
  } else {
    overloadTicks = 0;
    digitalWrite(PIN_RELAY, HIGH);    // restore power
  }
}

// ═══════════════════════════════════════════════════════════
//  LED INDICATORS
// ═══════════════════════════════════════════════════════════
void updateLEDs() {
  digitalWrite(PIN_LED_RED,   LOW);
  digitalWrite(PIN_LED_AMBER, LOW);
  digitalWrite(PIN_LED_GREEN, LOW);

  if (alertActive || powerW >= ALERT_THRESHOLD_W) {
    digitalWrite(PIN_LED_RED, HIGH);
  } else if (powerW >= 1000) {
    digitalWrite(PIN_LED_AMBER, HIGH);
  } else {
    digitalWrite(PIN_LED_GREEN, HIGH);
  }
}

// ═══════════════════════════════════════════════════════════
//  OLED DISPLAY
// ═══════════════════════════════════════════════════════════
void oledSplash() {
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(1);
  oled.setCursor(10, 10); oled.println("Smart Energy Monitor");
  oled.setCursor(20, 26); oled.println("  IoT Course v1.0  ");
  oled.setCursor(12, 44); oled.println("Initialising...");
  oled.display();
  delay(1500);
}

void updateOLED() {
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);

  // Header bar
  oled.fillRect(0, 0, 128, 10, SSD1306_WHITE);
  oled.setTextColor(SSD1306_BLACK);
  oled.setTextSize(1);
  oled.setCursor(18, 1);
  oled.print(alertActive ? "  !! ALERT !!" : " Energy Monitor");
  oled.setTextColor(SSD1306_WHITE);

  // Readings
  oled.setTextSize(1);
  oled.setCursor(0, 14); oled.printf("V: %6.1f V", voltageRMS);
  oled.setCursor(0, 24); oled.printf("I: %6.3f A", currentRMS);
  oled.setCursor(0, 34); oled.printf("P: %6.1f W", powerW);
  oled.setCursor(0, 44); oled.printf("E: %.4f kWh", energyKwh);
  oled.setCursor(0, 54); oled.printf("Rs %.4f", costINR);

  // Wi-Fi indicator
  oled.setCursor(100, 54);
  oled.print(WiFi.status() == WL_CONNECTED ? "WiFi" : "----");

  oled.display();
}

// ═══════════════════════════════════════════════════════════
//  SERIAL MONITOR OUTPUT
// ═══════════════════════════════════════════════════════════
void printSerial() {
  unsigned long uptimeSec = (millis() - sessionStartMs) / 1000;
  Serial.printf(
    "[%5lus]  V=%6.1fV  I=%5.3fA  P=%7.2fW  E=%.6fkWh  Rs%.4f  %s\n",
    uptimeSec, voltageRMS, currentRMS, powerW,
    energyKwh, costINR,
    alertActive ? "⚠ ALERT" : "OK"
  );
}

// ═══════════════════════════════════════════════════════════
//  MQTT PUBLISH
// ═══════════════════════════════════════════════════════════
void publishMQTT() {
  if (!mqtt.connected()) return;

  StaticJsonDocument<256> doc;
  doc["device"]      = MQTT_CLIENT;
  doc["voltage_v"]   = round(voltageRMS * 10) / 10.0;
  doc["current_a"]   = round(currentRMS * 1000) / 1000.0;
  doc["power_w"]     = round(powerW * 100) / 100.0;
  doc["energy_kwh"]  = energyKwh;
  doc["cost_inr"]    = costINR;
  doc["alert"]       = alertActive ? 1 : 0;
  doc["alert_count"] = alertCount;
  doc["uptime_s"]    = (millis() - sessionStartMs) / 1000;

  char buf[256];
  serializeJson(doc, buf);
  mqtt.publish(MQTT_TOPIC, buf, true);   // retained message
  Serial.printf("[MQTT] Published to %s\n", MQTT_TOPIC);
}

// ═══════════════════════════════════════════════════════════
//  BUZZER ALERT
// ═══════════════════════════════════════════════════════════
void triggerAlertBuzzer() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(PIN_BUZZER, HIGH);
    delay(150);
    digitalWrite(PIN_BUZZER, LOW);
    delay(100);
  }
}

void blinkAllLEDs(int times, int ms) {
  for (int i = 0; i < times; i++) {
    digitalWrite(PIN_LED_GREEN, HIGH);
    digitalWrite(PIN_LED_AMBER, HIGH);
    digitalWrite(PIN_LED_RED,   HIGH);
    delay(ms);
    digitalWrite(PIN_LED_GREEN, LOW);
    digitalWrite(PIN_LED_AMBER, LOW);
    digitalWrite(PIN_LED_RED,   LOW);
    delay(ms);
  }
}

// ═══════════════════════════════════════════════════════════
//  Wi-Fi CONNECT
// ═══════════════════════════════════════════════════════════
void connectWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;
  Serial.printf("[WiFi] Connecting to %s ", WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  uint8_t tries = 0;
  while (WiFi.status() != WL_CONNECTED && tries < 20) {
    delay(500); Serial.print("."); tries++;
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\n[WiFi] Connected! IP: %s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("\n[WiFi] Failed – running offline.");
  }
}

// ═══════════════════════════════════════════════════════════
//  MQTT CONNECT
// ═══════════════════════════════════════════════════════════
void connectMQTT() {
  uint8_t tries = 0;
  while (!mqtt.connected() && tries < 3) {
    Serial.printf("[MQTT] Connecting to %s...", MQTT_BROKER);
    if (mqtt.connect(MQTT_CLIENT)) {
      Serial.println(" connected.");
      mqtt.publish(MQTT_TOPIC "/status", "{\"status\":\"online\"}", true);
    } else {
      Serial.printf(" failed (rc=%d). Retry in 2s.\n", mqtt.state());
      delay(2000);
    }
    tries++;
  }
}
