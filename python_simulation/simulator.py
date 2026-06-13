"""
python_simulation/simulator.py
────────────────────────────────
Orchestrates the simulation loop:
  • Reads sensor data every N seconds
  • Prints a live terminal table
  • Logs readings to CSV
  • Exports dashboard JSON snapshot after every reading
  • Fires terminal alerts on threshold breach

Real-World Calibration (June 2026)
──────────────────────────────────
Thresholds and appliance ratings calibrated against actual sensor data
to match Indian household electricity patterns:

  Typical Voltage:     230V ±3.5% (range: 222.71–237.84V)
  Typical Current:     0.2–0.7A for light loads, 5–19A for heavy
  Typical Power:       40–160W (normal), 1100–3700W (heavy loads)
  Alert Threshold:     2000W (MCB safe limit @ 230V, 15A circuit)

Reference Standards:
  • IS 16001:2012  – Indian voltage standards (230V ±10%)
  • IS 6001:2010   – Electrical safety code
"""

import csv
import json
import os
import sys
import time
from datetime import datetime
from typing import List

from python_simulation.sensor import EnergySensor, SensorReading, ALERT_THRESHOLD_W

# ── Paths ─────────────────────────────────────────────────────────────────────
PROJECT_ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR      = os.path.join(PROJECT_ROOT, "data")
DASHBOARD_DIR = os.path.join(PROJECT_ROOT, "dashboard")

os.makedirs(DATA_DIR,      exist_ok=True)
os.makedirs(DASHBOARD_DIR, exist_ok=True)

CSV_HEADER = [
    "Timestamp", "Voltage_V", "Current_A", "Power_W",
    "Energy_kWh", "Cost_INR", "Appliance", "Alert",
]


class EnergySimulator:
    """
    Full simulation pipeline mimicking an ESP32 + sensor setup.

    Parameters
    ----------
    mode : str
        Scenario – 'normal' | 'high' | 'overload'
    tariff : float
        INR per kWh (default ₹8)
    """

    def __init__(self, mode: str = "normal", tariff: float = 8.0):
        self.mode     = mode
        self.sensor   = EnergySensor(mode=mode, tariff_per_kwh=tariff)
        self.readings : List[SensorReading] = []

        ts_tag      = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.csv_path = os.path.join(DATA_DIR, f"energy_log_{ts_tag}.csv")

        # Initialise CSV file with header
        with open(self.csv_path, "w", newline="") as f:
            csv.writer(f).writerow(CSV_HEADER)

    # ── Terminal UI helpers ───────────────────────────────────────────────────

    @staticmethod
    def _header():
        print("\n" + "─" * 100)
        print(
            f"{'Timestamp':<20} {'Voltage':>8} {'Current':>9} "
            f"{'Power':>10} {'Energy':>14} {'Cost(₹)':>10}  Appliance"
        )
        print("─" * 100)

    @staticmethod
    def _print_row(r: SensorReading, idx: int):
        alert_str = "  ⚠ ALERT ⚠" if r.alert else ""
        print(
            f"{r.timestamp:<20} "
            f"{r.voltage_v:>7.1f}V  "
            f"{r.current_a:>7.3f}A  "
            f"{r.power_w:>9.2f}W  "
            f"{r.energy_kwh:>12.6f}kWh  "
            f"₹{r.cost_inr:>8.4f}  "
            f"{r.appliance}"
            f"{alert_str}"
        )
        if r.alert:
            print(
                f"\n  ╔══════════════════════════════════════════════════╗"
                f"\n  ║  ⚠  HIGH POWER ALERT: {r.power_w:.1f}W  "
                f"(threshold {ALERT_THRESHOLD_W}W)  ║"
                f"\n  ╚══════════════════════════════════════════════════╝\n"
            )

    # ── CSV Logging ───────────────────────────────────────────────────────────

    def _log_csv(self, r: SensorReading):
        with open(self.csv_path, "a", newline="") as f:
            csv.writer(f).writerow([
                r.timestamp, r.voltage_v, r.current_a, r.power_w,
                r.energy_kwh, r.cost_inr, r.appliance, int(r.alert),
            ])

    # ── Dashboard JSON export ─────────────────────────────────────────────────

    def _export_dashboard_json(self):
        """Write live_data.json that the dashboard HTML reads."""
        last_20 = [r.to_dict() for r in self.readings[-20:]]
        payload = {
            "last_reading":    self.readings[-1].to_dict() if self.readings else {},
            "history":         last_20,
            "total_energy_kwh": self.sensor.cumulative_kwh,
            "total_cost_inr":   self.sensor.total_cost_inr,
            "alert_count":      sum(1 for r in self.readings if r.alert),
            "mode":             self.mode,
            "generated_at":     datetime.now().isoformat(),
        }
        out = os.path.join(DASHBOARD_DIR, "live_data.json")
        with open(out, "w") as f:
            json.dump(payload, f, indent=2)

    # ── Main loop ─────────────────────────────────────────────────────────────

    def run(self, duration: int = 30, interval: float = 1.0):
        """
        Run the simulation for `duration` seconds, sampling every `interval` s.

        Parameters
        ----------
        duration : int
            Total run time in seconds.
        interval : float
            Seconds between samples.
        """
        print(f"\n[INFO] Mode       : {self.mode.upper()}")
        print(f"[INFO] Duration   : {duration}s")
        print(f"[INFO] Interval   : {interval}s")
        print(f"[INFO] CSV output : {self.csv_path}")
        print(f"[INFO] Alert at   : {ALERT_THRESHOLD_W}W\n")

        self._header()

        steps     = int(duration / interval)
        start_ts  = time.time()

        for i in range(steps):
            elapsed = 3600 #interval  # each step represents `interval` seconds
            reading = self.sensor.read(elapsed)
            self.readings.append(reading)

            self._print_row(reading, i)
            self._log_csv(reading)
            self._export_dashboard_json()

            # Sleep to simulate real-time sampling
            time.sleep(interval)

        print("\n" + "─" * 100)
        print(f"\n[SUMMARY]")
        print(f"  Samples collected : {len(self.readings)}")
        print(f"  Total energy      : {self.sensor.cumulative_kwh:.6f} kWh")
        print(f"  Total cost        : ₹{self.sensor.total_cost_inr:.4f}")
        print(f"  Alerts fired      : {sum(1 for r in self.readings if r.alert)}")
        print(f"  CSV               : {self.csv_path}\n")