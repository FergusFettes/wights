"""Heather in the diet of deer on two hills to build on, by ground and by heath_mix (docs/predictions.md 70)."""

import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from joint import build, draws

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import smooth
from wights.start import founders

N, BODIES = 30, (0, 3, 8, 22)
# yearly growth, kg/ha: grass and heather of the heath, then of the wet ground
GROUNDS = {"as made up": ((700, 1300), (1800, 200)), "bog with heather": ((700, 1300), (900, 1300)), "and a poorer heath": ((200, 1770), (900, 1300))}


def hill(body, ground, mix, shares, months, per_km2, years=2, only=None):
    """Share of green, dead, heather in the food of `months`, the last of `years`."""
    s, supply = build(draws()[body])
    supply = supply.__class__(**(vars(supply) | dict(zip(("heath", "wet"), GROUNDS[ground]))))
    w = smooth(np.random.default_rng([body, 10]), N, 2)
    a, b = np.quantile(w, [shares[0], 1 - shares[1]]) if shares[0] + shares[1] < 1 else [np.quantile(w, shares[0])] * 2
    p = Pasture(Land(100.0, np.zeros((N, N)), np.ones((N, N), bool)), w < a, w >= b, (w >= a) & (w < b), seed=body, supply=supply)
    start = 0 if years > 1 else months[0]
    h = Herd(p.land, p.standing(start), body, month=start, species=s._replace(breed=1.0, build=0.08, womb_size=0.75, heath_mix=mix))
    founders(h, round(per_km2 * 9), seed=body)
    ate = np.zeros((12, 4))
    for _ in range(12 * years if years > 1 else len(months)):
        m = h.month % 12
        got = h.step(p.food(h.month, h.standing)).eaten.sum((0, 1))
        ate[m] = got
    got = ate[list(months) if only is None else [only]].sum(0)
    return got[:3] / got.sum()


def one(job):
    g, mix, body = job
    return job, np.r_[hill(body, g, mix, (0.11, 0.52), (3,), 8), hill(body, g, mix, (0.2, 0.8), (5, 6), 250, 1)]


if __name__ == "__main__":
    mixes = [float(a) for a in sys.argv[1:]] or [0.0, 0.5, 1.0, 2.0, 4.0]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, product(GROUNDS, mixes, BODIES)))
    print("Cairngorms, April: heather 0.58, grass and herbs 0.39. Mosaic plots, June and July: grass 0.27 on one site, 0.45 on the other")
    print("| ground | mix | April: green | dead | heather | June: green and dead | heather |\n|" + "---|" * 7)
    for g, mix in product(GROUNDS, mixes):
        d = np.nanmean([x for j, x in got if j[:2] == (g, mix)], 0)
        print(f"| {g} | {mix} | {d[0]:.2f} | {d[1]:.2f} | {d[2]:.2f} | {d[3] + d[4]:.2f} | {d[5]:.2f} |")
