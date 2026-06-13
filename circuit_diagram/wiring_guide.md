# Circuit Diagram — Smart Home Energy Monitoring System
**File:** `circuit_diagram/wiring_guide.md`

---

## Component Overview

| # | Component | Purpose | Interface |
|---|-----------|---------|-----------|
| 1 | ESP32 DevKit V1 | Microcontroller / Wi-Fi / ADC | — |
| 2 | ACS712-30A | AC Current Sensing | Analogue (ADC) |
| 3 | ZMPT101B | AC Voltage Sensing | Analogue (ADC) |
| 4 | 0.96" OLED SSD1306 | Live readings display | I2C |
| 5 | 5V Relay Module | Circuit cut-off on overload | Digital GPIO |
| 6 | Buzzer (5V passive) | Audible alert | Digital GPIO |
| 7 | LED – Green | Safe power indicator | Digital GPIO |
| 8 | LED – Amber | Moderate load indicator | Digital GPIO |
| 9 | LED – Red | Overload / alert indicator | Digital GPIO |
| 10 | 220 Ω Resistors (×3) | Current limiting for LEDs | — |
| 11 | Breadboard + jumper wires | Prototyping | — |
| 12 | 5V USB power supply | Power for ESP32 | Micro-USB |

---

## ASCII Schematic

```
  MAINS AC ──────────────────────────────────────────────────
  (Live wire)                                               |
       |                                                    |
       ├──────────────────────────┐                         |
       |                         |                         |
  [ZMPT101B]               [ACS712-30A]                     |
  Voltage Sensor           Current Sensor                   |
       |                         |                         |
       |  OUT─────→ GPIO35       |  OUT─────→ GPIO34        |
       |  VCC─────→ 3.3V         |  VCC─────→ 3.3V          |
       |  GND─────→ GND          |  GND─────→ GND           |
       |                         |                         |
       |                    [LOAD LINE]                     |
       |                    connects to                     |
       |                    appliance(s)                    |
       |                         |                         |
       └─────────────────────────┴─────────────────── GND  |
  (Neutral wire) ─────────────────────────────────────────GND


                  ┌───────────────────────────┐
                  │        ESP32 DevKit V1    │
                  │                           │
    GPIO34 ───────┤ ADC (Current)             │
    GPIO35 ───────┤ ADC (Voltage)             │
                  │                           │
    GPIO21 ───────┤ SDA ─────→ OLED SDA       │
    GPIO22 ───────┤ SCL ─────→ OLED SCL       │
                  │                           │
    GPIO26 ───────┤ Relay IN  (active LOW)    │
    GPIO27 ───────┤ Buzzer +                  │
    GPIO32 ───────┤ LED Green (via 220Ω→GND)  │
    GPIO33 ───────┤ LED Amber (via 220Ω→GND)  │
    GPIO25 ───────┤ LED Red   (via 220Ω→GND)  │
                  │                           │
          3.3V ───┤ 3.3V → Sensor VCC         │
           GND ───┤ GND  → Sensor GND / LEDs  │
          USB  ───┤ 5V   → Relay VCC          │
                  └───────────────────────────┘
```

---

## Pin Connection Table

### ACS712 Current Sensor → ESP32

| ACS712 Pin | ESP32 Pin | Wire Colour |
|------------|-----------|-------------|
| VCC | 3.3V | Red |
| GND | GND | Black |
| OUT | GPIO 34 | Yellow |
| IP+ | Mains Live (IN) | — |
| IP– | Load (OUT) | — |

> **Note:** IP+ and IP– carry mains AC. Use insulated terminals and safety precautions. For simulation, leave IP+/IP– unconnected and supply a test signal.

### ZMPT101B Voltage Sensor → ESP32

| ZMPT101B Pin | ESP32 Pin | Wire Colour |
|--------------|-----------|-------------|
| VCC | 3.3V | Red |
| GND | GND | Black |
| OUT | GPIO 35 | Blue |
| AC IN | Mains L + N via 470kΩ resistors | — |

> Adjust the onboard trimpot until voltage reading matches multimeter.

### OLED SSD1306 (I2C) → ESP32

| OLED Pin | ESP32 Pin |
|----------|-----------|
| VCC | 3.3V |
| GND | GND |
| SDA | GPIO 21 |
| SCL | GPIO 22 |

### Relay Module → ESP32

| Relay Pin | ESP32 Pin | Note |
|-----------|-----------|------|
| VCC | 5V (VIN) | Relay coil needs 5V |
| GND | GND | |
| IN | GPIO 26 | Active LOW – HIGH = relay OFF |

> Load wires (mains) connect to COM and NO terminals of the relay.

### LEDs → ESP32

| LED | GPIO | Resistor | GND |
|-----|------|----------|-----|
| Green | 32 | 220 Ω | GND |
| Amber | 33 | 220 Ω | GND |
| Red | 25 | 220 Ω | GND |

### Buzzer → ESP32

| Buzzer Pin | ESP32 Pin |
|------------|-----------|
| + (VCC) | GPIO 27 |
| – (GND) | GND |

---

## Important Safety Notes

1. **NEVER connect mains AC (220V/110V) directly to ESP32 GPIO pins.** The sensors (ACS712, ZMPT101B) provide galvanic isolation / voltage scaling.
2. Work on mains-side connections only when the circuit is **de-energised**.
3. Enclose the mains-connected components in a proper enclosure.
4. The relay module switches the load circuit — ensure its contact rating matches your load.
5. For lab/course demonstration, use a **low-voltage AC source (e.g. 12V AC transformer)** instead of mains.

---

## Wokwi Simulation Link (Online Simulator)

Since hardware may not be available, simulate this circuit at:  
**https://wokwi.com**

Steps:
1. Create a new ESP32 project.
2. Add components: ACS712 (use Potentiometer as substitute), OLED, LED × 3, Buzzer, Relay.
3. Wire per the table above.
4. Paste the `smart_energy_monitor.ino` code.
5. Simulate and screenshot for GitHub.

---

## Circuit Diagram Image

> Place your Fritzing or Wokwi screenshot at:  
> `circuit_diagram/circuit_diagram.png`

To create a Fritzing diagram:
1. Download Fritzing from https://fritzing.org
2. Add ESP32 board (community part)
3. Wire all components per the table above
4. Export as PNG → save to `circuit_diagram/`