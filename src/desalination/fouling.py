"""Membrane fouling decline and cleaning recovery over time.

Between cleanings the fouling factor decays from its cycle-start value
toward a floor:

    FF(t) = FF_floor + (FF_start - FF_floor) * exp(-t / tau)

Cleaning restores most, but not all, of the lost permeability: each
cycle starts at ``cleaning_recovery`` times the previous cycle start,
which models irreversible fouling / membrane ageing.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class FoulingProfile:
    initial_factor: float = 0.95
    floor_factor: float = 0.55
    time_constant_days: float = 60.0
    cleaning_interval_days: float = 45.0
    cleaning_recovery: float = 0.97   # fraction of cycle-start FF restored

    def __post_init__(self) -> None:
        if not 0.0 < self.floor_factor < self.initial_factor <= 1.0:
            raise ValueError("need 0 < floor_factor < initial_factor <= 1")
        if self.time_constant_days <= 0 or self.cleaning_interval_days <= 0:
            raise ValueError("time constant and cleaning interval must be > 0")
        if not 0.0 < self.cleaning_recovery <= 1.0:
            raise ValueError("cleaning_recovery must be in (0, 1]")


def fouling_factor_at(profile: FoulingProfile, day: float) -> float:
    """Fouling factor on a given day, including past cleanings."""
    if day < 0:
        raise ValueError("day must be non-negative")
    cycle = int(day // profile.cleaning_interval_days)
    day_in_cycle = day - cycle * profile.cleaning_interval_days
    cycle_start = profile.initial_factor * profile.cleaning_recovery ** cycle
    floor = min(profile.floor_factor, cycle_start)
    return floor + (cycle_start - floor) * math.exp(
        -day_in_cycle / profile.time_constant_days)


def fouling_series(profile: FoulingProfile, days: int,
                   step_days: float = 1.0) -> list[tuple[float, float]]:
    """(day, fouling factor) samples from day 0 to ``days`` inclusive."""
    if days < 0 or step_days <= 0:
        raise ValueError("days must be >= 0 and step_days > 0")
    points: list[tuple[float, float]] = []
    day = 0.0
    while day <= days + 1e-9:
        points.append((round(day, 6), fouling_factor_at(profile, day)))
        day += step_days
    return points


def cleaning_days(profile: FoulingProfile, horizon_days: float) -> list[float]:
    days = []
    day = profile.cleaning_interval_days
    while day <= horizon_days:
        days.append(day)
        day += profile.cleaning_interval_days
    return days
