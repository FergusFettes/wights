"""Seconds a year for the 1 km form on made-up ground the size of Britain, full of deer. scripts/coarse_speed.py [side=480] [reach=11]"""

import sys
import time

import numba
import numpy as np

from wights.coarse import Coarse, load

o = {k: int(v) for k, v in (a.split("=") for a in sys.argv[1:])}
side, reach = o.get("side", 480), o.get("reach", 11)
r = load("data/coarse/3.npz")
rng = np.random.default_rng(0)
room = rng.dirichlet([0.4, 1.3, 0.9, 0.3], (side, side)) @ r.room
n = int(room.sum() * 0.9)
c = Coarse(rng.integers(0, 2, n), np.minimum(rng.geometric(0.2, n) - 1, 14), rng.uniform(0, side, n), rng.uniform(0, side, n), room, r, reach=reach)
c.step()
t = time.time()
for _ in range(5):
    c.step()
s = (time.time() - t) / 5
print(f"{side * side} cells, {c.n} deer: {s:.2f} s a year on {numba.get_num_threads()} cores at most, {s * 10000 / 3600:.1f} hours for 10,000 years; reach {reach}")
