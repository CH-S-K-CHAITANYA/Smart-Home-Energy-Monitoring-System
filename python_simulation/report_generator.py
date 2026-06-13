"""
python_simulation/report_generator.py
---------------------------------------
Generates an energy consumption report in two formats:
  1. CSV summary (outputs/energy_summary.csv)
  2. PDF report  (reports/energy_report.pdf)

Uses fpdf2 for PDF generation – no external dependencies on LaTeX.
"""

import csv
import json
import math
import os
import random
from datetime import datetime, timedelta

# ── Paths ─────────────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR     = os.path.join(PROJECT_ROOT, "data")
OUTPUTS_DIR  = os.path.join(PROJECT_ROOT, "outputs")
REPORTS_DIR  = os.path.join(PROJECT_ROOT, "reports")

os.makedirs(DATA_DIR,    exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)


# ── Sample data generator (used when no real CSV exists) ─────────────────────

def _generate_sample_rows(n: int = 48) -> list:
    """
    Generate `n` simulated hourly readings over the past 2 days.
    Returns a list of dicts matching the CSV schema.
    """
    rows     = []
    now      = datetime.now()
    energy   = 0.0
    tariff   = 8.0  # INR. /kWh
    appliances = [
        "LED Lights", "Ceiling Fan", "Smart TV",
        "Refrigerator", "Air Conditioner", "Washing Machine",
    ]

    for i in range(n):
        ts        = now - timedelta(hours=(n - i))
        hour      = ts.hour
        # Consumption pattern: higher during morning (7-9) and evening (18-22)
        base_w    = 80 + 300 * (1 if 7 <= hour <= 9 or 18 <= hour <= 22 else 0)
        power_w   = base_w + random.gauss(0, 30)
        power_w   = max(40, power_w)
        voltage_v = random.gauss(230, 2)
        current_a = power_w / (voltage_v * 0.9)
        delta_kwh = power_w / 1000.0          # 1-hour interval
        energy   += delta_kwh
        cost      = energy * tariff
        alert     = 1 if power_w >= 2000 else 0
        appliance = random.choice(appliances)

        rows.append({
            "Timestamp":  ts.strftime("%Y-%m-%d %H:%M:%S"),
            "Voltage_V":  round(voltage_v, 2),
            "Current_A":  round(current_a, 3),
            "Power_W":    round(power_w, 2),
            "Energy_kWh": round(energy, 6),
            "Cost_INR":   round(cost, 4),
            "Appliance":  appliance,
            "Alert":      alert,
        })

    return rows


# ── CSV summary writer ────────────────────────────────────────────────────────

