"""Matplotlib figures built from real simulation runs (preview image)."""
from __future__ import annotations

from . import scenarios


def make_preview_figure(path: str) -> str:
    """Four-panel figure: recovery sweep, scenario SEC/TDS, fouling cycle."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    sweep = scenarios.sweep_recovery()
    rec = np.array([y * 100 for y, _ in sweep])
    sec = np.array([r.sec_kwh_m3 for _, r in sweep])
    pressure = np.array([r.feed_pressure_bar for _, r in sweep])

    results = scenarios.run_scenarios()
    names = list(results)
    sec_scen = [results[n].sec_kwh_m3 for n in names]
    tds_scen = [results[n].permeate_tds_mg_l for n in names]

    timeline = scenarios.fouling_timeline(days=180)
    days = np.array([d for d, _, _ in timeline])
    ff = np.array([f for _, f, _ in timeline])
    sec_time = np.array([r.sec_kwh_m3 for _, _, r in timeline])

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Reverse-osmosis desalination plant simulator",
                 fontsize=15, fontweight="bold")

    ax = axes[0][0]
    ax.plot(rec, sec, marker="o", color="#0b6fa4", label="SEC (kWh/m3)")
    ax.axhspan(2.5, 4.0, color="#0b6fa4", alpha=0.08,
               label="SWRO literature band")
    ax.set_xlabel("Recovery (%)")
    ax.set_ylabel("SEC (kWh/m3)", color="#0b6fa4")
    ax2 = ax.twinx()
    ax2.plot(rec, pressure, marker="s", color="#c75109",
             label="Feed pressure (bar)")
    ax2.set_ylabel("Feed pressure (bar)", color="#c75109")
    ax.set_title("Energy and pressure vs recovery")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=8)

    ax = axes[0][1]
    x = np.arange(len(names))
    bars = ax.bar(x, sec_scen, color="#0b6fa4", alpha=0.85, label="SEC")
    for bar, value in zip(bars, sec_scen):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.05,
                f"{value:.2f}", ha="center", fontsize=9)
    ax.set_xticks(x, names, rotation=20, ha="right", fontsize=9)
    ax.set_ylabel("SEC (kWh/m3)")
    ax.set_title("Scenario specific energy consumption")
    ax.grid(axis="y", alpha=0.3)

    ax = axes[1][0]
    ax.plot(days, ff, color="#2e7d32", label="Fouling factor")
    ax.set_xlabel("Day")
    ax.set_ylabel("Fouling factor", color="#2e7d32")
    ax2 = ax.twinx()
    ax2.plot(days, sec_time, color="#c75109", label="SEC (kWh/m3)")
    ax2.set_ylabel("SEC (kWh/m3)", color="#c75109")
    ax.set_title("Fouling decline and cleaning recovery (180 days)")
    ax.grid(alpha=0.3)

    ax = axes[1][1]
    bars = ax.bar(x, tds_scen, color="#5e35b1", alpha=0.85)
    ax.axhline(500, color="#c62828", linestyle="--",
               label="500 mg/L palatability guideline")
    for bar, value in zip(bars, tds_scen):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 8,
                f"{value:.0f}", ha="center", fontsize=9)
    ax.set_xticks(x, names, rotation=20, ha="right", fontsize=9)
    ax.set_ylabel("Permeate TDS (mg/L)")
    ax.set_title("Permeate quality by scenario")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8)

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
