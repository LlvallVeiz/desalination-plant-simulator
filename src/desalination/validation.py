"""Sanity checks against ranges reported in the RO literature.

These are deliberately coarse plausibility bands (see docs/RESEARCH.md),
not a substitute for pilot data: modern seawater RO with isobaric energy
recovery runs at roughly 2.5-4 kWh/m3, single-pass permeate is normally
below the commonly used
500 mg/L palatability guideline, and seawater feed pressure
sits in the 50-70 bar range for typical recovery.
"""
from __future__ import annotations

from dataclasses import dataclass

from .config import PlantConfig
from .plant import PlantResult

TDS_PALATABILITY_GUIDELINE_MG_L = 500.0


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str


def validate_result(config: PlantConfig, result: PlantResult) -> list[Check]:
    checks: list[Check] = []
    is_seawater = config.feed_tds_mg_l >= 20_000
    if is_seawater and config.use_energy_recovery:
        checks.append(Check(
            "SWRO SEC in literature band 2.5-4.0 kWh/m3",
            2.5 <= result.sec_kwh_m3 <= 4.0,
            f"SEC = {result.sec_kwh_m3:.2f} kWh/m3"))
        checks.append(Check(
            "SWRO feed pressure in 50-70 bar band",
            50.0 <= result.feed_pressure_bar <= 70.0,
            f"feed pressure = {result.feed_pressure_bar:.1f} bar"))
    if not is_seawater:
        checks.append(Check(
            "Brackish SEC below 1.5 kWh/m3",
            result.sec_kwh_m3 < 1.5,
            f"SEC = {result.sec_kwh_m3:.2f} kWh/m3"))
    checks.append(Check(
        "Permeate TDS below 500 mg/L palatability guideline",
        result.permeate_tds_mg_l < TDS_PALATABILITY_GUIDELINE_MG_L,
        f"permeate TDS = {result.permeate_tds_mg_l:.0f} mg/L"))
    checks.append(Check(
        "Salt rejection above 98%",
        result.salt_rejection_percent > 98.0,
        f"rejection = {result.salt_rejection_percent:.2f}%"))
    checks.append(Check(
        "Water balance closes",
        abs(result.water_balance_error_m3_h) < 1e-9,
        f"error = {result.water_balance_error_m3_h:.2e} m3/h"))
    checks.append(Check(
        "Salt balance closes",
        abs(result.salt_balance_error_kg_h) < 1e-6,
        f"error = {result.salt_balance_error_kg_h:.2e} kg/h"))
    checks.append(Check(
        "Within membrane pressure limit",
        not result.exceeds_pressure_limit,
        f"{result.feed_pressure_bar:.1f} bar vs "
        f"{config.membrane.max_pressure_bar:.0f} bar limit"))
    checks.append(Check(
        "Energy recovery saves energy",
        result.sec_kwh_m3 < result.sec_without_erd_kwh_m3,
        f"{result.sec_kwh_m3:.2f} vs {result.sec_without_erd_kwh_m3:.2f} "
        f"kWh/m3 ({result.erd_saving_percent:.0f}% saving)"))
    return checks


def all_passed(checks: list[Check]) -> bool:
    return all(check.passed for check in checks)
