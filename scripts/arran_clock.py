"""What a year on Arran costs, by number of deer: scripts/arena.sh scripts/arran_clock.py"""

import time

import numpy as np

from wights.arena import Arena
from wights.herd import Herd
from wights.start import founders

a = Arena("arran")
a.greet()
for n in (100, 2000, 8000):
    a.plants.next = None
    a.herd = Herd(a.plants.land, a.plants.standing(), 1, species=a.body)
    founders(a.herd, n, seed=1)
    if n == 100:
        a.year()  # to compile
    else:
        parts, t0, step = {}, time.time(), a.herd.step
        def timed(food, tell=-1):
            t = time.time()
            out = step(food, tell)
            parts["deer"] = parts.get("deer", 0) + time.time() - t
            return out
        a.herd.step = timed
        a.year()
        print(f"{n} deer on {a.km2:.0f} km2: a year {time.time() - t0:.1f} s, of it the deer {parts['deer']:.1f} s; {a.herd.n} left", flush=True)
