"""Forecast of the kept diets from their sites alone (docs/predictions.md 69). Forest: Bialowieza; hill: eastern Cairngorms. Prints food shares: grass, dead grass, heather, browse."""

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

N = 30
BODIES = (0, 3, 8, 22, 31, 39)
FOREST = tuple(product((400, 800), (15, 50)))  # floor and browse in reach, kg/ha of wood a year: guessed
HILL = tuple(product((800,), (10, 50)))
MONTHS = {"forest": {"autumn": (8, 9, 10, 11), "winter": (0, 1, 2)}, "hill": {"January": (0,), "April": (3,)}}


def one(job):
    place, body, (floor, browse) = job
    s, supply = build(draws()[body])
    supply = supply.__class__(**(vars(supply) | {"wood": (floor, browse)}))
    p = Pasture(Land(100.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.0, 1.0, 0.0, seed=body, supply=supply)
    if place == "forest":
        crowns = np.full((N, N), 0.9)
    else:
        z, w = (smooth(np.random.default_rng([body, k]), N, 3) for k in (9, 10))
        crowns = 0.7 * (z >= np.quantile(z, 0.89))
        a, b = np.quantile(w, [0.11, 0.48])
        p.open[...] = np.stack([w < a, w >= b, (w >= a) & (w < b)], -1)
    p.lay(crowns)
    h = Herd(p.land, p.standing(0), body, species=s._replace(breed=1.0, build=0.08, womb_size=0.75))
    founders(h, 45, seed=body)
    ate = np.zeros((12, 4))
    for t in range(24):
        ate[t % 12] += h.step(p.food(h.month, h.standing)).eaten.sum((0, 1))
    got = np.array([ate[list(m)].sum(0) for m in MONTHS[place].values()])
    return job, got / got.sum(1, keepdims=True)


if __name__ == "__main__":
    jobs = [(p, b, g) for p, gs in (("forest", FOREST), ("hill", HILL)) for b in BODIES for g in gs]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, jobs))
    for place, gs in (("forest", FOREST), ("hill", HILL)):
        for g, (i, when) in product(gs, enumerate(MONTHS[place])):
            d = np.array([x[i] for j, x in got if j[0] == place and j[2] == g])
            print(place, g, when, np.round(np.nanmean(d, 0), 2), "browse, bodies", np.round(np.nanmin(d[:, 3]), 2), np.round(np.nanmax(d[:, 3]), 2))
