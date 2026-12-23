# Desalination Plant Simulator

A reverse-osmosis (RO) desalination plant simulator in Python that models the
full process chain end to end: feed-water osmotic pressure, solution-diffusion
membrane transport with fouling and cleaning, pressure-vessel array sizing,
isobaric pressure-exchanger energy recovery, specific energy consumption
(SEC), permeate quality, scenario comparison, and operating cost. It is built
for engineers and students who want to see *why* seawater RO runs at ~60 bar
and ~2.5 kWh/m³, what fouling and recovery really cost, and how much energy
recovery saves — with every headline number validated against literature
bands and closed water/salt balances.

![preview](assets/preview.png)

## Headline results (from actual runs)

Baseline plant: 100 m³/h seawater feed at 35,000 mg/L TDS, 25 °C, 45%
recovery, 14 LMH design flux, pressure-exchanger energy recovery.

| Scenario | Recovery | Feed pressure | SEC | Permeate TDS | Brine TDS | Power |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 45% | 59.3 bar | 2.54 kWh/m³ | 204 mg/L | 63,470 mg/L | 114.4 kW |
| heavy-fouling (FF 0.60) | 45% | 67.0 bar | 2.81 kWh/m³ | 204 mg/L | 63,470 mg/L | 126.6 kW |
| high-recovery | 55% | 63.1 bar | 2.61 kWh/m³ | 223 mg/L | 77,506 mg/L | 143.7 kW |
| brackish (3,000 mg/L) | 75% | 13.1 bar | 0.62 kWh/m³ | 37 mg/L | 11,889 mg/L | 46.7 kW |
| warm-feed (32 °C) | 45% | 57.5 bar | 2.48 kWh/m³ | 251 mg/L | 63,431 mg/L | 111.5 kW |
| cold-feed (15 °C) | 45% | 62.8 bar | 2.66 kWh/m³ | 151 mg/L | 63,513 mg/L | 119.9 kW |
| no energy recovery | 45% | 59.3 bar | 4.82 kWh/m³ | 204 mg/L | 63,470 mg/L | 216.8 kW |

Key findings the model reproduces:

- **Energy recovery is the biggest lever**: removing the pressure exchanger
  raises baseline SEC from 2.54 to 4.82 kWh/m³ (a 47% saving with the PX).
- **SEC vs recovery is U-shaped**, with a shallow minimum of 2.53 kWh/m³
  near 37% recovery, rising to 2.67 kWh/m³ at 60% as brine osmotic pressure
  dominates.
- **Fouling costs energy**: dropping the fouling factor from 0.85 to 0.60
  raises feed pressure 59.3 → 67.0 bar and SEC 2.54 → 2.81 kWh/m³. Over
  180 days with cleaning every 45 days, SEC saw-tooths between ~2.47 and
  ~2.67 kWh/m³.
- **Temperature trades energy for quality**: warming feed 15 → 32 °C cuts
  pressure 62.8 → 57.5 bar but permeate TDS rises 151 → 251 mg/L, because
  salt permeability grows faster with temperature than water permeability.
- **Brackish is a different world**: 3,000 mg/L feed needs only 13.1 bar
  and 0.62 kWh/m³ at 75% recovery.
- Baseline operating cost is **0.429 USD/m³** (energy 0.305, membrane
  replacement 0.034, chemicals 0.040, maintenance 0.050) at
  0.12 USD/kWh, producing 1,080 m³/day through 87 elements in 13 vessels.
- Permeate TDS (204 mg/L baseline) sits well below the commonly used
  500 mg/L palatability guideline, with 99.42% salt rejection, and both
  water and salt balances close to numerical precision.

## Skills demonstrated

- Process simulation and mass/energy balances (water, salt, pressure, power)
- Membrane transport modelling (solution-diffusion, concentration
  polarization, temperature correction, fouling/cleaning dynamics)
- Thermodynamics (van't Hoff osmotic pressure) and hydraulics (pumps,
  isobaric energy recovery, SEC analysis)
- Scenario and sensitivity analysis; techno-economic (OPEX) estimation
- Literature-based model validation against published performance bands
- Python package design: dataclasses, typed modules, CLI (argparse),
  Markdown reporting, matplotlib visualisation, 82 unit tests (unittest)

## Quick start

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m desalination simulate            # baseline plant
PYTHONPATH=src python -m desalination simulate --scenario brackish
PYTHONPATH=src python -m desalination simulate --tds 42000 --recovery 0.5 --fouling 0.7
PYTHONPATH=src python -m desalination compare --all       # scenario table
PYTHONPATH=src python -m desalination validate            # literature-band checks
PYTHONPATH=src python -m desalination report --output report.md
```

Example output (`simulate`, baseline):

```text
Feed               100.0 m3/h at 35,000 mg/L, 25 C
Permeate            45.0 m3/h (1,080 m3/day), TDS 204 mg/L
Brine               55.0 m3/h, TDS 63,470 mg/L
Recovery            45.0 %
Salt rejection      99.42 %
Feed pressure       59.3 bar (osmotic wall 40.2 + NDP 18.3)
Flux                14.0 LMH over 3,214 m2 (87 elements, 13 vessels)
Power              114.4 kW (HP 90.5 + booster 8.2 + aux 15.7)
SEC                  2.54 kWh/m3 (without ERD 4.82, saving 47%)
OPEX                0.429 USD/m3 (energy 0.305, membrane 0.034, chemicals 0.040, maintenance 0.050)
```

Library use:

```python
from desalination import PlantConfig, simulate, operating_cost

