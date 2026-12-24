"""Few deer for ten years and a herd for a hundred on weald's plants, with body numbers changed by name.
scripts/long_weald.py NAME DRAW... [field=value ...]     out/long/<NAME>_<draw>.npz"""

import sys
from pathlib import Path

import numpy as np
from joint import build, draws, run

from wights.wealdplants import WealdPlants

Path("out/long").mkdir(parents=True, exist_ok=True)
name, rest, D = sys.argv[1], sys.argv[2:], draws()
change = {k: float(v) for k, v in (a.split("=") for a in rest if "=" in a)}
for i in (int(a) for a in rest if "=" not in a):
    s, p = build(D[i])
    s = s._replace(**change)
    np.savez(f"out/long/{name}_{i}.npz", few=run(s, p, 10, 60, seed=i % 5, ground=WealdPlants), long=run(s, p, 100, 430, seed=i % 5, ground=WealdPlants))
