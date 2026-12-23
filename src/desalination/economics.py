"""Simple operating-cost (OPEX) estimate per cubic metre of permeate.

Covers electricity, membrane replacement amortized over membrane life,
chemicals, and a fixed maintenance allowance.  Capital cost, intake /
outfall works and financing are intentionally out of scope.
"""
from __future__ import annotations

from dataclasses import dataclass

from .config import PlantConfig
from .plant import PlantResult


@dataclass(frozen=True)
class CostAssumptions:
    electricity_price_usd_kwh: float = 0.12
    element_cost_usd: float = 700.0
    membrane_life_years: float = 5.0
    chemicals_usd_m3: float = 0.04
    maintenance_usd_m3: float = 0.05

    def __post_init__(self) -> None:
        if min(self.electricity_price_usd_kwh, self.element_cost_usd,
               self.chemicals_usd_m3, self.maintenance_usd_m3) < 0:
            raise ValueError("cost inputs must be non-negative")
        if self.membrane_life_years <= 0:
            raise ValueError("membrane_life_years must be positive")


@dataclass(frozen=True)
class OpexBreakdown:
    energy_usd_m3: float
    membrane_usd_m3: float
    chemicals_usd_m3: float
    maintenance_usd_m3: float
    total_usd_m3: float
    annual_permeate_m3: float
    annual_energy_kwh: float
    annual_cost_usd: float


def operating_cost(config: PlantConfig, result: PlantResult,
                   costs: CostAssumptions | None = None) -> OpexBreakdown:
    costs = costs or CostAssumptions()
    annual_permeate = (result.permeate_flow_m3_h * 8760.0
                       * config.availability)
    energy = result.sec_kwh_m3 * costs.electricity_price_usd_kwh
    membrane = (result.elements * costs.element_cost_usd
                / (costs.membrane_life_years * annual_permeate))
    total = energy + membrane + costs.chemicals_usd_m3 + costs.maintenance_usd_m3
    return OpexBreakdown(
        energy_usd_m3=energy,
        membrane_usd_m3=membrane,
        chemicals_usd_m3=costs.chemicals_usd_m3,
        maintenance_usd_m3=costs.maintenance_usd_m3,
        total_usd_m3=total,
        annual_permeate_m3=annual_permeate,
        annual_energy_kwh=result.sec_kwh_m3 * annual_permeate,
        annual_cost_usd=total * annual_permeate,
    )
