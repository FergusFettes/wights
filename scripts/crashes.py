"""What makes deer die together: one switch at a time (docs/predictions.md, 17). Argument: seeds."""
import sys

import numpy as np

from wights import RED_DEER, Herd
from wights.edge import arrivals
from wights.standin import Square, Supply
from wights.start import founders

RUNS = {"base": ({}, {}), "steady weather": ({}, dict(vary_growth=0.0, vary_air=0.0)), "animals differ": (dict(vary=0.1), {}), "places differ": ({}, dict(patch=0.4)),
        "stags leave": (dict(open=1.0), {}), "hungry leave too": (dict(open=2.0), {})}  # fmt: skip


def life(s, p, seed, outside, years=60):
    sq = Square(5000.0, seed=seed, supply=Supply(**p))
    h = Herd(sq.land, sq.standing(5), seed, 5, RED_DEER._replace(**s))
    founders(h, 600, seed)
    n, hinds, prime, dead = [], [], [], []
    for t in range(12 * years):
        if t % 12 == 0:
            old = h.years
            q = (h.a["sex"] == 0) & (old >= 2) & (old < 9)
            n.append((old > 0.9).sum()); hinds.append(((h.a["sex"] == 0) & (old > 0.9)).sum()); prime.append(q.sum()); dead.append(np.zeros((12, 2)))
            who = set(h.a["ident"][q])
        if s.get("open"):
            arrivals(h, outside)
        d = h.step(sq.food(h.month, h.standing)).deaths
        dead[-1][t % 12] = [(d[:, 2] == 2).sum(), sum(i in who and c != 3 for i, c in zip(d[:, 1], d[:, 2]))]
        if h.n == 0:
            break
    n, hinds, dead, prime = np.array(n), np.array(hinds), np.array(dead), np.array(prime)
    k = slice(15, None)
    if len(n) < years:
        return n.mean(), np.nan, np.nan, np.nan, np.nan, 1
    hunger = dead[k, :, 0]
    top = np.argsort(-hunger.sum(1))[:5]
    bunch = np.mean([hunger[y].max() / max(hunger[y].sum(), 1) for y in top])
    return n[k].mean(), n[k].max() / max(n[k].min(), 1), hinds[k].max() / max(hinds[k].min(), 1), (1 - dead[k, :, 1].sum(1) / np.maximum(prime[k], 1)).min(), bunch, 0


for seed in map(int, sys.argv[1:] if __name__ == "__main__" else []):
    outside = 25
    for name, (s, p) in RUNS.items():
        r = life(s, p, seed, outside)
        if name == "base":
            outside = r[0] / 25
        print(seed, f"{name:17s} deer/km2 {r[0]/25:5.1f}  swing {r[1]:6.1f}  hinds' swing {r[2]:6.1f}  worst year prime hinds {r[3]:.2f}  hunger deaths in the worst month {r[4]:.2f}{'  DIED OUT' if r[5] else ''}", flush=True)
