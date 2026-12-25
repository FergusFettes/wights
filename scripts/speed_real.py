"""Seconds a year inside the engine on real ground, ten deer per km2, and the herd's digest at the end; least of three. Ground plants settled five years, trees still.
scripts/arena.sh scripts/speed_real.py PLACE [sward]"""

import sys
import time

import numpy as np

from wights import browse
from wights.arena import EATERS, Arena
from wights.herd import Herd
from wights.standin import Supply
from wights.start import founders

place, sward = sys.argv[1], "sward" in sys.argv[2:]
a = Arena(place, 1, wood=False, supply=Supply(stand=1.0, thick=1.0) if sward else None, body=dict(one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0) if sward else None)
a.greet()
a.plants.settle = 5
a.plants.settled()
start, best = dict(a.plants.state), np.inf
for turn in range(3):
    a.plants.state, a.plants.next = dict(start), None
    a.plants.land.__dict__.pop("_seen_for", None)  # ways over the water are asked anew
    h = Herd(a.plants.land, a.plants.standing(), 1, species=a.body)
    founders(h, round(10 * a.km2), seed=1)
    spent, none = 0.0, 0
    for _ in range(12):
        f = a.plants.food(h.month, h.standing)
        if turn == 0 and h.month == 0:  # the compiler's own time is not the engine's
            h.step(f)
            continue
        none += int((h.standing[..., [0, 1, 3]].sum(-1) <= 0)[a.dry].sum())
        t = time.process_time()
        h.step(f)
        spent += time.process_time() - t
    if turn:
        best = min(best, spent)
print(f"{place}{' sward' if sward else ''}: {best:.2f} s a year in the engine, {h.n} deer, digest {h.digest()[:16]}, dry cells with no grass in a month {none} of {12 * int(a.dry.sum())}", flush=True)
shape = (200, 200, 16)
rng = np.random.default_rng(0)
offer = rng.random(shape) * (rng.random(shape) < 0.4)
choice = np.array(list(EATERS["high"].values()))
t = []
for _ in range(3):
    s = time.process_time()
    browse.split(rng.random(shape[:2]) * offer.sum(-1), offer, choice)
    t.append(time.process_time() - s)
print(f"split, 200 x 200 cells, 16 trees: {1000 * min(t):.0f} ms")
