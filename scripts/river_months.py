"""The two rivers of scripts/river.py by month, on their riffles, from wold's network. Air temperature is kept from the table as it stands.

uv run --with-editable $WOLD_AT python scripts/river_months.py NETWORK.npz OUT.csv"""

import csv
import sys

import numpy as np
from wold.rivers import Network

PLACES = {"spey": (284_125, 806_325, 1011), "middle": (270_025, 797_275, 416)}  # east, north, km2 drained

if __name__ == "__main__":
    n = Network.load(sys.argv[1])
    rows = list(csv.DictReader(open("data/river_months.csv")))
    depth, speed, run, width = n.depth(at="riffle"), n.speed(at="riffle"), n.speed(), n.width()
    for r in rows:
        x, y, area = PLACES[r["river"]]
        off, m = np.hypot(n.x - x, n.y - y), int(r["month"])
        k = np.argmin(off + (np.abs(n.area_km2 - area) > 0.05 * area) * 1e6)
        if off[k] > 1000:
            raise SystemExit(f"{r['river']}: no stretch of {area} km2 within 1 km of its place; the network has changed there")
        r |= {"depth_m": f"{depth[k, m]:.3f}", "speed_m_s": f"{speed[k, m]:.3f}", "run_speed_m_s": f"{run[k, m]:.3f}", "flow_m3_s": f"{n.flow[k, m]:.2f}", "width_m": f"{width[k, m]:.1f}"}
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
