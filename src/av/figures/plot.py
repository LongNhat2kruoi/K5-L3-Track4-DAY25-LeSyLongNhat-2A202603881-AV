"""Render submission figures from the original CSVs; run: python figures/plot.py.

Optional plotting dependency: python -m pip install matplotlib
"""
from pathlib import Path
import csv
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / "results" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    rows = read("delay_sweep.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, speed in zip(axes, (15, 23, 30)):
        for kind, compensated, label in (
            ("pure_pursuit", False, "Pure pursuit"), ("stanley", False, "Stanley"),
            ("mpc", False, "MPC"), ("mpc", True, "MPC + delay compensation"),
        ):
            subset = [r for r in rows if r["kind"] == kind and float(r["v_set"]) == speed
                      and ((float(r.get("comp_delay") or 0) > 0) == compensated
                           or (compensated and float(r["delay"]) == 0))]
            subset.sort(key=lambda r: float(r["delay"]))
            line, = ax.plot([float(r["delay"]) for r in subset],
                            [float(r["cte_rms"]) for r in subset], "o-", label=label)
            failed = [r for r in subset if r["completed"].lower() not in ("true", "1")]
            ax.scatter([float(r["delay"]) for r in failed], [float(r["cte_rms"]) for r in failed],
                       marker="x", s=90, color=line.get_color(), zorder=5)
        ax.set(title=f"Set speed = {speed} m/s", xlabel="Actuator delay (s)", xticks=[0, .1, .2, .3])
        ax.grid(alpha=.25)
    axes[0].set_ylabel("CTE RMS (m)")
    axes[-1].legend(fontsize=8)
    fig.suptitle("Empty course: tracking error (x = episode did not complete)")
    fig.tight_layout()
    fig.savefig(OUT / "delay_cte.png", dpi=150)
    plt.close(fig)

    rows = read("eval.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    for ax, metric, unit in zip(axes, ("cte_rms", "jerk_max_settled", "lat_acc_max"),
                                ("m", "m/s³", "m/s²")):
        for safety, label in ((False, "Controller"), (True, "Controller + safety")):
            medians = []
            for delay in (0, .1, .2, .3):
                subset = [float(r[metric]) for r in rows if float(r["delay"]) == delay
                          and (r["safety"].lower() in ("true", "1")) == safety]
                medians.append(statistics.median(subset))
            ax.plot([0, .1, .2, .3], medians, "o-", label=label)
        ax.set(xlabel="Actuator delay (s)", ylabel=f"Median {metric} ({unit})", xticks=[0, .1, .2, .3])
        ax.grid(alpha=.25)
    axes[-1].legend(fontsize=8)
    fig.suptitle("Traffic: all 4 held-out seeds, set speed 23 m/s (including failed runs)")
    fig.tight_layout()
    fig.savefig(OUT / "safety_tradeoff.png", dpi=150)
    plt.close(fig)
    for path in OUT.glob("*.png"):
        if path.stat().st_size >= 500_000:
            raise RuntimeError(f"Figure exceeds submission limit: {path}")
        print(f"{path.name}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
