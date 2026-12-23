"""Configuration dataclasses and membrane presets.

All quantities use SI-derived engineering units common in desalination:
flows in m3/h, pressures in bar, concentrations (TDS) in mg/L, membrane
flux in L/(m2*h) ("LMH") and permeability in LMH/bar (water, A) or LMH
(salt, B).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class MembraneSpec:
    """Solution-diffusion membrane properties at 25 degC."""

    name: str
    water_permeability_a_lmh_per_bar: float  # A coefficient
    salt_permeability_b_lmh: float           # B coefficient
    element_area_m2: float = 37.0            # standard 8-inch element
    max_pressure_bar: float = 83.0           # typical SWRO element limit
    max_flux_lmh: float = 35.0

    def __post_init__(self) -> None:
        if self.water_permeability_a_lmh_per_bar <= 0:
            raise ValueError("water permeability A must be positive")
        if self.salt_permeability_b_lmh < 0:
            raise ValueError("salt permeability B must be non-negative")
        if self.element_area_m2 <= 0:
            raise ValueError("element area must be positive")


# Representative (not vendor-specific) thin-film composite membranes.
# Seawater RO elements have low A and very low B; brackish elements trade
# some salt rejection for much higher water permeability.  See
# docs/RESEARCH.md for the literature ranges these sit inside.
SEAWATER_MEMBRANE = MembraneSpec(
    name="seawater-ro (representative)",
    water_permeability_a_lmh_per_bar=0.90,
    salt_permeability_b_lmh=0.055,
    max_pressure_bar=83.0,
)
BRACKISH_MEMBRANE = MembraneSpec(
    name="brackish-ro (representative)",
    water_permeability_a_lmh_per_bar=3.20,
    salt_permeability_b_lmh=0.12,
    max_pressure_bar=41.0,
)
MEMBRANE_PRESETS = {"seawater": SEAWATER_MEMBRANE, "brackish": BRACKISH_MEMBRANE}


@dataclass(frozen=True)
class PlantConfig:
    """One steady-state reverse-osmosis plant operating point."""

    feed_flow_m3_h: float = 100.0
    feed_tds_mg_l: float = 35_000.0        # typical seawater
    temperature_c: float = 25.0
    recovery: float = 0.45                 # permeate / feed
    design_flux_lmh: float = 14.0
    membrane: MembraneSpec = field(default_factory=lambda: SEAWATER_MEMBRANE)
    fouling_factor: float = 0.85           # 1.0 = clean membrane
    concentration_polarization_factor: float = 1.12
    module_pressure_drop_bar: float = 2.0  # feed -> brine, whole array
    use_energy_recovery: bool = True
    px_efficiency: float = 0.96            # isobaric pressure exchanger
    hp_pump_efficiency: float = 0.82
    booster_pump_efficiency: float = 0.80
    auxiliary_sec_kwh_m3: float = 0.35     # intake, pretreatment, post-treatment
    membrane_area_m2: float | None = None   # None -> size from design flux
    elements_per_vessel: int = 7
    availability: float = 0.92

    def __post_init__(self) -> None:
        checks = [
            (self.feed_flow_m3_h > 0, "feed_flow_m3_h must be positive"),
            (100.0 <= self.feed_tds_mg_l <= 60_000.0,
             "feed_tds_mg_l must be between 100 and 60000 mg/L"),
            (0.0 <= self.temperature_c <= 45.0,
             "temperature_c must be between 0 and 45"),
            (0.05 <= self.recovery <= 0.85, "recovery must be between 0.05 and 0.85"),
            (3.0 <= self.design_flux_lmh <= 35.0,
             "design_flux_lmh must be between 3 and 35 LMH"),
            (0.30 <= self.fouling_factor <= 1.0,
             "fouling_factor must be between 0.30 and 1.0"),
            (1.0 <= self.concentration_polarization_factor <= 1.6,
             "concentration polarization factor must be between 1.0 and 1.6"),
            (self.module_pressure_drop_bar >= 0,
             "module_pressure_drop_bar must be non-negative"),
            (0.0 < self.px_efficiency <= 1.0, "px_efficiency must be in (0, 1]"),
            (0.0 < self.hp_pump_efficiency <= 1.0,
             "hp_pump_efficiency must be in (0, 1]"),
            (0.0 < self.booster_pump_efficiency <= 1.0,
             "booster_pump_efficiency must be in (0, 1]"),
            (self.auxiliary_sec_kwh_m3 >= 0, "auxiliary_sec_kwh_m3 must be >= 0"),
            (self.elements_per_vessel >= 1, "elements_per_vessel must be >= 1"),
            (0.0 < self.availability <= 1.0, "availability must be in (0, 1]"),
        ]
        for ok, message in checks:
            if not ok:
                raise ValueError(message)
        if self.membrane_area_m2 is not None and self.membrane_area_m2 <= 0:
            raise ValueError("membrane_area_m2 must be positive")

    @property
    def permeate_flow_m3_h(self) -> float:
        return self.feed_flow_m3_h * self.recovery

    @property
    def brine_flow_m3_h(self) -> float:
        return self.feed_flow_m3_h * (1.0 - self.recovery)

    def sized_membrane_area_m2(self) -> float:
        """Explicit area if given, else area implied by the design flux."""
        if self.membrane_area_m2 is not None:
            return self.membrane_area_m2
        return self.permeate_flow_m3_h * 1000.0 / self.design_flux_lmh

    def with_changes(self, **kwargs) -> "PlantConfig":
        return replace(self, **kwargs)
