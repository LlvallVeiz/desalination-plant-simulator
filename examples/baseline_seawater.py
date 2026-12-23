"""Baseline seawater RO plant: full operating-point printout."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from desalination import PlantConfig, simulate
from desalination.report import format_result
from desalination.validation import validate_result

if __name__ == "__main__":
    config = PlantConfig()
    result = simulate(config)
    print(format_result(config, result))
    print()
    for check in validate_result(config, result):
        print(f"[{'PASS' if check.passed else 'FAIL'}] {check.name}"
              f" - {check.detail}")
