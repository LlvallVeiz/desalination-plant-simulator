"""High-pressure pumping and isobaric energy recovery (pressure exchanger).

With a pressure exchanger (PX), the pressurized brine transfers its
pressure to an equal flow of incoming feed.  The high-pressure pump then
only pressurizes roughly the permeate flow, and a small booster pump
makes up PX inefficiency and module pressure drop on the brine-sized
stream.  Without energy recovery the HP pump pressurizes the full feed
and the brine pressure energy is throttled away.

SEC (specific energy consumption) is reported in kWh per m3 of permeate.
"""
from __future__ import annotations

from dataclasses import dataclass

BAR_TO_PA = 100_000.0
JOULES_PER_KWH = 3.6e6


def pump_power_kw(flow_m3_h: float, pressure_rise_bar: float,
                  efficiency: float) -> float:
    if flow_m3_h < 0 or pressure_rise_bar < 0:
        raise ValueError("flow and pressure rise must be non-negative")
    if not 0.0 < efficiency <= 1.0:
        raise ValueError("efficiency must be in (0, 1]")
    flow_m3_s = flow_m3_h / 3600.0
    return flow_m3_s * pressure_rise_bar * BAR_TO_PA / efficiency / 1000.0


@dataclass(frozen=True)
class EnergyBreakdown:
    hp_pump_kw: float
    booster_pump_kw: float
    auxiliary_kw: float
    total_kw: float
    sec_kwh_m3: float
    hp_sec_kwh_m3: float
    booster_sec_kwh_m3: float
    auxiliary_sec_kwh_m3: float


def energy_breakdown(feed_flow_m3_h: float, recovery: float,
                     feed_pressure_bar: float, module_pressure_drop_bar: float,
                     use_energy_recovery: bool, px_efficiency: float,
                     hp_pump_efficiency: float, booster_pump_efficiency: float,
                     auxiliary_sec_kwh_m3: float) -> EnergyBreakdown:
    permeate = feed_flow_m3_h * recovery
    brine = feed_flow_m3_h - permeate
    if use_energy_recovery:
        hp_kw = pump_power_kw(permeate, feed_pressure_bar, hp_pump_efficiency)
        brine_pressure = max(feed_pressure_bar - module_pressure_drop_bar, 0.0)
        px_outlet_pressure = px_efficiency * brine_pressure
        booster_rise = max(feed_pressure_bar - px_outlet_pressure, 0.0)
        booster_kw = pump_power_kw(brine, booster_rise, booster_pump_efficiency)
    else:
        hp_kw = pump_power_kw(feed_flow_m3_h, feed_pressure_bar,
                              hp_pump_efficiency)
        booster_kw = 0.0
    auxiliary_kw = auxiliary_sec_kwh_m3 * permeate
    total_kw = hp_kw + booster_kw + auxiliary_kw
    return EnergyBreakdown(
        hp_pump_kw=hp_kw,
        booster_pump_kw=booster_kw,
        auxiliary_kw=auxiliary_kw,
        total_kw=total_kw,
        sec_kwh_m3=total_kw / permeate,
        hp_sec_kwh_m3=hp_kw / permeate,
        booster_sec_kwh_m3=booster_kw / permeate,
        auxiliary_sec_kwh_m3=auxiliary_sec_kwh_m3,
    )
