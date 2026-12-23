"""Why brackish RO is so much cheaper than seawater RO."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from desalination import scenarios, simulate
from desalination.report import format_result

if __name__ == "__main__":
    for name in ("brackish", "baseline"):
        config = scenarios.get_scenario(name)
        print(f"=== {name} ===")
        print(format_result(config, simulate(config)))
        print()
