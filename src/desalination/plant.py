"""Steady-state plant simulation tying the sub-models together.

Given feed flow, TDS, temperature, recovery and design flux, the model
solves for the feed pressure that delivers the target permeate flow:

    Pf = pi_wall - pi_permeate + Jw / A_eff + dP_module / 2

where pi_wall uses the log-mean feed-side concentration raised by the
concentration-polarization factor.  Permeate TDS follows from the
solution-diffusion salt flux; brine TDS closes the salt balance exactly.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from . import feedwater, hydraulics, membrane
from .config import PlantConfig
from .staging import ArrayLayout, size_array


@dataclass(frozen=True)
class PlantResult:
    feed_flow_m3_h: float
    permeate_flow_m3_h: float
    brine_flow_m3_h: float
    permeate_m3_day: float
    recovery: float
    feed_tds_mg_l: float
    permeate_tds_mg_l: float
    brine_tds_mg_l: float
    salt_rejection_percent: float
    feed_osmotic_pressure_bar: float
    brine_osmotic_pressure_bar: float
    wall_osmotic_pressure_bar: float
    net_driving_pressure_bar: float
    feed_pressure_bar: float
    brine_pressure_bar: float
    flux_lmh: float
    membrane_area_m2: float
    elements: int
    vessels: int
    sec_kwh_m3: float
    sec_without_erd_kwh_m3: float
    erd_saving_percent: float
    total_power_kw: float
    hp_pump_kw: float
    booster_pump_kw: float
    auxiliary_kw: float
    exceeds_pressure_limit: bool
    exceeds_flux_limit: bool
    water_balance_error_m3_h: float
    salt_balance_error_kg_h: float

    def to_dict(self) -> dict:
        return asdict(self)


def simulate(config: PlantConfig) -> PlantResult:
    area = config.sized_membrane_area_m2()
    layout: ArrayLayout = size_array(area, config.membrane.element_area_m2,
                                     config.elements_per_vessel)
    permeate = config.permeate_flow_m3_h
    brine = config.brine_flow_m3_h
    flux = permeate * 1000.0 / area

    a_eff = membrane.effective_a(config.membrane, config.temperature_c,
                                 config.fouling_factor)
    b_eff = membrane.effective_b(config.membrane, config.temperature_c)
    ndp = membrane.net_driving_pressure_bar(flux, a_eff)

    avg_tds = feedwater.average_feed_side_tds(config.feed_tds_mg_l,
                                              config.recovery)
    wall_tds = avg_tds * config.concentration_polarization_factor

    # Permeate TDS and brine TDS are coupled through the salt balance;
    # two fixed-point passes are far more than enough at these rejections.
    permeate_tds = membrane.permeate_tds_mg_l(b_eff, wall_tds, flux)
    for _ in range(3):
        brine_tds = feedwater.concentrate_tds(
            config.feed_tds_mg_l, permeate_tds, config.recovery)
        permeate_tds = membrane.permeate_tds_mg_l(b_eff, wall_tds, flux)
    brine_tds = feedwater.concentrate_tds(
        config.feed_tds_mg_l, permeate_tds, config.recovery)

    wall_pi = feedwater.osmotic_pressure_bar(wall_tds, config.temperature_c)
    permeate_pi = feedwater.osmotic_pressure_bar(permeate_tds,
                                                 config.temperature_c)
    feed_pressure = (wall_pi - permeate_pi + ndp
                     + config.module_pressure_drop_bar / 2.0)
    brine_pressure = max(feed_pressure - config.module_pressure_drop_bar, 0.0)

    energy = hydraulics.energy_breakdown(
        config.feed_flow_m3_h, config.recovery, feed_pressure,
        config.module_pressure_drop_bar, config.use_energy_recovery,
        config.px_efficiency, config.hp_pump_efficiency,
        config.booster_pump_efficiency, config.auxiliary_sec_kwh_m3)
    energy_no_erd = hydraulics.energy_breakdown(
        config.feed_flow_m3_h, config.recovery, feed_pressure,
        config.module_pressure_drop_bar, False,
        config.px_efficiency, config.hp_pump_efficiency,
        config.booster_pump_efficiency, config.auxiliary_sec_kwh_m3)
    erd_saving = (100.0 * (energy_no_erd.sec_kwh_m3 - energy.sec_kwh_m3)
                  / energy_no_erd.sec_kwh_m3)

    salt_in = config.feed_flow_m3_h * config.feed_tds_mg_l / 1000.0      # kg/h
    salt_out = (permeate * permeate_tds + brine * brine_tds) / 1000.0    # kg/h

    return PlantResult(
        feed_flow_m3_h=config.feed_flow_m3_h,
        permeate_flow_m3_h=permeate,
        brine_flow_m3_h=brine,
        permeate_m3_day=permeate * 24.0,
        recovery=config.recovery,
        feed_tds_mg_l=config.feed_tds_mg_l,
        permeate_tds_mg_l=permeate_tds,
        brine_tds_mg_l=brine_tds,
        salt_rejection_percent=100.0 * membrane.salt_rejection(
            config.feed_tds_mg_l, permeate_tds),
        feed_osmotic_pressure_bar=feedwater.osmotic_pressure_bar(
            config.feed_tds_mg_l, config.temperature_c),
        brine_osmotic_pressure_bar=feedwater.osmotic_pressure_bar(
            brine_tds, config.temperature_c),
        wall_osmotic_pressure_bar=wall_pi,
        net_driving_pressure_bar=ndp,
        feed_pressure_bar=feed_pressure,
        brine_pressure_bar=brine_pressure,
        flux_lmh=flux,
        membrane_area_m2=area,
        elements=layout.elements,
        vessels=layout.vessels,
        sec_kwh_m3=energy.sec_kwh_m3,
        sec_without_erd_kwh_m3=energy_no_erd.sec_kwh_m3,
        erd_saving_percent=erd_saving,
        total_power_kw=energy.total_kw,
        hp_pump_kw=energy.hp_pump_kw,
        booster_pump_kw=energy.booster_pump_kw,
        auxiliary_kw=energy.auxiliary_kw,
        exceeds_pressure_limit=feed_pressure > config.membrane.max_pressure_bar,
        exceeds_flux_limit=flux > config.membrane.max_flux_lmh,
        water_balance_error_m3_h=config.feed_flow_m3_h - permeate - brine,
        salt_balance_error_kg_h=salt_in - salt_out,
    )
