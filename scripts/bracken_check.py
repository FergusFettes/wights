"""Does weald's bracken keep off peat and stop short of the whole hill at Rannoch? The ground alone, no mouths, trees standing still (docs/predictions.md 150).
COVER=today scripts/arena.sh scripts/bracken_check.py SEED [YEARS]     by tens: ground it is on, all dry land, open hill, cells half bog or more by the 2024 map, and the open hill by height of warmth"""

import sys

import numpy as np
from open_hill import MAP, open_hill

seed, years = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 100
a, hill = open_hill("rannoch", seed, "low")
p = a.plants
b = list(p.plants.model.gl_names).index("bracken")
with np.load(MAP) as z:
    bog = (z["bog"] >= 0.5) & a.dry
warm = p.tas.mean(-1)
half = np.median(warm[hill])
where = {"land": a.dry, "open": hill, "bog": bog, "open, no bog, warm half": hill & ~bog & (warm >= half), "open, no bog, cold half": hill & ~bog & (warm < half)}


def told(year):
    on = (np.asarray(p.state["gl_here"], float)[..., b] * p.frac).sum(-1)
    print(seed, "year", year, "; ".join(f"{k} {on[v].mean():.3f}" for k, v in where.items()), flush=True)


told(0)
stock = p.standing()
for y in range(years):
    for m in range(12):
        p.food(12 * y + m, stock)
    if y % 10 == 9:
        told(y + 1)
