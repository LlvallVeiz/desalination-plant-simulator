"""Compare all named scenarios side by side."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from desalination import scenarios
from desalination.report import scenario_table

if __name__ == "__main__":
    print(scenario_table(scenarios.run_scenarios(
        sorted(scenarios.SCENARIOS))))
