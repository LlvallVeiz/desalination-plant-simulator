"""Reverse-osmosis desalination plant simulator.

Steady-state educational model: feed-water osmotic pressure,
solution-diffusion membrane transport with fouling, pressure-vessel
array sizing, isobaric (pressure-exchanger) energy recovery, specific
energy consumption, permeate quality, scenarios and operating cost.
"""
from .config import (BRACKISH_MEMBRANE, MEMBRANE_PRESETS, SEAWATER_MEMBRANE,
                     MembraneSpec, PlantConfig)
from .economics import CostAssumptions, OpexBreakdown, operating_cost
from .fouling import FoulingProfile, fouling_factor_at, fouling_series
from .plant import PlantResult, simulate
from .scenarios import get_scenario, run_scenarios
from .validation import validate_result

__version__ = "1.0.0"
__all__ = [
    "BRACKISH_MEMBRANE", "MEMBRANE_PRESETS", "SEAWATER_MEMBRANE",
    "MembraneSpec", "PlantConfig", "CostAssumptions", "OpexBreakdown",
    "operating_cost", "FoulingProfile", "fouling_factor_at",
    "fouling_series", "PlantResult", "simulate", "get_scenario",
    "run_scenarios", "validate_result", "__version__",
]
