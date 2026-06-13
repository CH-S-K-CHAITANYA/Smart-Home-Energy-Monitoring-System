# Smart Home Energy Monitoring System — Complete Project Documentation

---

## 1. Project Explanation

### Simple Explanation

A **Smart Home Energy Monitoring System** is a device that watches how much electricity your home is using — in real time. It connects to the electrical wiring, measures voltage and current every second, calculates the power being consumed, adds it up over time (energy), estimates your electricity bill, and alerts you when usage is too high.

**Think of it like a smart electricity meter that shows you:**
- How many Watts you're using right now
- How many units (kWh) you've consumed today
- How much it's costing you
- Which appliance is drawing the most power
- A warning buzzer/LED when someone leaves the AC and heater on together

---

### Technical Explanation

The system uses:
- An **ACS712 Hall-effect current sensor** to measure AC current via the magnetic field it generates (non-contact, safe)
- A **ZMPT101B transformer-based voltage sensor** to measure AC mains voltage safely
- An **ESP32 microcontroller** that reads both sensors 500 times per second (True RMS calculation), computes Power = V × I × PF, integrates over time to get Energy (kWh), and publishes results to the cloud via MQTT
- A **cloud/local dashboard** displaying live gauges, trend charts, and alerts
- An alert engine that triggers a buzzer, red LED, and cuts the relay when power exceeds 2000W

---

### Full System Workflow

```
Mains AC Supply
     │
     ├──── ZMPT101B Voltage Sensor ──────┐
     │                                   │
     └──── ACS712 Current Sensor ────────┤
                                         │
                                    ESP32 ADC
                                    (12-bit, 500 samples/s)
                                         │
                              True-RMS Calculation
                              V_rms, I_rms
                                         │
                              Power Calculation
                              P = V × I × PF (0.9)
                                         │
                              Energy Integration
                              E += (P/1000) × Δt_hours
                                         │
                              Cost Estimation
                              Cost = E × ₹8/kWh
                                         │
                           ┌─────────────┴──────────────┐
                           │                            │
                    Threshold Check              OLED Display
                    P ≥ 2000W?                  V, I, P, E, ₹
                           │
                    Yes ───┼─── Buzzer beep (3×)
                           │    Red LED ON
                           │    Relay cuts load
                           │    MQTT alert published
                           │
                    MQTT Publish (every 5s)
                    Topic: iot/home/energy
                           │
                    Node-RED / Cloud Dashboard
                    Live gauges, charts, history
                           │
                    CSV / PDF Report Generation
                    Daily & Monthly summaries
```

---

## 2. Industry Relevance

### Smart Homes
Amazon Echo, Google Nest, and Philips Hue all integrate energy monitoring. Smart plugs (TP-Link Kasa, Eve Energy) use the same ACS712 + Wi-Fi principle. Revenue: \$28B market by 2026.

### Commercial Buildings
HVAC, lighting, and elevator systems monitored via Building Management Systems (BMS). Companies: Siemens, Schneider Electric, Honeywell. ISO 50001 energy management standard requires sub-metering.

### Factories / Industry
Industry 4.0 uses real-time energy monitoring per machine line. OEE (Overall Equipment Effectiveness) calculations depend on energy data. Predictive maintenance uses energy anomaly detection.

### Energy Management Companies
Companies like Enel X, Enphase, and SolarEdge offer demand response platforms that this exact architecture underpins — IoT sensor → MQTT → cloud → analytics → billing.

### Solar Energy Companies
Solar inverters publish generation and consumption via MQTT. Net metering (energy exported to grid vs consumed) uses this math: Net Energy = Generated − Consumed.

### Business Value
- **10–30% energy reduction** through behavioural change when users see real-time data
- **ROI in 6–18 months** through bill reduction
- **Predictive maintenance**: motors drawing more current than rated = wear detected early

---

## 3. Architecture

### Input Layer
| Source | Sensor | Data |
|--------|--------|------|
| AC mains | ACS712-30A | Current (A) — True RMS |
| AC mains | ZMPT101B | Voltage (V) — True RMS |
| GPIO | Digital input | Appliance relay status |

