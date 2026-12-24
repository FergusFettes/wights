"""How often a herd left alone loses half or more in a year, on ground like palimpsest's Lakes (docs/predictions.md 71)."""

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from joint import build, draws

from wights import RED_DEER, Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Supply
from wights.start import founders

N, KM2, YEARS = 20, 25.0, 70
WORK = dict(breed=1.0, build=0.08, womb_size=0.75)
ARMS = {"as theirs": (None, {}, {}, False), "even growth": (None, {}, {"vary_growth": 0.0}, False), "browse": (None, {}, {}, True), "working": (None, WORK, {}, True)}
ARMS |= {f"body {d}": (d, WORK, {}, True) for d in (3, 8, 12, 22, 31, 39)}


def one(job):
    """By year: head count on 1 January, share dead in the year, calves born to a head."""
    arm, seed = job
    draw, body, more, twig = ARMS[arm]
    s, supply = (RED_DEER, Supply(chill=0.0)) if draw is None else build(draws()[draw])
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed, supply=supply.__class__(**(vars(supply) | more)))
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=s._replace(**body))
    founders(h, 100, seed=seed)
    rows = []
    for _ in range(YEARS):
        n, dead, born = h.n, 0, 0
        for _ in range(12):
            f = p.food(h.month, h.standing)
            m = h.step(f if twig else replace(f, twig=-1))
            dead, born = dead + len(m.deaths), born + m.births
        rows.append((n / KM2, dead / max(n, 1), born / max(n, 1)))
    return job, np.array(rows)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        got = dict(pool.map(one, product(ARMS, (1, 2, 3))))
    print("| arm | crashes in 100 years | worst year | deer per km2, middle and most | years died out |\n|" + "---|" * 5)
    for arm in ARMS:
        r = np.stack([got[arm, s] for s in (1, 2, 3)])[:, 5:]
        live = r[..., 0] * KM2 >= 20
        print(f"| {arm} | {100 * ((r[..., 1] >= 0.5) & live).sum() / live.sum():.1f} | {r[..., 1][live].max():.2f} | {np.median(r[..., 0]):.0f}, {r[..., 0].max():.0f} | {(~live).mean():.2f} |")
    np.savez("out/crash.npz", **{f"{a}_{s}": v for (a, s), v in got.items()})