config = PlantConfig(feed_tds_mg_l=38_000, recovery=0.48)
result = simulate(config)
print(result.feed_pressure_bar, result.sec_kwh_m3, result.permeate_tds_mg_l)
print(operating_cost(config, result).total_usd_m3)
```

## How it works

1. **Feed chemistry** — osmotic pressure from the van't Hoff relation
   (35,000 mg/L seawater ≈ 27 bar at 25 °C); log-mean feed-side
   concentration along the array, raised by a concentration-polarization
   factor to the membrane-wall concentration.
2. **Membrane** — solution-diffusion: `Jw = A·(ΔP − Δπ)`,
   `Js = B·(Cm − Cp)`, `Cp = Js/Jw`, with temperature-corrected A/B and a
   fouling factor scaling A. Required feed pressure is solved from the
   target flux: `Pf = π_wall − π_permeate + Jw/A_eff + ΔP_module/2`.
3. **Array** — membrane area from design flux, rounded up to whole
   37 m² elements and 7-element pressure vessels.
4. **Energy** — with a pressure exchanger (96% efficiency) the HP pump
   pressurizes roughly the permeate flow and a booster pump covers PX and
   module losses on the brine stream; auxiliary loads are a flat SEC adder.
   SEC is reported in kWh per m³ of permeate.
5. **Fouling dynamics** — exponential permeability decay between cleanings,
   cleaning restores most of it with a small irreversible loss per cycle.
6. **Economics** — electricity, membrane replacement amortized over a
   5-year life, chemicals and maintenance, per m³ and annualized.

See [docs/THEORY.md](docs/THEORY.md) for the physics,
[docs/DESIGN.md](docs/DESIGN.md) for architecture and assumptions,
[docs/RESEARCH.md](docs/RESEARCH.md) for literature sources, and
[docs/USER_GUIDE.md](docs/USER_GUIDE.md) for full CLI/library usage.

## Project structure

```text
src/desalination/
  config.py      PlantConfig / MembraneSpec, seawater & brackish presets
  feedwater.py   osmotic pressure, TDS classification, brine balance
  membrane.py    solution-diffusion transport, temperature correction
  fouling.py     fouling decay, cleaning recovery, irreversible fouling
  staging.py     elements / pressure-vessel array sizing
  hydraulics.py  HP pump, booster, pressure exchanger, SEC
  plant.py       steady-state plant solve and balance closure
  scenarios.py   named scenarios, sweeps, 180-day fouling timeline
  economics.py   operating-cost breakdown
  validation.py  literature-band sanity checks
  report.py      text tables and Markdown report
  charts.py      four-panel preview figure from real runs
  cli.py         simulate / compare / validate / report
tests/           82 unittest tests (physics, monotonicity, CLI, reports)
examples/        baseline, scenario comparison, fouling, brackish, sweeps
tools/           make_preview.py regenerates assets/preview.png
docs/            RESEARCH, DESIGN, THEORY, USER_GUIDE
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
# Ran 82 tests ... OK
python tools/make_preview.py   # regenerate assets/preview.png from real runs
```

Tests cover osmotic pressure, solution-diffusion behaviour, fouling and
cleaning recovery, array sizing, pump/PX energy, closed water and salt
balances, monotonicity (recovery, fouling, TDS, temperature), the U-shaped
SEC curve, scenario ordering, OPEX arithmetic, literature-band validation,
and the CLI including JSON output and error handling.

## Limitations

This is an **educational steady-state model, not a plant design tool**. It
uses a single equivalent salt (no boron or multi-ion chemistry), one lumped
membrane array (no per-element staging, flux distribution, or scaling
limits), a constant concentration-polarization factor, fouling that affects
permeability only, and OPEX without capital, intake/outfall, or brine
disposal costs. Real design requires vendor projection software, feed-water
analysis, and pilot testing.

## References

Fritzmann et al. (2007), *Desalination* 216:1–76; Elimelech & Phillip
(2011), *Science* 333:712–717; Greenlee et al. (2009), *Water Research*
43:2317–2348; Lonsdale, Merten & Riley (1965), *J. Appl. Polym. Sci.*
9:1341–1362; Stover (2007), *Desalination* 203:168–175; Voutchkov,
*Desalination Engineering* (2013); WHO *Guidelines for Drinking-Water
Quality* (4th ed.). Full citations with DOIs in
[docs/RESEARCH.md](docs/RESEARCH.md).

## License

MIT — see [LICENSE](LICENSE).

Built by [Muhammad Rivaldy Pratama](https://github.com/LlvallVeiz) (LlvallVeiz).