### Processing Layer (ESP32)
| Stage | Formula | Output |
|-------|---------|--------|
| ADC sampling | 500 samples × 12-bit | Raw ADC values |
| True-RMS | √(Σx²/n) | V_rms, I_rms |
| Apparent power | S = V × I | VA |
| Real power | P = S × PF | Watts |
| Energy | E += (P/1000) × Δt_h | kWh |
| Cost | C = E × tariff | ₹ INR |
| Threshold | P ≥ 2000 W? | Alert flag |

### Output Layer
| Destination | Protocol | Data |
|------------|---------|------|
| OLED display | I2C | V, I, P, E, ₹ |
| LEDs (3) | GPIO | Status indicator |
| Buzzer | GPIO PWM | Alert beep |
| Relay | GPIO | Load cut-off |
| MQTT broker | TCP/IP | JSON payload |
| Dashboard | HTTP/WebSocket | Charts, gauges |
| CSV file | SD card / serial | Data logging |

---

## 4. Phase-by-Phase Implementation Plan

### Phase 1 — Environment Setup
**Objective:** Set up all tools and dependencies.

**Tasks:**
- Install Arduino IDE + ESP32 board support
- Install libraries: Adafruit SSD1306, PubSubClient, ArduinoJson
- Install Python: `pip install fpdf2 pandas matplotlib paho-mqtt`
- Create project folder structure

**Expected Output:** Arduino IDE opens `smart_energy_monitor.ino` without errors. Python `main.py --mode report` generates a PDF.

**Common Mistakes:** ESP32 board URL not added in Arduino preferences. `pip install` without `--break-system-packages` on newer Python.

---

### Phase 2 — Sensor Setup
**Objective:** Wire sensors and verify analogue readings.

**Tasks:**
- Wire ACS712 → GPIO34, ZMPT101B → GPIO35
- Upload a test sketch to print raw ADC values to Serial Monitor
- Adjust ZMPT101B trimpot until voltage reading = multimeter reading

**Expected Output:** Serial Monitor shows voltage ~230V and current ~0A (with no load).

**Common Mistakes:** Reading 0V or noise — check GND connection is shared. GPIO34/35 are input-only on ESP32; do not drive them as outputs.

---

### Phase 3 — Data Collection
**Objective:** Collect 500 ADC samples per second for True-RMS.

**Tasks:**
- Implement `readSensors()` with 500-sample loop
- Add `delayMicroseconds(50)` between samples (20kHz sample rate)
- Print raw and calibrated values

**Expected Output:** Stable V_rms and I_rms in Serial Monitor.

**Common Mistakes:** Not enough samples → noisy reading. ADC attenuation not set to `ADC_11db` → readings capped at 1.1V.

---

### Phase 4 — Power Calculation
**Objective:** Calculate apparent and real power.

**Tasks:**
- Implement: `P = V_rms × I_rms × PF`
- Test with a known load (e.g. 60W bulb: expect ~60W reading)
- Add power factor constant (0.9 for mixed load)

**Expected Output:** 60W bulb reads 55–65W (±10% tolerance).

**Common Mistakes:** Forgetting power factor — overestimates power. Wrong ACS712 variant (5A vs 20A vs 30A has different sensitivity: 185/100/66 mV/A).

---

### Phase 5 — Energy Consumption Calculation
**Objective:** Integrate power over time to get kWh.

**Tasks:**
- Add `energyKwh += (powerW / 1000.0) * dt_h` in the sample loop
- Reset on button press or daily at midnight

**Expected Output:** Energy counter increases realistically (a 100W load for 10 minutes = 0.0167 kWh).

**Common Mistakes:** Using `delay()` instead of `millis()` timing → inaccurate dt. Not using `double` for energy accumulation → floating-point drift.

---

### Phase 6 — Cost Estimation
**Objective:** Convert kWh to rupees.

**Tasks:**
- `costINR = energyKwh × 8.0`
- Make tariff configurable (different states/countries have different rates)
- Display on OLED and MQTT

