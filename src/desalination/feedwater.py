"""Feed-water chemistry: classification and osmotic pressure.

Osmotic pressure uses the van't Hoff relation for a sodium-chloride
equivalent solution

    pi = phi * i * C * R * T

with C the molar concentration of NaCl equivalent, i = 2 ions, and an
osmotic coefficient phi < 1 that folds in non-ideality.  Calibrated this
way, 35,000 mg/L seawater at 25 degC gives pi ~= 27 bar, matching the
textbook value used across the RO literature (see docs/RESEARCH.md).
"""
from __future__ import annotations

GAS_CONSTANT_L_BAR_PER_MOL_K = 0.08314
NACL_MOLAR_MASS_G_PER_MOL = 58.44
VAN_T_HOFF_FACTOR = 2.0        # Na+ and Cl-
OSMOTIC_COEFFICIENT = 0.91     # non-ideality of seawater-strength brine


def osmotic_pressure_bar(tds_mg_l: float, temperature_c: float = 25.0) -> float:
    """Osmotic pressure (bar) of a solution with the given TDS."""
    if tds_mg_l < 0:
        raise ValueError("tds_mg_l must be non-negative")
    molar_conc = (tds_mg_l / 1000.0) / NACL_MOLAR_MASS_G_PER_MOL  # mol/L
    kelvin = temperature_c + 273.15
    return (OSMOTIC_COEFFICIENT * VAN_T_HOFF_FACTOR * molar_conc
            * GAS_CONSTANT_L_BAR_PER_MOL_K * kelvin)


def classify_water(tds_mg_l: float) -> str:
    """Common TDS classification bands."""
    if tds_mg_l < 0:
        raise ValueError("tds_mg_l must be non-negative")
    if tds_mg_l < 500:
        return "fresh / drinking-water range"
    if tds_mg_l < 1_000:
        return "fresh"
    if tds_mg_l < 10_000:
        return "brackish"
    if tds_mg_l < 35_000:
        return "saline"
    return "seawater / brine"


def average_feed_side_tds(feed_tds_mg_l: float, recovery: float) -> float:
    """Log-mean feed-side concentration along a plug-flow array.

    As permeate is withdrawn the remaining feed concentrates; for a
    differential element the average concentration factor over the array
    is ln(1/(1-Y)) / Y (salt passage neglected in this factor).
    """
    if not 0.0 < recovery < 1.0:
        raise ValueError("recovery must be in (0, 1)")
    import math
    return feed_tds_mg_l * math.log(1.0 / (1.0 - recovery)) / recovery


def concentrate_tds(feed_tds_mg_l: float, permeate_tds_mg_l: float,
                    recovery: float) -> float:
    """Brine TDS from an exact overall salt balance."""
    if not 0.0 < recovery < 1.0:
        raise ValueError("recovery must be in (0, 1)")
    return (feed_tds_mg_l - recovery * permeate_tds_mg_l) / (1.0 - recovery)
