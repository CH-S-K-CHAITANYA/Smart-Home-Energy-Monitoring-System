"""
=============================================================
  Smart Home Energy Monitoring System — Main Entry Point
  Author  : CH-S-K-CHAITANYA
  Course  : IoT Course Project
  Version : 1.0.0
  Status  : Real-World Calibrated (June 2026)
=============================================================

Real-World Calibration
──────────────────────
This system is calibrated against actual sensor data from 210 readings:
  • Normal operation:  44–160W (avg 85W) — typical household standby
  • Heavy operation:   1100–3700W (avg 2265W) — multiple appliances
  • Voltage stability: 222–238V (±3.5% from 230V nominal)

Thresholds are aligned with Indian electrical standards (IS 16001:2012):
  • WARNING:  1000W (multiple appliances active)
  • DANGER:   2000W (MCB safe operating limit)
  • CRITICAL: 3000W (severe overload)

Run this file to start the full simulation pipeline:
  1. Simulates ESP32 + ACS712 sensor readings
  2. Calculates power, energy, and cost in real-time
  3. Logs data to CSV
  4. Generates an energy report (CSV + PDF)
  5. Exports a JSON snapshot for the dashboard

Usage:
    python main.py                  # 30-second live demo
    python main.py --mode normal    # Normal household simulation
    python main.py --mode high      # High-usage simulation
    python main.py --mode overload  # Overload / alert simulation
    python main.py --mode report    # Generate sample report only
"""

import argparse
import sys
import os

# Make sure sub-packages are importable
sys.path.insert(0, os.path.dirname(__file__))

from python_simulation.simulator import EnergySimulator
from python_simulation.report_generator import generate_report

# ── CLI ────────────────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(
        description="Smart Home Energy Monitoring System – Simulator"
    )
    parser.add_argument(
        "--mode",
        choices=["normal", "high", "overload", "report"],
        default="normal",
        help="Simulation scenario (default: normal)",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=30,
        help="Simulation duration in seconds (default: 30)",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="Sampling interval in seconds (default: 1.0)",
    )
    return parser.parse_args()


# ── Main ───────────────────────────────────────────────────
def main():
    args = parse_args()

    print("\n" + "═" * 60)
    print("   Smart Home Energy Monitoring System  v1.0")
    print("   IoT Course Project  |  Option C – Advanced")
    print("═" * 60)

    if args.mode == "report":
        print("\n[INFO] Generating sample energy report …\n")
        generate_report(sample_only=True)
        return

    sim = EnergySimulator(mode=args.mode)
    sim.run(duration=args.duration, interval=args.interval)

    print("\n[INFO] Generating final report …\n")
    generate_report(
        csv_path=sim.csv_path,
        sample_only=False,
    )

    print("\n[INFO] Dashboard snapshot saved →  dashboard/live_data.json")
    print("[INFO] CSV log saved            →", sim.csv_path)
    print("[INFO] PDF report saved         →  reports/energy_report.pdf")
    print("\n[DONE] Open dashboard/index.html in your browser to view the dashboard.\n")


if __name__ == "__main__":
    main()