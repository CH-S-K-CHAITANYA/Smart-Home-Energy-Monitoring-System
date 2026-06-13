"""Quick script to analyze real-world data statistics"""
import csv
from pathlib import Path

data_dir = Path('data')
all_powers = []
all_voltages = []
all_currents = []

for csv_file in sorted(data_dir.glob('*.csv')):
    powers = []
    voltages = []
    currents = []
    
    with open(csv_file) as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                power = float(row['Power_W'])
                voltage = float(row['Voltage_V'])
                current = float(row['Current_A'])
                
                powers.append(power)
                voltages.append(voltage)
                currents.append(current)
                
                all_powers.append(power)
                all_voltages.append(voltage)
                all_currents.append(current)
            except:
                pass
    
    if powers:
        print(f'\n{csv_file.name}:')
        print(f'  Samples: {len(powers)}')
        print(f'  Power_W:   min={min(powers):7.2f}, avg={sum(powers)/len(powers):7.2f}, max={max(powers):7.2f}')
        print(f'  Voltage_V: min={min(voltages):7.2f}, avg={sum(voltages)/len(voltages):7.2f}, max={max(voltages):7.2f}')
        print(f'  Current_A: min={min(currents):7.3f}, avg={sum(currents)/len(currents):7.3f}, max={max(currents):7.3f}')

if all_powers:
    print(f'\n\nOVERALL STATS (all files combined):')
    print(f'  Total Samples: {len(all_powers)}')
    print(f'  Power_W:   min={min(all_powers):7.2f}, avg={sum(all_powers)/len(all_powers):7.2f}, max={max(all_powers):7.2f}')
    print(f'  Voltage_V: min={min(all_voltages):7.2f}, avg={sum(all_voltages)/len(all_voltages):7.2f}, max={max(all_voltages):7.2f}')
    print(f'  Current_A: min={min(all_currents):7.3f}, avg={sum(all_currents)/len(all_currents):7.3f}, max={max(all_currents):7.3f}')
