"""How unlike hinds of two years and more are in fat in February, by the spread of upkeep between animals, `vary`; against elk of the Black Hills (docs/predictions.md 72)."""

import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
from crash_rate import WORK
from crash_trace import start

from wights.standin import Supply

VARY = [float(v) for v in sys.argv[1:]] or [0.06, 0.12, 0.18, 0.24]


def one(job):
    """By February: mean fat share and its spread between hinds, in a herd kept at 100 deer on 25 km2."""
    vary, seed = job
    p, h = start(seed, Supply(chill=0.0), WORK | {"vary": vary})
    rng, out = np.random.default_rng([seed, 9]), []
    for t in range(12 * 25):
        if t % 12 == 9 and h.n > 100:  # taken in October, whoever it is
            h.reorder(np.sort(rng.permutation(h.n)[:100]))
        if t % 12 == 1:
            f = h.fat_share[(h.a["sex"] == 0) & (h.years >= 1.6)]
            out.append((f.mean(), f.std(ddof=1), len(f)))
        h.step(p.food(h.month, h.standing))
    return job, np.array(out[8:])


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        got = dict(pool.map(one, product(VARY, (1, 2, 3, 4))))
    print("| vary | mean fat in February, % | spread between hinds, points | over the mean |\n|---|---|---|---|\n| elk, 2011 to 2013 | 6.1, 7.1, 5.5 | 2.3, 1.3, 2.3 | 0.38, 0.18, 0.42 |")
    for v in VARY:
        r = np.concatenate([got[v, s] for s in (1, 2, 3, 4)])
        print(f"| {v} | {100 * r[:, 0].mean():.1f} | {100 * np.sqrt((r[:, 1] ** 2).mean()):.1f} | {(r[:, 1] / r[:, 0]).mean():.2f} |")
