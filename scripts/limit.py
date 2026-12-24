"""A herd left alone at its limit, 25 km2, 50 years after 20: heavy losses, calves, and fat of prime hinds, as the deer are now, with one day's biting, and with that and live grass bitten out of the whole stand (docs/predictions.md 89). Those of 81 and 82 had their own arms, at 9c85ad5 and 06de72e. uv run python scripts/limit.py PROCESSES DRAW..."""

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
    (one_day, sward), d, seed = job
    s, supply = build(draws()[d])
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed, supply=replace(supply, chill=0.0))
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=s._replace(**WORK, one_day=one_day, sward=sward))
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
    arms = {"now": (0, 0.0), "one day": (1, 0.0), "one day, whole stand, 3": (1, 3.0), "the same, 6": (1, 6.0)}
    with ProcessPoolExecutor(int(sys.argv.pop(1))) as pool:
        got = dict(pool.map(one, product(arms.values(), map(int, sys.argv[1:]), (1, 2))))
    for name, arm in arms.items():
        each = [v[:, 0] for (a, *_), v in got.items() if a == arm]
        swing = np.median([np.diff(np.log(np.maximum(v, 0.04))).std() for v in each if np.median(v) * KM2 >= 50])
        r = np.concatenate([v for (a, *_), v in got.items() if a == arm])
        r = r[r[:, 0] * KM2 >= 50]
        print(f"{name}: {len(r)} winters of 50 deer or more; deer per km2 {np.median(r[:, 0]):.1f}; yearly change, sd of log {swing:.2f}; dead in winter, middle {np.nanmedian(r[:, 1]):.2f}, worst {np.nanmax(r[:, 1]):.2f}, half or more {100 * (r[:, 1] >= 0.5).mean():.1f} in 100; calves dead {np.nanmean(r[:, 2]):.2f}; prime hinds' fat November {np.nanmean(r[:, 3]):.3f}, May {np.nanmean(r[:, 4]):.3f}")
