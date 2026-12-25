"""60 deer on 25 km2 of weald's plants, ten years, with the winter of docs/predictions.md 95: out/few_winter/<draw>.npy; then few_pick.py out/few_winter.
uv run --with "weald @ git+file://weald@28d4b57" python scripts/few_winter.py DRAW KEEP_WINTER_X"""

import sys
from pathlib import Path

import numpy as np
from joint import build, draws, measured, run

from wights.wealdplants import WealdPlants

i, x = int(sys.argv[1]), float(sys.argv[2])
to = Path("out/few_winter")
to.mkdir(parents=True, exist_ok=True)
s, p = build(draws()[i])
np.save(to / f"{i}.npy", run(s._replace(keep_winter=s.keep_winter * x, one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0, keep_least=0.30), measured(p), 10, 60, seed=i % 5, ground=WealdPlants))