def _write_csv_summary(rows: list) -> str:
    out = os.path.join(OUTPUTS_DIR, "energy_summary.csv")
    fields = ["Timestamp", "Voltage_V", "Current_A", "Power_W",
              "Energy_kWh", "Cost_INR", "Appliance", "Alert"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return out


# ── PDF report writer ─────────────────────────────────────────────────────────

def _write_pdf_report(rows: list) -> str:
    try:
        from fpdf import FPDF
    except ImportError:
        print("[WARN] fpdf2 not installed. Skipping PDF generation.")
        print("       Run: pip install fpdf2 --break-system-packages")
        return ""

    class PDF(FPDF):
        def header(self):
            self.set_font("Helvetica", "B", 14)
            self.set_fill_color(20, 30, 60)
            self.set_text_color(255, 255, 255)
            self.cell(0, 12, "Smart Home Energy Monitoring System", ln=True,
                      align="C", fill=True)
            self.set_text_color(0, 0, 0)
            self.set_font("Helvetica", "", 9)
            self.cell(0, 6,
                      f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                      ln=True, align="C")
            self.ln(4)

        def footer(self):
            self.set_y(-12)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8,
                      f"Page {self.page_no()}  |  IoT Course Project  |  Energy Monitoring",
                      align="C")

    pdf = PDF(orientation="L", format="A4")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    # ── Summary statistics ────────────────────────────────────────────────────
    total_energy = rows[-1]["Energy_kWh"] if rows else 0
    total_cost   = rows[-1]["Cost_INR"]   if rows else 0
    max_power    = max(r["Power_W"] for r in rows) if rows else 0
    avg_power    = sum(r["Power_W"] for r in rows) / len(rows) if rows else 0
    alert_count  = sum(r["Alert"] for r in rows)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(230, 240, 255)
    pdf.cell(0, 8, "Summary Statistics", ln=True, fill=True)
    pdf.ln(2)

    stats = [
        ("Total Energy Consumed", f"{total_energy:.4f} kWh"),
        ("Total Estimated Cost",  f"Rs. {total_cost:.2f}"),
        ("Peak Power Recorded",   f"{max_power:.2f} W"),
        ("Average Power",         f"{avg_power:.2f} W"),
        ("High-Consumption Alerts",f"{alert_count}"),
        ("Readings Collected",    str(len(rows))),
    ]

    pdf.set_font("Helvetica", "", 10)
    for label, value in stats:
        pdf.set_fill_color(245, 248, 255)
        pdf.cell(80, 7, label + ":", fill=True)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(60, 7, value, ln=True)
        pdf.set_font("Helvetica", "", 10)

    pdf.ln(6)

    # ── Detailed readings table ───────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(20, 30, 60)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "Detailed Readings", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)

    # Table header
    col_widths = [44, 24, 24, 24, 30, 26, 48, 18]
    headers    = ["Timestamp", "Voltage(V)", "Current(A)", "Power(W)",
                  "Energy(kWh)", "Cost(INR. )", "Appliance", "Alert"]

    pdf.set_font("Helvetica", "B", 8)
    pdf.set_fill_color(70, 100, 180)
    pdf.set_text_color(255, 255, 255)
    for h, w in zip(headers, col_widths):
        pdf.cell(w, 7, h, border=1, fill=True, align="C")
    pdf.ln()
    pdf.set_text_color(0, 0, 0)

    pdf.set_font("Helvetica", "", 7.5)
    for i, row in enumerate(rows):
        fill = i % 2 == 0
        pdf.set_fill_color(245, 248, 255) if fill else pdf.set_fill_color(255, 255, 255)
        alert_str = "YES - WARNING!" if row["Alert"] else "No"
        if row["Alert"]:
            pdf.set_text_color(200, 30, 30)
        values = [
            row["Timestamp"],
            str(row["Voltage_V"]),
            str(row["Current_A"]),
            str(row["Power_W"]),
            f"{row['Energy_kWh']:.6f}",
            f"{row['Cost_INR']:.4f}",
            row["Appliance"],
            alert_str,
        ]
        for val, w in zip(values, col_widths):
            pdf.cell(w, 6, val, border=1, fill=fill, align="C")
        pdf.ln()
        pdf.set_text_color(0, 0, 0)

    # ── Cost breakdown ────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(20, 30, 60)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "Estimated Monthly Cost Projection", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    duration_h    = len(rows)          # assume 1 row = 1 hour
    daily_kwh     = total_energy * (24 / max(duration_h, 1))
    monthly_kwh   = daily_kwh * 30
    monthly_cost  = monthly_kwh * 8.0  # INR. 8/kWh

    pdf.set_font("Helvetica", "", 10)
    projections = [
        ("Avg Hourly Consumption",  f"{total_energy / max(duration_h,1):.4f} kWh"),
        ("Projected Daily",         f"{daily_kwh:.4f} kWh  ->  INR. {daily_kwh*8:.2f}"),
        ("Projected Monthly",       f"{monthly_kwh:.2f} kWh  ->  INR. {monthly_cost:.2f}"),
        ("Projected Yearly",        f"{monthly_kwh*12:.2f} kWh  ->  INR. {monthly_cost*12:.2f}"),
    ]
    for label, value in projections:
        pdf.set_fill_color(245, 248, 255)
        pdf.cell(90, 8, label + ":", fill=True)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(80, 8, value, ln=True)
        pdf.set_font("Helvetica", "", 10)

    out = os.path.join(REPORTS_DIR, "energy_report.pdf")
    pdf.output(out)
    return out


# ── Public API ────────────────────────────────────────────────────────────────

def generate_report(csv_path: str = None, sample_only: bool = False):
    """
    Generate energy report.

    Parameters
    ----------
    csv_path : str | None
        Path to the simulation CSV log. If None or sample_only=True,
        synthetic data is used.
    sample_only : bool
        If True, ignore csv_path and generate from synthetic data.
    """
    if sample_only or csv_path is None or not os.path.exists(csv_path):
        print("[INFO] Using sample / synthetic data for report.")
        rows = _generate_sample_rows(48)
    else:
        rows = []
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                r["Voltage_V"]  = float(r["Voltage_V"])
                r["Current_A"]  = float(r["Current_A"])
                r["Power_W"]    = float(r["Power_W"])
                r["Energy_kWh"] = float(r["Energy_kWh"])
                r["Cost_INR"]   = float(r["Cost_INR"])
                r["Alert"]      = int(r["Alert"])
                rows.append(r)

    if not rows:
        print("[WARN] No data rows found. Aborting report generation.")
        return

    csv_out = _write_csv_summary(rows)
    pdf_out = _write_pdf_report(rows)

    print(f"[REPORT] CSV summary : {csv_out}")
    if pdf_out:
        print(f"[REPORT] PDF report  : {pdf_out}")