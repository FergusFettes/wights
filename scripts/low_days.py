"""How long one waits at a ford: days and runs of days by month at the Scottish build gauges, 1991 to 2020 (docs/predictions.md 36).

uv run python scripts/low_days.py     needs scripts/sepa_fetch.py
Contains SEPA data © Scottish Environment Protection Agency and database right 2026. Open Government Licence."""

import csv
from datetime import date

import numpy as np

HERE = "data/raw/sepa/"
OVER = (1.0, 1.5, 2.0, 2.5, 3.0)  # the month's mean flow over the most that can be waded


def flows(gauge):
    """Days since 1991 with a flow, and the flow, m3/s."""
    days, q = [], []
    for line in open(f"{HERE}{gauge}.csv", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        t, v, *_ = line.rstrip("\n").split(";")
        if v not in ("", "null"):
            days.append(date.fromisoformat(t[:10]).toordinal())
            q.append(float(v))
    return np.array(days), np.array(q)


def waits(open_, day, month_of, m):
    """For someone who comes to the ford on any day of month m, the days until it is open: 0 if it is open then. Gaps in the record end the count, and those days are left out."""
    n = len(day)
    until = np.full(n, np.nan)
    for i in range(n - 1, -1, -1):
        if open_[i]:
            until[i] = 0
        elif i + 1 < n and day[i + 1] == day[i] + 1:
            until[i] = until[i + 1] + 1
    v = until[month_of == m]
    return v[np.isfinite(v)]


if __name__ == "__main__":
    G = [r for r in csv.DictReader(open(HERE + "stations.csv"))]
    table, keep = [], []
    for g in G:
        try:
            day, q = flows(g["id"])
        except FileNotFoundError:
            continue
        month = np.array([date.fromordinal(d).month - 1 for d in day])
        if len(day) < 15 * 365:
            print(g["id"], g["name"], "left out,", len(day), "days")
            continue
        row = []
        for m in range(12):
            r = q[month == m] / q[month == m].mean()
            sigma = np.log(np.maximum(r, 1e-3)).std()
            row.append([*np.quantile(r, (0.1, 0.5, 0.9)), sigma, *[(r <= 1 / k).mean() for k in OVER]])
        table.append(row)
        keep.append((g, day, q, month))
    t, area = np.array(table), np.array([float(g["area_km2"]) for g, *_ in keep])
    print(len(t), "gauges")
    for m, name in ((0, "January"), (3, "April"), (6, "July"), (9, "October")):
        a = t[:, m]
        print(f"{name}: flow over the month's mean at 10, 50, 90 % of days, middle gauge {np.median(a[:, :3], 0).round(2)}; gauges' own middles {np.quantile(a[:, 1], (0.1, 0.9)).round(2)}")
        print("   share of days open, where the mean is k times the most that can be waded: " + ", ".join(f"{k}: {np.median(a[:, 4 + i]):.0%} ({np.quantile(a[:, 4 + i], 0.1):.0%} to {np.quantile(a[:, 4 + i], 0.9):.0%})" for i, k in enumerate(OVER)))
        for k in (1.5, 2.5):
            w = [waits(q <= q[month == m].mean() / k, day, month, m) for _, day, q, month in keep]
            s = np.array([[*np.quantile(v, (0.5, 0.9)), v.max()] for v in w])
            print(f"   wait in days, from any day of the month, k = {k}: middle, nine in ten, longest: middle gauge {np.median(s, 0).round(0)}; between gauges {np.quantile(s[:, 1], (0.1, 0.9)).round(0)} for nine in ten")
    for lo, hi in ((50, 150), (150, 400), (400, 2000)):
        k = (area >= lo) & (area < hi)
        print(f"{lo} to {hi} km2, {k.sum()} gauges: spread of log flow in January {np.median(t[k, 0, 3]):.2f}, July {np.median(t[k, 6, 3]):.2f}")
