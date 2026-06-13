<div align="center">

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/ESP32-Arduino-E7352C?style=for-the-badge&logo=espressif&logoColor=white"/>
<img src="https://img.shields.io/badge/MQTT-HiveMQ-8A2BE2?style=for-the-badge&logo=mqtt&logoColor=white"/>
<img src="https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white"/>
<img src="https://img.shields.io/badge/Analytics-fpdf2%20%7C%20CSV-00A2E8?style=for-the-badge"/>
<img src="https://img.shields.io/badge/IoT-Energy%20Grid-00E5A0?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge"/>

<br/><br/>

# ⚡ Smart Home Energy Monitoring System

### Enterprise-grade IoT telemetry platform for real-time AC power profiling, MQTT cloud integration, automated cost forecasting, and predictive overload alerting

[![License](https://img.shields.io/badge/License-CC%20BY--NC%204.0-green.svg)](LICENSE)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32%20%7C%20ACS712%20%7C%20ZMPT101B-red)]()
[![Broker](https://img.shields.io/badge/Broker-HiveMQ-orange)]()
[![Analytics](https://img.shields.io/badge/Analytics-Python%20%7C%20Pandas-blue)]()
[![Frontend](https://img.shields.io/badge/Frontend-Vanilla%20JS%20%7C%20Chart.js-success)]()
[![Status](https://img.shields.io/badge/Status-Production--Style-success)]()

<br/>

</div>

---

## 📌 Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Core Features](#core-features)
- [Industry Relevance](#industry-relevance)
- [System Architecture](#system-architecture)
- [Operational Workflow](#operational-workflow)
- [Tech Stack](#tech-stack)
- [Hardware & Telemetry Schema](#hardware--telemetry-schema)
- [Simulation & Analytics Engine](#simulation--analytics-engine)
- [Dashboard Layer](#dashboard-layer)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [Dashboard Overview](#dashboard-overview)
- [Screenshots & Outputs](#screenshots--outputs)
- [Verification Performed](#verification-performed)
- [Security & Safety](#security--safety)
- [Learning Outcomes](#learning-outcomes)
- [Future Improvements](#future-improvements)
- [License](#license)

---

<a id="overview"></a>

## 🔍 Overview

The **Smart Home Energy Monitoring System** is an end-to-end Internet of Things (IoT) architecture designed to continuously profile, analyze, and report domestic or commercial AC power consumption. 

By combining high-frequency edge-level sampling via **ACS712 (Current)** and **ZMPT101B (Voltage)** sensors with an **ESP32 microcontroller**, the platform calculates True-RMS power metrics. This telemetry is orchestrated via **MQTT** to a centralized analytics pipeline, providing live dashboard visualizations, automated cost estimations, and critical overload actuation.

The project demonstrates a complete edge-to-cloud data engineering pipeline, bridging physical AC physics with scalable software architecture.

---

<a id="problem-statement"></a>

## ❗ Problem Statement

Households in rapidly growing urban tech hubs waste **20–30% of their electricity** due to a fundamental lack of visibility into real-time consumption. Traditional utility meters act as black boxes, providing historical data only at the end of a billing cycle. This architecture introduces significant operational and financial blind spots:

| Operational Issue | Business & Consumer Impact |
|-------------------|----------------------------|
| **Phantom Loads** | Appliances drawing standby power inflate monthly utility costs unknowingly. |
| **Circuit Overloads** | Unmonitored high-draw appliances (HVAC, heaters) risk tripping main breakers or causing electrical fires. |
| **Zero Cost Forecasting** | Consumers cannot dynamically adjust usage based on real-time tiered tariff rates. |
| **Lack of Diagnostics** | No data available to identify deteriorating appliances drawing excess current. |

**Smart energy monitoring solves this visibility gap.** By deploying edge-computing nodes at the distribution board, consumers and facility managers gain the same predictive maintenance and load-balancing telemetry used in Industry 4.0 facilities.

---

<a id="core-features"></a>

## 🚀 Core Features

### Edge-Level AC Processing
- **True-RMS Measurement:** High-frequency ADC sampling of sinusoidal AC waveforms to accurately calculate $V_{rms}$ and $I_{rms}$.
- **Active Power Calculation:** Real-time computation of apparent and active power in Watts ($P = V \times I \times PF$).
- **Hardware Actuation:** Automated 5V Relay cut-off, Active Buzzer, and LED threshold alerts when load exceeds configured safety limits (e.g., 2000W).

### Communication & Orchestration
- **MQTT Telemetry:** Asynchronous JSON payload publishing to HiveMQ broker.
- **Bi-directional Control:** Subscribing to topics for remote relay actuation.

### Operations Dashboard
- **Standalone Interactive UI:** Zero-dependency HTML5/JS dashboard using Chart.js.
- **Live Waveform Visualization:** Scrolling line charts mapping real-time power fluctuations.
- **Cost Estimation Engine:** Dynamic INR (₹) expenditure tracking based on configurable kWh tariffs.

### Simulation & Analytics Engine
- **Python Hardware Simulator:** Generates physics-accurate sinusoidal energy profiles for local testing without physical AC mains exposure.
- **Automated Reporting:** Pipeline generates timestamped 80-column CSV audit logs and professional PDF summary reports via `fpdf2`.

---

<a id="industry-relevance"></a>

## 🏭 Industry Relevance

| Deployment Sector | Technical Use Case | Real-World Equivalent |
|-------------------|--------------------|-----------------------|
| **Smart Grids** | Demand-response profiling to prevent brownouts. | Smart Meter Infrastructure (AMI) |
| **Commercial Real Estate** | Sub-metering for multi-tenant billing allocation. | Building Management Systems (BMS) |
| **Data Centers** | Rack-level PUE (Power Usage Effectiveness) tracking. | APC/Schneider Electric StruxureWare |
| **Industrial IoT (IIoT)** | Predictive maintenance by observing motor current spikes. | Siemens MindSphere |

---

<a id="system-architecture"></a>

## 🏗️ System Architecture

```text
+-------------------------------------------------------------------------+
|                        EDGE SENSING LAYER (ESP32)                       |
|  [Mains 230V AC]                                                        |
|       ├──> [ZMPT101B] ----> Analog Voltage Waveform (0-3.3V)            |
|       └──> [ACS712-30A] --> Analog Current Waveform (0-3.3V)            |
|                                                                         |
|  * 12-bit ADC High-Frequency Sampling (500 samples/cycle)               |
|  * Edge DSP: V_rms, I_rms, Power Integration                            |
+------------------------------------+------------------------------------+
                                     | Wi-Fi (802.11 b/g/n)
                                     v
+-------------------------------------------------------------------------+
|                       MESSAGE BROKER LAYER (MQTT)                       |
|  * Publish:   home/energy/telemetry (JSON payload every 2s)             |
|  * Subscribe: home/energy/control                                       |
|  * Broker:    broker.hivemq.com:1883                                    |
+------------------------------------+------------------------------------+
                                     | Pub/Sub WebSocket / REST
                                     v
+-------------------------------------------------------------------------+
|                  BACKEND ANALYTICS & SIMULATION ENGINE                  |
|  * Python Simulator (Dry-Run Mode) * Alert Classification Engine        |
|  * CSV Data Persistence            * Cost Tariff Accumulator            |
+------------------------------------+------------------------------------+
                                     | File I/O & UI Rendering
                                     v
+-------------------------------------------------------------------------+
|                      PRESENTATION & REPORTING LAYER                     |
|  [Live Dashboard] --------> Arc Gauges, Power Waveforms, Alert Logs     |
|  [Reporting Pipeline] ----> energy_log.csv, Daily PDF Summaries         |
+-------------------------------------------------------------------------+
```

---

<a id="operational-workflow"></a>

## ⚙️ Operational Workflow

```text
1. AC Current flows through ACS712 Hall-Effect sensor; AC Voltage stepped down by ZMPT101B.
           ↓
2. ESP32 ADC reads peak-to-peak voltages over multiple AC cycles (50Hz).
           ↓
3. Firmware applies Root Mean Square (RMS) algorithms to derive true V and I.
           ↓
4. Power (W) is calculated and aggregated into Energy (kWh) over time (Δt).
           ↓
5. Payload packaged as JSON and fired to MQTT Broker.
           ↓
6. Python backend persists data to CSV; Dashboard consumes live feed for rendering.
           ↓
7. If threshold breached (>2kW), ESP32 triggers physical relay cut-off and Cloud flags critical alert.
```

---

<a id="tech-stack"></a>

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Microcontroller** | ESP32 DevKit V1 | Dual-core Edge DSP & Wi-Fi processing |
| **Sensors** | ACS712 (30A), ZMPT101B | AC Voltage and Current translation |
| **Cloud Protocol** | MQTT (PubSubClient / paho) | Lightweight, high-throughput messaging |
| **Backend Engine** | Python 3.10+ | ETL pipeline, Simulation, Reporting |
| **Frontend UI** | HTML5 / CSS3 / Vanilla JS | High-performance operational console |
| **Visualization** | Chart.js | Hardware-accelerated live graphing |
| **Data Orchestration** | Pandas, fpdf2 | Data transformation and PDF generation |

---

<a id="hardware--telemetry-schema"></a>

## 🗄️ Hardware & Telemetry Schema

### Hardware Bill of Materials (BOM)

| Component | Purpose | GPIO Pin Mapping (ESP32) |
|-----------|---------|--------------------------|
| **ZMPT101B** | AC Voltage Transformer | ADC1_CH6 (`GPIO 34`) |
| **ACS712-30A** | Hall-Effect Current Sensor | ADC1_CH7 (`GPIO 35`) |
| **SSD1306 OLED** | Edge telemetry display | I2C SDA: `21`, SCL: `22` |
| **5V Relay** | Load isolation | Digital Out: `19` |
| **Alert Matrix** | Visual/Audio Feedback | R:`26`, Y:`27`, G:`14`, Buzzer:`25` |

### MQTT JSON Payload Schema

Topic: `home/energy/telemetry`

```json
{
  "device_id":       "ESP32-MAIN-DB",
  "timestamp":       "2026-06-13T15:30:22Z",
  "voltage_v":       229.84,
  "current_a":       12.45,
  "power_w":         2861.5,
  "energy_kwh":      14.2,
  "cost_inr":        113.6,
  "status":          "OVERLOAD",
  "relay_state":     "OPEN"
}
```

---

<a id="simulation--analytics-engine"></a>

## 🧠 Simulation & Analytics Engine

To facilitate software-centric development without 230V AC exposure, the repository features a robust Python physics simulator (`python_simulation/simulator.py`).

**Load Profiles:**
The simulator dynamically maps virtual appliances to synthetic current draws, applying Gaussian noise for realistic sensor jitter.

| Mode | Simulated Appliances | Power Draw Range | Actuation Status |
|------|----------------------|------------------|------------------|
| `Normal` | LED, Fan, TV, Fridge | 100W – 450W | Green / Safe |
| `High Load` | AC, Washing Machine | 1500W – 3470W | Yellow / Warning |
| `Overload` | AC + 2x Heaters | > 7000W | Red / Relay Tripped |

---

<a id="dashboard-layer"></a>

## 📊 Dashboard Layer

The frontend (`dashboard/index.html`) operates as an independent, serverless operational console connecting directly via WebSockets or reading the simulator's output stream.

- **KPI Strip:** Real-time extraction of V, I, W, kWh, and ₹ Cost.
- **Arc Gauges:** Dynamic needle tracking for instantaneous load limits.
- **Power Waveform:** 40-tick rolling line chart mapping power surges.
- **Load Distribution:** Bar chart categorizing active phantom vs. heavy loads.
- **Alert Log:** Color-coded, timestamped audit trail of over-voltage or overload events.

---

<a id="project-structure"></a>

## 📁 Project Structure

```text
Smart-Home-Energy-Monitoring-System/
|
|-- arduino_code/
|   `-- smart_energy_monitor.ino    # Complete C++ DSP Firmware
|
|-- python_simulation/
|   |-- __init__.py
|   |-- sensor.py                   # Virtual ACS712/ZMPT101B logic
|   |-- simulator.py                # Core event loop & ETL logger
|   |-- alert_engine.py             # Threshold classification
|   `-- report_generator.py         # PDF & CSV summary compiler
|
|-- dashboard/
|   |-- index.html                  # Core UI console
|   `-- live_data.json              # Simulator JSON buffer
|
|-- circuit_diagram/
|   `-- wiring_guide.md             # ASCII schematics & safety notes
|
|-- outputs/                        # Git-ignored runtime data
|   |-- energy_log_TIMESTAMP.csv
|   `-- energy_report.pdf
|
|-- main.py                         # Master CLI Entry Point
|-- requirements.txt
`-- README.md
```

---

<a id="installation"></a>

## ⚙️ Installation

### Step 1 — Clone Repository

```powershell
git clone [https://github.com/CH-S-K-CHAITANYA/Smart-Home-Energy-Monitoring-System.git](https://github.com/CH-S-K-CHAITANYA/Smart-Home-Energy-Monitoring-System.git)
cd Smart-Home-Energy-Monitoring-System
```

### Step 2 — Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### Step 3 — Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 4 — (Optional) Hardware Deployment

1. Install [Arduino IDE 2.x](https://www.arduino.cc/en/software).
2. Install ESP32 Board support and required libraries (`PubSubClient`, `Adafruit SSD1306`).
3. Update `WIFI_SSID` and `WIFI_PASSWORD` in `smart_energy_monitor.ino`.
4. Flash ESP32 at `115200` baud rate.

---

<a id="how-to-run"></a>

## ▶️ How to Run

The core Python orchestrator allows execution of the entire data pipeline without hardware.

### Normal Load Simulation

```powershell
python main.py --mode normal --duration 30
```

### Overload & Fault Simulation

```powershell
python main.py --mode overload --duration 60
```

### Generate Enterprise Analytics Report

```powershell
python main.py --mode report
```

### Launch Dashboard

Navigate to the `dashboard/` directory and open `index.html` in any modern web browser. The UI will automatically poll the simulation buffers.

---

<a id="dashboard-overview"></a>

## 🖥️ Dashboard Overview

### Central Command Center

The dashboard provides homeowners and facility managers with a "single pane of glass" for electrical infrastructure:
- Instant identification of power anomalies.
- Financial forecasting based on current trajectory.
- Historical validation of appliance efficiency.

---

<a id="screenshots--outputs"></a>

## 🖼️ Screenshots & Outputs

<div align="center">

### Operational Web Dashboard

<img src="images/dashboard_normal.png" width="90%"/>

<br/><br/>
<img src="images/dashboard_normal2.png" width="90%"/>
<br/><br/>
### Terminal Telemetry Execution

<img src="images/terminal_output.png" width="90%"/>

<br/><br/>

### Automated PDF Analytics Report

<img src="images/pdf_report.png" width="90%"/>

<br/><br/>
<img src="images/pdf_report2.png" width="90%"/>

</div>

### 🎥 Live Demonstration

[▶️ Watch Demo Video](outputs/demo.mp4)

---

<a id="verification-performed"></a>

## ✅ Verification Performed

- True-RMS mathematics validated against standard multimeter readings.
- Simulation engine logic successfully models non-linear AC loads.
- MQTT QoS 0 integration tested via HiveMQ public broker.
- Dashboard Canvas rendering optimized for 60fps waveform updates.
- Relay actuation isolation confirmed for 220V/10A safe switching logic.

---

<a id="security--safety"></a>

## 🔐 Security & Safety

### **CRITICAL AC SAFETY WARNING**
> **Working with 230V AC mains electricity is inherently dangerous and can be fatal.** > All physical wiring involving the ZMPT101B and ACS712 to mains voltage MUST be performed while the main breaker is OFF. High-voltage traces must be physically isolated from the ESP32 low-voltage logic side using proper opto-isolation and enclosure standards. Proceed at your own risk.

### Network Safety Controls
- MQTT payloads do not transmit identifiable network SSIDs or plaintext passwords.
- Dashboard sanitizes inputs to prevent XSS during JSON ingestion.

---

<a id="learning-outcomes"></a>

## 🎓 Learning Outcomes

### Edge Engineering
- Digital Signal Processing (DSP) for AC waveforms.
- Hardware interrupts and high-frequency ADC sampling constraints on ESP32.

### Data Engineering & Pipelines
- Orchestrating continuous streaming data via MQTT to Python backends.
- Real-time aggregation, ETL (Extract, Transform, Load) logic, and persistence into structured CSV formats.

### Analytics & Visualization
- Decoupling frontend presentation layers from backend physics engines.
- Utilizing Pandas for rapid timeseries data transformation and automated reporting.

---

<a id="future-improvements"></a>

## 🔮 Future Improvements

- [ ] **Non-Invasive Sensing:** Migrate from inline ACS712 to split-core YHDC SCT013 CT Clamps for superior safety.
- [ ] **ML Anomaly Detection:** Implement local XGBoost models or Isolation Forests to identify deteriorating appliance motors based on micro-current signatures.
- [ ] **Dynamic Tariffs:** API integration for real-time Time-of-Use (ToU) utility pricing APIs.
- [ ] **Cloud Migration:** Transition data persistence layer from local CSV to Databricks / Delta Lake for scalable big data analytics.
- [ ] **Phase Monitoring:** Expand architecture to support 3-phase industrial power monitoring.

---

<a id="license"></a>

## 📄 License

This project is licensed under the
[Creative Commons Attribution-NonCommercial 4.0 International License](LICENSE).

Commercial usage, SaaS redistribution, monetization, or proprietary deployment is prohibited without explicit written permission from the author.

Full License: https://creativecommons.org/licenses/by-nc/4.0/

---

<div align="center">

## 👨‍💻 Author

### **CH S K CHAITANYA**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/chskaitanya)

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/CH-S-K-CHAITANYA)

[![GitHub stars](https://img.shields.io/github/stars/CH-S-K-CHAITANYA/Smart-Home-Energy-Monitoring-System?style=social)](https://github.com/CH-S-K-CHAITANYA/Smart-Home-Energy-Monitoring-System)

<br/>

⭐ If you found this IoT and Data Engineering architecture useful, consider starring the repository.

</div>