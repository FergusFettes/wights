"""Numbers told of a herd left alone: deer per km2, change from year to year, worst year and the grass that led to it (default and working body, 14 seeds; the 14 bodies on their own ground). uv run python scripts/told.py [working ...] [field=value ...]"""

import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np
from crash_rate import KM2, WORK, N
from joint import build, draws

from wights import RED_DEER, Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Supply
from wights.start import founders

MORE = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:] if "=" in a)}
KINDS = [a for a in sys.argv[1:] if "=" not in a] or ["default", "working", "bodies"]
BODIES = (0, 3, 5, 6, 8, 12, 13, 20, 21, 22, 23, 31, 32, 39)


def one(job):
    """Deer on 1 November of years 20 to 69, and growth of each year against the mean."""
    kind, d, more = job
    s, supply = build(draws()[d]) if kind == "bodies" else (RED_DEER, Supply())
    s = s if kind == "default" else s._replace(**WORK)
    s = s._replace(**more)
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=d, supply=replace(supply, chill=0.0) if kind == "bodies" else supply)
    p.lay(np.random.default_rng([d, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), d, species=s)
    founders(h, 100, seed=d)
    deer, grass = [], []
    for t in range(12 * 70):
        if t % 12 == 10 and t > 240:
            deer.append(h.n / KM2)
            grass.append(p.much(t // 12))
        h.step(p.food(h.month, h.standing))
    return kind, np.array(deer), np.array(grass)


if __name__ == "__main__":
    rum = [float(r["all"]) for r in csv.DictReader(open(Path(__file__).parents[1] / "checks/data/rum_counts_building.csv"))]
    print(f"Rum 1974 to 1985, sd of the yearly change in log: {np.diff(np.log(rum)).std():.3f}; worst year {1 - np.exp(np.diff(np.log(rum)).min()):.2f}")
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, product(KINDS, BODIES, [MORE])))
    for kind in KINDS:
        runs = [(n, g) for k, n, g in got if k == kind]
        mid = np.array([n.mean() for n, _ in runs])
        sd = [np.diff(np.log(np.maximum(n, 1 / KM2))).std() for n, _ in runs]
        lost = np.concatenate([1 - n[1:] / np.maximum(n[:-1], 1e-9) for n, _ in runs])
        big = np.concatenate([n[:-1] >= 4 for n, _ in runs])
        before, same = np.concatenate([g[:-1] for _, g in runs]), np.concatenate([g[1:] for _, g in runs])
        q = np.flatnonzero(big)[np.argsort(-lost[big])[:8]]
        print(f"{kind}: mean of 50 years, by run {mid.min():.1f} to {mid.max():.1f}, middle {np.median(mid):.1f}; any year {min(n.min() for n, _ in runs):.1f} to {max(n.max() for n, _ in runs):.1f}; sd of yearly change {np.median(sd):.2f} ({min(sd):.2f} to {max(sd):.2f})")
        print("  worst years: " + "; ".join(f"lost {lost[i]:.2f}, grass {before[i]:.2f} then {same[i]:.2f}" for i in q) + f"; half or more lost in {100 * (lost[big] >= 0.5).mean():.1f} of 100 years")
