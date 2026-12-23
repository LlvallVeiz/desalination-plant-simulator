"""Command-line interface: simulate / compare / validate / report."""
from __future__ import annotations

import argparse
import json
import sys

from . import scenarios
from .config import MEMBRANE_PRESETS, PlantConfig
from .plant import simulate
from .report import format_result, markdown_report, scenario_table
from .validation import all_passed, validate_result


def _add_plant_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--scenario", default="baseline",
                        choices=sorted(scenarios.SCENARIOS),
                        help="named scenario to start from")
    parser.add_argument("--feed-flow", type=float, help="feed flow, m3/h")
    parser.add_argument("--tds", type=float, help="feed TDS, mg/L")
    parser.add_argument("--temperature", type=float, help="temperature, degC")
    parser.add_argument("--recovery", type=float, help="recovery, 0-1")
    parser.add_argument("--flux", type=float, help="design flux, LMH")
    parser.add_argument("--fouling", type=float, help="fouling factor, 0-1")
    parser.add_argument("--membrane", choices=sorted(MEMBRANE_PRESETS),
                        help="membrane preset")
    parser.add_argument("--no-erd", action="store_true",
                        help="disable pressure-exchanger energy recovery")


def _config_from_args(args: argparse.Namespace) -> PlantConfig:
    config = scenarios.get_scenario(args.scenario)
    changes = {}
    if args.feed_flow is not None:
        changes["feed_flow_m3_h"] = args.feed_flow
    if args.tds is not None:
        changes["feed_tds_mg_l"] = args.tds
    if args.temperature is not None:
        changes["temperature_c"] = args.temperature
    if args.recovery is not None:
        changes["recovery"] = args.recovery
    if args.flux is not None:
        changes["design_flux_lmh"] = args.flux
    if args.fouling is not None:
        changes["fouling_factor"] = args.fouling
    if args.membrane is not None:
        changes["membrane"] = MEMBRANE_PRESETS[args.membrane]
    if args.no_erd:
        changes["use_energy_recovery"] = False
    return config.with_changes(**changes) if changes else config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="desalination",
        description="Reverse-osmosis desalination plant simulator")
    sub = parser.add_subparsers(dest="command", required=True)

    sim = sub.add_parser("simulate", help="simulate one operating point")
    _add_plant_args(sim)
    sim.add_argument("--json", action="store_true", help="emit JSON")

    comp = sub.add_parser("compare", help="compare headline scenarios")
    comp.add_argument("--all", action="store_true",
                      help="include every named scenario")

    val = sub.add_parser("validate",
                         help="check an operating point vs literature bands")
    _add_plant_args(val)

    rep = sub.add_parser("report", help="write a Markdown report")
    _add_plant_args(rep)
    rep.add_argument("--output", default="desalination-report.md")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "compare":
            names = (sorted(scenarios.SCENARIOS) if args.all
                     else scenarios.HEADLINE_SCENARIOS)
            print(scenario_table(scenarios.run_scenarios(names)))
            return 0

        config = _config_from_args(args)
        result = simulate(config)

        if args.command == "simulate":
            if args.json:
                print(json.dumps(result.to_dict(), indent=2))
            else:
                print(format_result(config, result))
            return 0
        if args.command == "validate":
            checks = validate_result(config, result)
            for check in checks:
                print(f"[{'PASS' if check.passed else 'FAIL'}] "
                      f"{check.name} - {check.detail}")
            return 0 if all_passed(checks) else 1
        if args.command == "report":
            text = markdown_report(config, result,
                                   scenarios.run_scenarios())
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(text)
            print(f"report written to {args.output}")
            return 0
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
