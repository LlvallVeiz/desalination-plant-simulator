"""Solution-diffusion membrane transport.

    Jw = A * (dP - dPi)        water flux, LMH
    Js = B * (Cm - Cp)         salt flux, mg/(m2*h)
    Cp = Js / Jw               permeate concentration, mg/L

A and B are temperature corrected; fouling scales A down through the
fouling factor.  Concentration polarization raises the wall
concentration Cm above the bulk average by a film factor beta.
"""
from __future__ import annotations

from .config import MembraneSpec

# Per-degree temperature sensitivities (fractional, exponential form).
# Salt permeability rises faster with temperature than water permeability,
# which is why warm feed gives more permeate but poorer rejection.
_A_TEMP_COEFF = 0.023
_B_TEMP_COEFF = 0.030


def temperature_correction_a(temperature_c: float) -> float:
    import math
    return math.exp(_A_TEMP_COEFF * (temperature_c - 25.0))


def temperature_correction_b(temperature_c: float) -> float:
    import math
    return math.exp(_B_TEMP_COEFF * (temperature_c - 25.0))


def effective_a(membrane: MembraneSpec, temperature_c: float,
                fouling_factor: float) -> float:
    """Water permeability after temperature and fouling corrections."""
    return (membrane.water_permeability_a_lmh_per_bar
            * temperature_correction_a(temperature_c) * fouling_factor)


def effective_b(membrane: MembraneSpec, temperature_c: float) -> float:
    return (membrane.salt_permeability_b_lmh
            * temperature_correction_b(temperature_c))


def water_flux_lmh(a_lmh_per_bar: float, net_driving_pressure_bar: float) -> float:
    return a_lmh_per_bar * net_driving_pressure_bar


def net_driving_pressure_bar(flux_lmh: float, a_lmh_per_bar: float) -> float:
    if a_lmh_per_bar <= 0:
        raise ValueError("permeability A must be positive")
    return flux_lmh / a_lmh_per_bar


def permeate_tds_mg_l(b_lmh: float, wall_tds_mg_l: float,
                      flux_lmh: float) -> float:
    """Cp from Js = B*(Cm - Cp) and Cp = Js/Jw, solved exactly."""
    if flux_lmh <= 0:
        raise ValueError("flux must be positive")
    return b_lmh * wall_tds_mg_l / (flux_lmh + b_lmh)


def salt_rejection(feed_tds_mg_l: float, permeate_tds_mg_l: float) -> float:
    if feed_tds_mg_l <= 0:
        raise ValueError("feed TDS must be positive")
    return 1.0 - permeate_tds_mg_l / feed_tds_mg_l
