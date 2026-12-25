"""A herd left alone at its limit, 25 km2, 50 years after 20: heavy losses, calves, and fat of prime hinds, as the deer are now, with one day's biting, and with the winter of 95 (docs/predictions.md 95). Those of 81, 82 and 89 had their own arms, at 9c85ad5, 06de72e and 8f69f16. uv run python scripts/limit.py PROCESSES KEEP_WINTER_X DRAW..."""

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
from crash_rate import KM2, WORK, N
from joint import build, draws, measured

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders


def one(job):
    more, d, seed = job
    more = dict(more)
    s, supply = build(draws()[d])
    supply = measured(supply) if more.pop("worth", 0) else supply
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed, supply=replace(supply, chill=0.0))
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=s._replace(**WORK, **{k: v * s.keep_winter if k == "keep_winter" else v for k, v in more.items()}))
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
    procs, x = int(sys.argv.pop(1)), float(sys.argv.pop(1))
    arms = {"now": (), "the winter of 95": tuple(dict(one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0, keep_least=0.30, worth=1.0, keep_winter=x).items())}
    with ProcessPoolExecutor(procs) as pool:
        got = dict(pool.map(one, product(arms.values(), map(int, sys.argv[1:]), (1, 2))))
    for name, arm in arms.items():
        each = [v[:, 0] for (a, *_), v in got.items() if a == arm]
        swing = np.median([np.diff(np.log(np.maximum(v, 0.04))).std() for v in each if np.median(v) * KM2 >= 50])
        r = np.concatenate([v for (a, *_), v in got.items() if a == arm])
        r = r[r[:, 0] * KM2 >= 50]
        print(f"{name}: {sum(v[-1] * KM2 < 50 for v in each)} of {len(each)} herds end under 50 deer; {len(r)} winters of 50 deer or more; deer per km2 {np.median(r[:, 0]):.1f}; yearly change, sd of log {swing:.2f}; dead in winter, middle {np.nanmedian(r[:, 1]):.2f}, worst {np.nanmax(r[:, 1]):.2f}, half or more {100 * (r[:, 1] >= 0.5).mean():.1f} in 100; calves dead {np.nanmean(r[:, 2]):.2f}; prime hinds' fat November {np.nanmean(r[:, 3]):.3f}, May {np.nanmean(r[:, 4]):.3f}")
