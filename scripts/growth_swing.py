"""How much grass growth differs between years on weald's plants with next to no deer, Tiree's weather 1961 to 1985: with both parts, with weald's own weather only, and with chance only in our part.
scripts/growth_swing.py DRAW...     measured beside Kirkton, 21 % used, 13 to 30 %"""

import sys

import numpy as np
from joint import build, draws, tiree

from wights import Herd
from wights.start import founders
from wights.wealdplants import WealdPlants

for i in map(int, sys.argv[1:]):
    s, p = build(draws()[i])
    out = {}
    for name in ("as run", "weald's weather alone", "weald's weather and chance"):
        sq = WealdPlants(1000.0, 100.0, i % 5, p, tiree())
        if name != "as run":
            sq.much = (lambda y: 1.0) if name == "weald's weather alone" else sq.year
        h = Herd(sq.land, sq.standing(5), i % 5, 12 * 1961 + 5, s)
        founders(h, 1, 0)
        g = np.zeros((24, 4))
        for m in range(24 * 12):  # years from June to May
            f = sq.food(h.month, h.standing)
            g[m // 12] += np.asarray(f.growth).mean((0, 1))
            h.step(f)
        g = g[4:]
        out[name] = g[:, 0] + g[:, 3]
        x = out[name] / out[name].mean()
        print(f"draw {i:2d} drawn {p.vary_growth:.2f}, {name:27s} grass {out[name].mean():5.0f} kg/ha a year, spread {x.std():.2f}, worst of 20 years {x.min():.2f}, best {x.max():.2f}", flush=True)
