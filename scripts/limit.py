"""A herd left alone at its limit, 25 km2, 50 years after 20: heavy losses, calves, and fat of prime hinds, with the calves' rates before docs/predictions.md 82 and now. That of 81 had its own arms, at 9c85ad5. uv run python scripts/limit.py DRAW..."""

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
from crash_rate import KM2, WORK, N
from joint import build, draws

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders


def one(job):
    (frail_x, newborn), d, seed = job
    s, supply = build(draws()[d])
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed, supply=replace(supply, chill=0.0))
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=s._replace(**WORK, frail=s.frail * frail_x, newborn=newborn))
    founders(h, 100, seed=seed)
    rows = []
    for t in range(12 * 70):
        m, a = t % 12, h.a
        prime = (a["sex"] == 0) & (h.years >= 3) & (h.years < 9)
        if m == 10:
            who, young, autumn = a["ident"].copy(), h.years < 1, h.fat_share[prime].mean() if prime.any() else np.nan
        if m == 4 and t > 240:
            left = np.isin(who, a["ident"])
            rows.append((len(who) / KM2, 1 - left.mean() if len(who) else np.nan, 1 - left[young].mean() if young.any() else np.nan, autumn, h.fat_share[prime].mean() if prime.any() else np.nan))
        h.step(p.food(h.month, h.standing))
    return job, np.array(rows)


if __name__ == "__main__":
    arms = {"before": (1 / 0.53, 0.004), "now": (1.0, 0.0064)}
    with ProcessPoolExecutor(5) as pool:
        got = dict(pool.map(one, product(arms.values(), map(int, sys.argv[1:]), (1, 2))))
    for name, arm in arms.items():
        r = np.concatenate([v for (a, *_), v in got.items() if a == arm])
        r = r[r[:, 0] * KM2 >= 50]
        print(f"{name}: {len(r)} winters of 50 deer or more; deer per km2 {np.median(r[:, 0]):.1f}; dead in winter, middle {np.nanmedian(r[:, 1]):.2f}, worst {np.nanmax(r[:, 1]):.2f}, half or more {100 * (r[:, 1] >= 0.5).mean():.1f} in 100; calves dead {np.nanmean(r[:, 2]):.2f}; prime hinds' fat November {np.nanmean(r[:, 3]):.3f}, May {np.nanmean(r[:, 4]):.3f}")
