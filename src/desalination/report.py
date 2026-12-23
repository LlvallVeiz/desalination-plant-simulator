"""Human-readable text tables and a Markdown engineering report."""
from __future__ import annotations

from .config import PlantConfig
from .economics import OpexBreakdown, operating_cost
from .plant import PlantResult
from .validation import Check, validate_result


def format_result(config: PlantConfig, result: PlantResult,
                  opex: OpexBreakdown | None = None) -> str:
    opex = opex or operating_cost(config, result)
    lines = [
        f"Feed            {result.feed_flow_m3_h:8.1f} m3/h at "
        f"{result.feed_tds_mg_l:,.0f} mg/L, {config.temperature_c:.0f} C",
        f"Permeate        {result.permeate_flow_m3_h:8.1f} m3/h "
        f"({result.permeate_m3_day:,.0f} m3/day), "
        f"TDS {result.permeate_tds_mg_l:.0f} mg/L",
        f"Brine           {result.brine_flow_m3_h:8.1f} m3/h, "
        f"TDS {result.brine_tds_mg_l:,.0f} mg/L",
        f"Recovery        {result.recovery * 100:8.1f} %",
        f"Salt rejection  {result.salt_rejection_percent:8.2f} %",
        f"Feed pressure   {result.feed_pressure_bar:8.1f} bar "
        f"(osmotic wall {result.wall_osmotic_pressure_bar:.1f} + "
        f"NDP {result.net_driving_pressure_bar:.1f})",
        f"Flux            {result.flux_lmh:8.1f} LMH over "
        f"{result.membrane_area_m2:,.0f} m2 "
        f"({result.elements} elements, {result.vessels} vessels)",
        f"Power           {result.total_power_kw:8.1f} kW "
        f"(HP {result.hp_pump_kw:.1f} + booster {result.booster_pump_kw:.1f} "
        f"+ aux {result.auxiliary_kw:.1f})",
        f"SEC             {result.sec_kwh_m3:8.2f} kWh/m3 "
        f"(without ERD {result.sec_without_erd_kwh_m3:.2f}, "
        f"saving {result.erd_saving_percent:.0f}%)",
        f"OPEX            {opex.total_usd_m3:8.3f} USD/m3 "
        f"(energy {opex.energy_usd_m3:.3f}, membrane "
        f"{opex.membrane_usd_m3:.3f}, chemicals {opex.chemicals_usd_m3:.3f}, "
        f"maintenance {opex.maintenance_usd_m3:.3f})",
    ]
    return "\n".join(lines)


def scenario_table(results: dict[str, PlantResult]) -> str:
    header = (f"{'scenario':<16} {'rec%':>5} {'Pf bar':>7} {'SEC':>6} "
              f"{'perm TDS':>9} {'brine TDS':>10} {'kW':>7}")
    rows = [header, "-" * len(header)]
    for name, r in results.items():
        rows.append(
            f"{name:<16} {r.recovery * 100:5.0f} {r.feed_pressure_bar:7.1f} "
            f"{r.sec_kwh_m3:6.2f} {r.permeate_tds_mg_l:9.0f} "
            f"{r.brine_tds_mg_l:10,.0f} {r.total_power_kw:7.1f}")
    return "\n".join(rows)


def markdown_report(config: PlantConfig, result: PlantResult,
                    scenario_results: dict[str, PlantResult] | None = None,
                    checks: list[Check] | None = None) -> str:
    opex = operating_cost(config, result)
    checks = checks if checks is not None else validate_result(config, result)
    out = [
        "# Reverse-Osmosis Desalination Plant Report",
        "",
        "Educational steady-state model (solution-diffusion membrane, "
        "isobaric energy recovery). Not a substitute for vendor projection "
        "software or pilot testing.",
        "",
        "## Operating point",
        "",
        "```text",
        format_result(config, result, opex),
        "```",
        "",
        "## Validation against literature bands",
        "",
    ]
    for check in checks:
        mark = "PASS" if check.passed else "FAIL"
        out.append(f"- [{mark}] {check.name} - {check.detail}")
    if scenario_results:
        out += ["", "## Scenario comparison", "",
                "| Scenario | Recovery | Feed pressure (bar) | SEC (kWh/m3) "
                "| Permeate TDS (mg/L) | Brine TDS (mg/L) |",
                "|---|---:|---:|---:|---:|---:|"]
        for name, r in scenario_results.items():
            out.append(
                f"| {name} | {r.recovery * 100:.0f}% | "
                f"{r.feed_pressure_bar:.1f} | {r.sec_kwh_m3:.2f} | "
                f"{r.permeate_tds_mg_l:.0f} | {r.brine_tds_mg_l:,.0f} |")
    out += ["", "## Annualized operation", "",
            f"- Permeate production: {opex.annual_permeate_m3:,.0f} m3/year "
            f"at {config.availability * 100:.0f}% availability",
            f"- Electricity: {opex.annual_energy_kwh:,.0f} kWh/year",
            f"- Operating cost: USD {opex.annual_cost_usd:,.0f}/year "
            f"({opex.total_usd_m3:.3f} USD/m3)",
            ""]
    return "\n".join(out)
