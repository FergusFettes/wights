"""Base flow index of the Scottish build gauges, and what it says of open days and waits in January (docs/predictions.md 37).

uv run --with scipy python scripts/base_flow.py [K]     K: the month's mean flow over the most that can be waded. Writes data/base_flow.csv
Contains SEPA data © Scottish Environment Protection Agency and database right 2026. Open Government Licence."""

import csv
import sys
from datetime import date

import numpy as np
from low_days import HERE, flows, waits
from scipy.stats import spearmanr


def index(day, q):
    """Over each unbroken stretch of a year or more: volume under the line through the turning points, over all the volume between the first and the last."""
    low, total = 0.0, 0.0
    for part in np.split(np.arange(len(day)), np.flatnonzero(np.diff(day) != 1) + 1):
        n = len(part) // 5
        if n < 73:
            continue
        b = q[part[: 5 * n]].reshape(n, 5)
        least, at = b.min(1), b.argmin(1) + 5 * np.arange(n)
        turn = np.flatnonzero((0.9 * least[1:-1] <= least[:-2]) & (0.9 * least[1:-1] <= least[2:])) + 1
        if len(turn) < 2:
            continue
        x = np.arange(at[turn[0]], at[turn[-1]] + 1)
        seen = q[part][x]
        low += np.minimum(np.interp(x, at[turn], least[turn]), seen).sum()
        total += seen.sum()
    return low / total


if __name__ == "__main__":
    k = float(sys.argv[1]) if len(sys.argv) > 1 else 2.5
    rows = []
    for g in csv.DictReader(open(HERE + "stations.csv")):
        day, q = flows(g["id"])
        month = np.array([date.fromordinal(d).month - 1 for d in day])
        can = q <= q[month == 0].mean() / k
        w = waits(can, day, month, 0)
        rows.append((g["id"], g["river"], g["name"], float(g["area_km2"]), index(day, q), can[month == 0].mean(), *np.quantile(w, (0.5, 0.9))))
    rows.sort(key=lambda r: r[4])
    for r in rows:
        print(f"{r[0]:>6} {r[1]:18.18s} {r[2]:18.18s} {r[3]:6.0f} km2  index {r[4]:.2f}  open {r[5]:4.0%}  wait {r[6]:.0f}, {r[7]:.0f}")
    v = np.array([r[3:] for r in rows], float)
    for i, name in ((2, "January days open"), (3, "wait, middle"), (4, "wait, one in ten")):
        print(f"index against {name}: rank correlation {spearmanr(v[:, 1], v[:, i])[0]:.2f}; area against it {spearmanr(v[:, 0], v[:, i])[0]:.2f}")
    with open("data/base_flow.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("id", "area_km2", "index"))
        w.writerows((r[0], r[3], f"{r[4]:.3f}") for r in rows)
