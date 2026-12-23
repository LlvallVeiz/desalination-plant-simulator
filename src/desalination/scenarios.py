"""Named operating scenarios and one-parameter sensitivity sweeps."""
from __future__ import annotations

from .config import BRACKISH_MEMBRANE, SEAWATER_MEMBRANE, PlantConfig
from .fouling import FoulingProfile, fouling_series
from .plant import PlantResult, simulate


def baseline() -> PlantConfig:
    """Seawater RO, 35,000 mg/L, 45% recovery, PX energy recovery."""
    return PlantConfig()


def heavy_fouling() -> PlantConfig:
    """Same plant after severe fouling (fouling factor 0.60)."""
    return PlantConfig(fouling_factor=0.60)


def high_recovery() -> PlantConfig:
    """Seawater pushed to 55% recovery."""
    return PlantConfig(recovery=0.55)


def brackish() -> PlantConfig:
    """Brackish feed (3,000 mg/L) at 75% recovery, brackish membrane."""
    return PlantConfig(feed_tds_mg_l=3_000.0, recovery=0.75,
                       design_flux_lmh=20.0, membrane=BRACKISH_MEMBRANE,
                       auxiliary_sec_kwh_m3=0.15)


def warm_feed() -> PlantConfig:
    """Seawater at 32 degC: more permeable, poorer rejection."""
    return PlantConfig(temperature_c=32.0)


def cold_feed() -> PlantConfig:
    """Seawater at 15 degC: stiffer membrane, higher pressure."""
    return PlantConfig(temperature_c=15.0)


def no_energy_recovery() -> PlantConfig:
    """Baseline plant with the pressure exchanger removed."""
    return PlantConfig(use_energy_recovery=False)


SCENARIOS = {
    "baseline": baseline,
    "heavy-fouling": heavy_fouling,
    "high-recovery": high_recovery,
    "brackish": brackish,
    "warm-feed": warm_feed,
    "cold-feed": cold_feed,
    "no-erd": no_energy_recovery,
}

# The five headline scenarios used in the README / preview figure.
HEADLINE_SCENARIOS = ["baseline", "heavy-fouling", "high-recovery",
                      "brackish", "warm-feed"]


def get_scenario(name: str) -> PlantConfig:
    try:
        return SCENARIOS[name]()
    except KeyError:
        raise ValueError(
            f"unknown scenario {name!r}; choose from {sorted(SCENARIOS)}") from None


def run_scenarios(names: list[str] | None = None) -> dict[str, PlantResult]:
    names = names or HEADLINE_SCENARIOS
    return {name: simulate(get_scenario(name)) for name in names}


def sweep_recovery(base: PlantConfig | None = None,
                   recoveries: list[float] | None = None,
                   ) -> list[tuple[float, PlantResult]]:
    base = base or baseline()
    recoveries = recoveries or [0.30 + 0.025 * i for i in range(13)]
    return [(y, simulate(base.with_changes(recovery=y))) for y in recoveries]


def sweep_temperature(base: PlantConfig | None = None,
                      temperatures: list[float] | None = None,
                      ) -> list[tuple[float, PlantResult]]:
    base = base or baseline()
    temperatures = temperatures or [10.0, 15.0, 20.0, 25.0, 30.0, 35.0]
    return [(t, simulate(base.with_changes(temperature_c=t)))
            for t in temperatures]


def sweep_fouling(base: PlantConfig | None = None,
                  factors: list[float] | None = None,
                  ) -> list[tuple[float, PlantResult]]:
    base = base or baseline()
    factors = factors or [1.0, 0.95, 0.90, 0.85, 0.80, 0.70, 0.60, 0.50]
    return [(ff, simulate(base.with_changes(fouling_factor=ff)))
            for ff in factors]


def fouling_timeline(base: PlantConfig | None = None,
                     profile: FoulingProfile | None = None,
                     days: int = 180,
                     ) -> list[tuple[float, float, PlantResult]]:
    """(day, fouling factor, plant result) with periodic cleaning."""
    base = base or baseline()
    profile = profile or FoulingProfile()
    return [(day, ff, simulate(base.with_changes(fouling_factor=ff)))
            for day, ff in fouling_series(profile, days)]
