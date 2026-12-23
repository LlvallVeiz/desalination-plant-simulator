# Design

## Architecture

```
config.py      PlantConfig / MembraneSpec dataclasses + presets + validation
feedwater.py   TDS classification, van't Hoff osmotic pressure, log-mean
               feed-side concentration, brine TDS from salt balance
membrane.py    solution-diffusion A/B coefficients, temperature correction,
               permeate TDS, salt rejection
fouling.py     fouling-factor decay between cleanings, cleaning recovery,
               irreversible fouling across cycles
staging.py     membrane area -> elements -> pressure vessels
hydraulics.py  HP pump, booster pump, isobaric pressure exchanger, SEC
plant.py       steady-state solve: required feed pressure, flows, quality,
               energy, water/salt balance errors
scenarios.py   named scenarios + recovery/temperature/fouling sweeps +
               180-day fouling timeline
economics.py   OPEX per m3 (energy, membranes, chemicals, maintenance)
validation.py  literature-band sanity checks
report.py      text tables and Markdown report
charts.py      four-panel preview figure from real runs
cli.py         simulate / compare / validate / report subcommands
```

Dependencies point one way: `plant` composes the physics modules,
`scenarios`/`economics`/`validation`/`report` build on `plant`, and the
CLI is a thin shell. The physics core uses only the standard library;
numpy/matplotlib are used solely for the preview figure.

## Solve procedure

Given feed flow `Qf`, recovery `Y` and design flux `Jw`:

1. `Qp = Y*Qf`, `Qb = Qf - Qp`, membrane area `= Qp / Jw`.
2. Log-mean feed-side TDS `Cf * ln(1/(1-Y)) / Y`, raised by the
   concentration-polarization factor to the wall concentration `Cm`.
3. Permeate TDS from solution-diffusion: `Cp = B*Cm / (Jw + B)`;
   brine TDS closes the overall salt balance exactly.
4. Feed pressure `Pf = pi(Cm) - pi(Cp) + Jw/A_eff + dP_module/2`, with
   `A_eff` corrected for temperature and fouling.
5. Energy: with a pressure exchanger the HP pump pressurizes about the
   permeate flow and a booster makes up PX inefficiency on the brine
   stream; without it the HP pump pressurizes the full feed. Auxiliary
   loads (intake, pretreatment, post-treatment) are a flat SEC adder.

## Key assumptions (and why)

- Single equivalent salt (NaCl) for osmotic pressure and rejection;
  real seawater is multi-ion and boron passage is not modelled.
- One lumped array: no per-element staging, flux distribution, or
  scaling chemistry (CaSO4, silica limits on recovery are not checked).
- Constant concentration-polarization factor instead of a film-model
  mass-transfer coefficient.
- Fouling affects permeability only; salt permeability ageing and
  differential-pressure growth are not modelled.
- OPEX excludes capital, intake/outfall, brine disposal and financing.

These keep the model transparent and fast while preserving the dominant
trade-offs: recovery vs pressure/energy, fouling vs SEC, temperature vs
rejection, and the value of energy recovery.
