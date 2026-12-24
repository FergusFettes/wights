"""60 deer on 25 km2 of weald's plants, ten years, for draws FROM to TO of scripts/joint.py (docs/predictions.md 46): out/few_weald_28d4b57/<draw>.npy
uv run --with "weald @ git+file://weald@28d4b57" python scripts/few_weald.py FROM TO"""

import sys
from pathlib import Path

import numpy as np
from joint import build, draws, run

from wights.wealdplants import WealdPlants

Path("out/few_weald_28d4b57").mkdir(parents=True, exist_ok=True)
D = draws()
for i in range(int(sys.argv[1]), int(sys.argv[2])):
    s, p = build(D[i])
    np.save(f"out/few_weald_28d4b57/{i}.npy", run(s, p, 10, 60, seed=i % 5, ground=WealdPlants))
