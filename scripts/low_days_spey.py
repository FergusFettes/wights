"""The January ford on the Spey by the days of the large Scottish build rivers: uv run python scripts/low_days_spey.py [M2_S]     the wading limit, depth times speed, m2/s"""

import csv
import sys
from datetime import date

import numpy as np
from low_days import HERE, flows, waits

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
POWER = 0.74  # depth times speed is flow over width, and width goes as flow to the 0.26 (Leopold and Maddock 1953)

if __name__ == "__main__":
    spey = [r for r in csv.DictReader(open("data/river_months.csv")) if r["river"] == "spey"]
    over = {int(r["month"]): (float(r["depth_m"]) * float(r["speed_m_s"]) / LIMIT) ** (1 / POWER) for r in spey}
    print(f"limit {LIMIT} m2/s; Spey, the month's mean flow over the most that can be waded:", {m + 1: round(k, 2) for m, k in over.items()})
    G = [g for g in csv.DictReader(open(HERE + "stations.csv")) if float(g["area_km2"]) >= 400]
    for m in (0, 1, 6):
        for g in G:
            day, q = flows(g["id"])
            month = np.array([date.fromordinal(d).month - 1 for d in day])
            can = q <= q[month == m].mean() / over[m]
            w = waits(can, day, month, m)
            # winters: each January's own share of open days
            year = np.array([date.fromordinal(d).year for d in day])
            own = np.array([can[(month == m) & (year == y)].mean() for y in np.unique(year) if ((month == m) & (year == y)).sum() > 25])
            print(f"  month {m + 1} {g['river']:9s} {g['name']:14s} {float(g['area_km2']):5.0f} km2: open {can[month == m].mean():4.0%} of days; wait {np.quantile(w, 0.5):.0f}, {np.quantile(w, 0.9):.0f}, longest {w.max():.0f} days; years with no open day in the month {np.mean(own == 0):.0%}")