**Expected Output:** Running a 2000W heater for 1 hour = 2 kWh = ₹16.

**Common Mistakes:** Using a global tariff — should be configurable per user. Not accounting for slab pricing (Indian electricity bills use slabs: first 100 units cheaper).

---

### Phase 7 — Dashboard Integration
**Objective:** Visualise data on Node-RED or web dashboard.

**Tasks:**
- Start MQTT broker (HiveMQ free tier or local Mosquitto)
- Import Node-RED flow (see `docs/node_red_flow.json`)
- Open `dashboard/index.html` for web simulation
- Add gauge nodes for V, I, P, E

**Expected Output:** Live gauges update every 5 seconds. Chart scrolls with power history.

**Common Mistakes:** MQTT topic name mismatch. Node-RED not reading retained messages on reconnect — set `retain: true` in publish.

---

### Phase 8 — Alert Generation
**Objective:** Detect overconsumption and notify user.

**Tasks:**
- Add threshold check: `if (powerW >= 2000) triggerAlert()`
- Implement buzzer sequence (3 beeps)
- Switch red LED on
- Cut relay after 3 consecutive alert ticks
- Publish alert flag via MQTT

**Expected Output:** Buzzer beeps and red LED turns on when simulated load exceeds 2000W.

**Common Mistakes:** Alert fires every tick (too noisy) — add hysteresis: alert ON at 2000W, OFF at 1800W. Relay stays cut after overload resolves — reset logic missing.

---

### Phase 9 — Data Logging
**Objective:** Save readings to CSV and generate PDF report.

**Tasks:**
- `python main.py --mode normal` → creates `data/energy_log_YYYYMMDD.csv`
- `python main.py --mode report` → creates `reports/energy_report.pdf`
- Verify CSV columns: Timestamp, V, I, P, E, Cost, Appliance, Alert

**Expected Output:** CSV file with 30+ rows, PDF with summary table and projections.

**Common Mistakes:** `fpdf2` vs `fpdf` — use `fpdf2` (newer, maintained). CSV file locked on Windows → close Excel before running.

---

### Phase 10 — GitHub Upload
**Objective:** Publish a professional GitHub repository.

**Tasks:**
- `git init` → `git add .` → `git commit -m "Initial commit"`
- Add `.gitignore` (exclude `__pycache__`, `*.pyc`, `data/*.csv`)
- Write `README.md` (see template below)
- Push to GitHub
- Add topics/tags: `iot`, `esp32`, `energy-monitoring`, `python`, `mqtt`

**Expected Output:** GitHub repository with all files, README rendered beautifully, green commit graph.

**Common Mistakes:** Pushing large binary files → add `*.pdf` and `data/` to `.gitignore`. README without screenshots → add at least 3 images.

---

## 5. Sensor Explanations

### ACS712 — Current Sensor
The ACS712 uses the **Hall Effect**: when current flows through a conductor, it creates a magnetic field. A Hall-effect IC converts this field to a proportional voltage output.

- **30A variant:** Sensitivity = 66 mV per Ampere
- **Zero-current output:** VCC/2 = 1.65V (2048 ADC counts at 12-bit, 3.3V)
- **Formula:** `I = (Vout - 1.65) / 0.066`
- **True-RMS:** Take 500 samples over 1 AC cycle (20ms at 50Hz), compute √(mean(I²))
- **Why True-RMS?** AC current is sinusoidal — simple averaging gives zero. RMS gives the equivalent DC value.

### ZMPT101B — Voltage Sensor
Transformer-based isolation. Scales mains AC (230V) down to a safe low-voltage signal (0–3.3V range).

- Built-in op-amp buffers the signal
- Trimpot adjusts the gain — calibrate against a multimeter
- Output is centred at VCC/2, oscillating above and below

### ESP32 ADC
- 12-bit resolution: 0–4095 counts
- 0–3.3V input range (with `ADC_11db` attenuation)
- Resolution: 3300/4095 ≈ 0.806 mV per count
- **Known issue:** ESP32 ADC is non-linear. Use a calibration curve or the `esp_adc_cal` library for precision.