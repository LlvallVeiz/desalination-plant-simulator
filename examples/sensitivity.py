"""One-parameter sweeps: recovery, temperature, fouling."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from desalination import scenarios

if __name__ == "__main__":
    print("Recovery sweep (seawater baseline otherwise)")
    for recovery, r in scenarios.sweep_recovery():
        print(f"  Y={recovery * 100:4.1f}%  Pf={r.feed_pressure_bar:5.1f} bar"
              f"  SEC={r.sec_kwh_m3:.3f} kWh/m3"
              f"  permeate={r.permeate_tds_mg_l:5.0f} mg/L")
    print("\nTemperature sweep")
    for temp, r in scenarios.sweep_temperature():
        print(f"  T={temp:4.0f} C  Pf={r.feed_pressure_bar:5.1f} bar"
              f"  SEC={r.sec_kwh_m3:.3f} kWh/m3"
              f"  permeate={r.permeate_tds_mg_l:5.0f} mg/L")
    print("\nFouling sweep (1.00 = clean)")
    for ff, r in scenarios.sweep_fouling():
        print(f"  FF={ff:.2f}  Pf={r.feed_pressure_bar:5.1f} bar"
              f"  SEC={r.sec_kwh_m3:.3f} kWh/m3")
