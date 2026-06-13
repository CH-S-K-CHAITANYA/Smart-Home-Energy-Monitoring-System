"""
python_simulation/alert_engine.py
────────────────────────────────────
Standalone alert engine that evaluates energy readings and
generates structured alert events.

Alert Levels (Calibrated to Real-World Data)
─────────────────────────────────────────────
Based on analysis of 210 sensor readings:
  • Normal operation:  44–160W (avg 85W)
  • Heavy operation:   1137–3728W (avg 2265W)

Thresholds per Indian Electrical Standards:
  INFO     – System started / mode changed
  WARNING  – 1000W (50% safe limit, multiple appliances active)
  DANGER   – 2000W (MCB safe operating boundary, ~58% of 3450W capacity)
  CRITICAL – 3000W (severe overload, risk of circuit damage)

Each alert is a dict logged to:
  • outputs/alert_log.csv    (persistent CSV)
  • terminal                 (coloured output)
"""

import csv
import os
from datetime import datetime
from typing import List, Dict

PROJECT_ROOT   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR    = os.path.join(PROJECT_ROOT, "outputs")
os.makedirs(OUTPUTS_DIR, exist_ok=True)

ALERT_LOG_PATH = os.path.join(OUTPUTS_DIR, "alert_log.csv")

# ANSI colours for terminal
_RED    = "\033[91m"
_AMBER  = "\033[93m"
_CYAN   = "\033[96m"
_GREEN  = "\033[92m"
_RESET  = "\033[0m"
_BOLD   = "\033[1m"

# Alert Thresholds (Watts)
# ────────────────────────────────────────────────────────────────────────────
# Calibrated against real-world Indian household circuits:
#  • Standard MCB rating: 15A @ 230V = 3450W nominal
#  • Safe operating limit: ~2000W (58% of capacity, reserves headroom)
#  • Data analysis (210 samples): normal ops 44-160W, heavy ops 1137-3728W
#
# Threshold Mapping:
#  • WARNING (1000W):   50% of safe limit, multiple appliances active
#  • DANGER (2000W):    Safe operating boundary, MCB at risk if exceeded
#  • CRITICAL (3000W):  Overload imminent, high fire/damage risk
# ────────────────────────────────────────────────────────────────────────────
THRESH_WARNING  = 1000    # Multiple appliances (e.g., AC + TV + lights)
THRESH_DANGER   = 2000    # Approaching MCB limit
THRESH_CRITICAL = 3000    # Severe overload, potential circuit damage


class AlertEngine:
    """
    Evaluates each SensorReading and emits alerts.

    Parameters
    ----------
    suppress_repeat : int
        Minimum number of samples between repeated alerts of the
        same level to avoid terminal flooding.
    """

    def __init__(self, suppress_repeat: int = 5):
        self.suppress_repeat = suppress_repeat
        self.history: List[Dict] = []
        self._last_level: str = "INFO"
        self._since_last: int = 0

        # Init CSV
        if not os.path.exists(ALERT_LOG_PATH):
            with open(ALERT_LOG_PATH, "w", newline="") as f:
                csv.writer(f).writerow(
                    ["Timestamp", "Level", "Power_W", "Voltage_V",
                     "Current_A", "Appliance", "Message"]
                )

    # ── Public ───────────────────────────────────────────────────────────────

    def evaluate(self, reading) -> Dict | None:
        """
        Evaluate a SensorReading and return an alert dict if triggered,
        else None.

        Parameters
        ----------
        reading : SensorReading
            One sensor snapshot from sensor.py.
        """
        self._since_last += 1

        level   = self._classify(reading.power_w)
        message = self._build_message(level, reading)

        # Suppress same-level repeats (except DANGER/CRITICAL)
        if (level == self._last_level
                and level in ("INFO", "WARNING")
                and self._since_last < self.suppress_repeat):
            return None

        self._last_level  = level
        self._since_last  = 0

        alert = {
            "timestamp": reading.timestamp,
            "level":     level,
            "power_w":   reading.power_w,
            "voltage_v": reading.voltage_v,
            "current_a": reading.current_a,
            "appliance": reading.appliance,
            "message":   message,
        }

        self.history.append(alert)
        self._log_csv(alert)
        self._print_alert(alert)
        return alert

    def summary(self) -> Dict:
        """Return a summary of all alerts generated this session."""
        counts = {"INFO": 0, "WARNING": 0, "DANGER": 0, "CRITICAL": 0}
        for a in self.history:
            counts[a["level"]] = counts.get(a["level"], 0) + 1
        return {
            "total":  len(self.history),
            "counts": counts,
            "log":    ALERT_LOG_PATH,
        }

    # ── Private ──────────────────────────────────────────────────────────────

    @staticmethod
    def _classify(power_w: float) -> str:
        if power_w >= THRESH_CRITICAL:
            return "CRITICAL"
        if power_w >= THRESH_DANGER:
            return "DANGER"
        if power_w >= THRESH_WARNING:
            return "WARNING"
        return "INFO"

    @staticmethod
    def _build_message(level: str, reading) -> str:
        msgs = {
            "CRITICAL": (f"CRITICAL OVERLOAD {reading.power_w:.1f}W on "
                         f'"{reading.appliance}" — circuit breaker risk!'),
            "DANGER":   (f"High power alert: {reading.power_w:.1f}W on "
                         f'"{reading.appliance}" (threshold={THRESH_DANGER}W)'),
            "WARNING":  (f"Moderate load: {reading.power_w:.1f}W — "
                         f'"{reading.appliance}"'),
            "INFO":     (f"Normal operation: {reading.power_w:.1f}W — "
                         f'"{reading.appliance}"'),
        }
        return msgs.get(level, "Unknown alert")

    def _log_csv(self, alert: Dict):
        with open(ALERT_LOG_PATH, "a", newline="") as f:
            csv.writer(f).writerow([
                alert["timestamp"], alert["level"],
                alert["power_w"],   alert["voltage_v"],
                alert["current_a"], alert["appliance"],
                alert["message"],
            ])

    @staticmethod
    def _print_alert(alert: Dict):
        colours = {
            "CRITICAL": _RED + _BOLD,
            "DANGER":   _RED,
            "WARNING":  _AMBER,
            "INFO":     _CYAN,
        }
        c = colours.get(alert["level"], _GREEN)
        print(f"  {c}[{alert['level']:8s}] {alert['message']}{_RESET}")