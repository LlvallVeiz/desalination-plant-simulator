# User guide

## Install

```bash
pip install -r requirements.txt
pip install -e .          # optional; or set PYTHONPATH=src
```

## CLI

```bash
python -m desalination simulate                      # baseline seawater
python -m desalination simulate --scenario brackish
python -m desalination simulate --tds 42000 --recovery 0.5 --fouling 0.7
python -m desalination simulate --no-erd --json
python -m desalination compare --all
python -m desalination validate
python -m desalination report --output report.md
```

Options for `simulate` / `validate` / `report`: `--scenario`,
`--feed-flow` (m3/h), `--tds` (mg/L), `--temperature` (degC),
`--recovery` (0-1), `--flux` (LMH), `--fouling` (0-1), `--membrane`
(`seawater` or `brackish`), `--no-erd`, and `--json` (simulate only).

Scenarios: `baseline`, `heavy-fouling`, `high-recovery`, `brackish`,
`warm-feed`, `cold-feed`, `no-erd`.

## Library use

```python
from desalination import PlantConfig, simulate, operating_cost

config = PlantConfig(feed_tds_mg_l=38_000, recovery=0.48)
result = simulate(config)
print(result.feed_pressure_bar, result.sec_kwh_m3,
      result.permeate_tds_mg_l)
print(operating_cost(config, result).total_usd_m3)
```

## Tests and preview

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python tools/make_preview.py     # regenerates assets/preview.png
```
