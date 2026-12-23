"""180 days of fouling decline with cleaning every 45 days."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from desalination import scenarios

if __name__ == "__main__":
    print(f"{'day':>5} {'fouling':>8} {'Pf bar':>7} {'SEC':>6}")
    for day, ff, result in scenarios.fouling_timeline(days=180):
        if day % 15 == 0 or day in (44.0, 89.0, 134.0):
            print(f"{day:5.0f} {ff:8.3f} "
                  f"{result.feed_pressure_bar:7.1f} "
                  f"{result.sec_kwh_m3:6.3f}")
