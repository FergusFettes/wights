"""60 deer on 25 km2 of weald's plants, ten years, for draws FROM to TO of scripts/joint.py (docs/predictions.md 46): out/few_weald_28d4b57/<draw>.npy
uv run --with "weald @ git+file://weald@28d4b57" python scripts/few_weald.py FROM TO [HEATH_MIX [DIET]]"""

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from joint import build, draws, run

from wights.wealdplants import WealdPlants

mix = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
diet = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
to = Path("out/few_weald_28d4b57" + (f"_heath{mix:g}" if mix else "") + ("_diet" if diet else ""))
to.mkdir(parents=True, exist_ok=True)
D = draws()
for i in range(int(sys.argv[1]), int(sys.argv[2])):
    s, p = build(D[i])
    np.save(to / f"{i}.npy", run(s._replace(heath_mix=mix), replace(p, diet=diet), 10, 60, seed=i % 5, ground=WealdPlants))
